"""User read-only API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.schemas.user import UserResponse
from backend.app.services.user_service import get_user_by_id

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/{user_id}",
    summary="Get user by ID",
    response_model=UserResponse,
    responses={status.HTTP_404_NOT_FOUND: {"description": "User not found"}},
)
def read_user(
    user_id: UUID,
    db: Session = Depends(get_db),
) -> UserResponse:
    """Return safe public fields for an existing user."""
    user = get_user_by_id(db, user_id)
    return UserResponse.model_validate(user)
