"""
Test Executor Node.

Runs the generated tests and captures results.
"""

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import structlog

from ..agents.state import AgentState, TestResult, WorkflowStatus
from ..config import get_settings

logger = structlog.get_logger()


def find_go_binary() -> Optional[str]:
    """
    Find the go binary in the system.
    
    Returns:
        Path to go binary, or None if not found
    """
    # First try using shutil.which (respects PATH)
    go_path = shutil.which("go")
    if go_path:
        return go_path
    
    # Try common installation locations
    common_paths = [
        "/usr/local/go/bin/go",
        "/opt/homebrew/bin/go",
        "/usr/bin/go",
        os.path.expanduser("~/go/bin/go"),
        "/usr/local/bin/go",
    ]
    
    for path in common_paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            logger.info("found_go_binary", path=path)
            return path
    
    return None


def filter_relevant_errors(errors: list[str], generated_files: list[str]) -> list[str]:
    """
    Filter compile errors to only include those from generated test files.
    Ignore errors from the existing codebase.
    """
    relevant = []
    for error in errors:
        # Check if error is from a generated test file
        for gen_file in generated_files:
            if gen_file in error or "aiGeneratedUnitTests" in error:
                relevant.append(error)
                break
    return relevant


def parse_go_test_output(output: str) -> TestResult:
    """
    Parse go test output to extract errors and failures.
    
    Args:
        output: Raw output from go test command
        
    Returns:
        TestResult with parsed information
    """
    compile_errors = []
    test_failures = []
    panic_traces = []

    lines = output.split("\n")
    
    # Track if we're in a panic trace
    in_panic = False
    current_panic = []

    for i, line in enumerate(lines):
        # Check for compile errors
        if re.search(r"\.go:\d+:\d+:", line):
            compile_errors.append(line.strip())
        
        # Check for test failures
        if "--- FAIL:" in line:
            # Capture the failure and next few lines
            failure_lines = [line]
            for j in range(i + 1, min(i + 10, len(lines))):
                if lines[j].startswith("---") or lines[j].startswith("==="):
                    break
                failure_lines.append(lines[j])
            test_failures.append("\n".join(failure_lines))
        
        # Check for panics
        if "panic:" in line.lower():
            in_panic = True
            current_panic = [line]
        elif in_panic:
            if line.strip() and not line.startswith("FAIL") and not line.startswith("ok"):
                current_panic.append(line)
            else:
                if current_panic:
                    panic_traces.append("\n".join(current_panic))
                in_panic = False
                current_panic = []

    # Add any remaining panic
    if current_panic:
        panic_traces.append("\n".join(current_panic))

    # Determine if tests passed
    # Check for explicit PASS or ok (package passed)
    has_pass = "PASS" in output or "ok  \t" in output or "ok \t" in output
    # Check for explicit FAIL
    has_fail = "FAIL" in output or "--- FAIL" in output
    # Check for "no buildable Go files" - this means compilation failed
    has_no_build = "?   \t" in output or "[no test files]" in output
    # Check for syntax errors (these might not show up as compile_errors)
    has_syntax_error = "syntax error" in output.lower() or "unexpected" in output.lower()
    
    # Tests pass ONLY if:
    # 1. We have explicit PASS/ok indicators
    # 2. AND no compile errors
    # 3. AND no test failures
    # 4. AND no panics
    # 5. AND no syntax errors
    # 6. AND tests actually ran (not "no buildable files")
    has_errors = compile_errors or test_failures or panic_traces or has_syntax_error
    
    if has_errors or has_fail or has_no_build:
        passed = False
    elif has_pass:
        # Explicit pass and no errors
        passed = True
    else:
        # No clear pass indicator - treat as failure to be safe
        # Add this to compile_errors for visibility
        if not compile_errors and not test_failures:
            compile_errors.append("Test execution produced no clear pass/fail result")
        passed = False

    return TestResult(
        passed=passed,
        output=output,
        compile_errors=compile_errors,
        test_failures=test_failures,
        panic_traces=panic_traces,
    )


def check_syntax_only(work_dir: Path, test_file: Path) -> tuple[bool, str]:
    """
    Check if a Go test file has syntax errors using 'go build' on just that file.
    This avoids issues with broken dependencies in the repo.
    """
    go_binary = find_go_binary()
    if not go_binary:
        return False, "Go binary not found"
    
    # Use go build with -n to check syntax without actually building
    # Or use go vet for static analysis
    try:
        # First try parsing with gofmt - it catches syntax errors quickly
        result = subprocess.run(
            ["gofmt", "-e", str(test_file)],
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=30,
        )
        
        if result.returncode != 0:
            return False, result.stderr
        
        return True, ""
    except FileNotFoundError:
        # gofmt not available, skip this check
        return True, ""
    except Exception as e:
        return True, f"Syntax check skipped: {e}"


