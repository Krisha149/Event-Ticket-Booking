from datetime import datetime, timedelta, timezone

from tests.conftest import event_payload, past_iso


def test_admin_can_create_event(client, admin):
    res = client.post("/api/events", json=event_payload(), headers=admin)
    assert res.status_code == 201
    assert res.json()["code"] == "EV-1" and res.json()["id"]


def test_regular_user_cannot_create_update_delete_or_add_seats(client, user, make_event):
    ev = make_event()
    assert client.post("/api/events", json=event_payload(code="X"), headers=user).status_code == 403
    assert client.put(f"/api/events/{ev['id']}", json={"name": "N"}, headers=user).status_code == 403
    assert client.delete(f"/api/events/{ev['id']}", headers=user).status_code == 403
    assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 5}, headers=user).status_code == 403


def test_duplicate_event_code_rejected_on_create(client, admin, make_event):
    make_event(code="DUP")
    res = client.post("/api/events", json=event_payload(code="DUP", name="Other"), headers=admin)
    assert res.status_code == 409 and "DUP" in res.json()["detail"]


def test_duplicate_event_code_rejected_on_update(client, admin, make_event):
    make_event(code="A")
    b = make_event(code="B")
    res = client.put(f"/api/events/{b['id']}", json={"code": "A"}, headers=admin)
    assert res.status_code == 409


def test_update_keeps_own_code_and_changes_fields(client, admin, make_event):
    ev = make_event()
    res = client.put(f"/api/events/{ev['id']}", json={"code": "EV-1", "name": "New", "price": 75}, headers=admin)
    assert res.status_code == 200 and res.json()["name"] == "New" and res.json()["price"] == 75


def test_create_validation(client, admin):
    assert client.post("/api/events", json=event_payload(price=-1), headers=admin).status_code == 400
    assert client.post("/api/events", json=event_payload(seats_available=1.5), headers=admin).status_code == 400
    assert client.post("/api/events", json=event_payload(starts_at="not-a-date"), headers=admin).status_code == 400
    bad = event_payload(); del bad["venue"]
    assert client.post("/api/events", json=bad, headers=admin).status_code == 400


def test_delete_event(client, admin, user, make_event):
    ev = make_event()
    assert client.delete(f"/api/events/{ev['id']}", headers=admin).status_code == 204
    assert client.get("/api/events", headers=user).json() == []
    assert client.delete(f"/api/events/{ev['id']}", headers=admin).status_code == 404


def test_list_returns_only_upcoming_sorted(client, user, make_event):
    make_event(code="LATE", starts_at=(datetime.now(timezone.utc) + timedelta(days=9)).isoformat())
    make_event(code="PAST", starts_at=past_iso())
    make_event(code="SOON", starts_at=(datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
    codes = [e["code"] for e in client.get("/api/events", headers=user).json()]
    assert codes == ["SOON", "LATE"]


def test_search_filters(client, user, make_event):
    d = lambda n: (datetime.now(timezone.utc) + timedelta(days=n)).isoformat()
    make_event(code="1", name="Jazz Night", venue="Blue Hall", category="concert", price=30, starts_at=d(2))
    make_event(code="2", name="Tech Talk", venue="Expo Center", category="conference", price=100, starts_at=d(10))
    make_event(code="3", name="Derby", venue="Blue Hall", category="sports", price=60, starts_at=d(20))
    names = lambda **p: sorted(e["name"] for e in client.get("/api/events/search", params=p, headers=user).json())
    assert names(name="jazz") == ["Jazz Night"]
    assert names(venue="blue") == ["Derby", "Jazz Night"]
    assert names(category="SPORTS") == ["Derby"]
    assert names(min_price=50) == ["Derby", "Tech Talk"]
    assert names(max_price=60) == ["Derby", "Jazz Night"]
    assert names(min_price=40, max_price=70) == ["Derby"]
    start = (datetime.now(timezone.utc) + timedelta(days=5)).date().isoformat()
    end = (datetime.now(timezone.utc) + timedelta(days=12)).date().isoformat()
    assert names(date_from=start, date_to=end) == ["Tech Talk"]


def test_add_seats(client, admin, make_event):
    ev = make_event(seats_available=5)
    res = client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": 50}, headers=admin)
    assert res.status_code == 200 and res.json()["seats_available"] == 55
    for bad in (0, -3, 2.5, "x", None):
        assert client.post(f"/api/events/{ev['id']}/add-seats", json={"seats": bad}, headers=admin).status_code == 400
