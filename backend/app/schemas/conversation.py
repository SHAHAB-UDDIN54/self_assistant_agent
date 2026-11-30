"""Pydantic request and response schemas for conversations."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _normalize_optional_title(value: str | None) -> str | None:
    """Trim whitespace from optional conversation titles and convert blank to None."""
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


class ConversationCreate(BaseModel):
    """Request payload for creating a conversation."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, max_length=255)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        return _normalize_optional_title(value)


class ConversationUpdate(BaseModel):
    """Request payload for updating a conversation's title."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, max_length=255)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        return _normalize_optional_title(value)


class ConversationResponse(BaseModel):
    """Safe representation of a conversation."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    title: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime


class ConversationListResponse(BaseModel):
    """Paginated list of conversations."""

    items: list[ConversationResponse]
    total: int
    limit: int
    offset: int


class ConversationDeleteResponse(BaseModel):
    """Confirmation payload returned after deleting a conversation."""

    deleted: bool = True
    id: UUID
    message: str = "Conversation deleted successfully."
