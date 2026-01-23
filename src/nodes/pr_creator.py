"""
PR Creator Node.

Creates a Pull Request with the generated tests.
"""

import httpx
import structlog

from ..agents.state import AgentState, CreatedPR, WorkflowStatus
from ..integrations.github_client import GitHubClient
from ..utils.prompts import PR_DESCRIPTION_TEMPLATE

logger = structlog.get_logger()


def generate_pr_description(state: AgentState) -> str:
    """Generate a detailed PR description."""
    # Build files tested table
    files_table_rows = []
    for test in state.generated_tests:
        functions = ", ".join(test.functions_tested) if test.functions_tested else "N/A"
        files_table_rows.append(f"| `{test.file_path}` | {functions} |")

    files_table = "\n".join(files_table_rows)

    # Count totals
    total_test_cases = len(state.generated_tests)
    total_functions = sum(len(t.functions_tested) for t in state.generated_tests)

    # Get edge cases count from test plan
    edge_cases = 0
    negative_cases = 0
    if state.test_plan:
        for item in state.test_plan.items:
            edge_cases += len(item.edge_cases)
            negative_cases += len(item.negative_cases)

    # Determine assumptions
    assumptions = []
    if state.rag_context and state.rag_context.mock_patterns:
        assumptions.append("Used existing mock patterns from the repository")
    else:
        assumptions.append("Created new mocks where needed")
    
    if state.retry_count > 0:
        assumptions.append(f"Required {state.retry_count} fix iteration(s) to resolve test errors")
    
    if state.status == WorkflowStatus.PARTIAL_SUCCESS:
        assumptions.append("Some tests could not be fully fixed and may require manual review")

    assumptions_list = "\n".join(f"- {a}" for a in assumptions)

    # Get packages to run
    packages = set()
    for test in state.generated_tests:
        parts = test.file_path.split("/")
        if len(parts) > 1:
            packages.add("./" + "/".join(parts[:-1]) + "/...")
        else:
            packages.add("./...")
    
    packages_str = " ".join(sorted(packages))

    # Build description - use replace() to avoid conflicts with {{}} in template
    description = PR_DESCRIPTION_TEMPLATE.replace("{original_pr_number}", str(state.pr_info.pr_number if state.pr_info else "N/A"))
    description = description.replace("{files_table}", files_table)
    description = description.replace("{total_test_cases}", str(total_test_cases))
    description = description.replace("{total_functions}", str(total_functions))
    description = description.replace("{edge_cases}", str(edge_cases))
    description = description.replace("{negative_cases}", str(negative_cases))
    description = description.replace("{assumptions_list}", assumptions_list)
    description = description.replace("{packages_str}", packages_str)

    return description


def generate_pr_title(state: AgentState) -> str:
    """Generate the PR title."""
    if state.pr_info:
        # Get a summary of what's being tested
        functions = []
        for test in state.generated_tests[:3]:
            functions.extend(test.functions_tested[:2])
        
        if functions:
            func_summary = ", ".join(functions[:3])
            if len(functions) > 3:
                func_summary += "..."
            return f"test: Add unit tests for PR #{state.pr_info.pr_number} ({func_summary})"
        
        return f"test: Add unit tests for PR #{state.pr_info.pr_number}"
    
    return "test: Add auto-generated unit tests"


