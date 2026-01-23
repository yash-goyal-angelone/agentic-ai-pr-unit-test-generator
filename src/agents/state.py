"""
Agent state definitions for the LangGraph workflow.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class WorkflowStatus(str, Enum):
    """Status of the workflow execution."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    FAILED = "failed"


@dataclass
class PRInfo:
    """Information about the Pull Request."""

    pr_number: int
    pr_url: str
    title: str
    description: str
    base_branch: str
    head_branch: str
    author: str
    changed_files: list[str] = field(default_factory=list)
    diff_content: str = ""
    commit_messages: list[str] = field(default_factory=list)


@dataclass
class CodeChange:
    """Represents a code change in a file."""

    file_path: str
    change_type: str  # added, modified, deleted
    old_content: Optional[str] = None
    new_content: Optional[str] = None
    diff_hunks: list[str] = field(default_factory=list)
    functions_changed: list[str] = field(default_factory=list)
    structs_changed: list[str] = field(default_factory=list)


@dataclass
class RAGContext:
    """Context retrieved from RAG system."""

    related_code: list[dict[str, Any]] = field(default_factory=list)
    existing_tests: list[dict[str, Any]] = field(default_factory=list)
    mock_patterns: list[dict[str, Any]] = field(default_factory=list)
    domain_context: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class TestPlanItem:
    """A single item in the test plan."""

    function_name: str
    file_path: str
    test_type: str  # unit, integration, edge_case
    description: str
    priority: int  # 1 = highest
    edge_cases: list[str] = field(default_factory=list)
    negative_cases: list[str] = field(default_factory=list)
    skip_reason: Optional[str] = None


@dataclass
class TestPlan:
    """Complete test plan for the PR."""

    items: list[TestPlanItem] = field(default_factory=list)
    skipped_items: list[TestPlanItem] = field(default_factory=list)
    reasoning: str = ""


@dataclass
class GeneratedTest:
    """A generated test file."""

    file_path: str
    content: str
    functions_tested: list[str] = field(default_factory=list)
    is_new_file: bool = False
    review_status: str = ""  # APPROVED, NEEDS_CHANGES, REJECTED
    review_notes: str = ""  # Summary from Senior Architect review


@dataclass
class TestResult:
    """Result of running tests."""

    passed: bool
    output: str
    compile_errors: list[str] = field(default_factory=list)
    test_failures: list[str] = field(default_factory=list)
    panic_traces: list[str] = field(default_factory=list)


@dataclass
class GitOperation:
    """Git operation details."""

    branch_name: str
    commit_message: str
    files_committed: list[str] = field(default_factory=list)
    pushed: bool = False


@dataclass
class CreatedPR:
    """Information about the created PR."""

    pr_number: int
    pr_url: str
    title: str
    description: str


@dataclass
class PromptRecord:
    """Record of an LLM prompt used during workflow."""

    stage: str  # "test_planner", "test_generator", "error_resolver"
    system_message: str
    user_message: str
    timestamp: str
    batch_info: Optional[str] = None  # For batched generation (e.g., "batch 1/3")


@dataclass
class AgentState:
    """
    Complete state for the LangGraph agent.
    
    This is passed between nodes and accumulates information
    as the workflow progresses.
    
    Supports two modes:
    1. PR Mode (default): Fetches code changes from a GitHub PR
    2. Direct Mode: Works directly with source files without a PR
    """

    # Input
    pr_url: str = ""  # Optional in direct mode
    request_id: str = ""
    
    # Repository Configuration
    working_directory: Optional[str] = None  # Actual working directory (local or cloned)
    is_cloned_repo: bool = False  # True if repo was cloned (needs cleanup)
    
    # Direct mode configuration
    direct_mode: bool = False
    direct_source_file: str = ""  # Path to source file in direct mode
    direct_target_functions: list[str] = field(default_factory=list)  # Functions to test
    comprehensive_mode: bool = True  # Generate comprehensive tests (more scenarios, deeper analysis)
    base_branch: str = "master"  # Branch to create PR against (and cut new branch from)

    # Workflow tracking
    status: WorkflowStatus = WorkflowStatus.PENDING
    current_node: str = ""
    error_message: Optional[str] = None
    retry_count: int = 0
    
    # User Input
    additional_prompt: Optional[str] = None  # Custom user instructions for LLM

    # PR Context
    pr_info: Optional[PRInfo] = None
    code_changes: list[CodeChange] = field(default_factory=list)

    # RAG Context
    rag_context: Optional[RAGContext] = None

    # Test Planning
    test_plan: Optional[TestPlan] = None

    # Test Generation
    generated_tests: list[GeneratedTest] = field(default_factory=list)

    # Test Execution
    test_results: list[TestResult] = field(default_factory=list)
    last_test_result: Optional[TestResult] = None

    # Git Operations
    git_operation: Optional[GitOperation] = None

    # Output
    created_pr: Optional[CreatedPR] = None

    # LLM Prompts Tracking
    used_prompts: list[PromptRecord] = field(default_factory=list)

    # Metadata
    execution_log: list[dict[str, Any]] = field(default_factory=list)

    def log_event(self, event: str, details: Optional[dict[str, Any]] = None) -> None:
        """Add an event to the execution log."""
        from datetime import datetime

        self.execution_log.append(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "node": self.current_node,
                "event": event,
                "details": details or {},
            }
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert state to dictionary for serialization."""
        from dataclasses import asdict

        return asdict(self)

