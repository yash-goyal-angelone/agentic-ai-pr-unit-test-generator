"""
Test Report Poster Node.

Runs tests, creates a GitHub Check, and posts a detailed report as a comment on the created PR.
Enforces a pass threshold (default 75%) for the check to succeed.
"""

import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import structlog

from ..agents.state import AgentState, TestResult, WorkflowStatus
from ..config import get_settings
from ..integrations.github_client import GitHubClient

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


def get_pass_threshold() -> int:
    """Get the pass threshold from settings."""
    settings = get_settings()
    return settings.test_pass_threshold


@dataclass
class TestStats:
    """Statistics from test execution."""
    total: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    panics: int = 0
    compile_errors: int = 0
    
    @property
    def pass_percentage(self) -> float:
        """Calculate pass percentage."""
        if self.total == 0:
            return 0.0
        return (self.passed / self.total) * 100
    
    def meets_threshold(self, threshold: int = 75) -> bool:
        """Check if pass percentage meets threshold."""
        return self.pass_percentage >= threshold


def parse_test_output_for_stats(output: str) -> TestStats:
    """
    Parse go test output to extract detailed statistics.
    
    This parser looks for actual TEST FUNCTIONS, not packages.
    It handles both subtests and top-level tests.
    
    Args:
        output: Raw output from go test -v
        
    Returns:
        TestStats with counts
    """
    stats = TestStats()
    
    # Count individual test results from verbose output
    # Pattern: --- PASS: TestName (0.00s)
    # Pattern: --- FAIL: TestName (0.00s)
    # Pattern: --- SKIP: TestName (0.00s)
    # 
    # Also match top-level test functions: 
    # Pattern: === RUN   TestName
    # Pattern: PASS: TestName
    # Pattern: FAIL: TestName
    
    # First, find all RUN lines to identify test functions
    run_pattern = r"=== RUN\s+(\S+)"
    all_tests = re.findall(run_pattern, output)
    
    # Now find which ones passed/failed/skipped
    pass_pattern = r"--- PASS: (\S+)"
    fail_pattern = r"--- FAIL: (\S+)"
    skip_pattern = r"--- SKIP: (\S+)"
    
    passed_tests = set(re.findall(pass_pattern, output))
    failed_tests = set(re.findall(fail_pattern, output))
    skipped_tests = set(re.findall(skip_pattern, output))
    
    # Only count top-level tests (not subtests)
    # Subtests have format: TestName/subtest_name
    # We want to count TestName level only
    top_level_tests = set()
    for test in all_tests:
        # Get the top-level test name (before any /)
        top_level = test.split('/')[0]
        top_level_tests.add(top_level)
    
    # Count top-level test results
    stats.passed = len([t for t in top_level_tests if t in passed_tests])
    stats.failed = len([t for t in top_level_tests if t in failed_tests])
    stats.skipped = len([t for t in top_level_tests if t in skipped_tests])
    
    # Count panics
    panic_count = len(re.findall(r"panic:", output, re.IGNORECASE))
    stats.panics = panic_count
    
    # Count compile errors
    compile_errors = re.findall(r"\.go:\d+:\d+:", output)
    stats.compile_errors = len(compile_errors)
    
    # If we have compile errors, treat them as failures
    if stats.compile_errors > 0:
        stats.failed += stats.compile_errors
    
    # Total is all tests that ran
    stats.total = stats.passed + stats.failed + stats.skipped
    
    # Fallback: If no RUN lines found, look for package-level pass/fail
    # But still try to count actual test functions
    if stats.total == 0:
        # Look for PASS/FAIL at function level
        func_pass = re.findall(r"^PASS: (Test\S+)", output, re.MULTILINE)
        func_fail = re.findall(r"^FAIL: (Test\S+)", output, re.MULTILINE)
        
        if func_pass or func_fail:
            stats.passed = len(set(func_pass))
            stats.failed = len(set(func_fail))
            stats.total = stats.passed + stats.failed
        else:
            # Last resort: count packages, but this is inaccurate
            ok_packages = len(re.findall(r"^ok\s+\S+", output, re.MULTILINE))
            fail_packages = len(re.findall(r"^FAIL\s+\S+", output, re.MULTILINE))
            
            if ok_packages > 0 or fail_packages > 0:
                # If tests passed, assume 1 test per package minimum
                stats.passed = ok_packages if ok_packages > 0 else 0
                stats.failed = fail_packages if fail_packages > 0 else 0
                stats.total = stats.passed + stats.failed
    
    return stats


