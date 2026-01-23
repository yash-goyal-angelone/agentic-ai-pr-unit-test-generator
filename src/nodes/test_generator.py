"""
Test Generator Node.

Generates Go unit tests based on the test plan.
"""

import re
from typing import Optional

import structlog

from ..agents.state import AgentState, GeneratedTest, PromptRecord, WorkflowStatus
from ..integrations.pragya_llm import PragyaLLM
from ..utils.prompts import TEST_GENERATOR_PROMPT

logger = structlog.get_logger()


def get_test_file_path(source_path: str) -> str:
    """
    Convert a source file path to AI-generated test file path.
    
    Always creates a NEW file with 'aiGeneratedUnitTests_' prefix to avoid
    overwriting existing test files.
    
    Example: 
        orders/validation.go -> orders/aiGeneratedUnitTests_validation_test.go
        utils/validator/rms_validator.go -> utils/validator/aiGeneratedUnitTests_rms_validator_test.go
    """
    if source_path.endswith("_test.go"):
        return source_path
    
    # Split path and filename
    path_parts = source_path.rsplit("/", 1)
    
    if len(path_parts) == 2:
        directory, filename = path_parts
        # Remove .go and add prefix + _test.go
        base_name = filename.replace(".go", "")
        return f"{directory}/aiGeneratedUnitTests_{base_name}_test.go"
    else:
        # No directory, just filename
        filename = source_path
        base_name = filename.replace(".go", "")
        return f"aiGeneratedUnitTests_{base_name}_test.go"


def extract_package_name(content: str) -> Optional[str]:
    """Extract package name from Go file content."""
    match = re.search(r"^package\s+(\w+)", content, re.MULTILINE)
    return match.group(1) if match else None


def fix_test_package_name(test_code: str, source_package: str) -> str:
    """
    Fix the package declaration in generated test code.
    
    Ensures the test package matches the source package (with _test suffix).
    This handles cases where the LLM incorrectly derives the package name
    from the filename instead of the source package.
    
    Args:
        test_code: The generated test code
        source_package: The package name from the source file (e.g., "v5")
        
    Returns:
        Test code with corrected package declaration
    """
    if not source_package:
        return test_code
    
    # Expected test package name
    expected_pkg = f"{source_package}_test"
    
    # Find current package declaration
    match = re.search(r"^package\s+(\w+)", test_code, re.MULTILINE)
    if not match:
        # No package found, add one
        return f"package {expected_pkg}\n\n{test_code}"
    
    current_pkg = match.group(1)
    
    # Check if package is correct (either source_package or source_package_test)
    if current_pkg == source_package or current_pkg == expected_pkg:
        return test_code
    
    # Package is wrong - fix it
    logger.warning(
        "fixing_incorrect_package",
        current=current_pkg,
        expected=expected_pkg,
        reason="LLM used wrong package name"
    )
    
    # Replace the package declaration
    fixed_code = re.sub(
        r"^package\s+\w+",
        f"package {expected_pkg}",
        test_code,
        count=1,
        flags=re.MULTILINE
    )
    
    return fixed_code


def extract_imports_from_source(source_content: str) -> dict[str, str]:
    """
    Extract import paths from source Go file.
    Returns a dict mapping package alias/name to full import path.
    """
    imports = {}
    in_import_block = False
    
    for line in source_content.split("\n"):
        stripped = line.strip()
        
        # Single-line import: import "path/to/pkg"
        if stripped.startswith('import "') or stripped.startswith("import `"):
            match = re.search(r'import\s+["`]([^"`]+)["`]', stripped)
            if match:
                path = match.group(1)
                pkg_name = path.split("/")[-1]
                imports[pkg_name] = path
        
        # Start of multi-line import block
        elif stripped.startswith("import ("):
            in_import_block = True
        
        # End of import block
        elif in_import_block and stripped == ")":
            in_import_block = False
        
        # Inside import block
        elif in_import_block and stripped and not stripped.startswith("//"):
            # Handle aliased imports: alias "path/to/pkg"
            # Handle normal imports: "path/to/pkg"
            match = re.search(r'(?:(\w+)\s+)?["`]([^"`]+)["`]', stripped)
            if match:
                alias = match.group(1)
                path = match.group(2)
                pkg_name = alias if alias else path.split("/")[-1]
                imports[pkg_name] = path
    
    return imports


