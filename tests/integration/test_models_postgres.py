"""Isolated PostgreSQL integration tests for User, Conversation, and Message."""

import uuid
from collections.abc import Generator
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.database.connection import check_database_connection, get_engine
from backend.app.database.models import Conversation, Message, User


@pytest.fixture()
def isolated_db_session() -> Generator[Session, None, None]:
    """Run each integration test inside a rolled-back outer PostgreSQL transaction."""
    if not check_database_connection():
        pytest.skip("PostgreSQL database is not reachable for integration tests.")

    engine = get_engine()
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


def test_user_conversation_and_chronological_messages_flow(
    isolated_db_session: Session,
) -> None:
    """Verify full persistence, relationships, UTC timestamps, and chronological order."""
    unique_suffix = uuid.uuid4().hex[:10]
    user = User(
        display_name=f"Test Owner {unique_suffix}",
        email=f"test_{unique_suffix}@example.local",
    )
    isolated_db_session.add(user)
    isolated_db_session.flush()

    assert isinstance(user.id, uuid.UUID)
    assert user.is_active is True
    assert user.created_at.tzinfo is not None
    assert user.updated_at.tzinfo is not None

    conversation = Conversation(
        user_id=user.id,
        title="Task 04 Integration Check",
    )
    isolated_db_session.add(conversation)
    isolated_db_session.flush()
    assert conversation.status == "active"

    base_time = datetime(2026, 11, 27, 12, 0, 0, tzinfo=timezone.utc)
    msg_assistant = Message(
        conversation_id=conversation.id,
        role="assistant",
        content="Ready to help.",
        metadata_json={"step": 3},
        created_at=base_time + timedelta(seconds=20),
    )
    msg_system = Message(
        conversation_id=conversation.id,
        role="system",
        content="System initialized.",
        created_at=base_time,
    )
    msg_user = Message(
        conversation_id=conversation.id,
        role="user",
        content="Plan my day.",
        metadata_json={"step": 2},
        created_at=base_time + timedelta(seconds=10),
    )
    msg_tool = Message(
        conversation_id=conversation.id,
        role="tool",
        content="Tool result ok.",
        created_at=base_time + timedelta(seconds=30),
    )
    isolated_db_session.add_all([msg_assistant, msg_system, msg_user, msg_tool])
    isolated_db_session.commit()

    isolated_db_session.refresh(user)
    isolated_db_session.refresh(conversation)

    assert len(user.conversations) == 1
    assert user.conversations[0].id == conversation.id
    assert [m.role for m in conversation.messages] == [
        "system",
        "user",
        "assistant",
        "tool",
    ]

    stmt = (
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
    )
    ordered_messages = list(isolated_db_session.scalars(stmt))
    assert [m.content for m in ordered_messages] == [
        "System initialized.",
        "Plan my day.",
        "Ready to help.",
        "Tool result ok.",
    ]


def test_nullable_email_allows_multiple_users_without_email(
    isolated_db_session: Session,
) -> None:
    """Verify email is optional and multiple NULL emails are permitted."""
    user_one = User(display_name="Owner One", email=None)
    user_two = User(display_name="Owner Two", email=None)
    isolated_db_session.add_all([user_one, user_two])
    isolated_db_session.commit()

    assert user_one.id != user_two.id
    assert user_one.email is None
    assert user_two.email is None


def test_unique_email_constraint_enforced(isolated_db_session: Session) -> None:
    """Verify duplicate non-null email raises IntegrityError."""
    shared_email = f"dup_{uuid.uuid4().hex[:10]}@example.local"
    isolated_db_session.add(User(display_name="User A", email=shared_email))
    isolated_db_session.commit()

    isolated_db_session.add(User(display_name="User B", email=shared_email))
    with pytest.raises(IntegrityError):
        isolated_db_session.commit()
    isolated_db_session.rollback()


def test_invalid_message_role_rejected_by_constraint(
    isolated_db_session: Session,
) -> None:
    """Verify unsupported message role violates ck_messages_valid_role."""
    user = User(display_name="Role Test User")
    isolated_db_session.add(user)
    isolated_db_session.flush()

    conversation = Conversation(user_id=user.id, title="Role Check")
    isolated_db_session.add(conversation)
    isolated_db_session.flush()

    bad_message = Message(
        conversation_id=conversation.id,
        role="moderator",
        content="Invalid role test",
    )
    isolated_db_session.add(bad_message)
    with pytest.raises(IntegrityError):
        isolated_db_session.commit()
    isolated_db_session.rollback()


def test_foreign_key_constraints_enforced(isolated_db_session: Session) -> None:
    """Verify foreign keys reject nonexistent user_id and conversation_id."""
    orphan_conv = Conversation(user_id=uuid.uuid4(), title="Orphan")
    isolated_db_session.add(orphan_conv)
    with pytest.raises(IntegrityError):
        isolated_db_session.commit()
    isolated_db_session.rollback()

    orphan_msg = Message(
        conversation_id=uuid.uuid4(),
        role="user",
        content="Orphan message",
    )
    isolated_db_session.add(orphan_msg)
    with pytest.raises(IntegrityError):
        isolated_db_session.commit()
    isolated_db_session.rollback()


def test_cascade_delete_user_removes_conversations_and_messages(
    isolated_db_session: Session,
) -> None:
    """Verify deleting a User cascades to its Conversations and Messages."""
    user = User(display_name="Cascade Owner")
    conversation = Conversation(user=user, title="Cascade Thread")
    message = Message(conversation=conversation, role="user", content="Cascade check")
    isolated_db_session.add_all([user, conversation, message])
    isolated_db_session.commit()

    conv_id = conversation.id
    msg_id = message.id

    isolated_db_session.delete(user)
    isolated_db_session.commit()

    assert isolated_db_session.get(Conversation, conv_id) is None
    assert isolated_db_session.get(Message, msg_id) is None
