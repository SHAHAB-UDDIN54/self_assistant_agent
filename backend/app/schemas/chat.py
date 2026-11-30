"""Pydantic request and response schemas for AI chat turns."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.app.schemas.message import MessageResponse, validate_non_whitespace_text


class ChatRequest(BaseModel):
    """Request payload for sending a user message to the AI chat endpoint."""

    model_config = ConfigDict(extra="forbid")

    content: str = Field(..., min_length=1, max_length=20_000)

    @field_validator("content")
    @classmethod
    def validate_non_empty_content(cls, value: str) -> str:
        """Reject empty or whitespace-only chat messages."""
        return validate_non_whitespace_text(value)


class ChatResponse(BaseModel):
    """Response payload returning the persisted user and assistant messages."""

    conversation_id: UUID
    user_message: MessageResponse
    assistant_message: MessageResponse
