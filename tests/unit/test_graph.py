"""Unit tests for LangGraph AgentState, LLM node, graph compilation, and execution."""

from collections.abc import Sequence
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from backend.app.config import Settings
from backend.app.graph import (
    AgentState,
    build_chat_graph,
    create_llm_node,
    run_chat_graph,
)
from backend.app.services.exceptions import (
    LLMProviderError,
    LLMServiceUnavailableError,
)
from backend.app.services.llm_service import (
    DEFAULT_ASSISTANT_INSTRUCTIONS,
    GroqLLMService,
    LLMMessage,
)


class FakeGraphLLMService:
    """Mock LLMService recording calls made through LangGraph nodes."""

    def __init__(self, reply: str = "Graph assistant response.") -> None:
        self.reply = reply
        self.calls: list[tuple[list[LLMMessage], str]] = []

    def generate_reply(
        self,
        history: Sequence[LLMMessage],
        instructions: str = DEFAULT_ASSISTANT_INSTRUCTIONS,
    ) -> str:
        self.calls.append((list(history), instructions))
        return self.reply


def test_agent_state_accepts_minimal_typed_fields() -> None:
    """Verify AgentState holds messages and optional assistant_response."""
    state: AgentState = {
        "messages": [{"role": "user", "content": "Hello"}],
    }
    assert state["messages"] == [{"role": "user", "content": "Hello"}]

    completed_state: AgentState = {
        "messages": [{"role": "user", "content": "Hello"}],
        "assistant_response": "Hi there!",
    }
    assert completed_state["assistant_response"] == "Hi there!"


def test_graph_compiles_with_expected_llm_node() -> None:
    """Verify START -> llm -> END workflow compiles cleanly."""
    compiled = build_chat_graph(llm_service=FakeGraphLLMService())
    graph_repr = compiled.get_graph()

    assert "llm" in graph_repr.nodes
    assert "__start__" in graph_repr.nodes
    assert "__end__" in graph_repr.nodes


def test_llm_node_generates_response_and_validates_inputs() -> None:
    """Verify llm_node invokes LLMService with system instructions and history."""
    fake_llm = FakeGraphLLMService(reply="  Node reply  ")
    node = create_llm_node(llm_service=fake_llm)

    result = node({"messages": [{"role": "user", "content": "Plan my morning"}]})

    assert result == {"assistant_response": "Node reply"}
    assert len(fake_llm.calls) == 1
    history, instructions = fake_llm.calls[0]
    assert history == [{"role": "user", "content": "Plan my morning"}]
    assert instructions == DEFAULT_ASSISTANT_INSTRUCTIONS

    with pytest.raises(ValueError):
        node({"messages": []})

    empty_node = create_llm_node(llm_service=FakeGraphLLMService(reply="   "))
    with pytest.raises(LLMProviderError):
        empty_node({"messages": [{"role": "user", "content": "Hello"}]})


def test_graph_invocation_with_mocked_groq_client_preserves_context() -> None:
    """Verify full LangGraph execution with GroqLLMService and mocked OpenAI client."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="Context-aware Groq response.")
            )
        ]
    )
    groq_service = GroqLLMService(
        app_settings=Settings(_env_file=None, groq_model="openai/gpt-oss-20b"),
        client=mock_client,
    )

    history: list[LLMMessage] = [
        {"role": "user", "content": "My project is Self Assistant Agent."},
        {"role": "assistant", "content": "Understood."},
        {"role": "user", "content": "What is my project name?"},
    ]

    reply = run_chat_graph(history, llm_service=groq_service)

    assert reply == "Context-aware Groq response."
    mock_client.chat.completions.create.assert_called_once_with(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": DEFAULT_ASSISTANT_INSTRUCTIONS},
            {"role": "user", "content": "My project is Self Assistant Agent."},
            {"role": "assistant", "content": "Understood."},
            {"role": "user", "content": "What is my project name?"},
        ],
        timeout=30.0,
    )


def test_graph_propagates_safe_llm_errors() -> None:
    """Verify LLMServiceUnavailableError and LLMProviderError propagate from graph."""
    unconfigured = GroqLLMService(
        app_settings=Settings(_env_file=None, groq_api_key="")
    )
    with pytest.raises(LLMServiceUnavailableError):
        run_chat_graph(
            [{"role": "user", "content": "Hello"}],
            llm_service=unconfigured,
        )

    class BrokenLLM:
        def generate_reply(
            self,
            history: Sequence[LLMMessage],
            instructions: str = DEFAULT_ASSISTANT_INSTRUCTIONS,
        ) -> str:
            raise LLMProviderError("upstream error")

    with pytest.raises(LLMProviderError):
        run_chat_graph(
            [{"role": "user", "content": "Hello"}],
            llm_service=BrokenLLM(),
        )


def test_chat_service_invokes_langgraph_workflow(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify send_chat_message delegates LLM execution through run_chat_graph."""
    import uuid
    from backend.app.schemas.chat import ChatRequest
    from backend.app.services import chat_service

    conv_id = uuid.uuid4()
    fake_user_msg = SimpleNamespace(id=uuid.uuid4(), role="user", content="Hi graph")
    fake_conv = SimpleNamespace(id=conv_id, updated_at=None)
    recorded_histories: list[list[LLMMessage]] = []

    monkeypatch.setattr(
        chat_service,
        "create_user_message",
        lambda _db, _cid, _payload: fake_user_msg,
    )
    monkeypatch.setattr(
        chat_service,
        "build_conversation_history",
        lambda _db, _cid, *, limit: [
            {"role": "user", "content": "Earlier"},
            {"role": "assistant", "content": "Reply"},
            {"role": "user", "content": "Hi graph"},
        ],
    )

    def fake_run_chat_graph(history, *, llm_service=None) -> str:
        recorded_histories.append(list(history))
        return "Response from LangGraph"

    monkeypatch.setattr(chat_service, "run_chat_graph", fake_run_chat_graph)
    monkeypatch.setattr(chat_service, "get_conversation_by_id", lambda _db, _cid: fake_conv)

    mock_db = MagicMock()
    returned_cid, returned_user_msg, returned_assistant_msg = chat_service.send_chat_message(
        mock_db,
        conv_id,
        ChatRequest(content="Hi graph"),
        app_settings=Settings(_env_file=None),
    )

    assert returned_cid == conv_id
    assert returned_user_msg is fake_user_msg
    assert returned_assistant_msg.role == "assistant"
    assert returned_assistant_msg.content == "Response from LangGraph"
    assert recorded_histories == [
        [
            {"role": "user", "content": "Earlier"},
            {"role": "assistant", "content": "Reply"},
            {"role": "user", "content": "Hi graph"},
        ]
    ]
    mock_db.commit.assert_called_once()
