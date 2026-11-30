"""Unit tests for User, Conversation, and Message ORM model definitions."""

import uuid
from datetime import datetime, timezone

from backend.app.database.base import Base
from backend.app.database.models import MESSAGE_ROLES, Conversation, Message, User


def test_user_model_creation_and_defaults() -> None:
    """Verify User model accepts nullable email and generates UUID and UTC timestamps."""
    user_id = uuid.uuid4()
    user = User(id=user_id, display_name="Owner")

    assert user.id == user_id
    assert user.display_name == "Owner"
    assert user.email is None
    assert user.__table__.columns["is_active"].default.arg is True
    assert user.__table__.columns["created_at"].type.timezone is True
    assert user.__table__.columns["updated_at"].type.timezone is True

    default_created = user.__table__.columns["created_at"].default.arg(None)
    assert isinstance(default_created, datetime)
    assert default_created.tzinfo == timezone.utc


def test_conversation_model_creation_and_defaults() -> None:
    """Verify Conversation model defaults and timezone-aware UTC timestamp columns."""
    conv_id = uuid.uuid4()
    user_id = uuid.uuid4()
    conversation = Conversation(id=conv_id, user_id=user_id, title="Daily Planning")

    assert conversation.id == conv_id
    assert conversation.user_id == user_id
    assert conversation.title == "Daily Planning"
    assert conversation.__table__.columns["status"].default.arg == "active"
    assert conversation.__table__.columns["created_at"].type.timezone is True
    assert conversation.__table__.columns["updated_at"].type.timezone is True


def test_message_model_creation_and_supported_roles() -> None:
    """Verify Message model fields, JSON metadata, and supported role constants."""
    assert MESSAGE_ROLES == ("system", "user", "assistant", "tool")
    conv_id = uuid.uuid4()

    for role in MESSAGE_ROLES:
        msg = Message(
            id=uuid.uuid4(),
            conversation_id=conv_id,
            role=role,
            content=f"Sample {role} content",
            metadata_json={"source": "unit_test"},
        )
        assert msg.role == role
        assert msg.content == f"Sample {role} content"
        assert msg.metadata_json == {"source": "unit_test"}

    assert Message.__table__.columns["created_at"].type.timezone is True


def test_model_relationships_in_memory() -> None:
    """Verify bidirectional ORM relationships between User, Conversation, and Message."""
    user = User(id=uuid.uuid4(), display_name="Assistant Owner")
    conversation = Conversation(id=uuid.uuid4(), title="Architecture Chat", user=user)
    message = Message(
        id=uuid.uuid4(),
        role="user",
        content="Hello assistant",
        conversation=conversation,
    )

    assert conversation in user.conversations
    assert conversation.user is user
    assert message in conversation.messages
    assert message.conversation is conversation


def test_model_constraints_and_indexes_registered_in_metadata() -> None:
    """Verify expected tables, foreign keys, indexes, and role check constraint."""
    assert {"users", "conversations", "messages"}.issubset(Base.metadata.tables.keys())

    user_indexes = {idx.name: idx for idx in User.__table__.indexes}
    assert "ix_users_email" in user_indexes
    assert user_indexes["ix_users_email"].unique is True

    conv_fks = list(Conversation.__table__.foreign_keys)
    assert len(conv_fks) == 1
    assert conv_fks[0].column.table.name == "users"
    assert conv_fks[0].ondelete == "CASCADE"

    conv_indexes = {idx.name for idx in Conversation.__table__.indexes}
    assert "ix_conversations_user_id" in conv_indexes
    assert "ix_conversations_created_at" in conv_indexes

    msg_fks = list(Message.__table__.foreign_keys)
    assert len(msg_fks) == 1
    assert msg_fks[0].column.table.name == "conversations"
    assert msg_fks[0].ondelete == "CASCADE"

    msg_indexes = {idx.name for idx in Message.__table__.indexes}
    assert "ix_messages_conversation_id" in msg_indexes
    assert "ix_messages_conversation_id_created_at" in msg_indexes

    msg_checks = {ck.name for ck in Message.__table__.constraints if ck.name}
    assert "ck_messages_valid_role" in msg_checks
