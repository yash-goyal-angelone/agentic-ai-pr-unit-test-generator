"""
LangGraph workflow definition for the Auto Test Generator.
"""

from typing import Optional

import structlog
from langgraph.graph import END, StateGraph

from ..nodes import (
    error_resolver,
    git_operator,
    go_module_setup,
    pr_context_fetcher,
    pr_creator,
    prompt_saver,
    rag_context_resolver,
    test_executor,
    test_generator,
    test_planner,
    test_report_poster,
    test_reviewer,
)
from .state import AgentState, WorkflowStatus

logger = structlog.get_logger()


def should_retry_tests(state: AgentState) -> str:
    """
    Determine if we should retry fixing tests or proceed.
    
    Returns:
        - "retry": Go to error_resolver node
        - "success": Go to git_operator node
        - "fail": Go to failure_handler
    """
    if state.last_test_result is None:
        return "retry"

    if state.last_test_result.passed:
        return "success"

    if state.retry_count >= 3:
        logger.warning(
            "max_retries_reached",
            retry_count=state.retry_count,
            pr_url=state.pr_url,
        )
        return "fail"

    return "retry"


def failure_handler(state: AgentState) -> AgentState:
    """
    Handle workflow failure after max retries.
    
    Creates partial results if any tests were generated successfully.
    """
    state.current_node = "failure_handler"
    state.log_event("handling_failure", {"retry_count": state.retry_count})

    # Check if we have any valid tests we can still commit
    valid_tests = []
    for test in state.generated_tests:
        # We could try to identify which tests compile/pass
        # For now, mark as partial success if we have any tests
        valid_tests.append(test)

    if valid_tests:
        state.status = WorkflowStatus.PARTIAL_SUCCESS
        state.error_message = (
            f"Some tests could not be fixed after {state.retry_count} attempts. "
            "Proceeding with partial test coverage."
        )
    else:
        state.status = WorkflowStatus.FAILED
        state.error_message = (
            f"Failed to generate valid tests after {state.retry_count} attempts."
        )

    return state


def determine_entry_point(state: AgentState) -> str:
    """
    Determine the entry point based on the mode.
    
    Args:
        state: Initial agent state
        
    Returns:
        Name of the entry node
    """
    if state.direct_mode:
        # In direct mode, skip PR fetching and start with RAG context
        return "rag_context_resolver"
    else:
        # In PR mode, start with PR context fetching
        return "pr_context_fetcher"


