"""
Git Operator Node.

Creates branch, commits tests, and pushes to remote.
"""

import subprocess
from pathlib import Path
from typing import Optional

import structlog
from git import Repo
from git.exc import GitCommandError

from ..agents.state import AgentState, GitOperation, WorkflowStatus
from ..config import get_settings

logger = structlog.get_logger()


def create_branch_name(pr_number: int) -> str:
    """Create a standardized branch name for auto-generated tests."""
    return f"auto-tests/{pr_number}"


def create_commit_message(pr_number: int, functions_tested: list[str]) -> str:
    """Create a descriptive commit message."""
    functions_str = ", ".join(functions_tested[:5])
    if len(functions_tested) > 5:
        functions_str += f", and {len(functions_tested) - 5} more"

    return f"test: add unit tests for PR #{pr_number}\n\nFunctions tested: {functions_str}"


def run(state: AgentState) -> AgentState:
    """
    Perform Git operations to create branch and commit tests.
    
    This node:
    1. Creates a new branch from the PR's head branch
    2. Writes test files
    3. Commits changes
    4. Pushes to remote
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with git operation details
    """
    state.current_node = "git_operator"
    state.log_event("starting")

    if not state.generated_tests:
        logger.warning("no_tests_to_commit")
        state.git_operation = GitOperation(
            branch_name="",
            commit_message="",
            pushed=False,
        )
        return state

    if not state.pr_info:
        logger.error("no_pr_info_for_git")
        state.status = WorkflowStatus.FAILED
        state.error_message = "No PR information available for git operations"
        return state

    settings = get_settings()
    
    # Use working_directory from state (local or cloned)
    if state.working_directory:
        repo_path = Path(state.working_directory)
    else:
        # Fallback to settings (for backward compatibility)
        repo_path = Path(settings.repo_path)
        logger.warning("no_working_directory_in_state_using_settings")

    try:
        # Initialize Git repo
        repo = Repo(repo_path)
        
        # Store current branch to restore if needed
        original_branch = repo.active_branch.name
        
        print("\n" + "=" * 80)
        print("📦 GIT OPERATIONS".center(80))
        print("=" * 80 + "\n")

        # Create branch name
        branch_name = create_branch_name(state.pr_info.pr_number)
        print(f"🌿 Target branch: {branch_name}")
        print(f"📍 Base: {state.pr_info.head_branch}")
        print(f"📁 Repo: {repo_path}\n")

        # Fetch latest from remote
        logger.info("fetching_from_remote")
        try:
            repo.remotes.origin.fetch()
        except GitCommandError as e:
            logger.warning("fetch_failed", error=str(e))

        # Clean working directory before checkout
        # This removes any uncommitted changes (like test files from test_executor)
        print("🧹 Cleaning working directory...")
        logger.info("cleaning_working_directory")
        try:
            # Reset any staged changes
            repo.git.reset("--hard")
            # Clean untracked files (including our AI-generated test files)
            repo.git.clean("-fd")
            print("   ✅ Working directory cleaned")
            logger.info("working_directory_cleaned")
        except GitCommandError as e:
            print(f"   ⚠️  Cleanup warning: {e}")
            logger.warning("cleanup_failed", error=str(e))

        # Get the PR's head branch
        pr_head_branch = state.pr_info.head_branch
        
        # Checkout PR's head branch
        print(f"📥 Checking out base branch: {pr_head_branch}...")
        logger.info("checking_out_pr_branch", branch=pr_head_branch)
        try:
            # Try to checkout the remote branch
            repo.git.checkout(f"origin/{pr_head_branch}")
            print(f"   ✅ Checked out origin/{pr_head_branch}")
        except GitCommandError:
            try:
                # Try local branch
                repo.git.checkout(pr_head_branch)
                print(f"   ✅ Checked out local {pr_head_branch}")
            except GitCommandError as e:
                print(f"   ❌ Checkout failed: {e}")
                logger.error("checkout_failed", branch=pr_head_branch, error=str(e))
                state.status = WorkflowStatus.FAILED
                state.error_message = f"Failed to checkout PR branch: {pr_head_branch}"
                return state

        # Delete existing auto-tests branch if it exists
        try:
            repo.git.branch("-D", branch_name)
            print(f"🗑️  Deleted existing branch: {branch_name}")
            logger.info("deleted_existing_branch", branch=branch_name)
        except GitCommandError:
            pass  # Branch doesn't exist, that's fine

        # Create new branch
        print(f"🌱 Creating new branch: {branch_name}...")
        logger.info("creating_branch", branch=branch_name)
        repo.git.checkout("-b", branch_name)
        print(f"   ✅ Branch created and checked out")

        # Write test files
        print(f"\n📝 Writing {len(state.generated_tests)} test file(s)...")
        files_committed = []
        all_functions = []
        
        for test in state.generated_tests:
            file_path = repo_path / test.file_path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, "w") as f:
                f.write(test.content)
            
            print(f"   ✅ {test.file_path}")
            files_committed.append(test.file_path)
            all_functions.extend(test.functions_tested)
            
            # Stage the file
            repo.index.add([test.file_path])
            logger.debug("staged_file", file=test.file_path)

        # Create commit message
        commit_message = create_commit_message(
            state.pr_info.pr_number,
            all_functions,
        )

        # Commit
        print(f"\n💾 Committing changes...")
        commit_first_line = commit_message.split("\n")[0]
        print(f"   Message: {commit_first_line}")
        logger.info("committing_changes", files=len(files_committed))
        repo.index.commit(commit_message)
        print(f"   ✅ Commit created")

        # Push to remote (unless skip_git_push is set)
        if settings.skip_git_push:
            print(f"\n⏭️  SKIPPING git push (skip_git_push=True)")
            print("=" * 80 + "\n")
            logger.info("skipping_git_push", reason="skip_git_push=True")
            pushed = False
        else:
            print(f"\n🚀 Pushing to origin/{branch_name}...")
            logger.info("pushing_to_remote", branch=branch_name)
            try:
                repo.git.push("-u", "origin", branch_name, "--force")
                pushed = True
                print(f"   ✅ Push successful!")
                print("=" * 80 + "\n")
                logger.info("push_successful")
            except GitCommandError as e:
                print(f"   ❌ Push failed: {e}")
                print("=" * 80 + "\n")
                logger.error("push_failed", error=str(e))
                pushed = False
                state.log_event("warning", {"error": f"Push failed: {str(e)}"})

        # Create git operation record
        state.git_operation = GitOperation(
            branch_name=branch_name,
            commit_message=commit_message,
            files_committed=files_committed,
            pushed=pushed,
        )

        state.log_event(
            "completed",
            {
                "branch": branch_name,
                "files": len(files_committed),
                "pushed": pushed,
            },
        )

    except Exception as e:
        logger.error("git_operation_failed", error=str(e))
        state.status = WorkflowStatus.FAILED
        state.error_message = f"Git operation failed: {str(e)}"
        state.log_event("error", {"error": str(e)})

    return state

