"""Chat orchestration service coordinating persistence and LangGraph execution."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import Settings, get_settings
from backend.app.database.models.message import Message
from backend.app.database.models.user import utc_now
from backend.app.graph.graph import run_chat_graph
from backend.app.schemas.chat import ChatRequest
from backend.app.schemas.message import MessageCreate
from backend.app.services.conversation_service import get_conversation_by_id
from backend.app.services.llm_service import LLMMessage, LLMService
from backend.app.services.message_service import create_user_message


def build_conversation_history(
    db: Session,
    conversation_id: UUID,
    *,
    limit: int,
) -> list[LLMMessage]:
    """Load the most recent user/assistant messages in chronological order."""
    stmt = (
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role.in_(("user", "assistant")),
        )
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(limit)
    )
    recent_desc = list(db.scalars(stmt))
    chronological = reversed(recent_desc)
    return [
        LLMMessage(
            role="user" if msg.role == "user" else "assistant",
            content=msg.content,
        )
        for msg in chronological
    ]


def send_chat_message(
    db: Session,
    conversation_id: UUID,
    payload: ChatRequest,
    *,
    llm_service: LLMService | None = None,
    app_settings: Settings | None = None,
) -> tuple[UUID, Message, Message]:
    """Persist user message, run the LangGraph chat flow, and persist assistant reply.

    The user message is committed before invoking the LangGraph workflow so it
    remains safely persisted if the upstream LLM provider fails or times out,
    without creating a fake assistant message or duplicating the user message.
    """
    active_settings = app_settings or get_settings()

    # Validate conversation and persist the user message once prior to graph invocation.
    user_message = create_user_message(
        db,
        conversation_id,
        MessageCreate(content=payload.content),
    )

    history = build_conversation_history(
        db,
        conversation_id,
        limit=active_settings.chat_context_message_limit,
    )

    reply_text = run_chat_graph(history, llm_service=llm_service)

    conversation = get_conversation_by_id(db, conversation_id)
    assistant_message = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=reply_text,
    )
    conversation.updated_at = utc_now()
    db.add(assistant_message)
    db.commit()
    db.refresh(assistant_message)

    return conversation_id, user_message, assistant_message