def create_test_generation_graph(direct_mode: bool = False) -> StateGraph:
    """
    Create the LangGraph workflow for test generation.
    
    Supports two modes:
    1. PR Mode (default): Fetches code changes from GitHub PR
    2. Direct Mode: Works directly with source files
    
    Flow (PR Mode):
    1. PR_CONTEXT_FETCHER -> Fetch PR details and changes
    2. RAG_CODE_CONTEXT_RESOLVER -> Get relevant code context
    3. TEST_PLANNER -> Plan what to test
    4. TEST_GENERATOR -> Generate test code
    5. TEST_EXECUTOR -> Run tests
    6. If tests fail and retries < 3:
       - ERROR_RESOLVER -> Fix errors
       - Back to TEST_GENERATOR
    7. If tests pass:
       - GIT_OPERATOR -> Create branch and commit
       - PR_CREATOR -> Create PR
       - TEST_REPORT_POSTER -> Post test results as PR comment
    8. If max retries exceeded:
       - FAILURE_HANDLER -> Handle gracefully
       
    Flow (Direct Mode):
    1. RAG_CODE_CONTEXT_RESOLVER -> Get relevant code context (skips PR fetching)
    2. Same as PR mode from step 3 onwards
    
    Args:
        direct_mode: If True, configures graph for direct mode (no PR fetching)
    
    Returns:
        Compiled StateGraph ready for execution.
    """
    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("pr_context_fetcher", pr_context_fetcher.run)
    workflow.add_node("rag_context_resolver", rag_context_resolver.run)
    workflow.add_node("test_planner", test_planner.run)
    workflow.add_node("go_module_setup", go_module_setup.run)
    workflow.add_node("test_generator", test_generator.run)
    workflow.add_node("test_reviewer", test_reviewer.run)  # NEW: Senior Architect Review
    workflow.add_node("test_executor", test_executor.run)
    workflow.add_node("error_resolver", error_resolver.run)
    workflow.add_node("git_operator", git_operator.run)
    workflow.add_node("pr_creator", pr_creator.run)
    workflow.add_node("prompt_saver", prompt_saver.run)
    workflow.add_node("test_report_poster", test_report_poster.run)
    workflow.add_node("failure_handler", failure_handler)

    # Set entry point based on mode
    if direct_mode:
        workflow.set_entry_point("rag_context_resolver")
    else:
        workflow.set_entry_point("pr_context_fetcher")

    # Add edges
    # PR mode: pr_context_fetcher -> rag_context_resolver
    # Direct mode: entry is rag_context_resolver directly
    if not direct_mode:
        workflow.add_edge("pr_context_fetcher", "rag_context_resolver")
    
    workflow.add_edge("rag_context_resolver", "test_planner")
    workflow.add_edge("test_planner", "go_module_setup")
    workflow.add_edge("go_module_setup", "test_generator")
    workflow.add_edge("test_generator", "test_reviewer")  # Architect → Senior Architect
    workflow.add_edge("test_reviewer", "test_executor")   # Senior Architect → Execution

    # Conditional routing after test execution
    workflow.add_conditional_edges(
        "test_executor",
        should_retry_tests,
        {
            "retry": "error_resolver",
            "success": "git_operator",
            "fail": "failure_handler",
        },
    )

    # Error resolver goes back to test generator
    workflow.add_edge("error_resolver", "test_generator")

    # Git operator goes to PR creator
    workflow.add_edge("git_operator", "pr_creator")

    # PR creator goes to prompt saver
    workflow.add_edge("pr_creator", "prompt_saver")

    # Prompt saver goes to test report poster
    workflow.add_edge("prompt_saver", "test_report_poster")

    # Test report poster ends the workflow
    workflow.add_edge("test_report_poster", END)

    # Failure handler also ends (but as partial/failed)
    workflow.add_edge("failure_handler", "git_operator")  # Try to commit what we have

    # Compile and return
    return workflow.compile()


def run_workflow(pr_url: str, request_id: str = "") -> AgentState:
    """
    Run the complete test generation workflow.
    
    Args:
        pr_url: GitHub PR URL to process
        request_id: Optional request ID for tracking
        
    Returns:
        Final AgentState with results
    """
    import uuid
    from ..utils.repo_manager import get_working_directory, cleanup_repository

    if not request_id:
        request_id = str(uuid.uuid4())[:8]

    logger.info("starting_workflow", pr_url=pr_url, request_id=request_id)

    # Initialize working directory (local or cloned)
    working_dir, is_cloned = get_working_directory(request_id)
    logger.info(
        "working_directory_initialized",
        working_directory=working_dir,
        is_cloned=is_cloned,
        request_id=request_id,
    )

    # Create initial state
    initial_state = AgentState(
        pr_url=pr_url,
        request_id=request_id,
        status=WorkflowStatus.IN_PROGRESS,
        working_directory=working_dir,
        is_cloned_repo=is_cloned,
    )

    # Create and run the graph
    graph = create_test_generation_graph()
    
    try:
        result = graph.invoke(initial_state)

        # LangGraph returns a dict, convert back to AgentState if needed
        if isinstance(result, dict):
            # Reconstruct AgentState from dict
            final_state = AgentState(
                pr_url=result.get("pr_url", pr_url),
                request_id=result.get("request_id", request_id),
                status=result.get("status", WorkflowStatus.FAILED),
                current_node=result.get("current_node", ""),
                error_message=result.get("error_message"),
                retry_count=result.get("retry_count", 0),
                pr_info=result.get("pr_info"),
                code_changes=result.get("code_changes", []),
                rag_context=result.get("rag_context"),
                test_plan=result.get("test_plan"),
                generated_tests=result.get("generated_tests", []),
                test_results=result.get("test_results", []),
                last_test_result=result.get("last_test_result"),
                git_operation=result.get("git_operation"),
                created_pr=result.get("created_pr"),
                used_prompts=result.get("used_prompts", []),
                execution_log=result.get("execution_log", []),
                working_directory=result.get("working_directory", working_dir),
                is_cloned_repo=result.get("is_cloned_repo", is_cloned),
            )
        else:
            final_state = result
    finally:
        # Always cleanup cloned repos
        if is_cloned:
            logger.info("cleaning_up_cloned_repository", working_directory=working_dir)
            cleanup_repository(working_dir, is_cloned)

    logger.info(
        "workflow_completed",
        pr_url=pr_url,
        request_id=request_id,
        status=final_state.status.value if hasattr(final_state.status, 'value') else final_state.status,
        created_pr=final_state.created_pr.pr_url if final_state.created_pr else None,
    )

    return final_state