def validate_go_code(code: str) -> tuple[bool, list[str]]:
    """
    Validate that generated Go code is complete and syntactically valid.
    Returns (is_valid, list of issues).
    """
    issues = []
    
    # Check for package declaration
    if not re.search(r'^package\s+\w+', code, re.MULTILINE):
        issues.append("Missing package declaration")
    
    # Check for balanced braces
    open_braces = code.count('{')
    close_braces = code.count('}')
    if open_braces != close_braces:
        issues.append(f"Unbalanced braces: {open_braces} open, {close_braces} close")
    
    # Check for balanced parentheses
    open_parens = code.count('(')
    close_parens = code.count(')')
    if open_parens != close_parens:
        issues.append(f"Unbalanced parentheses: {open_parens} open, {close_parens} close")
    
    # Check for common truncation indicators
    truncation_patterns = [
        (r'func\s+\w+\([^)]*$', "Truncated function signature"),
        (r'{\s*$', "Code ends with open brace"),
        (r',\s*$', "Code ends with comma"),
        (r'\(\s*$', "Code ends with open parenthesis"),
        (r':\s*$', "Code ends with colon"),
    ]
    
    last_lines = "\n".join(code.strip().split("\n")[-3:])
    for pattern, msg in truncation_patterns:
        if re.search(pattern, last_lines):
            issues.append(f"Possible truncation: {msg}")
    
    # Check for at least one test function
    if not re.search(r'func\s+Test\w+\s*\(', code):
        issues.append("No test functions found")
    
    return len(issues) == 0, issues


def fix_common_code_errors(code: str) -> str:
    """
    Fix common code errors like typos.
    Only fixes code OUTSIDE of comments.
    """
    fixes = [
        # Common typos
        (r'\bconsts\.', 'constants.'),  # consts -> constants
    ]
    
    fixed_code = code
    for pattern, replacement in fixes:
        fixed_code = re.sub(pattern, replacement, fixed_code, flags=re.MULTILINE)
    
    # Don't remove lines - it breaks code structure
    # Instead, let the error resolver handle invalid code
    
    return fixed_code


def fix_unterminated_comments(code: str) -> str:
    """
    Fix unterminated block comments by adding closing */
    """
    # Count opening /* and closing */
    open_comments = code.count('/*')
    close_comments = code.count('*/')
    
    if open_comments > close_comments:
        # Add missing closing comments
        missing = open_comments - close_comments
        for _ in range(missing):
            code = code.rstrip() + '\n*/\n'
        logger.info("fixed_unterminated_comments", count=missing)
    
    return code


def fix_duplicate_imports(code: str) -> str:
    """
    Remove duplicate import lines.
    """
    import_match = re.search(r'import\s*\(\s*\n([\s\S]*?)\n\s*\)', code)
    if not import_match:
        return code
    
    imports_block = import_match.group(1)
    lines = imports_block.split('\n')
    
    seen = set()
    unique_lines = []
    for line in lines:
        # Extract the import path
        match = re.search(r'"([^"]+)"', line)
        if match:
            path = match.group(1)
            if path in seen:
                logger.info("removed_duplicate_import", path=path)
                continue
            seen.add(path)
        unique_lines.append(line)
    
    new_imports = '\n'.join(unique_lines)
    return code[:import_match.start(1)] + new_imports + code[import_match.end(1):]


def add_missing_imports(code: str) -> str:
    """
    Add commonly used imports that are missing.
    """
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


