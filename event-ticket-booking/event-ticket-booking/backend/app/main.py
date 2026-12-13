"""FastAPI application: HTTP routing only; business rules live in the service modules."""
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Body, Depends, FastAPI, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import auth_service, booking_service, event_service
from .database import connect, init_db
from .errors import AppError
from .security import decode_token


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.message})


# ---- dependencies ----
def get_db():
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


def current_user(authorization: Optional[str] = Header(None), db=Depends(get_db)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AppError(401, "Authentication required")
    payload = decode_token(authorization.split(" ", 1)[1])
    user = auth_service.get_user(db, int(payload["sub"]))
    if not user:
        raise AppError(401, "User no longer exists")
    return dict(user)


def admin_user(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "admin":
        raise AppError(403, "Admin access required")
    return user


# ---- auth ----
@app.post("/api/auth/register", status_code=201)
def register(body: dict = Body(...), db=Depends(get_db)):
    return auth_service.register(db, body)


@app.post("/api/auth/login")
def login(body: dict = Body(...), db=Depends(get_db)):
    return auth_service.login(db, body)


# ---- events ----
@app.get("/api/events")
def list_events(include_past: bool = False, db=Depends(get_db), _=Depends(current_user)):
    return event_service.search_events(db, include_past=include_past)


@app.get("/api/events/search")  # declared before /{id} routes
def search(name: Optional[str] = None, venue: Optional[str] = None, category: Optional[str] = None,
           date_from: Optional[str] = None, date_to: Optional[str] = None,
           min_price: Optional[float] = None, max_price: Optional[float] = None,
           db=Depends(get_db), _=Depends(current_user)):
    return event_service.search_events(db, name, venue, category, date_from, date_to, min_price, max_price)


@app.post("/api/events", status_code=201)
def create_event(body: dict = Body(...), db=Depends(get_db), _=Depends(admin_user)):
    return event_service.create_event(db, body)


@app.put("/api/events/{event_id}")
def update_event(event_id: int, body: dict = Body(...), db=Depends(get_db), _=Depends(admin_user)):
    return event_service.update_event(db, event_id, body)


@app.delete("/api/events/{event_id}", status_code=204)
def delete_event(event_id: int, db=Depends(get_db), _=Depends(admin_user)):
    event_service.delete_event(db, event_id)


@app.post("/api/events/{event_id}/add-seats")
def add_seats(event_id: int, body: dict = Body(...), db=Depends(get_db), _=Depends(admin_user)):
    return event_service.add_seats(db, event_id, body.get("seats"))


# ---- bookings ----
@app.post("/api/events/{event_id}/book", status_code=201)
def book(event_id: int, body: dict = Body(...), db=Depends(get_db), user=Depends(current_user)):
    return booking_service.book_tickets(db, user["id"], event_id, body.get("tickets"))


@app.get("/api/bookings/me")
def my_bookings(db=Depends(get_db), user=Depends(current_user)):
    return booking_service.my_bookings(db, user["id"])


@app.post("/api/bookings/{booking_id}/cancel")
def cancel(booking_id: int, db=Depends(get_db), user=Depends(current_user)):
    return booking_service.cancel_booking(db, user["id"], booking_id)
