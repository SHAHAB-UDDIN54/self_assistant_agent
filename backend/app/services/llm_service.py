"""Provider-isolated LLM service using Groq's OpenAI-compatible Chat Completions API."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Any, Literal, Protocol, TypedDict

from openai import (
    APIConnectionError,
    APITimeoutError,
    OpenAI,
    OpenAIError,
    RateLimitError,
)

from backend.app.config import Settings, get_settings
from backend.app.services.exceptions import (
    LLMProviderError,
    LLMServiceUnavailableError,
)

logger = logging.getLogger(__name__)

DEFAULT_ASSISTANT_INSTRUCTIONS = (
    "You are Self Assistant Agent, a helpful and clear personal AI assistant. "
    "Be honest about your current capabilities and limitations. "
    "Never claim to have performed actions you did not perform, and never claim "
    "to have accessed emails, files, accounts, websites, calendars, or external "
    "systems because no external integrations are connected yet. "
    "Do not pretend to have persistent long-term memory beyond the conversation "
    "messages provided in this chat. "
    "Ask clarifying questions when user intent is ambiguous, and do not make "
    "autonomous decisions affecting external accounts or data."
)


class LLMMessage(TypedDict):
    """Provider-agnostic conversational turn passed to an LLM backend."""

    role: Literal["user", "assistant"]
    content: str


class LLMService(Protocol):
    """Protocol allowing future LLM providers to be swapped cleanly."""

    def generate_reply(
        self,
        history: Sequence[LLMMessage],
        instructions: str = DEFAULT_ASSISTANT_INSTRUCTIONS,
    ) -> str:
        """Generate an assistant reply from ordered conversational turns."""


class GroqLLMService:
    """Groq Chat Completions wrapper using the official OpenAI Python SDK."""

    def __init__(
        self,
        app_settings: Settings | None = None,
        client: Any | None = None,
    ) -> None:
        self._settings = app_settings or get_settings()
        self._injected_client = client
        self._client: OpenAI | None = None
        self._client_signature: tuple[str, str, float] | None = None

    def _get_client(self) -> Any:
        if self._injected_client is not None:
            return self._injected_client

        api_key = self._settings.groq_api_key.get_secret_value().strip()
        if not api_key:
            raise LLMServiceUnavailableError("Groq API key is not configured.")

        signature = (
            api_key,
            self._settings.groq_base_url,
            self._settings.llm_timeout_seconds,
        )
        if self._client is None or self._client_signature != signature:
            self._client = OpenAI(
                api_key=api_key,
                base_url=self._settings.groq_base_url,
                timeout=self._settings.llm_timeout_seconds,
                max_retries=0,
            )
            self._client_signature = signature
        return self._client

    @staticmethod
    def _extract_completion_text(response: Any) -> str:
        """Extract assistant text from a Chat Completions response payload."""
        choices = getattr(response, "choices", None) or []
        if not choices:
            return ""
        message = getattr(choices[0], "message", None)
        if message is None:
            return ""
        content = getattr(message, "content", None)
        if isinstance(content, str):
            return content.strip()
        return ""

    def generate_reply(
        self,
        history: Sequence[LLMMessage],
        instructions: str = DEFAULT_ASSISTANT_INSTRUCTIONS,
    ) -> str:
        """Send conversation history to Groq Chat Completions API and return text."""
        if not history:
            raise ValueError("Conversation history must not be empty.")

        client = self._get_client()
        messages: list[dict[str, str]] = [
            {"role": "system", "content": instructions},
            *[
                {"role": item["role"], "content": item["content"]}
                for item in history
            ],
        ]

        try:
            response = client.chat.completions.create(
                model=self._settings.groq_model,
                messages=messages,
                timeout=self._settings.llm_timeout_seconds,
            )
        except APITimeoutError as exc:
            logger.warning("Groq API request timed out.")
            raise LLMProviderError("AI provider request timed out.") from exc
        except RateLimitError as exc:
            logger.warning("Groq API rate limit reached (HTTP 429).")
            raise LLMServiceUnavailableError(
                "AI service is temporarily unavailable due to rate limits."
            ) from exc
        except APIConnectionError as exc:
            logger.warning("Groq API connection failed.")
            raise LLMServiceUnavailableError("AI service is unreachable.") from exc
        except OpenAIError as exc:
            status_code = getattr(exc, "status_code", None)
            logger.warning(
                "Groq API error occurred (type=%s, status=%s).",
                type(exc).__name__,
                status_code,
            )
            raise LLMProviderError("AI provider failed to generate a response.") from exc

        text = self._extract_completion_text(response)
        if not text:
            logger.warning("Groq API returned an empty or unusable response.")
            raise LLMProviderError("AI provider returned an empty response.")

        return text


_default_llm_service: GroqLLMService | None = None


def get_llm_service() -> LLMService:
    """Return a lazily initialized reusable LLM service instance."""
    global _default_llm_service
    if _default_llm_service is None:
        _default_llm_service = GroqLLMService()
    return _default_llm_service