def run_direct_workflow(
    source_file: str,
    target_function: Optional[str] = None,
    comprehensive: bool = True,
    repo_path: Optional[str] = None,
    request_id: Optional[str] = None,
    base_branch: str = "master",
    additional_prompt: Optional[str] = None,
) -> AgentState:
    """
    Run the test generation workflow in direct mode (no PR required).
    
    Args:
        source_file: Path to the Go source file (e.g., "api/v5/order.go")
        target_function: Optional specific function to test
        comprehensive: Generate tests for all functions in file
        repo_path: Path to the repository root
        request_id: Optional request ID for tracking
        base_branch: Branch to create PR against (defaults to "master")
        
    Returns:
        Final AgentState with results
    """
    import uuid
    from pathlib import Path
    from ..config import get_settings
    from ..rag.go_parser import GoParser
    from ..utils.repo_manager import get_working_directory, cleanup_repository
    from .state import CodeChange, PRInfo
    
    if not request_id:
        request_id = str(uuid.uuid4())[:8]
    
    # Initialize working directory if not provided
    if not repo_path:
        working_dir, is_cloned = get_working_directory(request_id)
        repo_path = working_dir
        logger.info(
            "working_directory_initialized",
            working_directory=working_dir,
            is_cloned=is_cloned,
            request_id=request_id,
        )
    else:
        # User provided repo_path explicitly (for backward compatibility)
        is_cloned = False
        logger.info(
            "using_provided_repo_path",
            repo_path=repo_path,
            request_id=request_id,
        )
    
    logger.info(
        "starting_direct_workflow",
        source_file=source_file,
        target_function=target_function,
        comprehensive=comprehensive,
        request_id=request_id,
    )
    
    # Read source file
    repo_path_obj = Path(repo_path)
    source_file_path = repo_path_obj / source_file
    
    if not source_file_path.exists():
        raise FileNotFoundError(f"Source file not found: {source_file_path}")
    
    # For direct mode, always target master branch for PRs
    # This ensures tests are raised against the main development branch
    import git
    default_branch = "master"  # amx-core uses master as main branch
    
    try:
        repo = git.Repo(repo_path)
        # Verify master branch exists
        if "master" not in [b.name for b in repo.branches]:
            # Fallback to current branch if master doesn't exist
            default_branch = repo.active_branch.name
            logger.warning("master_branch_not_found", using_branch=default_branch)
        else:
            logger.info("targeting_master_branch", branch=default_branch)
    except Exception as e:
        logger.warning("branch_detection_failed", error=str(e), using_default=default_branch)
    
    source_content = source_file_path.read_text()
    
    # Extract functions from source file
    parser = GoParser()
    
    def extract_all_functions(content: str) -> list[str]:
        """Extract all function names from Go code."""
        import re
        func_pattern = r'^func\s+(?:\([^)]+\)\s+)?(\w+)\s*\('
        functions = []
        for line in content.split('\n'):
            match = re.match(func_pattern, line)
            if match:
                func_name = match.group(1)
                functions.append(func_name)
        return functions
    
    all_functions = extract_all_functions(source_content)
    
    if comprehensive:
        # In comprehensive mode, test all functions
        target_functions_list = all_functions
    elif target_function:
        # Test specific function
        if target_function not in all_functions:
            raise ValueError(f"Function '{target_function}' not found in {source_file}")
        target_functions_list = [target_function]
    else:
        raise ValueError("Must specify either target_function or set comprehensive=True")
    
    logger.info(
        "direct_mode_target_functions",
        functions=target_functions_list,
        count=len(target_functions_list),
    )
    
    # Create synthetic code change
    code_change = CodeChange(
        file_path=source_file,
        change_type="modified",
        functions_changed=target_functions_list,
        diff_hunks=[f"Direct test generation for {', '.join(target_functions_list[:3])}{'...' if len(target_functions_list) > 3 else ''}"],
    )
    
    # Create synthetic PR info
    pr_info = PRInfo(
        pr_number=0,
        pr_url="",
        title=f"Unit tests for {source_file}",
        description=f"Comprehensive unit test generation for {', '.join(target_functions_list[:3])}{'...' if len(target_functions_list) > 3 else ''}",
        base_branch=default_branch,
        head_branch=default_branch,
        author="auto-test-generator",
    )
    
    # Create initial state in direct mode
    initial_state = AgentState(
        pr_url="",  # No PR in direct mode
        request_id=request_id,
        status=WorkflowStatus.IN_PROGRESS,
        working_directory=repo_path,
        is_cloned_repo=is_cloned,
        direct_mode=True,
        direct_source_file=source_file,
        direct_target_functions=target_functions_list,
        comprehensive_mode=comprehensive,
        base_branch=base_branch,  # Use the provided base branch
        additional_prompt=additional_prompt,  # Pass user's custom instructions
        pr_info=pr_info,
        code_changes=[code_change],
    )
    
    # Create and run the graph
    graph = create_test_generation_graph(direct_mode=True)
    
    try:
        result = graph.invoke(initial_state)
        
        # LangGraph returns a dict, convert back to AgentState if needed
        if isinstance(result, dict):
            # Reconstruct AgentState from dict
            final_state = AgentState(
                pr_url=result.get("pr_url"),
                request_id=result.get("request_id", request_id),
                status=result.get("status", WorkflowStatus.FAILED),
                current_node=result.get("current_node", ""),
                error_message=result.get("error_message"),
                retry_count=result.get("retry_count", 0),
                working_directory=result.get("working_directory", repo_path),
                is_cloned_repo=result.get("is_cloned_repo", is_cloned),
                direct_mode=result.get("direct_mode", True),
                direct_source_file=result.get("direct_source_file", ""),
                direct_target_functions=result.get("direct_target_functions", []),
                comprehensive_mode=result.get("comprehensive_mode", True),
                pr_info=result.get("pr_info"),
                code_changes=result.get("code_changes", []),
                rag_context=result.get("rag_context"),
                test_plan=result.get("test_plan"),
                generated_tests=result.get("generated_tests", []),
                test_results=result.get("test_results", []),
                last_test_result=result.get("last_test_result"),
                git_operation=result.get("git_operation"),
                created_pr=result.get("created_pr"),
                used_prompts=result.get("used_prompts", []),
                execution_log=result.get("execution_log", []),
            )
        else:
            final_state = result
    finally:
        # Always cleanup cloned repos
        if is_cloned:
            logger.info("cleaning_up_cloned_repository", working_directory=repo_path)
            cleanup_repository(repo_path, is_cloned)
    
    logger.info(
        "direct_workflow_completed",
        source_file=source_file,
        request_id=request_id,
        status=final_state.status.value if hasattr(final_state.status, 'value') else final_state.status,
        created_pr=final_state.created_pr.pr_url if final_state.created_pr else None,
    )
    
    return final_state

