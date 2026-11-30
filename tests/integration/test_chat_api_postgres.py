"""Isolated PostgreSQL integration tests for the Task 06 AI chat endpoint."""

import uuid
from collections.abc import Generator, Sequence
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import Settings, get_settings
from backend.app.database.connection import check_database_connection, get_engine
from backend.app.database.models import Conversation, Message, User
from backend.app.database.session import get_db
from backend.app.main import app
from backend.app.services.exceptions import (
    LLMProviderError,
    LLMServiceUnavailableError,
)
from backend.app.services.llm_service import (
    DEFAULT_ASSISTANT_INSTRUCTIONS,
    GroqLLMService,
    LLMMessage,
    get_llm_service,
)


class RecordingMockLLMService:
    """Fake LLM service capturing history and instructions for assertions."""

    def __init__(self, reply_text: str = "Hello! I am your AI assistant.") -> None:
        self.reply_text = reply_text
        self.calls: list[tuple[list[LLMMessage], str]] = []

    def generate_reply(
        self,
        history: Sequence[LLMMessage],
        instructions: str = DEFAULT_ASSISTANT_INSTRUCTIONS,
    ) -> str:
        self.calls.append((list(history), instructions))
        return self.reply_text


class FailingMockLLMService:
    """Fake LLM service raising a configured provider/availability exception."""

    def __init__(self, exc: Exception) -> None:
        self.exc = exc

    def generate_reply(
        self,
        history: Sequence[LLMMessage],
        instructions: str = DEFAULT_ASSISTANT_INSTRUCTIONS,
    ) -> str:
        raise self.exc


@pytest.fixture()
def chat_db_client() -> Generator[tuple[TestClient, Session], None, None]:
    """Provide a TestClient wired to a rolled-back PostgreSQL transaction."""
    if not check_database_connection():
        pytest.skip("PostgreSQL database is not reachable for integration tests.")

    engine = get_engine()
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    try:
        yield client, session
    finally:
        app.dependency_overrides.clear()
        session.close()
        transaction.rollback()
        connection.close()


def _create_user_and_conversation(
    session: Session,
    title: str = "AI Chat",
) -> tuple[User, Conversation]:
    suffix = uuid.uuid4().hex[:8]
    user = User(display_name=f"Chat Owner {suffix}")
    session.add(user)
    session.flush()
    conversation = Conversation(user_id=user.id, title=title)
    session.add(conversation)
    session.commit()
    session.refresh(user)
    session.refresh(conversation)
    return user, conversation