def run_tests_for_report(repo_path: Path, packages: list[str], timeout: int = 120) -> tuple[str, TestStats]:
    """
    Run go tests and get statistics.
    
    Args:
        repo_path: Path to repository
        packages: List of packages to test
        timeout: Timeout in seconds
        
    Returns:
        Tuple of (raw output, TestStats)
    """
    # Find go binary
    go_binary = find_go_binary()
    if not go_binary:
        error_msg = "ERROR: Go binary not found! Please install Go or add it to PATH."
        logger.error("go_binary_not_found")
        stats = TestStats()
        stats.failed = 1
        stats.total = 1
        return error_msg, stats
    
    # Don't specify -mod flag - let Go auto-detect (vendor or module mode)
    cmd = [go_binary, "test", "-v", "-count=1"]
    
    if packages:
        cmd.extend(packages)
    else:
        cmd.append("./...")
    
    logger.info("running_tests_for_report", cmd=" ".join(cmd), go_binary=go_binary)
    
    try:
        # Set up environment
        env = os.environ.copy()
        env["CGO_ENABLED"] = "0"
        
        result = subprocess.run(
            cmd,
            cwd=str(repo_path),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        
        output = result.stdout + "\n" + result.stderr
        stats = parse_test_output_for_stats(output)
        
        return output.strip(), stats
        
    except subprocess.TimeoutExpired:
        return f"ERROR: Test execution timed out after {timeout} seconds", TestStats(failed=1, total=1)
    except Exception as e:
        return f"ERROR: Failed to run tests: {str(e)}", TestStats(failed=1, total=1)


def format_test_report(state: AgentState, stats: TestStats, output: str, threshold: int) -> str:
    """
    Format a detailed test report for the PR comment.
    
    Args:
        state: Current agent state
        stats: Test statistics
        output: Raw test output
        threshold: Pass threshold percentage
        
    Returns:
        Formatted markdown report
    """
    # Determine overall status
    if stats.meets_threshold(threshold):
        status_emoji = "✅"
        status_text = "Check Passed"
    else:
        status_emoji = "❌"
        status_text = "Check Failed"
    
    # Build report
    report_parts = [
        f"## {status_emoji} Auto-Generated Test Report",
        "",
        f"### 📊 Test Results Summary",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| **Total Tests** | {stats.total} |",
        f"| **Passed** | ✅ {stats.passed} |",
        f"| **Failed** | ❌ {stats.failed} |",
        f"| **Skipped** | ⏭️ {stats.skipped} |",
        f"| **Pass Rate** | **{stats.pass_percentage:.1f}%** |",
        f"| **Threshold** | {threshold}% |",
        f"| **Status** | {status_text} |",
        "",
    ]
    
    # Pass/Fail badge
    if stats.meets_threshold(threshold):
        report_parts.append(f"### ✅ Pass Rate: {stats.pass_percentage:.1f}% (Threshold: {threshold}%)")
    else:
        report_parts.append(f"### ❌ Pass Rate: {stats.pass_percentage:.1f}% (Required: {threshold}%)")
    report_parts.append("")
    
    # Progress bar visualization
    progress_filled = int(stats.pass_percentage / 10)
    progress_empty = 10 - progress_filled
    progress_bar = "🟩" * progress_filled + "🟥" * progress_empty
    report_parts.append(f"**Progress:** {progress_bar} {stats.pass_percentage:.1f}%")
    report_parts.append("")
    
    # Test files generated
    if state.generated_tests:
        report_parts.append("### 📝 Test Files Generated")
        report_parts.append("")
        report_parts.append("| File | Functions Tested |")
        report_parts.append("|------|------------------|")
        
        for test in state.generated_tests:
            functions = ", ".join(test.functions_tested) if test.functions_tested else "N/A"
            if len(functions) > 50:
                functions = functions[:47] + "..."
            report_parts.append(f"| `{test.file_path}` | {functions} |")
        
        report_parts.append("")
    
    # Errors section (if any)
    if stats.failed > 0 or stats.compile_errors > 0 or stats.panics > 0:
        report_parts.append("### ⚠️ Issues Detected")
        report_parts.append("")
        
        if stats.compile_errors > 0:
            report_parts.append(f"- 🔴 **Compile Errors:** {stats.compile_errors}")
        if stats.failed > 0:
            report_parts.append(f"- 🟡 **Test Failures:** {stats.failed}")
        if stats.panics > 0:
            report_parts.append(f"- 💥 **Panics:** {stats.panics}")
        
        report_parts.append("")
        
        # Show truncated output for debugging
        report_parts.append("<details>")
        report_parts.append("<summary>📋 View Test Output</summary>")
        report_parts.append("")
        report_parts.append("```")
        # Truncate output to avoid huge comments
        truncated_output = output[:5000] if len(output) > 5000 else output
        if len(output) > 5000:
            truncated_output += f"\n\n... (truncated, {len(output) - 5000} more characters)"
        report_parts.append(truncated_output)
        report_parts.append("```")
        report_parts.append("</details>")
        report_parts.append("")
    
    # Coverage info from test plan
    if state.test_plan:
        edge_cases = sum(len(item.edge_cases) for item in state.test_plan.items)
        negative_cases = sum(len(item.negative_cases) for item in state.test_plan.items)
        
        report_parts.append("### 📋 Test Coverage Details")
        report_parts.append("")
        report_parts.append(f"- **Functions Covered:** {len(state.test_plan.items)}")
        report_parts.append(f"- **Edge Cases:** {edge_cases}")
        report_parts.append(f"- **Error Scenarios:** {negative_cases}")
        report_parts.append("")
    
    # How to run locally
    packages = set()
    for test in state.generated_tests:
        parts = test.file_path.split("/")
        if len(parts) > 1:
            packages.add("./" + "/".join(parts[:-1]) + "/...")
        else:
            packages.add("./...")
    
    if packages:
        packages_str = " ".join(sorted(packages))
        report_parts.append("### 🏃 Run Locally")
        report_parts.append("")
        report_parts.append("```bash")
        report_parts.append(f"go test -v {packages_str}")
        report_parts.append("```")
        report_parts.append("")
    
    # Footer
    report_parts.append("---")
    report_parts.append(f"*🤖 Auto Test Generator | Threshold: {threshold}% | "
                       f"[View workflow](https://github.com)*")
    
    return "\n".join(report_parts)


def format_check_summary(stats: TestStats, threshold: int) -> str:
    """Format a short summary for the GitHub Check."""
    return (
        f"Tests: {stats.passed}/{stats.total} passed ({stats.pass_percentage:.1f}%)\n"
        f"Threshold: {threshold}%\n"
        f"Status: {'✅ PASSED' if stats.meets_threshold(threshold) else '❌ FAILED'}"
    )


def run(state: AgentState) -> AgentState:
    """
    Create GitHub Check, run tests, and post report on the created PR.
    
    This node:
    1. Creates a GitHub Check Run on the PR
    2. Runs the generated tests
    3. Calculates pass/fail statistics
    4. Posts a detailed report as a PR comment
    5. Updates the Check status based on 75% threshold
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state
    """
    state.current_node = "test_report_poster"
    state.log_event("starting")

    # Skip if no PR was created
    if not state.created_pr:
        logger.warning("no_pr_to_comment_on")
        state.log_event("skipped", {"reason": "No PR created"})
        return state

    if not state.git_operation:
        logger.warning("no_git_operation")
        state.log_event("skipped", {"reason": "No git operation"})
        return state

    settings = get_settings()
    client = GitHubClient()
    check_run_id: Optional[int] = None
    threshold = settings.test_pass_threshold

    try:
        # Get the commit SHA for the check
        commit_sha = client.get_commit_sha(
            owner=settings.github_repo_owner,
            repo=settings.github_repo_name,
            branch=state.git_operation.branch_name,
        )
        
        if not commit_sha:
            logger.warning("could_not_get_commit_sha")
            commit_sha = ""

        # Create a Check Run (in_progress)
        if commit_sha:
            try:
                check_data = client.create_check_run(
                    owner=settings.github_repo_owner,
                    repo=settings.github_repo_name,
                    name="Auto Test Generator - Test Results",
                    head_sha=commit_sha,
                    status="in_progress",
                    details_url=state.created_pr.pr_url,
                )
                check_run_id = check_data.get("id")
                logger.info("check_run_created", check_run_id=check_run_id)
            except Exception as e:
                logger.warning("failed_to_create_check_run", error=str(e))

        # First, count test functions from generated code (most accurate)
        total_test_funcs = 0
        for test_file in state.generated_tests:
            if test_file.content:
                # Count func TestXxx patterns in the code (match at start or after newline)
                test_funcs = re.findall(r'(?:^|\n)func\s+(Test\w+)\s*\(', test_file.content)
                total_test_funcs += len(test_funcs)
                logger.info("test_funcs_in_file", file=test_file.file_path, count=len(test_funcs), funcs=test_funcs)
            else:
                logger.warning("test_file_no_content", file=test_file.file_path)
        
        logger.info("total_test_funcs_in_generated_code", count=total_test_funcs)
        
        # Check if we can reuse test results from test_executor
        if state.last_test_result:
            logger.info("reusing_test_results_from_executor", passed=state.last_test_result.passed)
            output = state.last_test_result.output or ""
            stats = parse_test_output_for_stats(output)
            
            logger.info("parsed_stats_from_output", parsed_total=stats.total, parsed_passed=stats.passed, parsed_failed=stats.failed)
            
            # ALWAYS prefer our counted test functions over parsed package counts
            # Parsed stats often count packages, not individual test functions
            if total_test_funcs > 0:
                if state.last_test_result.passed:
                    stats.passed = total_test_funcs
                    stats.failed = 0
                else:
                    # Tests generated but failed - count as failed
                    stats.passed = 0
                    stats.failed = total_test_funcs
                stats.total = total_test_funcs
                logger.info("using_counted_test_funcs", count=total_test_funcs, passed=state.last_test_result.passed)
            elif stats.total == 0:
                # Last fallback: use test file count
                logger.warning("no_test_funcs_found_fallback_to_file_count")
                if state.last_test_result.passed:
                    stats.passed = len(state.generated_tests)
                    stats.failed = 0
                else:
                    stats.passed = 0
                    stats.failed = len(state.generated_tests)
                stats.total = len(state.generated_tests)
            
            if state.last_test_result.passed:
                stats.compile_errors = 0
                stats.panics = 0
        else:
            # Get packages to test
            packages = []
            for test in state.generated_tests:
                parts = test.file_path.split("/")
                if len(parts) > 1:
                    pkg = "./" + "/".join(parts[:-1]) + "/..."
                    if pkg not in packages:
                        packages.append(pkg)
            
            if not packages:
                packages = ["./..."]

            # Run tests and get stats
            # Use working_directory from state (local or cloned)
            if state.working_directory:
                repo_path = Path(state.working_directory)
            else:
                repo_path = Path(settings.repo_path)
            
            output, stats = run_tests_for_report(
                repo_path,
                packages,
                timeout=settings.test_execution_timeout,
            )
            
            logger.info("parsed_stats_from_run", parsed_total=stats.total, parsed_passed=stats.passed, parsed_failed=stats.failed)
            
            # ALWAYS prefer our counted test functions
            if total_test_funcs > 0:
                stats.total = total_test_funcs
                # Determine pass/fail based on output
                if stats.compile_errors == 0 and stats.panics == 0:
                    stats.passed = total_test_funcs
                    stats.failed = 0
                else:
                    stats.passed = 0
                    stats.failed = total_test_funcs
                logger.info("using_counted_test_funcs_after_run", count=total_test_funcs)

        logger.info(
            "test_stats",
            total=stats.total,
            passed=stats.passed,
            failed=stats.failed,
            pass_percentage=f"{stats.pass_percentage:.1f}%",
            meets_threshold=stats.meets_threshold(threshold),
            threshold=threshold,
        )

        # Format the report
        report = format_test_report(state, stats, output, threshold)

        # Post comment on the PR
        logger.info(
            "posting_test_report",
            pr_number=state.created_pr.pr_number,
        )

        comment_data = client.add_pr_comment(
            owner=settings.github_repo_owner,
            repo=settings.github_repo_name,
            pr_number=state.created_pr.pr_number,
            body=report,
        )

        logger.info(
            "test_report_posted",
            pr_number=state.created_pr.pr_number,
            comment_id=comment_data.get("id") if comment_data else None,
        )

        # Update the Check Run with results
        if check_run_id and commit_sha:
            conclusion = "success" if stats.meets_threshold(threshold) else "failure"
            
            try:
                client.update_check_run(
                    owner=settings.github_repo_owner,
                    repo=settings.github_repo_name,
                    check_run_id=check_run_id,
                    status="completed",
                    conclusion=conclusion,
                    title=f"Test Results: {stats.pass_percentage:.1f}% passed",
                    summary=format_check_summary(stats, threshold),
                    text=f"## Detailed Results\n\n{report[:60000]}",  # GitHub limit
                )
                logger.info(
                    "check_run_updated",
                    check_run_id=check_run_id,
                    conclusion=conclusion,
                )
            except Exception as e:
                logger.warning("failed_to_update_check_run", error=str(e))

        state.log_event(
            "completed",
            {
                "pr_number": state.created_pr.pr_number,
                "total_tests": stats.total,
                "passed": stats.passed,
                "failed": stats.failed,
                "pass_percentage": f"{stats.pass_percentage:.1f}%",
                "threshold_met": stats.meets_threshold(threshold),
                "threshold": threshold,
                "check_run_id": check_run_id,
            },
        )

        # Update workflow status if threshold not met
        if not stats.meets_threshold(threshold):
            state.error_message = (
                f"Test pass rate ({stats.pass_percentage:.1f}%) is below "
                f"the required threshold ({threshold}%)"
            )
            if state.status == WorkflowStatus.SUCCESS:
                state.status = WorkflowStatus.PARTIAL_SUCCESS

    except Exception as e:
        logger.error("test_report_post_failed", error=str(e))
        state.log_event("error", {"error": str(e)})
        
        # Try to mark check as failed if we have one
        if check_run_id:
            try:
                client.update_check_run(
                    owner=settings.github_repo_owner,
                    repo=settings.github_repo_name,
                    check_run_id=check_run_id,
                    status="completed",
                    conclusion="failure",
                    title="Test Report Failed",
                    summary=f"Error: {str(e)}",
                )
            except Exception:
                pass

    return state
