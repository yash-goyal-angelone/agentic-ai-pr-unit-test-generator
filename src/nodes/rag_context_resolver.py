"""
RAG Code Context Resolver Node.

Retrieves relevant code context from the RAG system.
"""

import structlog

from ..agents.state import AgentState, RAGContext, WorkflowStatus
from ..rag.retriever import CodeRetriever

logger = structlog.get_logger()


def run(state: AgentState) -> AgentState:
    """
    Retrieve relevant code context using RAG.
    
    This node:
    1. Queries RAG for related production code
    2. Fetches existing tests for similar functions
    3. Identifies mock patterns used in the repo
    4. Gathers domain-specific context
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with RAG context
    """
    state.current_node = "rag_context_resolver"
    state.log_event("starting")

    # Skip if no code changes
    if not state.code_changes:
        logger.warning("no_code_changes_to_analyze")
        state.rag_context = RAGContext()
        return state

    try:
        retriever = CodeRetriever()

        related_code = []
        existing_tests = []
        mock_patterns = []
        domain_context = []

        for change in state.code_changes:
            # Get the package path from file path
            package_path = "/".join(change.file_path.split("/")[:-1])

            # Query for related code in same package
            package_code = retriever.query(
                query=f"package code in {package_path}",
                filter_type="code",
                top_k=3,
            )
            related_code.extend(package_code)

            # Query for existing tests for changed functions
            for func_name in change.functions_changed:
                test_results = retriever.query(
                    query=f"test for {func_name} in {package_path}",
                    filter_type="test",
                    top_k=2,
                )
                existing_tests.extend(test_results)

            # Query for mock patterns if the package uses mocks
            mock_results = retriever.query(
                query=f"mock implementation in {package_path}",
                filter_type="mock",
                top_k=2,
            )
            mock_patterns.extend(mock_results)

        # Get domain context from the PR description and commit messages
        if state.pr_info:
            domain_query = f"{state.pr_info.title} {state.pr_info.description}"
            if domain_query.strip():
                domain_results = retriever.query(
                    query=domain_query[:500],  # Limit query length
                    filter_type="code",
                    top_k=3,
                )
                domain_context.extend(domain_results)

        # Deduplicate results by file path
        seen_files = set()
        
        def dedupe(items: list) -> list:
            result = []
            for item in items:
                file_path = item.get("file_path", "")
                if file_path not in seen_files:
                    seen_files.add(file_path)
                    result.append(item)
            return result

        state.rag_context = RAGContext(
            related_code=dedupe(related_code),
            existing_tests=dedupe(existing_tests),
            mock_patterns=dedupe(mock_patterns),
            domain_context=dedupe(domain_context),
        )

        state.log_event(
            "completed",
            {
                "related_code_count": len(state.rag_context.related_code),
                "existing_tests_count": len(state.rag_context.existing_tests),
                "mock_patterns_count": len(state.rag_context.mock_patterns),
            },
        )

        logger.info(
            "rag_context_resolved",
            related_code=len(state.rag_context.related_code),
            existing_tests=len(state.rag_context.existing_tests),
            mock_patterns=len(state.rag_context.mock_patterns),
        )

    except Exception as e:
        # RAG errors are non-fatal, we can proceed with less context
        logger.warning("rag_context_error", error=str(e))
        state.rag_context = RAGContext()
        state.log_event("warning", {"error": str(e), "message": "Proceeding without RAG context"})

    return state

