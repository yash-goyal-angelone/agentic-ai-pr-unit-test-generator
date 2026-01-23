#!/usr/bin/env python3
"""
Direct Test Generation Script - Generate tests without requiring a PR.

This script:
1. Reads source files directly from the repository
2. Analyzes existing test coverage
3. Creates synthetic AgentState
4. Runs the test generation workflow starting from RAG context resolution
5. Generates comprehensive tests for specified functions

Usage:
    python scripts/generate_direct_tests.py \\
        --file=/path/to/source.go \\
        --function=functionName \\
        --repo-path=/path/to/repo
        
    # For placeOrderController:
    python scripts/generate_direct_tests.py \\
        --file=/Users/Yash.Goyal/amx-core/api/v5/order.go \\
        --function=placeOrderController \\
        --repo-path=/Users/Yash.Goyal/amx-core
"""

import argparse
import re
import sys
import uuid
from pathlib import Path
from typing import List, Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents.graph import create_test_generation_graph
from src.agents.state import AgentState, CodeChange, PRInfo, WorkflowStatus
from src.config import get_settings
import structlog

logger = structlog.get_logger()


def extract_function_code(source_content: str, function_name: str) -> Optional[tuple[int, int, str]]:
    """
    Extract a specific function's code from source file.
    
    Args:
        source_content: Full source file content
        function_name: Name of function to extract
        
    Returns:
        Tuple of (start_line, end_line, function_code) or None if not found
    """
    lines = source_content.split("\n")
    
    # Pattern for function definition
    func_pattern = rf'^func\s+(?:\([^)]+\)\s+)?{re.escape(function_name)}\s*\('
    
    start_line = None
    brace_count = 0
    in_function = False
    function_lines = []
    
    for i, line in enumerate(lines, 1):
        if not in_function:
            if re.match(func_pattern, line.strip()):
                in_function = True
                start_line = i
                function_lines.append(line)
                brace_count += line.count("{") - line.count("}")
        else:
            function_lines.append(line)
            brace_count += line.count("{") - line.count("}")
            if brace_count == 0:
                # Function ends
                end_line = i
                return (start_line, end_line, "\n".join(function_lines))
                
    return None


def extract_all_functions(source_content: str, exclude_controllers: bool = True) -> List[str]:
    """
    Extract all function names from source file.
    
    Args:
        source_content: Full source file content
        exclude_controllers: Exclude *Controller functions (typically tested separately)
        
    Returns:
        List of function names
    """
    functions = []
    
    func_pattern = r'^func\s+(?:\([^)]+\)\s+)?(\w+)\s*\('
    
    for line in source_content.split("\n"):
        match = re.match(func_pattern, line.strip())
        if match:
            func_name = match.group(1)
            # Optionally exclude controller functions
            if exclude_controllers and func_name.lower().endswith('controller'):
                continue
            functions.append(func_name)
            
    return functions


def find_helper_functions(source_file: Path, main_function: str) -> List[str]:
    """
    Find helper functions in the same file as the main function.
    
    Args:
        source_file: Path to source file
        main_function: Main function being tested
        
    Returns:
        List of helper function names
    """
    content = source_file.read_text(encoding="utf-8")
    all_functions = extract_all_functions(content, exclude_controllers=False)
    
    # Filter to get helpers (exclude the main function and controllers)
    helpers = [
        f for f in all_functions 
        if f != main_function 
        and not f.lower().endswith('controller')
        and not f[0].isupper()  # Exclude exported functions for now
    ]
    
    return helpers


def extract_package_name(source_content: str) -> str:
    """Extract package name from Go source file."""
    match = re.search(r'^package\s+(\w+)', source_content, re.MULTILINE)
    if match:
        return match.group(1)
    return "main"


def create_synthetic_diff(
    source_content: str,
    function_name: str
) -> str:
    """
    Create a synthetic diff focusing on the target function.
    
    This helps the LLM understand what needs testing.
    
    Args:
        source_content: Full source file content
        function_name: Target function name
        
    Returns:
        Synthetic diff string
    """
    result = extract_function_code(source_content, function_name)
    
    if not result:
        return ""
        
    start_line, end_line, func_code = result
    
    # Create a diff-like format
    diff_lines = [
        f"@@ -{start_line},1 +{start_line},{end_line - start_line + 1} @@ func {function_name}",
        "",
    ]
    
    # Add function code as if it's all new (with + prefix)
    for line in func_code.split("\n"):
        diff_lines.append(f"+{line}")
        
    return "\n".join(diff_lines)


