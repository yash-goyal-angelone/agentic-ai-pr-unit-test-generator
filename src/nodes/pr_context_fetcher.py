"""
PR Context Fetcher Node.

Fetches PR details, diff, and changed files from GitHub.
"""

import re
from typing import Optional

import structlog

from ..agents.state import AgentState, CodeChange, PRInfo, WorkflowStatus
from ..integrations.github_client import GitHubClient

logger = structlog.get_logger()


def parse_pr_url(pr_url: str) -> tuple[str, str, int]:
    """
    Parse GitHub PR URL to extract owner, repo, and PR number.
    
    Supports:
        - https://github.com/owner/repo/pull/123
        - github.com/owner/repo/pull/123
        - owner/repo#123
    
    Returns:
        Tuple of (owner, repo, pr_number)
        
    Raises:
        ValueError: If URL format is not recognized
    """
    # Full URL format
    full_url_pattern = r"(?:https?://)?github\.com/([^/]+)/([^/]+)/pull/(\d+)"
    match = re.match(full_url_pattern, pr_url)
    if match:
        return match.group(1), match.group(2), int(match.group(3))

    # Short format: owner/repo#123
    short_pattern = r"([^/]+)/([^#]+)#(\d+)"
    match = re.match(short_pattern, pr_url)
    if match:
        return match.group(1), match.group(2), int(match.group(3))

    raise ValueError(f"Could not parse PR URL: {pr_url}")


def extract_changed_functions(diff: str, file_path: str) -> list[str]:
    """
    Extract function names from a diff.
    
    Looks for Go function definitions in added/modified lines.
    """
    functions = []
    
    # Pattern for Go function definitions
    func_pattern = r"func\s+(?:\([^)]+\)\s+)?(\w+)\s*\("
    
    for line in diff.split("\n"):
        if line.startswith("+") and not line.startswith("+++"):
            match = re.search(func_pattern, line)
            if match:
                functions.append(match.group(1))

    # Also check context lines for function containing the changes
    context_pattern = r"@@ .+ @@\s*func\s+(?:\([^)]+\)\s+)?(\w+)\s*\("
    for match in re.finditer(context_pattern, diff):
        func_name = match.group(1)
        if func_name not in functions:
            functions.append(func_name)

    return functions


def extract_changed_structs(diff: str) -> list[str]:
    """Extract struct names from a diff."""
    structs = []
    struct_pattern = r"type\s+(\w+)\s+struct"
    
    for line in diff.split("\n"):
        if line.startswith("+") and not line.startswith("+++"):
            match = re.search(struct_pattern, line)
            if match:
                structs.append(match.group(1))

    return structs


