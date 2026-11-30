"""Pydantic v2 request and response schemas for Self Assistant Agent."""

from backend.app.schemas.chat import ChatRequest, ChatResponse
from backend.app.schemas.conversation import (
    ConversationCreate,
    ConversationDeleteResponse,
    ConversationListResponse,
    ConversationResponse,
    ConversationUpdate,
)
from backend.app.schemas.message import (
    MessageCreate,
    MessageListResponse,
    MessageResponse,
)
from backend.app.schemas.user import UserResponse

__all__ = [
    "ChatRequest",
    "ChatResponse",
    "ConversationCreate",
    "ConversationDeleteResponse",
    "ConversationListResponse",
    "ConversationResponse",
    "ConversationUpdate",
    "MessageCreate",
    "MessageListResponse",
    "MessageResponse",
    "UserResponse",
]
