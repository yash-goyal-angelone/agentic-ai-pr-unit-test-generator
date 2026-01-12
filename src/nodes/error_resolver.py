"""
Error Resolver Node.

Analyzes test errors and fixes them using LLM.
"""

import structlog

from ..agents.state import AgentState, GeneratedTest, PromptRecord, WorkflowStatus
from ..integrations.pragya_llm import PragyaLLM
from ..utils.prompts import ERROR_RESOLVER_PROMPT

logger = structlog.get_logger()


def extract_imports_from_code(code: str) -> list[str]:
    """Extract import statements from Go code."""
    imports = []
    in_import_block = False
    
    for line in code.split("\n"):
        stripped = line.strip()
        
        # Single-line import
        if stripped.startswith("import \"") or stripped.startswith("import `"):
            imports.append(stripped)
        
        # Start of multi-line import block
        elif stripped.startswith("import ("):
            in_import_block = True
        
        # End of import block
        elif in_import_block and stripped == ")":
            in_import_block = False
        
        # Inside import block
        elif in_import_block and stripped:
            imports.append(stripped)
    
    return imports


def build_error_context(state: AgentState) -> str:
    """Build context for error resolution."""
    context_parts = []

    if not state.last_test_result:
        return ""

    result = state.last_test_result

    # ⚠️ CRITICAL: Show correct imports from source files FIRST
    context_parts.append("## ⚠️ CRITICAL: CORRECT IMPORT PATHS FROM SOURCE FILES")
    context_parts.append("You MUST use EXACTLY these import paths. Do NOT invent your own:")
    context_parts.append("")
    
    all_imports = set()
    for change in state.code_changes:
        if change.new_content:
            imports = extract_imports_from_code(change.new_content)
            for imp in imports:
                all_imports.add(imp)
    
    if all_imports:
        context_parts.append("```go")
        for imp in sorted(all_imports):
            context_parts.append(f"    {imp}")
        context_parts.append("```")
        context_parts.append("")
        context_parts.append("**USE THESE EXACT PATHS** - especially for angel-one packages!")
        context_parts.append("")

    # Include the error output
    context_parts.append("## Test Execution Output")
    context_parts.append(f"```\n{result.output[:5000]}\n```")

    # Compile errors
    if result.compile_errors:
        context_parts.append("\n## Compile Errors")
        for error in result.compile_errors:
            context_parts.append(f"- {error}")

    # Test failures
    if result.test_failures:
        context_parts.append("\n## Test Failures")
        for failure in result.test_failures:
            context_parts.append(f"```\n{failure}\n```")

    # Panic traces
    if result.panic_traces:
        context_parts.append("\n## Panic Traces")
        for trace in result.panic_traces:
            context_parts.append(f"```\n{trace[:1000]}\n```")

    # Current test code
    context_parts.append("\n## Current Test Code")
    for test in state.generated_tests:
        context_parts.append(f"\n### {test.file_path}")
        content = test.content
        if len(content) > 3000:
            content = content[:3000] + "\n... (truncated)"
        context_parts.append(f"```go\n{content}\n```")

    # Related source code
    context_parts.append("\n## Source Code Being Tested")
    for change in state.code_changes:
        if change.new_content:
            context_parts.append(f"\n### {change.file_path}")
            content = change.new_content
            if len(content) > 2000:
                content = content[:2000] + "\n... (truncated)"
            context_parts.append(f"```go\n{content}\n```")

    return "\n".join(context_parts)


def fix_common_code_errors(code: str) -> str:
    """
    Fix common code errors like typos.
    """
    import re
    fixes = [
        (r'\bconsts\.', 'constants.'),  # consts -> constants typo
    ]
    
    fixed = code
    for pattern, replacement in fixes:
        fixed = re.sub(pattern, replacement, fixed)
    return fixed


def add_missing_imports(code: str) -> str:
    """
    Add commonly used imports that are missing.
    """
    import re
    
    missing_imports = [
        ('constants.', '"github.com/angel-one/amx-core/constants"'),
        ('models.', '"github.com/angel-one/amx-core/models"'),
    ]
    
    for usage, import_path in missing_imports:
        if usage in code and import_path not in code:
            code = re.sub(
                r'(import\s*\(\s*\n)',
                rf'\1\t{import_path}\n',
                code
            )
            logger.info("added_missing_import", package=usage.rstrip('.'))
    
    return code


