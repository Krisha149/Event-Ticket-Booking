import pytest

from tests.conftest import auth, past_iso


def seats(client, user, event_id):
    return next(e for e in client.get("/api/events", headers=user).json() if e["id"] == event_id)["seats_available"]


def test_booking_reduces_seats_and_stores_record(client, user, make_event):
    ev = make_event(price=50, seats_available=10)
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=user)
    assert res.status_code == 201
    b = res.json()
    assert b["tickets"] == 3 and b["total_price"] == 150 and b["status"] == "confirmed" and b["booked_at"]
    assert seats(client, user, ev["id"]) == 7


def test_total_uses_price_at_time_of_booking(client, admin, user, make_event):
    ev = make_event(price=50)
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user)
    client.put(f"/api/events/{ev['id']}", json={"price": 500}, headers=admin)
    assert client.get("/api/bookings/me", headers=user).json()[0]["total_price"] == 100


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", None, True])
def test_invalid_ticket_counts_rejected_and_seats_unchanged(client, user, make_event, tickets):
    ev = make_event(seats_available=10)
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": tickets}, headers=user)
    assert res.status_code == 400 and res.json()["detail"]
    assert seats(client, user, ev["id"]) == 10


def test_cannot_book_more_than_available(client, user, make_event):
    ev = make_event(seats_available=2)
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 3}, headers=user)
    assert res.status_code == 400 and "2" in res.json()["detail"]
    assert seats(client, user, ev["id"]) == 2


def test_can_book_exactly_remaining_then_sold_out(client, user, make_event):
    ev = make_event(seats_available=2)
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user).status_code == 201
    assert client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user).status_code == 400


def test_cannot_book_past_event(client, user, make_event):
    ev = make_event(starts_at=past_iso())
    res = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user)
    assert res.status_code == 400 and "started" in res.json()["detail"]


def test_book_unknown_event_404(client, user):
    assert client.post("/api/events/999/book", json={"tickets": 1}, headers=user).status_code == 404


def test_my_bookings_lists_only_own(client, user, make_event):
    ev = make_event()
    other = auth(client, "other@example.com")
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user)
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=other)
    mine = client.get("/api/bookings/me", headers=user).json()
    assert len(mine) == 1 and mine[0]["tickets"] == 1 and mine[0]["can_cancel"] is True
    assert mine[0]["event_name"] == "Rock Fest"


def test_cancel_returns_seats_and_marks_cancelled(client, user, make_event):
    ev = make_event(seats_available=10)
    b = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 4}, headers=user).json()
    res = client.post(f"/api/bookings/{b['id']}/cancel", headers=user)
    assert res.status_code == 200 and res.json()["status"] == "cancelled"
    assert seats(client, user, ev["id"]) == 10
    assert client.get("/api/bookings/me", headers=user).json()[0]["can_cancel"] is False


def test_cannot_cancel_twice(client, user, make_event):
    ev = make_event()
    b = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user).json()
    client.post(f"/api/bookings/{b['id']}/cancel", headers=user)
    assert client.post(f"/api/bookings/{b['id']}/cancel", headers=user).status_code == 409
    assert seats(client, user, ev["id"]) == 10


def test_only_owner_can_cancel(client, user, make_event):
    ev = make_event(seats_available=10)
    b = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 2}, headers=user).json()
    intruder = auth(client, "intruder@example.com")
    assert client.post(f"/api/bookings/{b['id']}/cancel", headers=intruder).status_code == 403
    assert seats(client, user, ev["id"]) == 8


def test_cannot_cancel_after_event_started(client, user, make_event):
    from app.database import connect
    ev = make_event()
    b = client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user).json()
    conn = connect()
    with conn:  # simulate time passing: the event has now started
        conn.execute("UPDATE events SET starts_at=? WHERE id=?", ("2000-01-01T00:00:00", ev["id"]))
    conn.close()
    res = client.post(f"/api/bookings/{b['id']}/cancel", headers=user)
    assert res.status_code == 400
    assert client.get("/api/bookings/me", headers=user).json()[0]["can_cancel"] is False


def test_cancel_unknown_booking_404(client, user):
    assert client.post("/api/bookings/999/cancel", headers=user).status_code == 404


def test_deleting_event_removes_its_bookings(client, admin, user, make_event):
    ev = make_event()
    client.post(f"/api/events/{ev['id']}/book", json={"tickets": 1}, headers=user)
    assert client.delete(f"/api/events/{ev['id']}", headers=admin).status_code == 204
    assert client.get("/api/bookings/me", headers=user).json() == []
