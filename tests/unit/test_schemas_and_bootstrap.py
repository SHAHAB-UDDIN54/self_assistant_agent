"""Unit tests for Pydantic schemas and owner bootstrap script behavior."""

import uuid
from contextlib import contextmanager
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from backend.app.database.models.user import User
from backend.app.schemas.conversation import ConversationCreate, ConversationUpdate
from backend.app.schemas.message import MessageCreate
from backend.app.services.user_service import bootstrap_owner
from scripts import create_owner


def test_conversation_schemas_validate_title_and_forbid_extra_fields() -> None:
    """Verify ConversationCreate and ConversationUpdate normalize title and reject extras."""
    created_empty = ConversationCreate()
    assert created_empty.title is None

    created_trimmed = ConversationCreate(title="  Morning Planning  ")
    assert created_trimmed.title == "Morning Planning"

    created_blank = ConversationCreate(title="   ")
    assert created_blank.title is None

    with pytest.raises(ValidationError):
        ConversationCreate(title="Test", user_id=str(uuid.uuid4()))  # type: ignore[call-arg]

    with pytest.raises(ValidationError):
        ConversationUpdate(title="New", status="archived")  # type: ignore[call-arg]

    with pytest.raises(ValidationError):
        ConversationUpdate(title="New", user_id=str(uuid.uuid4()))  # type: ignore[call-arg]


def test_message_create_schema_validates_content_and_forbids_role() -> None:
    """Verify MessageCreate enforces non-empty content, max length, and forbids extra fields."""
    valid = MessageCreate(content="Help me plan my week.")
    assert valid.content == "Help me plan my week."

    with pytest.raises(ValidationError):
        MessageCreate(content="")

    with pytest.raises(ValidationError):
        MessageCreate(content="   \t\n  ")

    with pytest.raises(ValidationError):
        MessageCreate(content="a" * 20_001)

    for forbidden_role in ("system", "tool", "assistant"):
        with pytest.raises(ValidationError):
            MessageCreate(content="Hello", role=forbidden_role)  # type: ignore[call-arg]


def test_bootstrap_owner_creates_once_and_prevents_duplicates() -> None:
    """Verify bootstrap_owner returns existing owner without inserting a duplicate."""
    mock_db = MagicMock()
    mock_db.scalars.return_value.first.return_value = None

    owner, created = bootstrap_owner(
        mock_db,
        display_name="  KhaN  ",
        email="owner@example.local",
    )
    assert created is True
    assert owner.display_name == "KhaN"
    assert owner.email == "owner@example.local"
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()

    existing_user = User(id=uuid.uuid4(), display_name="Existing Owner")
    mock_db_existing = MagicMock()
    mock_db_existing.scalars.return_value.first.return_value = existing_user

    returned, created_again = bootstrap_owner(mock_db_existing, display_name="Duplicate")
    assert created_again is False
    assert returned is existing_user
    mock_db_existing.add.assert_not_called()


def test_create_owner_script_handles_existing_owner_and_db_errors(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify scripts/create_owner.py handles existing owners and DB errors safely."""
    existing = User(id=uuid.uuid4(), display_name="Primary Owner")
    mock_session = MagicMock()

    @contextmanager
    def fake_session_cm():
        yield mock_session

    monkeypatch.setattr(create_owner, "get_session_factory", lambda: fake_session_cm)
    monkeypatch.setattr(create_owner, "get_existing_owner", lambda _db: existing)

    exit_code = create_owner.main(["--display-name", "Another Owner"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "already exists" in captured.out
    assert str(existing.id) in captured.out

    def failing_session_cm():
        raise SQLAlchemyError("simulated connection failure")

    monkeypatch.setattr(create_owner, "get_session_factory", lambda: failing_session_cm)
    err_code = create_owner.main(["--display-name", "Owner"])
    err_captured = capsys.readouterr()
    assert err_code == 1
    assert "Database error" in err_captured.err
    assert "DB_PASSWORD" not in err_captured.err