def fix_common_import_errors(code: str) -> str:
    """
    Post-process code to fix common import path errors.
    Uses regex patterns to catch variations.
    """
    import re
    
    # Known incorrect import patterns and their corrections
    known_fixes = [
        # scripmasterpayload is inside scripmasterpoller (NESTED!)
        (
            r'"github\.com/angel-one/scrip-master-poller/scripmasterpayload"',
            '"github.com/angel-one/scrip-master-poller/scripmasterpoller/scripmasterpayload"'
        ),
        (
            r'"github\.com/angel-one/amx-core/utils/scripmasterpayload"',
            '"github.com/angel-one/scrip-master-poller/scripmasterpoller/scripmasterpayload"'
        ),
        (
            r'"github\.com/angel-one/amx-core/scripmasterpayload"',
            '"github.com/angel-one/scrip-master-poller/scripmasterpoller/scripmasterpayload"'
        ),
        # scripmasterpoller package
        (
            r'"github\.com/angel-one/amx-core/scripmasterpoller"',
            '"github.com/angel-one/scrip-master-poller/scripmasterpoller"'
        ),
        # arom-market-timing-poller packages
        (
            r'"github\.com/angel-one/amx-core/arommarkettimingpoller"',
            '"github.com/angel-one/arom-market-timing-poller/arommarkettimingpoller"'
        ),
        # go-utils packages
        (
            r'"github\.com/angel-one/amx-core/utils/goutils"',
            '"github.com/angel-one/go-utils"'
        ),
        # go-cache-client
        (
            r'"github\.com/angel-one/amx-core/cache"',
            '"github.com/angel-one/go-cache-client"'
        ),
    ]
    
    fixed_code = code
    for wrong_pattern, right in known_fixes:
        if re.search(wrong_pattern, fixed_code):
            fixed_code = re.sub(wrong_pattern, right, fixed_code)
            logger.info("fixed_import_path", pattern=wrong_pattern[:40], replacement=right[:50])
    
    return fixed_code


def fix_truncated_code(code: str) -> str:
    """
    Attempt to fix obviously truncated code by:
    1. Removing incomplete statements
    2. Adding missing closing braces
    """
    import re
    
    lines = code.split("\n")
    fixed_lines = []
    
    # Patterns indicating truncated lines - only in last 5 lines
    truncated_patterns = [
        r'^\s*[A-Z]\w*:\s*$',              # Field name with colon but no value
        r'^\s*[a-z]\w*\s*=\s*$',           # Assignment with no value
    ]
    
    for i, line in enumerate(lines):
        stripped = line.rstrip()
        
        # Only check last 5 lines for truncation
        if i >= len(lines) - 5:
            is_truncated = False
            for pattern in truncated_patterns:
                if re.match(pattern, stripped):
                    is_truncated = True
                    logger.warning("removing_truncated_line", line=i+1)
                    break
            
            if is_truncated:
                continue  # Skip this line but keep processing
        
        fixed_lines.append(line)
    
    code = "\n".join(fixed_lines)
    
    # Fix unbalanced braces
    open_braces = code.count('{')
    close_braces = code.count('}')
    
    if open_braces > close_braces:
        missing = open_braces - close_braces
        closing_lines = []
        for i in range(missing):
            if i < missing - 1:
                closing_lines.append("\t" * max(0, missing - 1 - i) + "},")
            else:
                closing_lines.append("}")
        
        code = code.rstrip() + "\n" + "\n".join(closing_lines) + "\n"
        logger.warning("fixed_truncated_code", missing_braces=missing)
    
    # Fix unbalanced parentheses
    open_parens = code.count('(')
    close_parens = code.count(')')
    
    if open_parens > close_parens:
        missing_parens = open_parens - close_parens
        code = code.rstrip() + (")" * missing_parens) + "\n"
        logger.warning("fixed_missing_parentheses", missing=missing_parens)
    
    return code


def validate_type_assertions(code: str) -> tuple[str, list[str]]:
    """
    Check for and fix invalid type assertions/conversions.
    """
    import re
    warnings = []
    fixed_code = code
    
    # Remove invalid interface checks for struct-like types
    struct_like_types = ['Poller', 'Client', 'Service', 'Manager', 'Handler', 'Config', 'Provider']
    interface_check_pattern = r'var\s+_\s+(\w+(?:\.\w+)?)\s*=\s*\(\*\w+\)\(nil\)\s*\n?'
    
    def remove_if_struct_check(match):
        type_name = match.group(1)
        if any(s in type_name for s in struct_like_types):
            warnings.append(f"Removed invalid interface check: {type_name}")
            return "// Removed: interface check not valid for struct type\n"
        return match.group(0)
    
    fixed_code = re.sub(interface_check_pattern, remove_if_struct_check, fixed_code)
    
    return fixed_code, warnings