def analyze_existing_tests(test_file_path: Path, function_name: str) -> List[str]:
    """
    Analyze existing test file to identify what's already tested.
    
    Args:
        test_file_path: Path to existing test file
        function_name: Function we're testing
        
    Returns:
        List of existing test function names related to target function
    """
    if not test_file_path.exists():
        logger.info("no_existing_tests", path=str(test_file_path))
        return []
        
    existing_tests = []
    
    try:
        content = test_file_path.read_text(encoding="utf-8")
        
        # Find test functions that mention our target function
        test_pattern = r'^func\s+(Test\w+)\s*\('
        
        for line in content.split("\n"):
            match = re.match(test_pattern, line.strip())
            if match:
                test_name = match.group(1)
                # Check if test name relates to our function
                if function_name.lower() in test_name.lower():
                    existing_tests.append(test_name)
                    
    except Exception as e:
        logger.warning("failed_to_analyze_existing_tests", error=str(e))
        
    return existing_tests


def create_synthetic_state(
    source_file: Path,
    function_name: str,
    repo_path: Path,
    request_id: str
) -> AgentState:
    """
    Create a synthetic AgentState for direct test generation.
    
    This mimics what pr_context_fetcher would create, but without a real PR.
    
    Args:
        source_file: Path to source Go file
        function_name: Function to test
        repo_path: Path to repository root
        request_id: Unique request ID
        
    Returns:
        AgentState configured for direct mode
    """
    # Read source file
    source_content = source_file.read_text(encoding="utf-8")
    
    # Extract package name
    package_name = extract_package_name(source_content)
    
    # Get all functions (including controllers for validation)
    all_functions = extract_all_functions(source_content, exclude_controllers=False)
    
    if function_name not in all_functions:
        raise ValueError(f"Function '{function_name}' not found in {source_file}")
        
    # Create synthetic diff
    diff = create_synthetic_diff(source_content, function_name)
    
    # Get relative path from repo root
    try:
        relative_path = str(source_file.relative_to(repo_path))
    except ValueError:
        # If source_file is not relative to repo_path, use absolute
        relative_path = str(source_file)
        
    # Analyze existing tests
    test_file_name = source_file.stem + "_test.go"
    test_file_path = source_file.parent / test_file_name
    existing_tests = analyze_existing_tests(test_file_path, function_name)
    
    # Create CodeChange
    code_change = CodeChange(
        file_path=relative_path,
        change_type="modified",  # Treat as modified to trigger testing
        old_content=source_content,  # Same as new for direct mode
        new_content=source_content,
        diff_hunks=[diff],
        functions_changed=[function_name],
        structs_changed=[],
    )
    
    # Create synthetic PR info
    pr_info = PRInfo(
        pr_number=0,  # No real PR
        pr_url="",
        title=f"Direct Test Generation: {function_name}",
        description=f"Generate comprehensive tests for {function_name} in {relative_path}",
        base_branch="main",
        head_branch=f"auto-test/{function_name.lower()}",
        author="auto-test-generator",
        changed_files=[relative_path],
        diff_content=diff,
        commit_messages=[f"Generate tests for {function_name}"],
    )
    
    # Create AgentState
    state = AgentState(
        pr_url="",  # No PR URL in direct mode
        request_id=request_id,
        direct_mode=True,
        direct_source_file=str(source_file),
        direct_target_functions=[function_name],
        comprehensive_mode=True,  # Enable comprehensive test generation
        status=WorkflowStatus.IN_PROGRESS,
        pr_info=pr_info,
        code_changes=[code_change],
    )
    
    logger.info(
        "created_synthetic_state",
        source_file=str(source_file),
        function=function_name,
        existing_tests=len(existing_tests),
        relative_path=relative_path,
    )
    
    if existing_tests:
        logger.info(
            "found_existing_tests",
            tests=existing_tests,
            note="New tests will complement (not duplicate) these"
        )
    
    return state


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Generate tests directly from source files (no PR required)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Generate tests for placeOrderController
    python scripts/generate_direct_tests.py \\
        --file=/Users/Yash.Goyal/amx-core/api/v5/order.go \\
        --function=placeOrderController \\
        --repo-path=/Users/Yash.Goyal/amx-core
        
    # Generate tests for multiple functions
    python scripts/generate_direct_tests.py \\
        --file=/path/to/source.go \\
        --function=function1 \\
        --function=function2 \\
        --repo-path=/path/to/repo
        
    # Dry run (analyze only, don't generate)
    python scripts/generate_direct_tests.py \\
        --file=/path/to/source.go \\
        --function=functionName \\
        --repo-path=/path/to/repo \\
        --dry-run
        """
    )
    
    parser.add_argument(
        "--file",
        required=True,
        help="Path to Go source file"
    )
    parser.add_argument(
        "--function",
        action="append",
        dest="functions",
        required=True,
        help="Function name to test (can specify multiple times)"
    )
    parser.add_argument(
        "--repo-path",
        help="Path to repository root (defaults to config setting)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Analyze only, don't generate tests"
    )
    parser.add_argument(
        "--output-strategy",
        choices=["complementary", "comprehensive"],
        default="complementary",
        help="complementary: avoid duplicating existing tests, comprehensive: generate all tests"
    )
    parser.add_argument(
        "--comprehensive",
        action="store_true",
        default=True,
        help="Generate comprehensive tests for ALL scenarios (default: True)"
    )
    parser.add_argument(
        "--include-helpers",
        action="store_true",
        help="Automatically include helper functions from same file"
    )
    
    args = parser.parse_args()
    
    # Validate paths
    source_file = Path(args.file)
    if not source_file.exists():
        print(f"❌ Source file not found: {source_file}", file=sys.stderr)
        sys.exit(1)
        
    # Get repo path
    settings = get_settings()
    if args.repo_path:
        repo_path = Path(args.repo_path)
    else:
        repo_path = Path(settings.repo_path)
        
    if not repo_path.exists():
        print(f"❌ Repository path not found: {repo_path}", file=sys.stderr)
        sys.exit(1)
        
    # Auto-detect helper functions if requested
    functions_to_test = list(args.functions)
    if args.include_helpers and len(args.functions) == 1:
        main_function = args.functions[0]
        helpers = find_helper_functions(source_file, main_function)
        if helpers:
            print(f"\n🔍 Auto-detected {len(helpers)} helper functions")
            functions_to_test.extend(helpers[:5])  # Limit to 5 helpers per run
    
    print("=" * 80)
    print("🧪 DIRECT TEST GENERATION MODE")
    print("=" * 80)
    print(f"\n📁 Source File: {source_file}")
    print(f"📂 Repository:  {repo_path}")
    print(f"🎯 Functions:   {', '.join(functions_to_test)}")
    print(f"📋 Strategy:    {args.output_strategy}")
    print(f"🔬 Comprehensive: {args.comprehensive}")
    print()
    
    # Run analysis for each function
    for function_name in functions_to_test:
        print(f"\n{'='*80}")
        print(f"Processing: {function_name}")
        print(f"{'='*80}\n")
        
        # Generate request ID
        request_id = str(uuid.uuid4())[:8]
        
        # Create synthetic state
        try:
            state = create_synthetic_state(
                source_file=source_file,
                function_name=function_name,
                repo_path=repo_path,
                request_id=request_id
            )
        except ValueError as e:
            print(f"❌ Error: {e}", file=sys.stderr)
            continue
            
        if args.dry_run:
            print("✅ Dry run complete - state created successfully")
            print(f"   PR Info: {state.pr_info.title}")
            print(f"   Code Changes: {len(state.code_changes)}")
            print(f"   Functions to test: {', '.join(state.direct_target_functions)}")
            continue
            
        # Create graph in direct mode
        print("🔨 Creating workflow graph (direct mode)...")
        graph = create_test_generation_graph(direct_mode=True)
        
        # Run the workflow
        print("🚀 Starting test generation workflow...\n")
        
        try:
            result = graph.invoke(state)
            
            # Convert dict result to AgentState if needed
            if isinstance(result, dict):
                final_status = result.get("status", "unknown")
                generated_tests = result.get("generated_tests", [])
                created_pr = result.get("created_pr")
                error_message = result.get("error_message")
            else:
                final_status = result.status
                generated_tests = result.generated_tests
                created_pr = result.created_pr
                error_message = result.error_message
                
            # Print results
            print("\n" + "=" * 80)
            print("📊 WORKFLOW RESULTS")
            print("=" * 80)
            print(f"\nStatus: {final_status}")
            print(f"Tests Generated: {len(generated_tests)}")
            
            if created_pr:
                if isinstance(created_pr, dict):
                    print(f"PR Created: {created_pr.get('pr_url', 'N/A')}")
                else:
                    print(f"PR Created: {created_pr.pr_url}")
            
            if error_message:
                print(f"\n⚠️  Error: {error_message}")
                
            if generated_tests:
                print(f"\n✅ Generated Test Files:")
                for test in generated_tests:
                    if isinstance(test, dict):
                        print(f"   • {test.get('file_path')}")
                        print(f"     Functions: {', '.join(test.get('functions_tested', []))}")
                    else:
                        print(f"   • {test.file_path}")
                        print(f"     Functions: {', '.join(test.functions_tested)}")
                        
        except Exception as e:
            print(f"\n❌ Workflow failed: {e}", file=sys.stderr)
            import traceback
            traceback.print_exc()
            sys.exit(1)
            
    print("\n" + "=" * 80)
    print("✨ DIRECT TEST GENERATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()