def run(state: AgentState) -> AgentState:
    """
    Fetch PR context from GitHub.
    
    This node:
    1. Parses the PR URL
    2. Fetches PR metadata (title, description, branches)
    3. Fetches the diff
    4. Identifies changed files, functions, and structs
    5. Extracts developer intent from commit messages
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with PR information
    """
    state.current_node = "pr_context_fetcher"
    state.log_event("starting", {"pr_url": state.pr_url})

    # Print workflow start banner
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "🚀 AUTO TEST GENERATOR WORKFLOW" + " " * 27 + "║")
    print("╠" + "═" * 78 + "╣")
    print(f"║  Request ID: {state.request_id:<62} ║")
    print(f"║  PR URL: {state.pr_url[:65]:<66} ║")
    print("╚" + "═" * 78 + "╝")
    print("\n")

    try:
        # Parse PR URL
        owner, repo, pr_number = parse_pr_url(state.pr_url)
        
        print("=" * 80)
        print("📥 FETCHING PR CONTEXT")
        print("=" * 80)
        print(f"\n📍 Repository: {owner}/{repo}")
        print(f"📌 PR Number: #{pr_number}")
        
        logger.info(
            "parsed_pr_url",
            owner=owner,
            repo=repo,
            pr_number=pr_number,
        )

        # Initialize GitHub client
        client = GitHubClient()

        # Fetch PR details
        pr_data = client.get_pull_request(owner, repo, pr_number)

        # Fetch PR diff
        diff_content = client.get_pull_request_diff(owner, repo, pr_number)

        # Fetch commit messages
        commits = client.get_pull_request_commits(owner, repo, pr_number)
        commit_messages = [c.get("commit", {}).get("message", "") for c in commits]

        # Fetch changed files
        files = client.get_pull_request_files(owner, repo, pr_number)

        # Build PR info
        pr_info = PRInfo(
            pr_number=pr_number,
            pr_url=state.pr_url,
            title=pr_data.get("title", ""),
            description=pr_data.get("body", "") or "",
            base_branch=pr_data.get("base", {}).get("ref", "main"),
            head_branch=pr_data.get("head", {}).get("ref", ""),
            author=pr_data.get("user", {}).get("login", ""),
            changed_files=[f.get("filename", "") for f in files],
            diff_content=diff_content,
            commit_messages=commit_messages,
        )

        # Build code changes for each file
        code_changes = []
        for file_info in files:
            filename = file_info.get("filename", "")
            
            # Skip non-Go files and test files (we're generating tests, not testing tests)
            if not filename.endswith(".go"):
                continue
            if filename.endswith("_test.go"):
                continue
            # Skip vendor directory
            if filename.startswith("vendor/"):
                continue

            status = file_info.get("status", "modified")
            patch = file_info.get("patch", "")

            change = CodeChange(
                file_path=filename,
                change_type=status,
                diff_hunks=[patch] if patch else [],
                functions_changed=extract_changed_functions(patch, filename),
                structs_changed=extract_changed_structs(patch),
            )
            
            # Fetch full file content for added/modified files
            if status in ("added", "modified"):
                try:
                    content = client.get_file_content(
                        owner, repo, filename, pr_info.head_branch
                    )
                    change.new_content = content
                except Exception as e:
                    logger.warning(
                        "failed_to_fetch_file_content",
                        filename=filename,
                        error=str(e),
                    )

            code_changes.append(change)

        # Update state
        state.pr_info = pr_info
        state.code_changes = code_changes
        
        # Print detailed summary
        total_functions = sum(len(c.functions_changed) for c in code_changes)
        total_structs = sum(len(c.structs_changed) for c in code_changes)
        
        print(f"\n📝 PR Title: {pr_info.title}")
        print(f"👤 Author: {pr_info.author}")
        print(f"🌿 Branch: {pr_info.head_branch} → {pr_info.base_branch}")
        
        print(f"\n📊 CHANGED FILES ANALYSIS:")
        print("-" * 60)
        print(f"   • Go files to test: {len(code_changes)}")
        print(f"   • Total functions changed: {total_functions}")
        print(f"   • Total structs changed: {total_structs}")
        
        if code_changes:
            print(f"\n📁 FILES TO GENERATE TESTS FOR:")
            print("   (Will create NEW test files with 'aiGeneratedUnitTests_' prefix)")
            print("-" * 60)
            for change in code_changes:
                # Use the same naming convention as test_generator
                path_parts = change.file_path.rsplit("/", 1)
                if len(path_parts) == 2:
                    directory, filename = path_parts
                    base_name = filename.replace(".go", "")
                    test_path = f"{directory}/aiGeneratedUnitTests_{base_name}_test.go"
                else:
                    base_name = change.file_path.replace(".go", "")
                    test_path = f"aiGeneratedUnitTests_{base_name}_test.go"
                
                print(f"\n   📄 {change.file_path} [{change.change_type}]")
                print(f"      ✨ {test_path} (NEW)")
                if change.functions_changed:
                    print(f"      📝 Functions: {', '.join(change.functions_changed)}")
                if change.structs_changed:
                    print(f"      🔧 Structs: {', '.join(change.structs_changed)}")
        
        print("\n" + "=" * 80 + "\n")
        
        state.log_event(
            "completed",
            {
                "files_found": len(code_changes),
                "functions_changed": total_functions,
            },
        )

        logger.info(
            "pr_context_fetched",
            pr_number=pr_number,
            changed_files=len(code_changes),
            total_functions=total_functions,
        )

    except ValueError as e:
        state.status = WorkflowStatus.FAILED
        state.error_message = str(e)
        state.log_event("error", {"error": str(e)})
        logger.error("pr_context_fetch_failed", error=str(e))

    except Exception as e:
        state.status = WorkflowStatus.FAILED
        state.error_message = f"Failed to fetch PR context: {str(e)}"
        state.log_event("error", {"error": str(e)})
        logger.exception("pr_context_fetch_error")

    return state