def fix_missing_trailing_commas(code: str) -> str:
    """
    Fix missing trailing commas in Go composite literals.
    """
    import re
    
    lines = code.split("\n")
    fixed_lines = []
    
    for i, line in enumerate(lines):
        stripped = line.rstrip()
        
        if not stripped:
            fixed_lines.append(line)
            continue
        
        # Look at next non-empty line
        next_meaningful_line = ""
        for j in range(i + 1, min(i + 3, len(lines))):
            next_stripped = lines[j].strip()
            if next_stripped:
                next_meaningful_line = next_stripped
                break
        
        # Pattern 1: Struct field without comma followed by closing brace
        if next_meaningful_line.startswith("}"):
            if re.search(r':\s*[^,{}\[\]]+\s*$', stripped):
                if not stripped.endswith(",") and not stripped.endswith("{"):
                    stripped = stripped + ","
                    logger.info("added_trailing_comma", line=i+1)
        
        # Pattern 2: `}` followed by `{` needs to be `},`
        if stripped == "}" and next_meaningful_line.startswith("{"):
            stripped = "},"
            logger.info("added_trailing_comma_to_brace", line=i+1)
        
        # Pattern 3: `}` at end followed by `{`
        if re.search(r'}\s*$', stripped) and not stripped.endswith("},"):
            if next_meaningful_line.startswith("{"):
                stripped = re.sub(r'}\s*$', '},', stripped)
                logger.info("added_trailing_comma_after_brace", line=i+1)
        
        leading_whitespace = line[:len(line) - len(line.lstrip())]
        fixed_lines.append(leading_whitespace + stripped.lstrip())
    
    return "\n".join(fixed_lines)


def fix_test_package_name(test_code: str, source_package: str) -> str:
    """
    Fix the package declaration in generated test code.
    
    Ensures the test package matches the source package (with _test suffix).
    """
    import re
    
    if not source_package:
        return test_code
    
    # Expected test package name
    expected_pkg = f"{source_package}_test"
    
    # Find current package declaration
    match = re.search(r"^package\s+(\w+)", test_code, re.MULTILINE)
    if not match:
        return f"package {expected_pkg}\n\n{test_code}"
    
    current_pkg = match.group(1)
    
    # Check if package is correct
    if current_pkg == source_package or current_pkg == expected_pkg:
        return test_code
    
    # Package is wrong - fix it
    logger.warning(
        "fixing_incorrect_package_in_error_resolver",
        current=current_pkg,
        expected=expected_pkg,
    )
    
    fixed_code = re.sub(
        r"^package\s+\w+",
        f"package {expected_pkg}",
        test_code,
        count=1,
        flags=re.MULTILINE
    )
    
    return fixed_code


def remove_self_imports(code: str, file_path: str) -> str:
    """
    Remove imports that would cause an import cycle.
    
    In Go, a test file in package X cannot import package X.
    """
    import re
    
    # Extract package directory from file path
    path_parts = file_path.replace("_test.go", "").replace(".go", "").split("/")
    
    # Build possible self-import patterns
    self_import_patterns = []
    
    if len(path_parts) >= 2:
        pkg_path = "/".join(path_parts[:-1])
        self_import_patterns.append(f'"github.com/angel-one/amx-core/{pkg_path}"')
        
    if len(path_parts) >= 1:
        pkg_dir = path_parts[-2] if len(path_parts) >= 2 else path_parts[0]
        self_import_patterns.append(f'amx-core/{pkg_dir}"')
    
    # Remove self-imports
    lines = code.split("\n")
    filtered_lines = []
    removed_imports = []
    in_import_block = False
    
    for line in lines:
        stripped = line.strip()
        
        if stripped.startswith("import ("):
            in_import_block = True
            filtered_lines.append(line)
            continue
        elif in_import_block and stripped == ")":
            in_import_block = False
            filtered_lines.append(line)
            continue
        
        is_self_import = False
        for pattern in self_import_patterns:
            if pattern in line:
                is_self_import = True
                removed_imports.append(line.strip())
                break
        
        if not is_self_import:
            filtered_lines.append(line)
    
    if removed_imports:
        logger.warning("removed_self_imports", imports=removed_imports)
    
    return "\n".join(filtered_lines)


