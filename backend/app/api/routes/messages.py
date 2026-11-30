"""Message persistence and chronological retrieval API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.message import (
    MessageCreate,
    MessageListResponse,
    MessageResponse,
)
from backend.app.services.message_service import (
    create_user_message,
    list_conversation_messages,
)

router = APIRouter(prefix="/conversations/{conversation_id}/messages", tags=["Messages"])


@router.post(
    "",
    summary="Add a user message to a conversation",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Conversation not found"}},
)
def post_user_message(
    conversation_id: UUID,
    payload: MessageCreate,
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Persist a message with role='user' inside an existing conversation."""
    message = create_user_message(db, conversation_id, payload)
    return MessageResponse.model_validate(message)


@router.get(
    "",
    summary="List conversation messages chronologically",
    response_model=MessageListResponse,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Conversation not found"}},
)
def get_conversation_messages(
    conversation_id: UUID,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> MessageListResponse:
    """List oldest-first paginated messages belonging to a conversation."""
    items, total = list_conversation_messages(
        db,
        conversation_id,
        limit=limit,
        offset=offset,
    )
    return MessageListResponse(
        items=[MessageResponse.model_validate(item) for item in items],
        total=total,
        limit=limit,
        offset=offset,
    )
