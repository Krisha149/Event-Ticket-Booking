# Stubly – Event Ticket Booking System

Full-stack event ticketing app built for the Incubyte TDD kata.

* **Backend:** Python 3.11+, FastAPI, SQLite (file database), JWT auth, pytest (+coverage)
* **Frontend:** React 18, Vite, Tailwind CSS, HTML5/CSS3
* Roles: regular **users** browse/search/book/cancel; **admins** also add/update/delete events and add seats.

## Project layout
```
backend/   app/ (routing, services, db, security)  tests/  seed.py
frontend/  src/ (App, api helper, components)
docs/      test-report.txt, TDD_COMMIT_GUIDE.md
prompts/   AI chat history (add yours)
```
Design: `main.py` handles HTTP only; business rules live in `auth_service`, `event_service` and `booking_service`
(single responsibility, easy to unit test). Seat changes use guarded SQL updates so concurrent bookings can't oversell.

## Run locally
### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                    # optional: admin@example.com / admin123 + sample events
uvicorn app.main:app --reload     # http://localhost:8000  (docs at /docs)
```
Environment variables (all optional): `DATABASE_URL` (SQLite file, default `tickets.db`), `JWT_SECRET`,
`ADMIN_EMAILS` (comma-separated emails that become admins on registration, default `admin@example.com`).

### Frontend
```bash
cd frontend
npm install
npm run dev                       # http://localhost:5173 (proxies /api to :8000)
```
For a deployed backend set `VITE_API_URL=https://your-api`.

### Tests
```bash
cd backend && pytest --cov=app --cov-report=term-missing
```

## API
| Method | Path | Access |
|---|---|---|
| POST | /api/auth/register, /api/auth/login | public |
| GET | /api/events, /api/events/search (`name, venue, category, date_from, date_to, min_price, max_price`) | user |
| POST | /api/events | admin |
| PUT / DELETE | /api/events/{id} | admin |
| POST | /api/events/{id}/book `{"tickets": 2}` | user |
| POST | /api/events/{id}/add-seats `{"seats": 50}` | admin |
| GET | /api/bookings/me | user |
| POST | /api/bookings/{id}/cancel | owner |

Business rules enforced: unique event code (409), tickets must be a whole number ≥ 1 and ≤ seats available (400, seats unchanged),
no booking of started events, booking record with price-at-booking total, cancellation only by owner, before start, never twice,
and cancelling returns seats.

## Test report
35 tests passing, 97% coverage – full output in [`docs/test-report.txt`](docs/test-report.txt).

## Screenshots
_Add screenshots of the login page, events dashboard, My Bookings and the admin page here
(e.g. `docs/screenshots/*.png`) after running the app._

## My AI Usage
> **Fill this section in honestly with your own details before submitting.**

* **Tools used:** e.g. Claude (Anthropic) – list every tool you used.
* **How I used them:** e.g. generated the initial scaffold, test cases and React components; I then reviewed, ran and modified them (describe what *you* changed).
* **Reflection:** how AI affected your speed, quality and learning; what you had to correct; what you'd do differently.

Every AI-assisted commit carries a `Co-authored-by:` trailer, and full chat exports are in `prompts/`.
