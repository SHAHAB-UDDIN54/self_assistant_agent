"""Conversation persistence and management API routes."""

from uuid import UUID

from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationDeleteResponse,
    ConversationListResponse,
    ConversationResponse,
    ConversationUpdate,
)
from backend.app.services.conversation_service import (
    create_conversation,
    delete_conversation,
    get_conversation_by_id,
    list_conversations_for_user,
    update_conversation_title,
)

router = APIRouter(tags=["Conversations"])


@router.post(
    "/users/{user_id}/conversations",
    summary="Create a conversation for a user",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found"}},
)
def create_user_conversation(
    user_id: UUID,
    payload: ConversationCreate = Body(default_factory=ConversationCreate),
    db: Session = Depends(get_db),
) -> ConversationResponse:
    """Create a new active conversation for the specified user."""
    conversation = create_conversation(db, user_id, payload)
    return ConversationResponse.model_validate(conversation)


@router.get(
    "/users/{user_id}/conversations",
    summary="List conversations for a user",
    response_model=ConversationListResponse,
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found"}},
)
def list_user_conversations(
    user_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> ConversationListResponse:
    """List newest-first paginated conversations belonging to the specified user."""
    items, total = list_conversations_for_user(db, user_id, limit=limit, offset=offset)
    return ConversationListResponse(
        items=[ConversationResponse.model_validate(item) for item in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/conversations/{conversation_id}",
    summary="Get conversation by ID",
    response_model=ConversationResponse,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Conversation not found"}},
)
def read_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
) -> ConversationResponse:
    """Return safe fields for a single conversation."""
    conversation = get_conversation_by_id(db, conversation_id)
    return ConversationResponse.model_validate(conversation)


@router.patch(
    "/conversations/{conversation_id}",
    summary="Update conversation title",
    response_model=ConversationResponse,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Conversation not found"}},
)
def patch_conversation(
    conversation_id: UUID,
    payload: ConversationUpdate,
    db: Session = Depends(get_db),
) -> ConversationResponse:
    """Update only the title of an existing conversation."""
    conversation = update_conversation_title(db, conversation_id, payload)
    return ConversationResponse.model_validate(conversation)


@router.delete(
    "/conversations/{conversation_id}",
    summary="Delete a conversation",
    response_model=ConversationDeleteResponse,
    responses={status.HTTP_404_NOT_FOUND: {"description": "Conversation not found"}},
)
def remove_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
) -> ConversationDeleteResponse:
    """Delete a conversation and cascade-delete its messages."""
    deleted_id = delete_conversation(db, conversation_id)
    return ConversationDeleteResponse(id=deleted_id)
