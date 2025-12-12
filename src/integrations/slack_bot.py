"""
Slack bot integration for receiving commands and sending notifications.
"""

import hashlib
import hmac
import re
import time
from typing import Any, Callable, Optional

import structlog
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

from ..config import get_settings

logger = structlog.get_logger()


class SlackBot:
    """
    Slack bot for handling the /generate-tests command.
    """

    def __init__(
        self,
        signing_secret: Optional[str] = None,
        bot_token: Optional[str] = None,
    ):
        """
        Initialize Slack bot.
        
        Args:
            signing_secret: Slack signing secret for webhook verification
            bot_token: Slack bot OAuth token
        """
        settings = get_settings()
        self.signing_secret = signing_secret or settings.slack_signing_secret
        self.bot_token = bot_token or settings.slack_bot_token
        
        if self.bot_token:
            self.client = WebClient(token=self.bot_token)
        else:
            self.client = None

    def verify_request(
        self,
        body: bytes,
        timestamp: str,
        signature: str,
    ) -> bool:
        """
        Verify that a request came from Slack.
        
        Args:
            body: Request body as bytes
            timestamp: X-Slack-Request-Timestamp header
            signature: X-Slack-Signature header
            
        Returns:
            True if signature is valid
        """
        if not self.signing_secret:
            logger.warning("no_signing_secret_configured")
            return False

        # Check timestamp to prevent replay attacks
        current_time = int(time.time())
        if abs(current_time - int(timestamp)) > 300:  # 5 minutes
            logger.warning("slack_request_timestamp_too_old")
            return False

        # Compute expected signature
        sig_basestring = f"v0:{timestamp}:{body.decode('utf-8')}"
        expected_sig = (
            "v0="
            + hmac.new(
                self.signing_secret.encode(),
                sig_basestring.encode(),
                hashlib.sha256,
            ).hexdigest()
        )

        return hmac.compare_digest(expected_sig, signature)

    def parse_command(self, text: str) -> Optional[str]:
        """
        Parse the /generate-tests command text to extract PR URL.
        
        Args:
            text: Command text (e.g., "https://github.com/owner/repo/pull/123")
            
        Returns:
            PR URL if found, None otherwise
        """
        text = text.strip()
        
        # Check for URL pattern
        url_pattern = r"https?://github\.com/[^/]+/[^/]+/pull/\d+"
        match = re.search(url_pattern, text)
        
        if match:
            return match.group(0)
        
        # Check for short format: owner/repo#123
        short_pattern = r"([^/\s]+/[^#\s]+#\d+)"
        match = re.search(short_pattern, text)
        
        if match:
            return match.group(1)
        
        return None

    def send_message(
        self,
        channel: str,
        text: str,
        thread_ts: Optional[str] = None,
        blocks: Optional[list[dict[str, Any]]] = None,
    ) -> Optional[str]:
        """
        Send a message to a Slack channel.
        
        Args:
            channel: Channel ID or name
            text: Message text (fallback for blocks)
            thread_ts: Thread timestamp for replies
            blocks: Block Kit blocks for rich formatting
            
        Returns:
            Message timestamp if sent, None on error
        """
        if not self.client:
            logger.warning("slack_client_not_configured")
            return None

        try:
            response = self.client.chat_postMessage(
                channel=channel,
                text=text,
                thread_ts=thread_ts,
                blocks=blocks,
            )
            return response.get("ts")
        except SlackApiError as e:
            logger.error("slack_send_error", error=str(e))
            return None

    def send_acknowledgment(
        self,
        channel: str,
        pr_url: str,
        user_id: str,
    ) -> Optional[str]:
        """
        Send acknowledgment that test generation has started.
        
        Args:
            channel: Channel ID
            pr_url: PR URL being processed
            user_id: User who triggered the command
            
        Returns:
            Message timestamp
        """
        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"🧪 <@{user_id}> Starting test generation for:\n<{pr_url}>",
                },
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "This may take a few minutes. I'll update you when done.",
                    }
                ],
            },
        ]
        
        return self.send_message(
            channel=channel,
            text=f"Starting test generation for {pr_url}",
            blocks=blocks,
        )

    def send_success(
        self,
        channel: str,
        thread_ts: str,
        pr_url: str,
        created_pr_url: str,
        files_tested: int,
        functions_tested: int,
    ) -> Optional[str]:
        """
        Send success notification with created PR details.
        
        Args:
            channel: Channel ID
            thread_ts: Thread to reply to
            pr_url: Original PR URL
            created_pr_url: Created test PR URL
            files_tested: Number of test files created
            functions_tested: Number of functions tested
            
        Returns:
            Message timestamp
        """
        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "✅ *Test generation complete!*",
                },
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Files Tested:*\n{files_tested}",
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Functions Covered:*\n{functions_tested}",
                    },
                ],
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"📝 *New PR:* <{created_pr_url}>",
                },
            },
        ]
        
        return self.send_message(
            channel=channel,
            text=f"Test generation complete! PR: {created_pr_url}",
            thread_ts=thread_ts,
            blocks=blocks,
        )

    def send_error(
        self,
        channel: str,
        thread_ts: str,
        error_message: str,
    ) -> Optional[str]:
        """
        Send error notification.
        
        Args:
            channel: Channel ID
            thread_ts: Thread to reply to
            error_message: Error description
            
        Returns:
            Message timestamp
        """
        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"❌ *Test generation failed*\n```{error_message[:500]}```",
                },
            },
        ]
        
        return self.send_message(
            channel=channel,
            text=f"Test generation failed: {error_message}",
            thread_ts=thread_ts,
            blocks=blocks,
        )

    def send_partial_success(
        self,
        channel: str,
        thread_ts: str,
        created_pr_url: str,
        warning_message: str,
    ) -> Optional[str]:
        """
        Send partial success notification.
        
        Args:
            channel: Channel ID
            thread_ts: Thread to reply to
            created_pr_url: Created PR URL
            warning_message: Warning about partial results
            
        Returns:
            Message timestamp
        """
        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "⚠️ *Test generation completed with warnings*",
                },
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"📝 *PR:* <{created_pr_url}>",
                },
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"⚠️ {warning_message}",
                    }
                ],
            },
        ]
        
        return self.send_message(
            channel=channel,
            text=f"Test generation completed with warnings. PR: {created_pr_url}",
            thread_ts=thread_ts,
            blocks=blocks,
        )