def run(state: AgentState) -> AgentState:
    """
    Create a Pull Request with the generated tests.
    
    This node:
    1. Creates a descriptive PR title
    2. Generates comprehensive PR description
    3. Creates PR via GitHub API
    4. Updates state with PR link
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with created PR details
    """
    from ..config import get_settings
    from .pr_analysis import analyze_generated_tests, format_analysis_as_markdown
    
    settings = get_settings()
    
    state.current_node = "pr_creator"
    state.log_event("starting")
    
    # Check if PR creation is skipped
    if settings.skip_pr_creation or settings.skip_git_push:
        print("\n" + "=" * 80)
        print("⏭️  SKIPPING PR CREATION (debug mode)")
        print("=" * 80)
        print(f"   skip_pr_creation={settings.skip_pr_creation}")
        print(f"   skip_git_push={settings.skip_git_push}")
        print("=" * 80 + "\n")
        logger.info("skipping_pr_creation", 
                   skip_pr_creation=settings.skip_pr_creation,
                   skip_git_push=settings.skip_git_push)
        state.log_event("skipped", {"reason": "debug mode"})
        return state

    if not state.git_operation or not state.git_operation.pushed:
        logger.warning("no_pushed_changes_for_pr")
        state.status = WorkflowStatus.FAILED
        state.error_message = "No changes were pushed to create PR"
        return state

    if not state.pr_info:
        logger.error("no_pr_info_for_pr_creation")
        state.status = WorkflowStatus.FAILED
        state.error_message = "No PR information available"
        return state

    try:
        client = GitHubClient()

        # Generate PR content
        title = generate_pr_title(state)
        basic_description = generate_pr_description(state)
        
        # Generate comprehensive analysis using LLM
        print("\n" + "=" * 80)
        print("🔍 GENERATING COMPREHENSIVE TEST ANALYSIS")
        print("=" * 80)
        logger.info("generating_comprehensive_analysis")
        
        analysis = analyze_generated_tests(state)
        analysis_markdown = format_analysis_as_markdown(analysis, state)
        
        # Combine basic description with comprehensive analysis
        description = f"{basic_description}\n\n{analysis_markdown}"

        print("\n" + "=" * 80)
        print("📤 CREATING PULL REQUEST")
        print("=" * 80)
        print(f"\n📝 Title: {title}")
        print(f"📌 Branch: {state.git_operation.branch_name}")
        print(f"🎯 Target: {state.base_branch}")

        # Check if a PR already exists from this branch
        print(f"\n🔍 Checking for existing PRs from branch: {state.git_operation.branch_name}")
        logger.info("checking_existing_prs", head=state.git_operation.branch_name)
        
        existing_prs = client.list_pull_requests(
            owner=settings.github_repo_owner,
            repo=settings.github_repo_name,
            state="open",
            head=f"{settings.github_repo_owner}:{state.git_operation.branch_name}",
            base=state.base_branch,  # Use base_branch from state
        )
        
        # Close existing PRs if found
        if existing_prs:
            for existing_pr in existing_prs:
                pr_num = existing_pr.get("number")
                pr_url = existing_pr.get("html_url")
                print(f"   ⚠️  Found existing PR #{pr_num}: {pr_url}")
                print(f"   🗑️  Closing old PR...")
                logger.info("closing_existing_pr", pr_number=pr_num)
                
                client.close_pull_request(
                    owner=settings.github_repo_owner,
                    repo=settings.github_repo_name,
                    pr_number=pr_num,
                    comment="🤖 **Auto-closing this PR**\n\nA new PR with updated test cases has been generated and will replace this one.",
                )
                print(f"   ✅ Old PR #{pr_num} closed")
        else:
            print(f"   ✅ No existing PRs found")

        # Create the PR
        print(f"\n📤 Creating new PR...")
        logger.info(
            "creating_pull_request",
            title=title,
            head=state.git_operation.branch_name,
            base=state.pr_info.head_branch,
        )

        pr_data = client.create_pull_request(
            owner=settings.github_repo_owner,
            repo=settings.github_repo_name,
            title=title,
            body=description,
            head=state.git_operation.branch_name,
            base=state.base_branch,  # Use base_branch from state
        )

        # Update state with created PR
        state.created_pr = CreatedPR(
            pr_number=pr_data.get("number", 0),
            pr_url=pr_data.get("html_url", ""),
            title=title,
            description=description,
        )

        # Mark as success
        if state.status != WorkflowStatus.PARTIAL_SUCCESS:
            state.status = WorkflowStatus.SUCCESS

        state.log_event(
            "completed",
            {
                "pr_number": state.created_pr.pr_number,
                "pr_url": state.created_pr.pr_url,
            },
        )

        print(f"\n✅ PR CREATED SUCCESSFULLY!")
        print(f"   PR #{state.created_pr.pr_number}")
        print(f"   🔗 {state.created_pr.pr_url}")
        print("=" * 80 + "\n")

        logger.info(
            "pull_request_created",
            pr_number=state.created_pr.pr_number,
            pr_url=state.created_pr.pr_url,
        )

    except Exception as e:
        # Log detailed error information
        error_msg = str(e)
        if isinstance(e, httpx.HTTPStatusError):
            try:
                error_json = e.response.json()
                error_msg = error_json.get("message", str(e))
                errors = error_json.get("errors", [])
                if errors:
                    error_msg += f" - {errors}"
            except:
                pass
        
        logger.error("pr_creation_failed", 
                    error=error_msg,
                    head=state.git_operation.branch_name,
                    base=state.pr_info.head_branch)
        
        print(f"\n❌ PR Creation Failed:")
        print(f"   Error: {error_msg}")
        print(f"   ✅ However, the code was pushed successfully to: {state.git_operation.branch_name}")
        print("=" * 80 + "\n")
        
        state.status = WorkflowStatus.FAILED
        state.error_message = f"Failed to create PR: {error_msg}"
        state.log_event("error", {"error": error_msg})

    return state

