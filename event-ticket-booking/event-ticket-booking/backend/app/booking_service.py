"""Booking and cancellation rules."""
from .errors import AppError
from .event_service import get_event, is_whole_number, now_str


def _booking(conn, booking_id: int) -> dict:
    row = conn.execute("SELECT * FROM bookings WHERE id=?", (booking_id,)).fetchone()
    if not row:
        raise AppError(404, "Booking not found")
    return dict(row)


def book_tickets(conn, user_id: int, event_id: int, tickets) -> dict:
    if not is_whole_number(tickets) or tickets < 1:
        raise AppError(400, "Tickets must be a whole number of at least 1")
    event = get_event(conn, event_id)
    if event["starts_at"] <= now_str():
        raise AppError(400, "This event has already started and cannot be booked")
    if tickets > event["seats_available"]:
        raise AppError(400, f"Only {event['seats_available']} seat(s) available")
    with conn:
        # Guarded update keeps the seat count correct even under concurrent requests.
        cur = conn.execute(
            "UPDATE events SET seats_available = seats_available - ? WHERE id=? AND seats_available >= ?",
            (tickets, event_id, tickets))
        if cur.rowcount == 0:
            raise AppError(400, "Not enough seats available")
        cur = conn.execute(
            "INSERT INTO bookings (user_id,event_id,tickets,total_price,booked_at,status) VALUES (?,?,?,?,?,'confirmed')",
            (user_id, event_id, tickets, round(event["price"] * tickets, 2), now_str()))
    return _booking(conn, cur.lastrowid)


def my_bookings(conn, user_id: int) -> list:
    rows = conn.execute(
        """SELECT b.*, e.name AS event_name, e.venue AS event_venue, e.starts_at AS event_starts_at
           FROM bookings b JOIN events e ON e.id = b.event_id
           WHERE b.user_id=? ORDER BY b.booked_at DESC, b.id DESC""", (user_id,)).fetchall()
    now = now_str()
    result = []
    for r in rows:
        d = dict(r)
        d["can_cancel"] = d["status"] == "confirmed" and d["event_starts_at"] > now
        result.append(d)
    return result


def cancel_booking(conn, user_id: int, booking_id: int) -> dict:
    booking = _booking(conn, booking_id)
    if booking["user_id"] != user_id:
        raise AppError(403, "You can only cancel your own bookings")
    if booking["status"] == "cancelled":
        raise AppError(409, "Booking is already cancelled")
    event = get_event(conn, booking["event_id"])
    if event["starts_at"] <= now_str():
        raise AppError(400, "The event has already started; booking cannot be cancelled")
    with conn:
        conn.execute("UPDATE bookings SET status='cancelled' WHERE id=?", (booking_id,))
        conn.execute("UPDATE events SET seats_available = seats_available + ? WHERE id=?",
                     (booking["tickets"], booking["event_id"]))
    return _booking(conn, booking_id)
