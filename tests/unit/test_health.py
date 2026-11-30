"""Unit tests for the root and health endpoints."""

from fastapi.testclient import TestClient

from backend.app.config import get_settings
from backend.app.main import app

client = TestClient(app)


def test_root_endpoint_returns_running_status() -> None:
    """Verify GET / returns HTTP 200 with expected application metadata."""
    settings = get_settings()

    response = client.get("/")

    assert response.status_code == 200
    payload = response.json()
    assert payload["app"] == settings.app_name
    assert payload["status"] == "running"
    assert payload["version"] == settings.app_version


def test_health_endpoint_returns_healthy_backend_status() -> None:
    """Verify GET /api/v1/health returns HTTP 200 and backend service identity."""
    settings = get_settings()

    response = client.get(f"{settings.api_prefix}/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload == {
        "status": "healthy",
        "service": "self-assistant-agent-backend",
    }
