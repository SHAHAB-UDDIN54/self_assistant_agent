"""Isolated PostgreSQL integration tests for users, conversations, and messages APIs."""

import uuid
from collections.abc import Generator
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.database.connection import check_database_connection, get_engine
from backend.app.database.models import Conversation, Message, User
from backend.app.database.session import get_db
from backend.app.main import app


@pytest.fixture()
def api_db_client() -> Generator[tuple[TestClient, Session], None, None]:
    """Provide a TestClient wired to a rolled-back PostgreSQL transaction."""
    if not check_database_connection():
        pytest.skip("PostgreSQL database is not reachable for integration tests.")

    engine = get_engine()
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    try:
        yield client, session
    finally:
        app.dependency_overrides.clear()
        session.close()
        transaction.rollback()
        connection.close()


def _create_test_user(session: Session, name: str = "Test Owner") -> User:
    suffix = uuid.uuid4().hex[:8]
    user = User(display_name=f"{name} {suffix}", email=f"u_{suffix}@example.local")
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def test_get_user_endpoint_returns_safe_fields_and_404_when_missing(
    api_db_client: tuple[TestClient, Session],
) -> None:
    """Verify GET /api/v1/users/{user_id} for existing and missing users."""
    client, session = api_db_client
    prefix = get_settings().api_prefix
    user = _create_test_user(session)

    resp = client.get(f"{prefix}/users/{user.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert set(data.keys()) == {
        "id",
        "display_name",
        "email",
        "is_active",
        "created_at",
        "updated_at",
    }
    assert data["id"] == str(user.id)
    assert data["display_name"] == user.display_name

    missing_resp = client.get(f"{prefix}/users/{uuid.uuid4()}")
    assert missing_resp.status_code == 404