def remove_unused_imports(code: str) -> str:
    """
    Remove imports that look unused.
    Uses a simple heuristic: if package name + "." doesn't appear in code after imports, remove it.
    """
    # Find the imports block
    import_match = re.search(r'import\s*\(\s*\n([\s\S]*?)\n\s*\)', code)
    if not import_match:
        return code
    
    imports_block = import_match.group(1)
    import_lines = imports_block.split('\n')
    
    # Get code after imports
    code_after_imports = code[import_match.end():]
    
    removed_any = False
    new_imports = []
    
    for line in import_lines:
        line_stripped = line.strip()
        if not line_stripped or line_stripped.startswith('//'):
            new_imports.append(line)
            continue
        
        # Extract package path
        match = re.search(r'"([^"]+)"', line)
        if not match:
            new_imports.append(line)
            continue
        
        import_path = match.group(1)
        pkg_name = import_path.split('/')[-1]
        
        # Check for aliased imports: alias "path/to/pkg"
        alias_match = re.match(r'\s*(\w+)\s+"', line)
        if alias_match:
            pkg_name = alias_match.group(1)
        
        # Check if package is used in code (pkg_name.)
        usage_pattern = rf'\b{re.escape(pkg_name)}\.'
        if not re.search(usage_pattern, code_after_imports):
            # Not used, skip this import
            logger.info("removed_unused_import", package=pkg_name, path=import_path)
            removed_any = True
            continue
        
        new_imports.append(line)
    
    if removed_any:
        # Rebuild imports block
        new_imports_block = '\n'.join(new_imports)
        code = code[:import_match.start(1)] + new_imports_block + code[import_match.end(1):]
    
    return code


def fix_common_import_errors(code: str, source_imports: Optional[dict[str, str]] = None) -> str:
    """
    Post-process generated code to fix common import path errors.
    
    Uses source imports (if provided) to correct paths, plus known fixes.
    """
    fixed_code = code
    
    # Known incorrect import patterns and their corrections
    # These are common mistakes the LLM makes for angel-one packages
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
        # go-utils packages - common error patterns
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
    
    for wrong_pattern, right in known_fixes:
        fixed_code = re.sub(wrong_pattern, right, fixed_code)
    
    # If we have source imports, use them to fix any remaining issues
    if source_imports:
        for pkg_name, correct_path in source_imports.items():
            # Find incorrect variations of this import in the code
            # Pattern: import with wrong path but same package name at end
            wrong_pattern = rf'"[^"]*/{re.escape(pkg_name)}"'
            correct_import = f'"{correct_path}"'
            
            # Only replace if it's actually different
            matches = re.findall(wrong_pattern, fixed_code)
            for match in matches:
                if match != correct_import and pkg_name in match:
                    fixed_code = fixed_code.replace(match, correct_import)
                    logger.info("fixed_import_from_source", 
                               pkg=pkg_name, wrong=match, right=correct_import)
    
    return fixed_code