def test_chat_endpoint_persists_user_and_assistant_messages_and_passes_context(
    chat_db_client: tuple[TestClient, Session],
) -> None:
    """Verify POST /chat persists both messages and sends isolated chronological history."""
    client, session = chat_db_client
    prefix = get_settings().api_prefix
    user, conv_main = _create_user_and_conversation(session, "Main Chat")
    other_conv = Conversation(user_id=user.id, title="Other Chat")
    session.add(other_conv)
    session.commit()
    session.refresh(other_conv)

    t0 = datetime(2026, 11, 30, 10, 0, 0, tzinfo=timezone.utc)
    session.add_all(
        [
            Message(
                conversation_id=conv_main.id,
                role="user",
                content="Earlier question",
                created_at=t0,
            ),
            Message(
                conversation_id=conv_main.id,
                role="assistant",
                content="Earlier answer",
                created_at=t0 + timedelta(seconds=5),
            ),
            Message(
                conversation_id=conv_main.id,
                role="tool",
                content="Internal tool artifact that must be excluded",
                created_at=t0 + timedelta(seconds=7),
            ),
            Message(
                conversation_id=other_conv.id,
                role="user",
                content="Secret from another conversation",
                created_at=t0 + timedelta(seconds=8),
            ),
        ]
    )
    session.commit()

    mock_llm = RecordingMockLLMService(reply_text="Here is your honest response.")
    app.dependency_overrides[get_llm_service] = lambda: mock_llm

    response = client.post(
        f"{prefix}/conversations/{conv_main.id}/chat",
        json={"content": "Hello, who are you?"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["conversation_id"] == str(conv_main.id)
    assert body["user_message"]["role"] == "user"
    assert body["user_message"]["content"] == "Hello, who are you?"
    assert body["assistant_message"]["role"] == "assistant"
    assert body["assistant_message"]["content"] == "Here is your honest response."

    assert len(mock_llm.calls) == 1
    passed_history, passed_instructions = mock_llm.calls[0]
    assert passed_instructions == DEFAULT_ASSISTANT_INSTRUCTIONS
    assert passed_history == [
        {"role": "user", "content": "Earlier question"},
        {"role": "assistant", "content": "Earlier answer"},
        {"role": "user", "content": "Hello, who are you?"},
    ]

    history_resp = client.get(f"{prefix}/conversations/{conv_main.id}/messages")
    assert history_resp.status_code == 200
    roles_and_contents = [
        (item["role"], item["content"]) for item in history_resp.json()["items"]
    ]
    assert roles_and_contents[-2:] == [
        ("user", "Hello, who are you?"),
        ("assistant", "Here is your honest response."),
    ]


def test_chat_endpoint_validation_and_not_found(
    chat_db_client: tuple[TestClient, Session],
) -> None:
    """Verify 404 for missing conversation and 422 for invalid/empty/oversized payloads."""
    client, session = chat_db_client
    prefix = get_settings().api_prefix
    _, conv = _create_user_and_conversation(session)

    mock_llm = RecordingMockLLMService()
    app.dependency_overrides[get_llm_service] = lambda: mock_llm

    assert (
        client.post(
            f"{prefix}/conversations/{uuid.uuid4()}/chat",
            json={"content": "Hello"},
        ).status_code
        == 404
    )

    for bad_payload in [
        {"content": ""},
        {"content": "   \n\t  "},
        {"content": "x" * 20_001},
        {"content": "Hello", "role": "assistant"},
    ]:
        assert (
            client.post(
                f"{prefix}/conversations/{conv.id}/chat",
                json=bad_payload,
            ).status_code
            == 422
        )

    assert len(mock_llm.calls) == 0


def test_chat_endpoint_missing_api_key_preserves_user_message_without_fake_reply(
    chat_db_client: tuple[TestClient, Session],
) -> None:
    """Verify missing Groq API key returns 503, keeps user message, and saves no fake reply."""
    client, session = chat_db_client
    prefix = get_settings().api_prefix
    _, conv = _create_user_and_conversation(session)

    unconfigured_llm = GroqLLMService(
        app_settings=Settings(_env_file=None, groq_api_key="")
    )
    app.dependency_overrides[get_llm_service] = lambda: unconfigured_llm

    resp = client.post(
        f"{prefix}/conversations/{conv.id}/chat",
        json={"content": "Save my message even without key"},
    )

    assert resp.status_code == 503
    assert resp.json() == {"detail": "AI service is currently unavailable."}

    saved_messages = list(
        session.scalars(
            select(Message)
            .where(Message.conversation_id == conv.id)
            .order_by(Message.created_at.asc())
        )
    )
    assert len(saved_messages) == 1
    assert saved_messages[0].role == "user"
    assert saved_messages[0].content == "Save my message even without key"


def test_chat_endpoint_provider_failure_preserves_user_message_and_hides_details(
    chat_db_client: tuple[TestClient, Session],
) -> None:
    """Verify upstream provider failure returns safe 502 and stores no fake assistant reply."""
    client, session = chat_db_client
    prefix = get_settings().api_prefix
    _, conv = _create_user_and_conversation(session)

    failing_llm = FailingMockLLMService(
        LLMProviderError("internal provider gsk-secret-detail")
    )
    app.dependency_overrides[get_llm_service] = lambda: failing_llm

    resp = client.post(
        f"{prefix}/conversations/{conv.id}/chat",
        json={"content": "Trigger provider error"},
    )

    assert resp.status_code == 502
    assert resp.json() == {"detail": "AI provider failed to generate a response."}
    assert "gsk-secret-detail" not in resp.text

    saved_messages = list(
        session.scalars(select(Message).where(Message.conversation_id == conv.id))
    )
    assert len(saved_messages) == 1
    assert saved_messages[0].role == "user"
    assert saved_messages[0].content == "Trigger provider error"


def test_chat_endpoint_rate_limit_or_unavailable_returns_503_and_keeps_user_message(
    chat_db_client: tuple[TestClient, Session],
) -> None:
    """Verify 503 on rate-limit/unavailable keeps user message and creates no fake reply."""
    client, session = chat_db_client
    prefix = get_settings().api_prefix
    _, conv = _create_user_and_conversation(session)

    app.dependency_overrides[get_llm_service] = lambda: FailingMockLLMService(
        LLMServiceUnavailableError("rate limit reached")
    )

    resp = client.post(
        f"{prefix}/conversations/{conv.id}/chat",
        json={"content": "Hello during rate limit"},
    )
    assert resp.status_code == 503
    assert resp.json() == {"detail": "AI service is currently unavailable."}

    saved_messages = list(
        session.scalars(select(Message).where(Message.conversation_id == conv.id))
    )
    assert len(saved_messages) == 1
    assert saved_messages[0].role == "user"
    assert saved_messages[0].content == "Hello during rate limit"
