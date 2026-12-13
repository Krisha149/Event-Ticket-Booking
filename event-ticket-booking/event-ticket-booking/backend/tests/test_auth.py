from tests.conftest import auth


def test_register_returns_token_and_user_role(client):
    res = client.post("/api/auth/register", json={"name": "A", "email": "a@x.com", "password": "secret1"})
    assert res.status_code == 201
    assert res.json()["user"]["role"] == "user" and res.json()["access_token"]


def test_configured_admin_email_gets_admin_role(client):
    res = client.post("/api/auth/register", json={"name": "Boss", "email": "admin@example.com", "password": "secret1"})
    assert res.json()["user"]["role"] == "admin"


def test_duplicate_email_rejected(client):
    auth(client, "dup@x.com")
    res = client.post("/api/auth/register", json={"name": "B", "email": "dup@x.com", "password": "secret1"})
    assert res.status_code == 409


def test_register_validation(client):
    assert client.post("/api/auth/register", json={"name": "", "email": "a@x.com", "password": "secret1"}).status_code == 400
    assert client.post("/api/auth/register", json={"name": "A", "email": "nope", "password": "secret1"}).status_code == 400
    assert client.post("/api/auth/register", json={"name": "A", "email": "a@x.com", "password": "123"}).status_code == 400


def test_login_success_and_failure(client):
    auth(client, "me@x.com")
    ok = client.post("/api/auth/login", json={"email": "me@x.com", "password": "secret123"})
    assert ok.status_code == 200 and ok.json()["access_token"]
    assert client.post("/api/auth/login", json={"email": "me@x.com", "password": "wrong"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "ghost@x.com", "password": "x"}).status_code == 401


def test_protected_routes_require_valid_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events", headers={"Authorization": "Bearer garbage"}).status_code == 401