def fix_truncated_code(code: str, package_name: str) -> str:
    """
    Attempt to fix obviously truncated code by:
    1. Removing incomplete statements (lines ending with just field names)
    2. Adding missing closing braces
    3. Adding missing package declarations
    """
    lines = code.split("\n")
    fixed_lines = []
    
    # First pass: remove obviously truncated lines
    # Only remove if in the LAST 5 lines and clearly incomplete
    truncated_patterns = [
        r'^\s*[A-Z]\w*:\s*$',              # Field name with colon but no value (must start with capital)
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
                    logger.warning("removing_truncated_line", line=i+1, content=stripped[:50])
                    # Don't add this line, but continue checking others
                    break
            
            if is_truncated:
                continue  # Skip this line but keep processing
        
        fixed_lines.append(line)
    
    code = "\n".join(fixed_lines)
    
    # Second pass: ensure proper closing braces
    open_braces = code.count('{')
    close_braces = code.count('}')
    
    if open_braces > close_braces:
        missing = open_braces - close_braces
        # Add intelligent closing braces
        # Analyze context to determine proper indentation
        closing_lines = []
        
        # Find the last non-empty line to determine context
        last_lines = [l for l in fixed_lines[-5:] if l.strip()]
        if last_lines:
            last_line = last_lines[-1]
            indent = len(last_line) - len(last_line.lstrip())
            
            # If we're in a struct literal, close with proper commas
            if '{' in last_line or ':' in last_line:
                # Likely inside a struct, close with },
                for i in range(missing):
                    tabs = max(0, (indent // 4) - i) if indent > 0 else max(0, missing - 1 - i)
                    if i < missing - 1:
                        closing_lines.append("\t" * tabs + "},")
                    else:
                        closing_lines.append("}")
            else:
                # Generic closing
                for i in range(missing):
                    tabs = max(0, (indent // 4) - i) if indent > 0 else max(0, missing - 1 - i)
                    closing_lines.append("\t" * tabs + "}")
        else:
            # Fallback: just add closing braces
            closing_lines = ["}"] * missing
        
        code = code.rstrip() + "\n" + "\n".join(closing_lines) + "\n"
        logger.warning("fixed_truncated_code", missing_braces=missing)
    
    # Fix unbalanced parentheses
    open_parens = code.count('(')
    close_parens = code.count(')')
    
    if open_parens > close_parens:
        missing_parens = open_parens - close_parens
        code = code.rstrip() + (")" * missing_parens) + "\n"
        logger.warning("fixed_missing_parentheses", missing=missing_parens)
    
    # Ensure package declaration exists
    if not re.search(r'^package\s+\w+', code, re.MULTILINE):
        code = f"package {package_name}\n\n" + code
        logger.warning("added_missing_package_declaration", package=package_name)
    
    return code


def fix_missing_trailing_commas(code: str) -> str:
    """
    Fix missing trailing commas in Go composite literals.
    
    Go requires trailing commas when elements are on separate lines.
    Common patterns that need fixing:
    - Struct fields: `field: value` at end of line needs `,`
    - Test cases: `}` at end of test case needs `},`
    """
    lines = code.split("\n")
    fixed_lines = []
    
    for i, line in enumerate(lines):
        stripped = line.rstrip()
        
        # Skip empty lines
        if not stripped:
            fixed_lines.append(line)
            continue
        
        # Look at next non-empty line to determine context
        next_meaningful_line = ""
        for j in range(i + 1, min(i + 3, len(lines))):
            next_stripped = lines[j].strip()
            if next_stripped:
                next_meaningful_line = next_stripped
                break
        
        # Pattern 1: Line ends with value (no comma) followed by closing brace
        # e.g., `want: true` followed by `}`
        if (next_meaningful_line.startswith("}") or 
            next_meaningful_line.startswith("}")):
            
            # Check if current line looks like a struct field without comma
            if re.search(r':\s*[^,{}\[\]]+\s*$', stripped):
                # Add comma if missing
                if not stripped.endswith(",") and not stripped.endswith("{"):
                    stripped = stripped + ","
                    logger.info("added_trailing_comma", line=i+1)
        
        # Pattern 2: Line is just `}` followed by `{` (test case boundary)
        # e.g., `}` followed by `{` needs to be `},`
        if stripped == "}" and next_meaningful_line.startswith("{"):
            stripped = "},"
            logger.info("added_trailing_comma_to_brace", line=i+1)
        
        # Pattern 3: Line ends with `}` followed by another `{` on same line
        # Already should have comma but let's check
        if re.search(r'}\s*$', stripped) and not stripped.endswith("},"):
            if next_meaningful_line.startswith("{"):
                stripped = re.sub(r'}\s*$', '},', stripped)
                logger.info("added_trailing_comma_after_brace", line=i+1)
        
        # Rebuild the line with original indentation
        leading_whitespace = line[:len(line) - len(line.lstrip())]
        fixed_lines.append(leading_whitespace + stripped.lstrip())
    
    return "\n".join(fixed_lines)


def validate_type_assertions(code: str) -> tuple[str, list[str]]:
    """
    Check for and warn about potentially invalid type assertions/conversions.
    Also attempts to remove obviously problematic patterns.
    """
    warnings = []
    fixed_code = code
    
    # Pattern: var _ SomeType = (*MockType)(nil)
    # This only works for interfaces, not structs
    # Remove these lines entirely if they look like struct checks
    struct_like_types = ['Poller', 'Client', 'Service', 'Manager', 'Handler', 'Config', 'Provider']
    interface_check_pattern = r'var\s+_\s+(\w+(?:\.\w+)?)\s*=\s*\(\*\w+\)\(nil\)\s*\n?'
    
    def remove_if_struct_check(match):
        type_name = match.group(1)
        if any(s in type_name for s in struct_like_types):
            warnings.append(f"Removed invalid interface check for struct-like type: {type_name}")
            return "// Removed: interface check not valid for struct type\n"
        return match.group(0)
    
    fixed_code = re.sub(interface_check_pattern, remove_if_struct_check, fixed_code)
    
    # Pattern: converting to pointer of external struct - likely invalid
    # e.g., (*scripmasterpoller.ScripMasterPoller)(mock)
    invalid_conversion_pattern = r'\(\*(\w+\.\w+)\)\s*\(\w+\)'
    for match in re.finditer(invalid_conversion_pattern, fixed_code):
        full_type = match.group(1)
        if any(s in full_type for s in struct_like_types):
            warnings.append(f"Found potentially invalid type conversion: {match.group(0)}")
    
    return fixed_code, warnings


def remove_self_imports(code: str, file_path: str) -> str:
    """
    Remove imports that would cause an import cycle.
    
    In Go, a test file in package X cannot import package X.
    This detects and removes such self-imports.
    """
    # Extract the package path from the file path
    # e.g., utils/validator/rms_validator_test.go -> github.com/angel-one/amx-core/utils/validator
    
    # Common patterns for self-imports in amx-core
    path_parts = file_path.replace("_test.go", "").replace(".go", "").split("/")
    
    # Build possible self-import patterns
    self_import_patterns = []
    
    # Full path patterns
    if len(path_parts) >= 2:
        # e.g., "github.com/angel-one/amx-core/utils/validator"
        pkg_path = "/".join(path_parts[:-1])  # Remove filename
        self_import_patterns.append(f'"github.com/angel-one/amx-core/{pkg_path}"')
        
    if len(path_parts) >= 1:
        # Just the last directory
        pkg_dir = path_parts[-2] if len(path_parts) >= 2 else path_parts[0]
        # Match any import ending with this package name
        self_import_patterns.append(f'amx-core/{pkg_dir}"')
    
    # Remove self-imports
    lines = code.split("\n")
    filtered_lines = []
    removed_imports = []
    in_import_block = False
    
    for line in lines:
        stripped = line.strip()
        
        # Track import block
        if stripped.startswith("import ("):
            in_import_block = True
            filtered_lines.append(line)
            continue
        elif in_import_block and stripped == ")":
            in_import_block = False
            filtered_lines.append(line)
            continue
        
        # Check for self-import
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


def build_generation_context(state: AgentState, file_path: str) -> str:
    """Build context for test generation for a specific file."""
    context_parts = []

    # Find the relevant code change
    change = next(
        (c for c in state.code_changes if c.file_path == file_path),
        None,
    )
    
    if not change:
        return ""

    # ⚠️ CRITICAL: Show correct imports FIRST - these MUST be copied exactly
    if change.new_content:
        source_imports = extract_imports_from_source(change.new_content)
        if source_imports:
            context_parts.append("## ⚠️ CRITICAL: CORRECT IMPORT PATHS (COPY EXACTLY)")
            context_parts.append("The source file uses these imports. You MUST use the EXACT same paths:")
            context_parts.append("```go")
            context_parts.append("import (")
            for pkg_name, path in sorted(source_imports.items()):
                context_parts.append(f'    "{path}"')
            context_parts.append(")")
            context_parts.append("```")
            context_parts.append("")
            context_parts.append("⚠️ DO NOT modify or shorten these paths! Use them EXACTLY as shown.")
            context_parts.append("")

    # ⚠️ SHOW THE DIFF FIRST - This is what's being CHANGED
    if change.diff_hunks:
        context_parts.append("## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)")
        context_parts.append("These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:")
        context_parts.append("")
        for hunk in change.diff_hunks:
            context_parts.append(f"```diff\n{hunk}\n```")
        context_parts.append("")
        context_parts.append("**Your tests MUST cover the logic in the + (added) lines above.**")
        context_parts.append("Analyze each if/else, switch/case, and conditional to create tests for each branch.")
        context_parts.append("")

    # Source file content (full context)
    context_parts.append("## Full Source File (for context)")
    context_parts.append(f"File: {file_path}")
    if change.new_content:
        context_parts.append(f"```go\n{change.new_content}\n```")

    # Extract function signatures from source
    func_signatures = {}
    if change.new_content:
        # Pattern to match Go function declarations
        sig_pattern = r'func\s+(?:\([^)]+\)\s+)?(\w+)\s*\([^)]*\)\s*(?:\([^)]*\)|[^{]*)?{'
        for match in re.finditer(sig_pattern, change.new_content):
            func_line = change.new_content[match.start():match.end()-1].strip()
            func_name = match.group(1)
            func_signatures[func_name] = func_line

    # Functions to test with EXACT signatures
    if state.test_plan:
        relevant_items = [
            item for item in state.test_plan.items
            if item.file_path == file_path
        ]
        if relevant_items:
            context_parts.append("\n## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)")
            context_parts.append("Use EXACTLY these function signatures when writing tests:")
            context_parts.append("")
            for item in relevant_items:
                context_parts.append(f"\n### {item.function_name}")
                # Show exact signature if available
                if item.function_name in func_signatures:
                    context_parts.append(f"**EXACT SIGNATURE:**")
                    context_parts.append(f"```go")
                    context_parts.append(func_signatures[item.function_name])
                    context_parts.append(f"```")
                context_parts.append(f"Description: {item.description}")
                context_parts.append(f"Type: {item.test_type}")
                if item.edge_cases:
                    context_parts.append(f"Edge Cases: {', '.join(item.edge_cases)}")
                if item.negative_cases:
                    context_parts.append(f"Negative Cases: {', '.join(item.negative_cases)}")

    # Existing test patterns from RAG
    if state.rag_context and state.rag_context.existing_tests:
        context_parts.append("\n## Existing Test Patterns (Follow These Conventions)")
        for test in state.rag_context.existing_tests[:2]:
            test_path = test.get("file_path", "")
            content = test.get("content", "")
            if len(content) > 2500:
                content = content[:2500] + "\n... (truncated)"
            context_parts.append(f"\n### {test_path}")
            context_parts.append(f"```go\n{content}\n```")

    # Mock patterns
    if state.rag_context and state.rag_context.mock_patterns:
        context_parts.append("\n## Mock Patterns (Use If Needed)")
        for mock in state.rag_context.mock_patterns[:1]:
            mock_path = mock.get("file_path", "")
            content = mock.get("content", "")
            if len(content) > 1500:
                content = content[:1500] + "\n... (truncated)"
            context_parts.append(f"\n### {mock_path}")
            context_parts.append(f"```go\n{content}\n```")

    return "\n".join(context_parts)


def extract_go_code(response: str) -> str:
    """
    Extract Go code from LLM response, removing markdown code fences.
    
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
    # This handles cases where extraction failed partially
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
    Generate Go unit tests based on the test plan.
    
    This node:
    1. Groups test plan items by file
    2. Generates tests for each file
    3. Ensures tests follow repo conventions
    4. Creates proper package declarations and imports
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with generated tests
    """
    state.current_node = "test_generator"
    state.log_event("starting")

    if not state.test_plan or not state.test_plan.items:
        logger.warning("no_test_plan_items")
        return state

    try:
        from ..integrations.llm_router import get_coding_llm
        llm = get_coding_llm()  # Use Qwen for code generation
        generated_tests = []

        # Group test items by file
        files_to_test = {}
        for item in state.test_plan.items:
            if item.file_path not in files_to_test:
                files_to_test[item.file_path] = []
            files_to_test[item.file_path].append(item)

        # Print generation header
        print("\n" + "=" * 80)
        print("🔨 GENERATING TESTS")
        print("=" * 80)
        print(f"\n📊 Files to process: {len(files_to_test)}")
        print(f"\n⚠️  NOTE: Creating NEW test files with 'aiGeneratedUnitTests_' prefix")
        print("   This ensures existing tests are never overwritten!")
        print("-" * 60)
        
        file_count = 0
        total_files = len(files_to_test)

        for file_path, items in files_to_test.items():
            file_count += 1
            test_file_path = get_test_file_path(file_path)
            
            print(f"\n[{file_count}/{total_files}] 📄 Source: {file_path}")
            print(f"        ✨ Creating NEW: {test_file_path}")
            print(f"        📝 Functions: {', '.join([i.function_name for i in items])}")
            
            logger.info("generating_tests", file=file_path, functions=len(items), target=test_file_path)

            # Build context for this file
            context = build_generation_context(state, file_path)
            
            if not context:
                logger.warning("no_context_for_file", file=file_path)
                continue

            # Get package name
            change = next(
                (c for c in state.code_changes if c.file_path == file_path),
                None,
            )
            package_name = ""
            if change and change.new_content:
                package_name = extract_package_name(change.new_content) or ""

            # BATCH PROCESSING: Split functions into batches to work around 4096 token limit
            BATCH_SIZE = 6  # Generate tests for 6 functions at a time
            all_test_code_parts = []
            
            # Split items into batches
            batches = [items[i:i + BATCH_SIZE] for i in range(0, len(items), BATCH_SIZE)]
            
            if len(batches) > 1:
                print(f"        🔄 Splitting into {len(batches)} batches for comprehensive coverage")
                logger.info("batch_processing", total_batches=len(batches), batch_size=BATCH_SIZE)
            
            for batch_idx, batch in enumerate(batches):
                batch_function_names = [item.function_name for item in batch]
                
                if len(batches) > 1:
                    print(f"        ⏳ Batch {batch_idx + 1}/{len(batches)}: {', '.join(batch_function_names[:3])}{'...' if len(batch_function_names) > 3 else ''}")
                
                # Get package name for this batch
                change = next(
                    (c for c in state.code_changes if c.file_path == file_path),
                    None,
                )
                package_name = ""
                if change and change.new_content:
                    package_name = extract_package_name(change.new_content) or ""
                
                # Create batch-specific prompt
                batch_prompt = TEST_GENERATOR_PROMPT.replace("{context}", context)
                batch_prompt = batch_prompt.replace("{package_name}", package_name)
                batch_prompt = batch_prompt.replace("{function_names}", ", ".join(batch_function_names))
                batch_prompt = batch_prompt.replace("{file_path}", file_path)
                
                # Add batch-specific instructions
                if batch_idx > 0:
                    batch_prompt += f"\n\nIMPORTANT: This is batch {batch_idx + 1}/{len(batches)}. Only generate test functions, DO NOT repeat package declaration or imports."
                
                # Add user's custom additional prompt to ensure specific requirements are met in every batch
                if state.additional_prompt:
                    batch_prompt += f"\n\nUSER'S CRITICAL INSTRUCTIONS:\n{state.additional_prompt}"
                
                try:
                    # Define the system message
                    generator_system_msg = (
                        "You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. "
                        "Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. "
                        "\n\n"
                        "CRITICAL REQUIREMENTS:\n"
                        "1. Generate 3-5 comprehensive test functions PER target function\n"
                        "2. Test EVERY edge case, error path, and business logic branch\n"
                        "3. Include table-driven tests with 10+ test cases\n"
                        "4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO\n"
                        "5. Test ALL scenarios: success, validation errors, auth failures, edge cases\n"
                        "6. Add detailed comments explaining trading domain concepts\n"
                        "7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch\n"
                        "\n"
                        "Generate 10,000-15,000 characters of comprehensive test code for this batch."
                    )
                    
                    # Call LLM for this batch
                    response = llm.chat(
                        messages=[
                            {
                                "role": "system",
                                "content": generator_system_msg,
                            },
                            {"role": "user", "content": batch_prompt},
                        ],
                        temperature=0.2,
                        max_tokens=None,  # UNLIMITED
                    )
                    
                    # Capture the prompt for later saving
                    from datetime import datetime
                    batch_info_str = f"batch {batch_idx + 1}/{len(batches)}: {', '.join(batch_function_names)}" if len(batches) > 1 else None
                    state.used_prompts.append(
                        PromptRecord(
                            stage="test_generator",
                            system_message=generator_system_msg,
                            user_message=batch_prompt,
                            timestamp=datetime.utcnow().isoformat(),
                            batch_info=batch_info_str,
                        )
                    )
                    
                    batch_code = extract_go_code(response)
                    if batch_code:
                        all_test_code_parts.append(batch_code)
                        logger.info("batch_generated", batch=batch_idx + 1, chars=len(batch_code))
                    
                except Exception as e:
                    logger.error("batch_generation_failed", batch=batch_idx + 1, error=str(e))
                    print(f"        ❌ Batch {batch_idx + 1} failed: {str(e)}")
                    continue
            
            if not all_test_code_parts:
                logger.warning("no_code_generated", file=file_path)
                continue
            
            # Combine all batch parts into single test file
            if len(all_test_code_parts) == 1:
                test_code = all_test_code_parts[0]
            else:
                # Merge: Keep package + imports from first batch, append test functions from others
                test_code = all_test_code_parts[0]
                
                for part in all_test_code_parts[1:]:
                    # Extract only test functions (skip package/imports)
                    lines = part.splitlines()
                    in_import = False
                    test_functions_start = -1
                    
                    for i, line in enumerate(lines):
                        if line.strip().startswith("package "):
                            continue
                        if line.strip().startswith("import ("):
                            in_import = True
                            continue
                        if in_import and line.strip() == ")":
                            in_import = False
                            continue
                        if in_import:
                            continue
                        if line.strip().startswith("func Test") or line.strip().startswith("// Test") or line.strip().startswith("// ==="):
                            test_functions_start = i
                            break
                    
                    if test_functions_start >= 0:
                        test_code += "\n\n" + "\n".join(lines[test_functions_start:])
                
                logger.info("batches_combined", total_batches=len(all_test_code_parts), final_size=len(test_code))
                print(f"        ✅ Combined {len(all_test_code_parts)} batches → {len(test_code):,} characters")
            
            if not test_code:
                logger.warning("no_code_generated", file=file_path)
                continue

            # Extract imports from source file to use for corrections
            source_imports = {}
            if change and change.new_content:
                source_imports = extract_imports_from_source(change.new_content)
                logger.info("extracted_source_imports", count=len(source_imports))

            # Post-process to fix common errors
            # CRITICAL: Fix package name first (LLM often uses wrong package derived from filename)
            test_code = fix_test_package_name(test_code, package_name)
            test_code = fix_common_code_errors(test_code)
            test_code = fix_common_import_errors(test_code, source_imports)
            test_code = fix_duplicate_imports(test_code)
            test_code = fix_unterminated_comments(test_code)
            test_code = add_missing_imports(test_code)
            test_code = remove_unused_imports(test_code)
            
            # Remove self-imports that would cause import cycles
            test_code = remove_self_imports(test_code, file_path)
            
            # Fix missing trailing commas (common Go syntax error)
            test_code = fix_missing_trailing_commas(test_code)
            
            # Check for and fix invalid type assertions
            test_code, type_warnings = validate_type_assertions(test_code)
            if type_warnings:
                logger.warning("type_validation_warnings", warnings=type_warnings)

            # Validate the generated code
            is_valid, issues = validate_go_code(test_code)
            if not is_valid:
                logger.warning("code_validation_issues", issues=issues)
                # Try to fix truncation issues
                test_code = fix_truncated_code(test_code, package_name)
                # Re-validate after fix
                is_valid_after, remaining_issues = validate_go_code(test_code)
                if remaining_issues:
                    logger.warning("remaining_issues_after_fix", issues=remaining_issues)

            # Determine test file path
            # IMPORTANT: Always creates a NEW file with 'aiGeneratedUnitTests_' prefix
            # This ensures we NEVER overwrite existing test files
            test_file_path = get_test_file_path(file_path)
            
            # This is always a new file - we never modify existing tests
            is_new_file = True

            generated_test = GeneratedTest(
                file_path=test_file_path,
                content=test_code,
                functions_tested=[item.function_name for item in items],
                is_new_file=is_new_file,
            )
            generated_tests.append(generated_test)

            print(f"        ✅ Generated: {test_file_path}")
            logger.info(
                "test_generated",
                file=test_file_path,
                functions=len(items),
            )

        state.generated_tests = generated_tests
        state.log_event(
            "completed",
            {"tests_generated": len(generated_tests)},
        )

        # Print generation summary
        print("\n" + "-" * 60)
        print(f"✅ TEST GENERATION COMPLETE")
        print(f"   Generated {len(generated_tests)} test file(s)")
        print("=" * 80 + "\n")

        logger.info("test_generation_completed", total=len(generated_tests))

    except Exception as e:
        logger.error("test_generation_error", error=str(e))
        state.log_event("error", {"error": str(e)})
        # Don't fail the workflow, let executor handle empty tests

    return state

