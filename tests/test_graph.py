"""
Tests for the LangGraph workflow.
"""

import pytest

from src.agents.state import AgentState, WorkflowStatus


class TestAgentState:
    """Tests for AgentState dataclass."""

    def test_initial_state(self):
        """Test initial state creation."""
        state = AgentState(pr_url="https://github.com/owner/repo/pull/123")
        
        assert state.pr_url == "https://github.com/owner/repo/pull/123"
        assert state.status == WorkflowStatus.PENDING
        assert state.retry_count == 0
        assert state.pr_info is None
        assert state.generated_tests == []

    def test_log_event(self):
        """Test event logging."""
        state = AgentState(pr_url="https://github.com/owner/repo/pull/123")
        state.current_node = "test_node"
        
        state.log_event("test_event", {"key": "value"})
        
        assert len(state.execution_log) == 1
        assert state.execution_log[0]["node"] == "test_node"
        assert state.execution_log[0]["event"] == "test_event"
        assert state.execution_log[0]["details"]["key"] == "value"

    def test_to_dict(self):
        """Test state serialization."""
        state = AgentState(
            pr_url="https://github.com/owner/repo/pull/123",
            status=WorkflowStatus.IN_PROGRESS,
        )
        
        result = state.to_dict()
        
        assert isinstance(result, dict)
        assert result["pr_url"] == "https://github.com/owner/repo/pull/123"
        assert result["status"] == WorkflowStatus.IN_PROGRESS


class TestWorkflowStatus:
    """Tests for WorkflowStatus enum."""

    def test_status_values(self):
        """Test all status values exist."""
        assert WorkflowStatus.PENDING.value == "pending"
        assert WorkflowStatus.IN_PROGRESS.value == "in_progress"
        assert WorkflowStatus.SUCCESS.value == "success"
        assert WorkflowStatus.PARTIAL_SUCCESS.value == "partial_success"
        assert WorkflowStatus.FAILED.value == "failed"