def extract_fixed_code(response: str, file_path: str) -> str:
    """
    Extract fixed Go test code from LLM response, removing markdown code fences.
    
    Handles various formats:
    - ```go\\ncode\\n```
    - ```\\ncode\\n```
    - Plain code without fences
    """
    code = response
    
    # Remove markdown code fences
    # Pattern 1: ```go\n...\n```
    if "```go" in code:
        start = code.find("```go")
        # Find the newline after ```go
        newline_after_fence = code.find("\n", start)
        if newline_after_fence != -1:
            start = newline_after_fence + 1
        else:
            start = start + 5  # Skip ```go
        
        # Find closing ```
        end = code.find("```", start)
        if end > start:
            code = code[start:end]
    
    # Pattern 2: ```\n...\n``` (generic code block)
    elif "```" in code:
        start = code.find("```")
        # Skip past ``` and any language identifier
        newline = code.find("\n", start)
        if newline > start and newline - start < 20:
            start = newline + 1
        else:
            start = start + 3
        
        # Find closing ```
        end = code.find("```", start)
        if end > start:
            code = code[start:end]
    
    # Clean up the extracted code
    code = code.strip()
    
    # Extra safety: remove any remaining backticks at start/end
    while code.startswith("```"):
        code = code[3:].strip()
    while code.endswith("```"):
        code = code[:-3].strip()
    
    # Remove any "go" or other language identifiers if they're on the first line alone
    lines = code.split("\n")
    if lines and lines[0].strip() in ["go", "golang", "Go"]:
        code = "\n".join(lines[1:]).strip()
    
    return code


