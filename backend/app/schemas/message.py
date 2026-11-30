"""Pydantic request and response schemas for messages."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


def validate_non_whitespace_text(value: str) -> str:
    """Reject empty or whitespace-only text payloads."""
    if not value.strip():
        raise ValueError("Message content must not be empty or whitespace-only.")
    return value


class MessageCreate(BaseModel):
    """Request payload for creating a user message inside a conversation."""

    model_config = ConfigDict(extra="forbid")

    content: str = Field(..., min_length=1, max_length=20_000)

    @field_validator("content")
    @classmethod
    def validate_non_empty_content(cls, value: str) -> str:
        """Reject empty or whitespace-only message content."""
        return validate_non_whitespace_text(value)


class MessageResponse(BaseModel):
    """Safe representation of a persisted message."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    role: str
    content: str
    metadata_json: dict[str, Any] | None = None
    created_at: datetime


class MessageListResponse(BaseModel):
    """Paginated chronological list of messages."""

    items: list[MessageResponse]
    total: int
    limit: int
    offset: int
