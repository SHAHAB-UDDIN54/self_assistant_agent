"""LangGraph nodes for Self Assistant Agent orchestration."""

from __future__ import annotations

from collections.abc import Callable

from backend.app.graph.state import AgentState
from backend.app.services.exceptions import LLMProviderError
from backend.app.services.llm_service import (
    DEFAULT_ASSISTANT_INSTRUCTIONS,
    LLMService,
    get_llm_service,
)


def create_llm_node(
    llm_service: LLMService | None = None,
) -> Callable[[AgentState], dict[str, str]]:
    """Create the primary LLM node bound to the shared LLM service."""

    def llm_node(state: AgentState) -> dict[str, str]:
        """Generate an assistant response from conversation messages in state."""
        messages = state.get("messages", [])
        if not messages:
            raise ValueError("AgentState.messages must not be empty.")

        active_llm = llm_service or get_llm_service()
        reply = active_llm.generate_reply(
            history=messages,
            instructions=DEFAULT_ASSISTANT_INSTRUCTIONS,
        ).strip()

        if not reply:
            raise LLMProviderError("AI provider returned an empty response.")

        return {"assistant_response": reply}

    return llm_node
