"""SQLAlchemy ORM model registry for Self Assistant Agent."""

from backend.app.database.models.conversation import Conversation
from backend.app.database.models.message import MESSAGE_ROLES, Message
from backend.app.database.models.user import User

__all__ = [
    "Conversation",
    "MESSAGE_ROLES",
    "Message",
    "User",
]