def test_conversation_crud_pagination_sorting_isolation_and_cascade(
    api_db_client: tuple[TestClient, Session],
) -> None:
    """Verify create, list, paginate, isolate, get, update title, and cascade delete."""
    client, session = api_db_client
    prefix = get_settings().api_prefix

    user_a = _create_test_user(session, "User A")
    user_b = _create_test_user(session, "User B")

    missing_user_resp = client.post(
        f"{prefix}/users/{uuid.uuid4()}/conversations",
        json={"title": "Should Fail"},
    )
    assert missing_user_resp.status_code == 404

    c1_resp = client.post(
        f"{prefix}/users/{user_a.id}/conversations",
        json={"title": "First Chat"},
    )
    assert c1_resp.status_code == 201
    c1 = c1_resp.json()
    assert c1["title"] == "First Chat"
    assert c1["status"] == "active"
    assert c1["user_id"] == str(user_a.id)

    c2_resp = client.post(
        f"{prefix}/users/{user_a.id}/conversations",
        json={},
    )
    assert c2_resp.status_code == 201
    c2 = c2_resp.json()
    assert c2["title"] is None

    c3_resp = client.post(
        f"{prefix}/users/{user_a.id}/conversations",
        json={"title": "Third Chat"},
    )
    assert c3_resp.status_code == 201
    c3 = c3_resp.json()

    base_time = datetime(2026, 11, 27, 10, 0, 0, tzinfo=timezone.utc)
    for idx, cid in enumerate([c1["id"], c2["id"], c3["id"]]):
        conv_obj = session.get(Conversation, uuid.UUID(cid))
        assert conv_obj is not None
        conv_obj.created_at = base_time + timedelta(minutes=idx)
    session.commit()

    cb_resp = client.post(
        f"{prefix}/users/{user_b.id}/conversations",
        json={"title": "User B Private Chat"},
    )
    assert cb_resp.status_code == 201

    page1 = client.get(f"{prefix}/users/{user_a.id}/conversations?limit=2&offset=0")
    assert page1.status_code == 200
    p1_data = page1.json()
    assert p1_data["total"] == 3
    assert p1_data["limit"] == 2
    assert p1_data["offset"] == 0
    assert [item["id"] for item in p1_data["items"]] == [c3["id"], c2["id"]]

    page2 = client.get(f"{prefix}/users/{user_a.id}/conversations?limit=2&offset=2")
    assert page2.status_code == 200
    assert [item["id"] for item in page2.json()["items"]] == [c1["id"]]

    get_resp = client.get(f"{prefix}/conversations/{c1['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "First Chat"
    assert client.get(f"{prefix}/conversations/{uuid.uuid4()}").status_code == 404

    patch_resp = client.patch(
        f"{prefix}/conversations/{c1['id']}",
        json={"title": "Renamed First Chat"},
    )
    assert patch_resp.status_code == 200
    patched = patch_resp.json()
    assert patched["title"] == "Renamed First Chat"
    assert patched["updated_at"] >= c1["updated_at"]

    assert (
        client.patch(
            f"{prefix}/conversations/{uuid.uuid4()}",
            json={"title": "Missing"},
        ).status_code
        == 404
    )

    msg_resp = client.post(
        f"{prefix}/conversations/{c1['id']}/messages",
        json={"content": "Message before delete"},
    )
    assert msg_resp.status_code == 201
    msg_id = uuid.UUID(msg_resp.json()["id"])

    del_resp = client.delete(f"{prefix}/conversations/{c1['id']}")
    assert del_resp.status_code == 200
    assert del_resp.json()["deleted"] is True

    assert client.get(f"{prefix}/conversations/{c1['id']}").status_code == 404
    assert session.get(Message, msg_id) is None
    assert client.delete(f"{prefix}/conversations/{c1['id']}").status_code == 404


def test_messages_create_validation_ordering_pagination_and_isolation(
    api_db_client: tuple[TestClient, Session],
) -> None:
    """Verify message creation, validation, chronological listing, pagination, and isolation."""
    client, session = api_db_client
    prefix = get_settings().api_prefix
    user = _create_test_user(session)

    conv1 = client.post(
        f"{prefix}/users/{user.id}/conversations",
        json={"title": "Conv 1"},
    ).json()
    conv2 = client.post(
        f"{prefix}/users/{user.id}/conversations",
        json={"title": "Conv 2"},
    ).json()

    assert (
        client.post(
            f"{prefix}/conversations/{uuid.uuid4()}/messages",
            json={"content": "Orphan"},
        ).status_code
        == 404
    )

    assert (
        client.post(
            f"{prefix}/conversations/{conv1['id']}/messages",
            json={"content": ""},
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"{prefix}/conversations/{conv1['id']}/messages",
            json={"content": "   \n\t  "},
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"{prefix}/conversations/{conv1['id']}/messages",
            json={"content": "x" * 20_001},
        ).status_code
        == 422
    )

    m1 = client.post(
        f"{prefix}/conversations/{conv1['id']}/messages",
        json={"content": "First user message"},
    )
    m2 = client.post(
        f"{prefix}/conversations/{conv1['id']}/messages",
        json={"content": "Second user message"},
    )
    m3 = client.post(
        f"{prefix}/conversations/{conv1['id']}/messages",
        json={"content": "Third user message"},
    )
    assert m1.status_code == 201
    assert m2.status_code == 201
    assert m3.status_code == 201
    assert m1.json()["role"] == "user"

    base_time = datetime(2026, 11, 27, 11, 0, 0, tzinfo=timezone.utc)
    for idx, resp in enumerate([m1, m2, m3]):
        msg_obj = session.get(Message, uuid.UUID(resp.json()["id"]))
        assert msg_obj is not None
        msg_obj.created_at = base_time + timedelta(seconds=idx * 5)
    session.commit()

    client.post(
        f"{prefix}/conversations/{conv2['id']}/messages",
        json={"content": "Other conversation message"},
    )

    list_p1 = client.get(f"{prefix}/conversations/{conv1['id']}/messages?limit=2&offset=0")
    assert list_p1.status_code == 200
    p1 = list_p1.json()
    assert p1["total"] == 3
    assert [m["content"] for m in p1["items"]] == [
        "First user message",
        "Second user message",
    ]

    list_p2 = client.get(f"{prefix}/conversations/{conv1['id']}/messages?limit=2&offset=2")
    assert list_p2.status_code == 200
    assert [m["content"] for m in list_p2.json()["items"]] == ["Third user message"]
