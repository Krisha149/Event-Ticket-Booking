from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.database import init_db
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", str(tmp_path / "test.db"))
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("ADMIN_EMAILS", "admin@example.com")
    init_db()
    return TestClient(app)


def auth(client, email="user@example.com", name="Test User"):
    res = client.post("/api/auth/register", json={"name": name, "email": email, "password": "secret123"})
    assert res.status_code == 201, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def admin(client):
    return auth(client, "admin@example.com", "Admin")


@pytest.fixture
def user(client):
    return auth(client)


def event_payload(**over):
    data = {"code": "EV-1", "name": "Rock Fest", "venue": "Main Arena", "category": "concert",
            "starts_at": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
            "price": 50, "seats_available": 10}
    data.update(over)
    return data


@pytest.fixture
def make_event(client, admin):
    def _make(**over):
        res = client.post("/api/events", json=event_payload(**over), headers=admin)
        assert res.status_code == 201, res.text
        return res.json()
    return _make


def past_iso():
    return (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
