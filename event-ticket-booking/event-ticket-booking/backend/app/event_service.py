"""Event management: CRUD, search and seat management."""
import sqlite3
from datetime import datetime, timezone

from .errors import AppError

FMT = "%Y-%m-%dT%H:%M:%S"
TEXT_FIELDS = ("code", "name", "venue", "category")


def now_str() -> str:
    return datetime.now(timezone.utc).strftime(FMT)


def normalize_dt(value, end_of_day: bool = False) -> str:
    """Parse an ISO-8601 string into canonical UTC text. Date-only values span the whole day."""
    text = str(value).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        raise AppError(400, f"Invalid date/time '{value}'; use ISO 8601")
    if len(text) == 10:  # date only
        dt = dt.replace(hour=23, minute=59, second=59) if end_of_day else dt
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime(FMT)


def is_whole_number(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _validate(data: dict, partial: bool) -> dict:
    clean = {}
    for f in TEXT_FIELDS:
        if f in data:
            if not isinstance(data[f], str) or not data[f].strip():
                raise AppError(400, f"'{f}' must be a non-empty string")
            clean[f] = data[f].strip()
        elif not partial:
            raise AppError(400, f"'{f}' is required")
    if "starts_at" in data:
        clean["starts_at"] = normalize_dt(data["starts_at"])
    elif not partial:
        raise AppError(400, "'starts_at' is required")
    if "price" in data:
        p = data["price"]
        if isinstance(p, bool) or not isinstance(p, (int, float)) or p < 0:
            raise AppError(400, "'price' must be a number of at least 0")
        clean["price"] = float(p)
    elif not partial:
        raise AppError(400, "'price' is required")
    if "seats_available" in data:
        s = data["seats_available"]
        if not is_whole_number(s) or s < 0:
            raise AppError(400, "'seats_available' must be a whole number of at least 0")
        clean["seats_available"] = s
    elif not partial:
        raise AppError(400, "'seats_available' is required")
    return clean


def get_event(conn, event_id: int) -> dict:
    row = conn.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not row:
        raise AppError(404, "Event not found")
    return dict(row)


def create_event(conn, data: dict) -> dict:
    clean = _validate(data, partial=False)
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO events (code,name,venue,category,starts_at,price,seats_available) VALUES (?,?,?,?,?,?,?)",
                (clean["code"], clean["name"], clean["venue"], clean["category"],
                 clean["starts_at"], clean["price"], clean["seats_available"]),
            )
    except sqlite3.IntegrityError:
        raise AppError(409, f"Event code '{clean['code']}' already exists")
    return get_event(conn, cur.lastrowid)


def update_event(conn, event_id: int, data: dict) -> dict:
    get_event(conn, event_id)
    clean = _validate(data, partial=True)
    if clean:
        cols = ", ".join(f"{k}=?" for k in clean)
        try:
            with conn:
                conn.execute(f"UPDATE events SET {cols} WHERE id=?", (*clean.values(), event_id))
        except sqlite3.IntegrityError:
            raise AppError(409, f"Event code '{clean.get('code')}' already exists")
    return get_event(conn, event_id)


def delete_event(conn, event_id: int) -> None:
    get_event(conn, event_id)
    with conn:
        conn.execute("DELETE FROM events WHERE id=?", (event_id,))


def search_events(conn, name=None, venue=None, category=None, date_from=None, date_to=None,
                  min_price=None, max_price=None, include_past=False) -> list:
    """Return events matching all supplied filters, soonest first. Upcoming only by default."""
    where, params = [], []
    if not include_past:
        where.append("starts_at > ?"); params.append(now_str())
    if name:
        where.append("name LIKE ?"); params.append(f"%{name}%")
    if venue:
        where.append("venue LIKE ?"); params.append(f"%{venue}%")
    if category:
        where.append("LOWER(category) = LOWER(?)"); params.append(category)
    if date_from:
        where.append("starts_at >= ?"); params.append(normalize_dt(date_from))
    if date_to:
        where.append("starts_at <= ?"); params.append(normalize_dt(date_to, end_of_day=True))
    if min_price is not None:
        where.append("price >= ?"); params.append(min_price)
    if max_price is not None:
        where.append("price <= ?"); params.append(max_price)
    sql = "SELECT * FROM events" + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY starts_at"
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def add_seats(conn, event_id: int, seats) -> dict:
    if not is_whole_number(seats) or seats < 1:
        raise AppError(400, "'seats' must be a whole number of at least 1")
    get_event(conn, event_id)
    with conn:
        conn.execute("UPDATE events SET seats_available = seats_available + ? WHERE id=?", (seats, event_id))
    return get_event(conn, event_id)
