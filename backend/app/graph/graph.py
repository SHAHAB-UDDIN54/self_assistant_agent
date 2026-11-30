"""Compiled LangGraph workflow for basic assistant conversation orchestration."""

from __future__ import annotations

from collections.abc import Sequence

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from backend.app.graph.nodes import create_llm_node
from backend.app.graph.state import AgentState
from backend.app.services.exceptions import LLMProviderError
from backend.app.services.llm_service import LLMMessage, LLMService, get_llm_service

_compiled_chat_graph: CompiledStateGraph | None = None


def build_chat_graph(llm_service: LLMService | None = None) -> CompiledStateGraph:
    """Build and compile the START -> llm -> END conversation workflow."""
    workflow = StateGraph(AgentState)
    workflow.add_node("llm", create_llm_node(llm_service=llm_service))
    workflow.add_edge(START, "llm")
    workflow.add_edge("llm", END)
    return workflow.compile()


def get_compiled_chat_graph() -> CompiledStateGraph:
    """Return a lazily compiled reusable default chat graph."""
    global _compiled_chat_graph
    if _compiled_chat_graph is None:
        _compiled_chat_graph = build_chat_graph()
    return _compiled_chat_graph


def run_chat_graph(
    history: Sequence[LLMMessage],
    *,
    llm_service: LLMService | None = None,
) -> str:
    """Execute the conversation graph and return the validated assistant reply."""
    if not history:
        raise ValueError("Conversation history must not be empty.")

    if llm_service is None or llm_service is get_llm_service():
        graph = get_compiled_chat_graph()
    else:
        graph = build_chat_graph(llm_service=llm_service)

    result = graph.invoke({"messages": list(history)})
    reply = (result.get("assistant_response") or "").strip()
    if not reply:
        raise LLMProviderError("AI provider returned an empty response.")
    return reply
