"""Security boundary tests for the Task 05 persistence API."""

import uuid
from collections.abc import Generator
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from backend.app.config import get_settings
from backend.app.database.session import get_db
from backend.app.main import app


def test_no_public_user_registration_or_deletion_endpoints_exist() -> None:
    """Ensure users cannot be created or deleted through public API routes."""
    client = TestClient(app)
    prefix = get_settings().api_prefix

    post_users = client.post(
        f"{prefix}/users",
        json={"display_name": "Unauthorized User"},
    )
    assert post_users.status_code in (404, 405)

    delete_user = client.delete(f"{prefix}/users/{uuid.uuid4()}")
    assert delete_user.status_code in (404, 405)

    register_route = client.post(
        f"{prefix}/auth/register",
        json={"display_name": "Unauthorized User"},
    )
    assert register_route.status_code == 404


def test_public_message_api_rejects_non_user_roles() -> None:
    """Ensure clients cannot inject system, tool, or assistant messages via POST."""
    client = TestClient(app)
    prefix = get_settings().api_prefix
    conv_id = uuid.uuid4()

    for forbidden_role in ("system", "tool", "assistant"):
        response = client.post(
            f"{prefix}/conversations/{conv_id}/messages",
            json={"role": forbidden_role, "content": "Injected privileged prompt"},
        )
        assert response.status_code == 422


def test_public_endpoints_never_expose_secrets_or_db_details_on_errors() -> None:
    """Ensure SQLAlchemy failures return generic 500 without leaking credentials or SQL."""
    mock_session = MagicMock()
    mock_session.get.side_effect = SQLAlchemyError(
        "FATAL: password authentication failed for postgresql+psycopg://postgres:secret@localhost"
    )

    def override_failing_db() -> Generator[MagicMock, None, None]:
        yield mock_session

    app.dependency_overrides[get_db] = override_failing_db
    client = TestClient(app, raise_server_exceptions=False)
    prefix = get_settings().api_prefix

    try:
        response = client.get(f"{prefix}/users/{uuid.uuid4()}")
        assert response.status_code == 500
        body = response.text.lower()
        assert response.json() == {"detail": "An internal database error occurred."}
        assert "postgresql" not in body
        assert "secret" not in body
        assert "password" not in body
        assert "traceback" not in body
    finally:
        app.dependency_overrides.clear()
