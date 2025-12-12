"""
Background Worker for Test Generation.

Handles concurrent requests with:
1. Request queuing - Process one at a time
2. Isolated workspaces - Each request gets its own repo clone
3. Status tracking - Real-time progress updates
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

import structlog

from .agents.graph import run_workflow
from .agents.state import WorkflowStatus
from .config import get_settings
from .integrations.slack_bot import SlackBot

logger = structlog.get_logger()


class RequestStatus(str, Enum):
    """Status of a test generation request."""
    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TestGenerationRequest:
    """A test generation request."""
    request_id: str
    pr_url: str
    slack_channel: Optional[str] = None
    slack_thread_ts: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: RequestStatus = RequestStatus.QUEUED
    result: Optional[dict] = None
    error_message: Optional[str] = None


class WorkerQueue:
    """
    Queue-based worker for processing test generation requests.
    
    Features:
    - Single-threaded processing (no conflicts)
    - Isolated workspaces per request
    - Status tracking
    - Automatic cleanup
    """
    
    def __init__(self):
        self.queue: Optional[asyncio.Queue] = None  # Created lazily when event loop starts
        self.active_requests: dict[str, TestGenerationRequest] = {}
        self.worker_task: Optional[asyncio.Task] = None
        self.running = False
    
    def _ensure_queue(self):
        """Ensure queue is created (lazy initialization)."""
        if self.queue is None:
            self.queue = asyncio.Queue()
        return self.queue
    
    def get_queue_size(self) -> int:
        """Get current queue size."""
        if self.queue is None:
            return 0
        return self.queue.qsize()
        
    async def start(self):
        """Start the background worker."""
        if self.running:
            logger.warning("worker_already_running")
            return
        
        # Initialize queue now that event loop is running
        self._ensure_queue()
        
        self.running = True
        self.worker_task = asyncio.create_task(self._worker_loop())
        logger.info("worker_started")
    
    async def stop(self):
        """Stop the background worker."""
        if not self.running:
            return
        
        self.running = False
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass
        
        logger.info("worker_stopped")
    
    async def submit_request(
        self,
        pr_url: str,
        slack_channel: Optional[str] = None,
        slack_thread_ts: Optional[str] = None,
    ) -> str:
        """
        Submit a new test generation request.
        
        Args:
            pr_url: GitHub PR URL
            slack_channel: Optional Slack channel for notifications
            slack_thread_ts: Optional Slack thread for replies
            
        Returns:
            Request ID
        """
        request_id = str(uuid.uuid4())[:8]
        
        request = TestGenerationRequest(
            request_id=request_id,
            pr_url=pr_url,
            slack_channel=slack_channel,
            slack_thread_ts=slack_thread_ts,
        )
        
        self.active_requests[request_id] = request
        queue = self._ensure_queue()
        await queue.put(request)
        
        logger.info(
            "request_queued",
            request_id=request_id,
            pr_url=pr_url,
            queue_size=queue.qsize(),
        )
        
        return request_id
    
    def get_request_status(self, request_id: str) -> Optional[dict]:
        """
        Get the status of a request.
        
        Args:
            request_id: Request ID
            
        Returns:
            Status dictionary or None if not found
        """
        request = self.active_requests.get(request_id)
        if not request:
            return None
        
        return {
            "request_id": request_id,
            "status": request.status.value,
            "pr_url": request.pr_url,
            "created_at": request.created_at.isoformat(),
            "started_at": request.started_at.isoformat() if request.started_at else None,
            "completed_at": request.completed_at.isoformat() if request.completed_at else None,
            "queue_position": self._get_queue_position(request_id),
            "result": request.result,
            "error_message": request.error_message,
        }
    
    def _get_queue_position(self, request_id: str) -> Optional[int]:
        """Get position in queue (1-indexed), or None if not queued."""
        request = self.active_requests.get(request_id)
        if not request or request.status != RequestStatus.QUEUED:
            return None
        
        # Count position in queue
        # Note: This is approximate as queue is async
        queue = self._ensure_queue()
        return queue.qsize()
    
    async def _worker_loop(self):
        """Main worker loop - processes requests one at a time."""
        logger.info("worker_loop_started")
        
        queue = self._ensure_queue()
        
        while self.running:
            try:
                # Wait for next request (with timeout so we can check self.running)
                try:
                    request = await asyncio.wait_for(queue.get(), timeout=1.0)
                except asyncio.TimeoutError:
                    continue
                
                # Process the request
                await self._process_request(request)
                
            except asyncio.CancelledError:
                logger.info("worker_loop_cancelled")
                break
            except Exception as e:
                logger.error("worker_loop_error", error=str(e), exc_info=True)
                # Continue processing next request
    
    async def _process_request(self, request: TestGenerationRequest):
        """
        Process a single test generation request.
        
        Uses the shared repository with sequential processing to avoid conflicts.
        No isolated workspace needed - the queue ensures only one request runs at a time.
        
        Args:
            request: The request to process
        """
        request.status = RequestStatus.IN_PROGRESS
        request.started_at = datetime.utcnow()
        
        logger.info(
            "processing_request",
            request_id=request.request_id,
            pr_url=request.pr_url,
        )
        
        try:
            # Run workflow in the shared repository
            # Since we process requests sequentially (one at a time),
            # there's no risk of conflicts - the queue acts as our lock!
            logger.info(
                "running_workflow",
                request_id=request.request_id,
            )
            
            # Run workflow in thread pool since it's sync
            loop = asyncio.get_event_loop()
            final_state = await loop.run_in_executor(
                None,
                run_workflow,
                request.pr_url,
                request.request_id,
            )
            
            # Extract result
            status_value = final_state.status.value if hasattr(final_state.status, 'value') else str(final_state.status)
            result = {
                "status": status_value,
                "message": final_state.error_message or "Completed",
            }
            
            if final_state.created_pr:
                result["created_pr_url"] = final_state.created_pr.pr_url
                result["created_pr_number"] = final_state.created_pr.pr_number
            
            request.result = result
            request.status = RequestStatus.COMPLETED
            
            # Send Slack notification if configured
            if request.slack_channel:
                await self._send_slack_notification(request, final_state)
            
            logger.info(
                "request_completed",
                request_id=request.request_id,
                status=status_value,
            )
            
        except Exception as e:
            request.status = RequestStatus.FAILED
            request.error_message = str(e)
            
            logger.error(
                "request_failed",
                request_id=request.request_id,
                error=str(e),
                exc_info=True,
            )
            
            # Send error notification to Slack
            if request.slack_channel:
                slack_bot = SlackBot()
                slack_bot.send_error(
                    channel=request.slack_channel,
                    thread_ts=request.slack_thread_ts or "",
                    error_message=str(e),
                )
        
        finally:
            request.completed_at = datetime.utcnow()
    
    
    async def _send_slack_notification(self, request: TestGenerationRequest, final_state):
        """Send Slack notification for completed request."""
        slack_bot = SlackBot()
        
        if final_state.status == WorkflowStatus.SUCCESS:
            files_tested = len(final_state.generated_tests)
            functions_tested = sum(
                len(t.functions_tested) for t in final_state.generated_tests
            )
            slack_bot.send_success(
                channel=request.slack_channel,
                thread_ts=request.slack_thread_ts or "",
                pr_url=request.pr_url,
                created_pr_url=final_state.created_pr.pr_url if final_state.created_pr else "",
                files_tested=files_tested,
                functions_tested=functions_tested,
            )
        elif final_state.status == WorkflowStatus.PARTIAL_SUCCESS:
            slack_bot.send_partial_success(
                channel=request.slack_channel,
                thread_ts=request.slack_thread_ts or "",
                created_pr_url=final_state.created_pr.pr_url if final_state.created_pr else "",
                warning_message=final_state.error_message or "Some tests may need review",
            )
        else:
            slack_bot.send_error(
                channel=request.slack_channel,
                thread_ts=request.slack_thread_ts or "",
                error_message=final_state.error_message or "Unknown error",
            )


# Global worker instance
worker_queue = WorkerQueue()

