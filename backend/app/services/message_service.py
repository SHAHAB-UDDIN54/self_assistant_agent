"""Service functions for message persistence and chronological retrieval."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database.models.message import Message
from backend.app.schemas.message import MessageCreate
from backend.app.services.conversation_service import get_conversation_by_id


def create_user_message(
    db: Session,
    conversation_id: UUID,
    payload: MessageCreate,
) -> Message:
    """Persist a user message inside an existing conversation."""
    get_conversation_by_id(db, conversation_id)

    message = Message(
        conversation_id=conversation_id,
        role="user",
        content=payload.content,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def list_conversation_messages(
    db: Session,
    conversation_id: UUID,
    *,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Message], int]:
    """Return oldest-first paginated messages belonging to conversation_id."""
    get_conversation_by_id(db, conversation_id)

    total = (
        db.scalar(
            select(func.count(Message.id)).where(
                Message.conversation_id == conversation_id
            )
        )
        or 0
    )

    stmt = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .limit(limit)
        .offset(offset)
    )
    items = list(db.scalars(stmt))
    return items, total
