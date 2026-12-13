"""User registration and login."""
import os
import re
import sqlite3

from .errors import AppError
from .security import create_token, hash_password, verify_password

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _admin_emails() -> set:
    raw = os.environ.get("ADMIN_EMAILS", "admin@example.com")
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def _public(row) -> dict:
    return {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}


def register(conn, data: dict) -> dict:
    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip().lower()
    password = data.get("password")
    if not name:
        raise AppError(400, "Name is required")
    if not EMAIL_RE.match(email):
        raise AppError(400, "A valid email is required")
    if not isinstance(password, str) or len(password) < 6:
        raise AppError(400, "Password must be at least 6 characters")
    role = "admin" if email in _admin_emails() else "user"
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?,?,?,?)",
                (name, email, hash_password(password), role),
            )
    except sqlite3.IntegrityError:
        raise AppError(409, "Email is already registered")
    row = conn.execute("SELECT * FROM users WHERE id=?", (cur.lastrowid,)).fetchone()
    return {"user": _public(row), "access_token": create_token(row["id"], role), "token_type": "bearer"}


def login(conn, data: dict) -> dict:
    email = str(data.get("email") or "").strip().lower()
    row = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not row or not verify_password(str(data.get("password") or ""), row["password_hash"]):
        raise AppError(401, "Incorrect email or password")
    return {"user": _public(row), "access_token": create_token(row["id"], row["role"]), "token_type": "bearer"}


def get_user(conn, user_id: int):
    return conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
