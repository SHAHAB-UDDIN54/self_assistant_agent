"""Typed LangGraph state definition for Self Assistant Agent."""

from typing import NotRequired, TypedDict

from backend.app.services.llm_service import LLMMessage


class AgentState(TypedDict):
    """Minimal state passed through the initial conversation graph."""

    messages: list[LLMMessage]
    assistant_response: NotRequired[str]