def run(state: AgentState) -> AgentState:
    """
    Resolve test errors using LLM.
    
    This node:
    1. Analyzes error output from test execution
    2. Uses LLM to fix the issues
    3. Updates generated tests with fixes
    4. Increments retry counter
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with fixed tests
    """
    state.current_node = "error_resolver"
    state.retry_count += 1
    state.log_event("starting", {"retry_count": state.retry_count})

    if not state.last_test_result:
        logger.warning("no_test_result_to_resolve")
        return state

    if not state.generated_tests:
        logger.warning("no_tests_to_fix")
        return state

    try:
        from ..integrations.llm_router import get_coding_llm
        llm = get_coding_llm()  # Use Qwen for code fixing

        # Build error context
        context = build_error_context(state)

        if not context:
            logger.warning("no_error_context")
            return state

        # Print error resolution header
        print("\n" + "=" * 80)
        print(f"🔧 ERROR RESOLUTION - RETRY {state.retry_count}/3")
        print("=" * 80)
        
        result = state.last_test_result
        print(f"\n📊 Test Results:")
        print(f"   • Passed: {result.passed}")
        print(f"   • Compile Errors: {len(result.compile_errors)}")
        print(f"   • Test Failures: {len(result.test_failures)}")
        print(f"   • Panics: {len(result.panic_traces)}")
        
        if result.compile_errors:
            print(f"\n❌ Compile Errors:")
            for err in result.compile_errors[:5]:  # Show first 5
                print(f"   • {err[:100]}...")
        
        if result.test_failures:
            print(f"\n❌ Test Failures:")
            for fail in result.test_failures[:3]:  # Show first 3
                lines = fail.split('\n')[:3]
                for line in lines:
                    print(f"   {line[:80]}")
        
        print(f"\n📁 Files to fix: {len(state.generated_tests)}")
        print("-" * 60)

        # For each test file with errors, try to fix it
        fixed_tests = []
        fix_count = 0

        for test in state.generated_tests:
            # Check if this file has errors
            file_has_errors = any(
                test.file_path in error or any(
                    test.file_path in failure for failure in state.last_test_result.test_failures
                )
                for error in state.last_test_result.compile_errors
            )

            # Also check by just filename (not full path)
            filename = test.file_path.split("/")[-1]
            file_has_errors = file_has_errors or any(
                filename in error for error in state.last_test_result.compile_errors
            )
            file_has_errors = file_has_errors or any(
                filename in failure for failure in state.last_test_result.test_failures
            )

            if not file_has_errors and state.last_test_result.passed:
                # This file is fine, keep it
                fixed_tests.append(test)
                continue

            fix_count += 1
            print(f"\n[{fix_count}] 🔧 Fixing: {test.file_path}")
            logger.info("fixing_test_file", file=test.file_path, retry=state.retry_count)

            # Create the prompt - use replace() to avoid conflicts with {{}} in prompt templates
            prompt = ERROR_RESOLVER_PROMPT.replace("{context}", context)
            prompt = prompt.replace("{file_path}", test.file_path)
            prompt = prompt.replace("{current_code}", test.content)

            # Define system message for error resolver
            error_resolver_system_msg = (
                "You are an expert Go developer fixing unit test errors. "
                "Analyze the errors carefully and provide corrected test code. "
                "Focus on fixing compile errors first, then test logic issues. "
                "ALWAYS generate complete code - never stop mid-function."
            )

            # Call LLM with high max_tokens to avoid truncation
            response = llm.chat(
                messages=[
                    {
                        "role": "system",
                        "content": error_resolver_system_msg,
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                # No max_tokens limit - generate complete fixes
            )

            # Capture the prompt for later saving
            from datetime import datetime
            state.used_prompts.append(
                PromptRecord(
                    stage="error_resolver",
                    system_message=error_resolver_system_msg,
                    user_message=prompt,
                    timestamp=datetime.utcnow().isoformat(),
                    batch_info=f"retry {state.retry_count}/3, file: {test.file_path}",
                )
            )

            # Extract fixed code
            fixed_code = extract_fixed_code(response, test.file_path)
            
            # Get the source package name from code changes
            # Test file path: api/v5/aiGeneratedUnitTests_order_test.go
            # Source file path: api/v5/order.go
            source_package = None
            test_dir = "/".join(test.file_path.split("/")[:-1]) if "/" in test.file_path else ""
            for change in state.code_changes:
                change_dir = "/".join(change.file_path.split("/")[:-1]) if "/" in change.file_path else ""
                if change_dir == test_dir and change.new_content:
                    # Extract package from source
                    import re
                    pkg_match = re.search(r"^package\s+(\w+)", change.new_content, re.MULTILINE)
                    if pkg_match:
                        source_package = pkg_match.group(1)
                        break
            
            # Post-process to fix common errors
            # CRITICAL: Fix package name first
            if source_package:
                fixed_code = fix_test_package_name(fixed_code, source_package)
            fixed_code = fix_common_code_errors(fixed_code)
            fixed_code = fix_common_import_errors(fixed_code)
            fixed_code = add_missing_imports(fixed_code)
            
            # Fix truncated code (missing braces)
            fixed_code = fix_truncated_code(fixed_code)
            
            # Remove self-imports that cause import cycles
            fixed_code = remove_self_imports(fixed_code, test.file_path)
            
            # Fix missing trailing commas
            fixed_code = fix_missing_trailing_commas(fixed_code)
            
            # Check and fix invalid type assertions
            fixed_code, type_warnings = validate_type_assertions(fixed_code)
            if type_warnings:
                logger.warning("type_validation_warnings", warnings=type_warnings)

            if fixed_code and fixed_code != test.content:
                fixed_test = GeneratedTest(
                    file_path=test.file_path,
                    content=fixed_code,
                    functions_tested=test.functions_tested,
                    is_new_file=test.is_new_file,
                )
                fixed_tests.append(fixed_test)
                print(f"    ✅ Fixed successfully")
                logger.info("test_fixed", file=test.file_path)
            else:
                # Keep original if fix didn't produce new code
                fixed_tests.append(test)
                print(f"    ⚠️  No changes made")
                logger.warning("fix_produced_no_changes", file=test.file_path)

        state.generated_tests = fixed_tests
        
        # Print summary
        print("\n" + "-" * 60)
        print(f"✅ ERROR RESOLUTION COMPLETE (Retry {state.retry_count})")
        print(f"   Files processed: {len(fixed_tests)}")
        print("=" * 80 + "\n")
        
        state.log_event(
            "completed",
            {"tests_fixed": len(fixed_tests), "retry_count": state.retry_count},
        )

    except Exception as e:
        logger.error("error_resolver_failed", error=str(e))
        state.log_event("error", {"error": str(e)})
        # Don't modify tests on error, let it retry with same code

    return state

