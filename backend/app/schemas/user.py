"""Pydantic response schemas for users."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class UserResponse(BaseModel):
    """Safe public representation of a user without credentials or internal secrets."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    display_name: str
    email: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
