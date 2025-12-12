"""
LangGraph workflow definition for the Auto Test Generator.
"""

import structlog
from langgraph.graph import END, StateGraph

from ..nodes import (
    error_resolver,
    git_operator,
    go_module_setup,
    pr_context_fetcher,
    pr_creator,
    rag_context_resolver,
    test_executor,
    test_generator,
    test_planner,
    test_report_poster,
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


def create_test_generation_graph() -> StateGraph:
    """
    Create the LangGraph workflow for test generation.
    
    Flow:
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
    workflow.add_node("test_executor", test_executor.run)
    workflow.add_node("error_resolver", error_resolver.run)
    workflow.add_node("git_operator", git_operator.run)
    workflow.add_node("pr_creator", pr_creator.run)
    workflow.add_node("test_report_poster", test_report_poster.run)
    workflow.add_node("failure_handler", failure_handler)

    # Set entry point
    workflow.set_entry_point("pr_context_fetcher")

    # Add edges
    workflow.add_edge("pr_context_fetcher", "rag_context_resolver")
    workflow.add_edge("rag_context_resolver", "test_planner")
    workflow.add_edge("test_planner", "go_module_setup")
    workflow.add_edge("go_module_setup", "test_generator")
    workflow.add_edge("test_generator", "test_executor")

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

    # PR creator goes to test report poster
    workflow.add_edge("pr_creator", "test_report_poster")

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

    if not request_id:
        request_id = str(uuid.uuid4())[:8]

    logger.info("starting_workflow", pr_url=pr_url, request_id=request_id)

    # Create initial state
    initial_state = AgentState(
        pr_url=pr_url,
        request_id=request_id,
        status=WorkflowStatus.IN_PROGRESS,
    )

    # Create and run the graph
    graph = create_test_generation_graph()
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
            execution_log=result.get("execution_log", []),
        )
    else:
        final_state = result

    logger.info(
        "workflow_completed",
        pr_url=pr_url,
        request_id=request_id,
        status=final_state.status.value if hasattr(final_state.status, 'value') else final_state.status,
        created_pr=final_state.created_pr.pr_url if final_state.created_pr else None,
    )

    return final_state

