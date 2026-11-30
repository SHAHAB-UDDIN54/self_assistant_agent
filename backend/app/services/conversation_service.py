"""Service functions for conversation persistence and management."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database.models.conversation import Conversation
from backend.app.database.models.user import utc_now
from backend.app.schemas.conversation import ConversationCreate, ConversationUpdate
from backend.app.services.exceptions import NotFoundError
from backend.app.services.user_service import get_user_by_id


def create_conversation(
    db: Session,
    user_id: UUID,
    payload: ConversationCreate,
) -> Conversation:
    """Create an active conversation owned by an existing user."""
    get_user_by_id(db, user_id)

    conversation = Conversation(
        user_id=user_id,
        title=payload.title,
        status="active",
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def list_conversations_for_user(
    db: Session,
    user_id: UUID,
    *,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[Conversation], int]:
    """Return newest-first paginated conversations belonging only to user_id."""
    get_user_by_id(db, user_id)

    total = (
        db.scalar(
            select(func.count(Conversation.id)).where(Conversation.user_id == user_id)
        )
        or 0
    )

    stmt = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.created_at.desc(), Conversation.id.desc())
        .limit(limit)
        .offset(offset)
    )
    items = list(db.scalars(stmt))
    return items, total


def get_conversation_by_id(db: Session, conversation_id: UUID) -> Conversation:
    """Fetch a conversation by UUID or raise NotFoundError."""
    conversation = db.get(Conversation, conversation_id)
    if conversation is None:
        raise NotFoundError("Conversation", conversation_id)
    return conversation


def update_conversation_title(
    db: Session,
    conversation_id: UUID,
    payload: ConversationUpdate,
) -> Conversation:
    """Update only the title and updated_at timestamp of an existing conversation."""
    conversation = get_conversation_by_id(db, conversation_id)
    conversation.title = payload.title
    conversation.updated_at = utc_now()
    db.commit()
    db.refresh(conversation)
    return conversation


def delete_conversation(db: Session, conversation_id: UUID) -> UUID:
    """Delete an existing conversation (cascading to its messages)."""
    conversation = get_conversation_by_id(db, conversation_id)
    db.delete(conversation)
    db.commit()
    return conversation_id