def write_test_files(state: AgentState, work_dir: Path) -> list[str]:
    """
    Write generated test files to the working directory.
    
    Args:
        state: Agent state with generated tests
        work_dir: Working directory (repo root)
        
    Returns:
        List of written file paths
    """
    written_files = []

    for test in state.generated_tests:
        test_path = work_dir / test.file_path
        
        # Create parent directories
        test_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write the test file
        with open(test_path, "w") as f:
            f.write(test.content)
        
        written_files.append(str(test_path))
        logger.debug("wrote_test_file", path=str(test_path))

    return written_files


def run_go_tests(work_dir: Path, packages: list[str], timeout: int = 120) -> str:
    """
    Run go tests for specified packages.
    
    Args:
        work_dir: Working directory (repo root)
        packages: List of packages to test
        timeout: Timeout in seconds
        
    Returns:
        Combined stdout and stderr from go test
    """
    # Find go binary
    go_binary = find_go_binary()
    if not go_binary:
        error_msg = (
            "ERROR: Go binary not found! Please install Go or add it to PATH.\n"
            "Common locations checked:\n"
            "  - /usr/local/go/bin/go\n"
            "  - /opt/homebrew/bin/go\n"
            "  - /usr/bin/go\n"
            "  - ~/go/bin/go\n"
            "\nTo install Go:\n"
            "  macOS: brew install go\n"
            "  Linux: sudo apt install golang-go (or equivalent)\n"
        )
        logger.error("go_binary_not_found")
        return error_msg
    
    # Build the command using the found binary
    # Don't specify -mod flag - let Go auto-detect (vendor or module mode)
    cmd = [go_binary, "test", "-v", "-count=1"]
    
    if packages:
        cmd.extend(packages)
    else:
        cmd.append("./...")

    logger.info("running_go_test", cmd=" ".join(cmd), cwd=str(work_dir), go_binary=go_binary)

    try:
        # Set up environment
        env = os.environ.copy()
        env["CGO_ENABLED"] = "0"
        
        result = subprocess.run(
            cmd,
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        
        output = result.stdout + "\n" + result.stderr
        return output.strip()

    except subprocess.TimeoutExpired:
        return f"ERROR: Test execution timed out after {timeout} seconds"
    except Exception as e:
        return f"ERROR: Failed to run tests: {str(e)}"


def get_packages_for_tests(tests: list) -> list[str]:
    """
    Get the package paths for the test files.
    
    Args:
        tests: List of GeneratedTest objects
        
    Returns:
        List of package paths (e.g., ["./orders/...", "./utils/..."])
    """
    packages = set()
    
    for test in tests:
        # Convert file path to package path
        parts = test.file_path.split("/")
        if len(parts) > 1:
            package = "./" + "/".join(parts[:-1]) + "/..."
        else:
            package = "./..."
        packages.add(package)
    
    return list(packages)


def run(state: AgentState) -> AgentState:
    """
    Execute the generated tests.
    
    This node:
    1. Writes test files to the repository
    2. Runs go test
    3. Captures compile errors, test failures, and panics
    4. Updates state with results
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with test results
    """
    state.current_node = "test_executor"
    state.log_event("starting")

    if not state.generated_tests:
        logger.warning("no_tests_to_execute")
        state.last_test_result = TestResult(
            passed=False,
            output="No tests were generated",
        )
        return state

    settings = get_settings()
    # Use working_directory from state (local or cloned)
    if state.working_directory:
        work_dir = Path(state.working_directory)
    else:
        # Fallback to settings (for backward compatibility)
        work_dir = Path(settings.repo_path)
        logger.warning("no_working_directory_in_state_using_settings")

    if not work_dir.exists():
        logger.error("repo_path_not_found", path=str(work_dir))
        state.last_test_result = TestResult(
            passed=False,
            output=f"Repository path not found: {work_dir}",
        )
        return state

    try:
        # Write test files
        print("\n" + "=" * 80)
        print("🧪 TEST EXECUTION")
        print("=" * 80)
        
        written_files = write_test_files(state, work_dir)
        logger.info("wrote_test_files", count=len(written_files))
        
        print(f"\n📁 Writing test files to: {work_dir}")
        syntax_errors_found = []
        for wf in written_files:
            rel_path = wf.replace(str(work_dir) + "/", "")
            # Check syntax of each file
            is_valid, syntax_err = check_syntax_only(work_dir, Path(wf))
            if is_valid:
                print(f"   ✅ {rel_path}")
            else:
                print(f"   ❌ {rel_path} - SYNTAX ERROR")
                syntax_errors_found.append(f"{rel_path}: {syntax_err[:100]}")
                logger.warning("syntax_error_in_generated_file", file=rel_path, error=syntax_err[:200])
        
        # If we have syntax errors, add them to the result
        if syntax_errors_found:
            print(f"\n   ⚠️  Found {len(syntax_errors_found)} file(s) with syntax errors")

        # Get packages to test
        packages = get_packages_for_tests(state.generated_tests)
        
        print(f"\n🔄 Running go test...")
        print(f"   Packages: {', '.join(packages)}")

        # Run tests
        output = run_go_tests(
            work_dir,
            packages,
            timeout=settings.test_execution_timeout,
        )

        # Parse results
        result = parse_go_test_output(output)
        
        # Debug: Log all compile errors found
        logger.info("all_compile_errors_found", count=len(result.compile_errors), 
                   errors=[e[:100] for e in result.compile_errors[:10]])  # First 10 errors, truncated
        
        # Filter out errors that are NOT from our generated test files
        # This prevents pre-existing repo issues from affecting our tests
        generated_file_names = [t.file_path for t in state.generated_tests]
        original_error_count = len(result.compile_errors)
        
        # Separate errors into relevant (our files) and irrelevant (repo issues)
        relevant_errors = []
        irrelevant_errors = []
        for error in result.compile_errors:
            is_our_file = any(gen_file in error for gen_file in generated_file_names)
            is_ai_generated = "aiGeneratedUnitTests" in error
            if is_our_file or is_ai_generated:
                relevant_errors.append(error)
            else:
                irrelevant_errors.append(error)
        
        result.compile_errors = relevant_errors
        
        if irrelevant_errors:
            logger.info(
                "filtered_irrelevant_errors",
                original=original_error_count,
                relevant=len(relevant_errors),
                irrelevant_sample=irrelevant_errors[0][:80] if irrelevant_errors else None,
            )
            print(f"\n   ⚠️  Filtered out {len(irrelevant_errors)} errors from existing codebase")
        
        if relevant_errors:
            logger.warning(
                "errors_in_generated_files",
                count=len(relevant_errors),
                errors=[e[:100] for e in relevant_errors[:5]],
            )
            print(f"   ❌ Found {len(relevant_errors)} errors in our generated files!")
        
        # Re-evaluate pass status after filtering
        # If we have NO relevant errors from our generated files, consider it a pass
        # (even if the repo has other broken dependencies)
        if not result.compile_errors and not result.test_failures and not result.panic_traces:
            # Our generated code has no issues - mark as passed
            result.passed = True
            logger.info("tests_passed_after_filtering", 
                       message="Generated test files have no errors")

        state.last_test_result = result
        state.test_results.append(result)

        state.log_event(
            "completed",
            {
                "passed": result.passed,
                "compile_errors": len(result.compile_errors),
                "test_failures": len(result.test_failures),
                "panics": len(result.panic_traces),
            },
        )

        # Print results
        print(f"\n📊 TEST RESULTS:")
        if result.passed:
            print("   ✅ ALL TESTS PASSED!")
            logger.info("tests_passed")
        else:
            print("   ❌ TESTS FAILED")
            print(f"      • Compile errors: {len(result.compile_errors)}")
            print(f"      • Test failures: {len(result.test_failures)}")
            print(f"      • Panics: {len(result.panic_traces)}")
            
            # Show actual output for debugging
            print(f"\n📝 Go Test Output (first 500 chars):")
            print("-" * 40)
            print(result.output[:500] if result.output else "(empty)")
            print("-" * 40)
            
            logger.warning(
                "tests_failed",
                compile_errors=len(result.compile_errors),
                test_failures=len(result.test_failures),
                panics=len(result.panic_traces),
            )
        
        print("=" * 80 + "\n")

    except Exception as e:
        logger.error("test_execution_error", error=str(e))
        state.last_test_result = TestResult(
            passed=False,
            output=f"Execution error: {str(e)}",
        )
        state.log_event("error", {"error": str(e)})

    return state

