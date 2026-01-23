"""
Main entry point for the Auto Test Generator.

This module provides:
1. FastAPI server for Slack webhooks and API endpoints
2. CLI for local testing
3. Background worker for processing requests
"""

import asyncio
import uuid
from contextlib import asynccontextmanager
from typing import Optional

import structlog
import uvicorn
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, HttpUrl

from .agents.graph import run_workflow
from .agents.state import WorkflowStatus
from .config import get_settings
from .integrations.slack_bot import SlackBot
from .worker import worker_queue

# Configure structured logging with console-friendly output
import logging
import sys

# Set up basic logging to stdout
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("app.log", mode="a", encoding="utf-8")
    ]
)

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.dev.ConsoleRenderer(pad_level=False),  # Human-readable, no padding
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


# Request/Response Models
class GenerateTestsRequest(BaseModel):
    """Request to generate tests for a PR."""

    pr_url: str


class DirectTestGenerationRequest(BaseModel):
    """Request model for direct test generation."""

    source_file: str = Field(
        ..., description="Path to the source file to generate tests for"
    )
    target_function: Optional[str] = Field(
        None, description="Specific function to test (optional, will test all if not provided)"
    )
    comprehensive: bool = Field(
        True, description="Whether to generate comprehensive tests including downstream functions"
    )
    repo_path: Optional[str] = Field(
        None, description="Path to the repository. Defaults to config.repo_path"
    )
    base_branch: str = Field(
        "master", description="Base branch for the PR (default: master)"
    )
    additional_prompt: Optional[str] = Field(
        None, description="Additional instructions for the LLM (e.g., 'Focus on edge cases', 'Add performance tests')"
    )


class GenerateTestsResponse(BaseModel):
    """Response from test generation."""

    request_id: str
    status: str
    message: str
    pr_url: Optional[str] = None
    created_pr_url: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str


# Background task storage
pending_tasks: dict[str, dict] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("starting_application")
    
    # Start background worker
    await worker_queue.start()
    logger.info("worker_queue_started")
    
    yield
    
    # Stop background worker
    await worker_queue.stop()
    logger.info("worker_queue_stopped")
    logger.info("shutting_down_application")


# FastAPI Application
app = FastAPI(
    title="Auto Test Generator",
    description="Automated Go unit test generation for GitHub PRs",
    version="1.0.0",
    lifespan=lifespan,
)


def process_test_generation(
    request_id: str,
    pr_url: str,
    slack_channel: Optional[str] = None,
    slack_thread_ts: Optional[str] = None,
):
    """
    Background task to process test generation.
    
    Args:
        request_id: Unique request identifier
        pr_url: GitHub PR URL
        slack_channel: Optional Slack channel for notifications
        slack_thread_ts: Optional Slack thread for replies
    """
    logger.info(
        "processing_test_generation",
        request_id=request_id,
        pr_url=pr_url,
    )

    try:
        # Update pending status
        pending_tasks[request_id] = {"status": "in_progress"}

        # Run the workflow
        final_state = run_workflow(pr_url, request_id)

        # Update completion status
        status_value = final_state.status.value if hasattr(final_state.status, 'value') else str(final_state.status)
        result = {
            "status": status_value,
            "message": final_state.error_message or "Completed",
        }

        if final_state.created_pr:
            result["created_pr_url"] = final_state.created_pr.pr_url
            result["created_pr_number"] = final_state.created_pr.pr_number

        pending_tasks[request_id] = result

        # Send Slack notification if channel provided
        if slack_channel:
            slack_bot = SlackBot()
            
            if final_state.status == WorkflowStatus.SUCCESS:
                files_tested = len(final_state.generated_tests)
                functions_tested = sum(
                    len(t.functions_tested) for t in final_state.generated_tests
                )
                slack_bot.send_success(
                    channel=slack_channel,
                    thread_ts=slack_thread_ts or "",
                    pr_url=pr_url,
                    created_pr_url=final_state.created_pr.pr_url if final_state.created_pr else "",
                    files_tested=files_tested,
                    functions_tested=functions_tested,
                )
            elif final_state.status == WorkflowStatus.PARTIAL_SUCCESS:
                slack_bot.send_partial_success(
                    channel=slack_channel,
                    thread_ts=slack_thread_ts or "",
                    created_pr_url=final_state.created_pr.pr_url if final_state.created_pr else "",
                    warning_message=final_state.error_message or "Some tests may need review",
                )
            else:
                slack_bot.send_error(
                    channel=slack_channel,
                    thread_ts=slack_thread_ts or "",
                    error_message=final_state.error_message or "Unknown error",
                )

        logger.info(
            "test_generation_completed",
            request_id=request_id,
            status=final_state.status.value,
        )

    except Exception as e:
        logger.exception("test_generation_failed", request_id=request_id)
        pending_tasks[request_id] = {
            "status": "failed",
            "message": str(e),
        }

        if slack_channel:
            SlackBot().send_error(
                channel=slack_channel,
                thread_ts=slack_thread_ts or "",
                error_message=str(e),
            )


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="healthy", version="1.0.0")


