"""Unit tests for database configuration, connection handling, sessions, and DB health."""

from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from backend.app.config import Settings, get_settings
from backend.app.database import session as db_session
from backend.app.database.connection import build_database_url, check_database_connection
from backend.app.main import app

client = TestClient(app)


def test_database_settings_defaults_and_custom_values() -> None:
    """Verify default and overridden database configuration values."""
    default_settings = Settings(_env_file=None)
    assert default_settings.db_host == "localhost"
    assert default_settings.db_port == 5432
    assert default_settings.db_name == "self_assistant_agent"
    assert default_settings.db_user == "postgres"
    assert default_settings.db_password.get_secret_value() == ""

    custom_settings = Settings(
        _env_file=None,
        db_host="127.0.0.1",
        db_port=5433,
        db_name="test_db",
        db_user="test_user",
        db_password="placeholder_value",
    )
    assert custom_settings.db_host == "127.0.0.1"
    assert custom_settings.db_port == 5433
    assert custom_settings.db_name == "test_db"
    assert custom_settings.db_user == "test_user"
    assert custom_settings.db_password.get_secret_value() == "placeholder_value"


def test_build_database_url_uses_sqlalchemy_url_create() -> None:
    """Verify URL.create() safely constructs and masks PostgreSQL credentials."""
    custom_settings = Settings(
        _env_file=None,
        db_host="localhost",
        db_port=5432,
        db_name="self_assistant_agent",
        db_user="postgres",
        db_password="p@ss:word%test",
    )

    url = build_database_url(custom_settings)

    assert url.drivername == "postgresql+psycopg"
    assert url.username == "postgres"
    assert url.password == "p@ss:word%test"
    assert url.host == "localhost"
    assert url.port == 5432
    assert url.database == "self_assistant_agent"
    assert "p@ss:word%test" not in str(url)


def test_build_database_url_omits_empty_password() -> None:
    """Verify empty DB password results in None in SQLAlchemy URL."""
    no_pw_settings = Settings(_env_file=None, db_password="")
    url = build_database_url(no_pw_settings)
    assert url.password is None


def test_check_database_connection_success() -> None:
    """Verify check_database_connection returns True when SELECT 1 succeeds."""
    mock_connection = MagicMock()
    mock_engine = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = mock_connection

    assert check_database_connection(db_engine=mock_engine) is True
    mock_connection.execute.assert_called_once()


def test_check_database_connection_failure() -> None:
    """Verify check_database_connection catches SQLAlchemyError and returns False."""
    mock_engine = MagicMock()
    mock_engine.connect.side_effect = SQLAlchemyError("connection refused")

    assert check_database_connection(db_engine=mock_engine) is False


def test_get_db_closes_session_after_use(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify get_db yields a session and closes it even if an error occurs."""
    mock_session = MagicMock()
    mock_factory = MagicMock(return_value=mock_session)
    monkeypatch.setattr(db_session, "get_session_factory", lambda: mock_factory)

    generator = db_session.get_db()
    yielded = next(generator)
    assert yielded is mock_session

    with pytest.raises(RuntimeError):
        generator.throw(RuntimeError("simulated request error"))

    mock_session.close.assert_called_once()


def test_database_health_endpoint_connected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify GET /api/v1/health/database returns 200 when DB is reachable."""
    settings = get_settings()
    monkeypatch.setattr(
        "backend.app.api.routes.health.check_database_connection",
        lambda: True,
    )

    response = client.get(f"{settings.api_prefix}/health/database")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }


def test_database_health_endpoint_disconnected_returns_503(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify GET /api/v1/health/database returns safe 503 when DB is unreachable."""
    settings = get_settings()
    monkeypatch.setattr(
        "backend.app.api.routes.health.check_database_connection",
        lambda: False,
    )

    response = client.get(f"{settings.api_prefix}/health/database")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unhealthy",
        "database": "disconnected",
    }
    raw_body = response.text.lower()
    assert "password" not in raw_body
    assert "postgresql" not in raw_body
    assert "select 1" not in raw_body
    assert "traceback" not in raw_body
