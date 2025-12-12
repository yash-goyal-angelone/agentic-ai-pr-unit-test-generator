"""
Pragya LLM client for AI-powered operations.
"""

from typing import Any, Optional

import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import get_settings

logger = structlog.get_logger()


class PragyaLLM:
    """
    Client for Pragya LLM API.
    
    Uses OpenAI-compatible chat completions endpoint.
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        """
        Initialize Pragya LLM client.
        
        Args:
            base_url: API base URL. If not provided, reads from settings.
            api_key: API key. If not provided, reads from settings.
            model: Model name. If not provided, reads from settings.
        """
        settings = get_settings()
        self.base_url = (base_url or settings.pragya_llm_base_url).rstrip("/")
        self.api_key = api_key or settings.pragya_llm_api_key
        self.model = model or settings.pragya_llm_model
        
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "x-litellm-api-key": self.api_key,
        }
        
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=self.headers,
            timeout=120.0,  # LLM calls can be slow
        )

    def __del__(self):
        """Cleanup HTTP client."""
        if hasattr(self, "_client"):
            self._client.close()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False,
    ) -> str:
        """
        Send a chat completion request.
        
        Args:
            messages: List of message dicts with "role" and "content"
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
            stream: Whether to stream response
            
        Returns:
            Generated text response
            
        Raises:
            httpx.HTTPStatusError: For non-2xx responses
        """
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens

        logger.debug(
            "llm_request",
            model=self.model,
            messages_count=len(messages),
            temperature=temperature,
        )

        response = self._client.post("/chat/completions", json=payload)
        response.raise_for_status()
        
        data = response.json()
        
        # Extract content from response
        choices = data.get("choices", [])
        if not choices:
            logger.warning("llm_empty_response")
            return ""
        
        content = choices[0].get("message", {}).get("content", "")
        
        # Log token usage
        usage = data.get("usage", {})
        logger.debug(
            "llm_response",
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            content_length=len(content),
        )
        
        return content

    def chat_with_structured_output(
        self,
        messages: list[dict[str, str]],
        response_format: dict[str, Any],
        temperature: float = 0.3,
    ) -> dict[str, Any]:
        """
        Send a chat completion request expecting JSON response.
        
        Args:
            messages: List of message dicts
            response_format: JSON schema for expected response
            temperature: Sampling temperature
            
        Returns:
            Parsed JSON response
        """
        import json

        # Add instruction for JSON output
        system_message = {
            "role": "system",
            "content": (
                "You must respond with valid JSON only. "
                "Do not include any text outside the JSON object."
            ),
        }
        
        # Insert system message at the beginning
        full_messages = [system_message] + messages
        
        response = self.chat(
            messages=full_messages,
            temperature=temperature,
        )
        
        # Try to parse JSON from response
        try:
            # Find JSON in response
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.warning("llm_json_parse_error", error=str(e))
        
        return {}

    def count_tokens(self, text: str) -> int:
        """
        Estimate token count for text.
        
        This is a rough estimate. For accurate counts, use tiktoken.
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Estimated token count
        """
        # Rough estimate: ~4 characters per token
        return len(text) // 4