@app.post("/api/generate-tests", response_model=GenerateTestsResponse)
async def generate_tests(
    request: GenerateTestsRequest,
):
    """
    API endpoint to trigger test generation from a PR.
    
    Queues the request in the worker queue for sequential processing.
    Each request runs in an isolated workspace to prevent conflicts.
    """
    logger.info(
        "received_generate_tests_request",
        pr_url=request.pr_url,
    )

    # Submit to worker queue
    request_id = await worker_queue.submit_request(
        pr_url=request.pr_url,
        slack_channel=None,
        slack_thread_ts=None,
    )

    queue_size = worker_queue.get_queue_size()
    
    logger.info(
        "request_queued",
        request_id=request_id,
        queue_size=queue_size,
    )

    return GenerateTestsResponse(
        request_id=request_id,
        status="queued",
        message=f"Test generation queued. Position in queue: {queue_size}. Check status at /api/status/{{request_id}}",
        pr_url=request.pr_url,
    )


@app.post("/api/generate-tests-direct", response_model=GenerateTestsResponse)
async def generate_tests_direct(
    request: DirectTestGenerationRequest,
):
    """
    API endpoint to generate tests directly for a controller/file.
    
    Generates comprehensive unit tests for any controller and its downstream functions.
    Automatically creates a PR with the generated tests.
    
    Example:
        POST /api/generate-tests-direct
        {
            "source_file": "api/v5/order.go",
            "target_function": "placeOrderController",
            "comprehensive": true
        }
    """
    logger.info(
        "received_direct_test_generation_request",
        source_file=request.source_file,
        target_function=request.target_function,
        comprehensive=request.comprehensive,
    )

    # Submit to worker queue with direct mode
    request_id = await worker_queue.submit_direct_request(
        source_file=request.source_file,
        target_function=request.target_function,
        comprehensive=request.comprehensive,
        repo_path=request.repo_path,
        base_branch=request.base_branch,
        additional_prompt=request.additional_prompt,
    )

    queue_size = worker_queue.get_queue_size()
    
    logger.info(
        "direct_request_queued",
        request_id=request_id,
        queue_size=queue_size,
    )

    return GenerateTestsResponse(
        request_id=request_id,
        status="queued",
        message=f"🧪 Test generation queued for {request.source_file}. Position in queue: {queue_size}. ⏱️ This may take up to 20 minutes for complex controllers with comprehensive testing. Check status at /api/status/{request_id}",
    )


@app.get("/api/status/{request_id}")
async def get_status(request_id: str):
    """
    Get detailed status of a test generation request.
    
    Returns:
        Status information including queue position, timing, and results
    """
    status = worker_queue.get_request_status(request_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Request not found")

    return status


@app.post("/slack/events")
async def slack_events(request: Request):
    """
    Slack events webhook handler.
    
    Handles the /generate-tests slash command.
    Requests are queued in the worker queue for sequential processing.
    """
    # Get headers for verification
    timestamp = request.headers.get("X-Slack-Request-Timestamp", "")
    signature = request.headers.get("X-Slack-Signature", "")
    body = await request.body()

    # Verify request
    slack_bot = SlackBot()
    if slack_bot.signing_secret and not slack_bot.verify_request(body, timestamp, signature):
        logger.warning("slack_verification_failed")
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Parse form data
    form_data = await request.form()
    
    # Handle URL verification challenge
    if "challenge" in form_data:
        return {"challenge": form_data["challenge"]}

    # Extract command data
    command = form_data.get("command", "")
    text = form_data.get("text", "")
    channel_id = form_data.get("channel_id", "")
    user_id = form_data.get("user_id", "")

    logger.info(
        "received_slack_command",
        command=command,
        text=text,
        channel=channel_id,
        user=user_id,
    )

    # Parse PR URL from command text
    pr_url = slack_bot.parse_command(str(text))
    
    if not pr_url:
        return JSONResponse(
            content={
                "response_type": "ephemeral",
                "text": "❌ Please provide a valid GitHub PR URL.\nUsage: `/generate-tests https://github.com/owner/repo/pull/123`",
            }
        )

    # Send acknowledgment
    ack_ts = slack_bot.send_acknowledgment(
        channel=channel_id,
        pr_url=pr_url,
        user_id=user_id,
    )

    # Submit to worker queue
    request_id = await worker_queue.submit_request(
        pr_url=pr_url,
        slack_channel=channel_id,
        slack_thread_ts=ack_ts,
    )
    
    queue_position = worker_queue.get_queue_size()

    logger.info(
        "slack_request_queued",
        request_id=request_id,
        queue_position=queue_position,
    )

    return JSONResponse(
        content={
            "response_type": "in_channel",
            "text": f"🧪 Test generation queued for {pr_url}\n📍 Position in queue: {queue_position}\n🔍 Track status: `/status {request_id}`",
        }
    )


def main():
    """Run the application."""
    settings = get_settings()
    
    logger.info(
        "starting_server",
        host=settings.server_host,
        port=settings.server_port,
    )

    uvicorn.run(
        "src.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=False,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()


