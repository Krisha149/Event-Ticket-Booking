"""Seed demo data: python seed.py  (creates admin@example.com / admin123 and sample events)."""
from datetime import datetime, timedelta, timezone

from app import auth_service, event_service
from app.database import connect, init_db
from app.errors import AppError

init_db()
conn = connect()
try:
    auth_service.register(conn, {"name": "Admin", "email": "admin@example.com", "password": "admin123"})
except AppError:
    pass
now = datetime.now(timezone.utc)
samples = [
    ("CON-001", "Indie Night Live", "Blue Hall", "concert", 7, 25, 120),
    ("CNF-001", "DevSummit 2027", "Tech Park", "conference", 20, 99, 300),
    ("SPT-001", "City Derby", "Riverside Stadium", "sports", 12, 40, 5000),
    ("THR-001", "Hamlet Reimagined", "Grand Theatre", "theatre", 30, 55, 200),
]
for code, name, venue, cat, days, price, seats in samples:
    try:
        event_service.create_event(conn, {"code": code, "name": name, "venue": venue, "category": cat,
            "starts_at": (now + timedelta(days=days)).isoformat(), "price": price, "seats_available": seats})
    except AppError:
        pass
print("Seeded.")
