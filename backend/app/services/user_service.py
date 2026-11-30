"""Service functions for user retrieval and owner bootstrap."""

from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID

from backend.app.database.models.user import User
from backend.app.services.exceptions import NotFoundError


def get_user_by_id(db: Session, user_id: UUID) -> User:
    """Fetch a user by UUID or raise NotFoundError."""
    user = db.get(User, user_id)
    if user is None:
        raise NotFoundError("User", user_id)
    return user


def get_existing_owner(db: Session) -> User | None:
    """Return the earliest created user if an owner already exists."""
    stmt = select(User).order_by(User.created_at.asc()).limit(1)
    return db.scalars(stmt).first()


def bootstrap_owner(
    db: Session,
    display_name: str,
    email: str | None = None,
) -> tuple[User, bool]:
    """Create the initial assistant owner if no user exists yet.

    Returns a tuple of (user, created), where created is False if an owner
    already existed and no duplicate record was inserted.
    """
    existing = get_existing_owner(db)
    if existing is not None:
        return existing, False

    cleaned_name = display_name.strip()
    if not cleaned_name:
        raise ValueError("Display name must not be empty.")

    cleaned_email = email.strip() if email and email.strip() else None

    owner = User(
        display_name=cleaned_name,
        email=cleaned_email,
        is_active=True,
    )
    db.add(owner)
    db.commit()
    db.refresh(owner)
    return owner, True
