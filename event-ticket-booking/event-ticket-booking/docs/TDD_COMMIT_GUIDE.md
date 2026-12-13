# Suggested commit history (Red → Green → Refactor)

The assessment checks your git history. Create it yourself, in a NEW repository, as you work
through the code. Suggested order (one RED commit with the failing test, then one GREEN commit):

1. `chore: scaffold backend (FastAPI, pytest) and SQLite schema`
2. `test: register/login (red)` → `feat: auth service + JWT (green)` → `refactor: extract security helpers`
3. `test: admin-only event CRUD + unique event code (red)` → `feat: event service (green)`
4. `test: event listing + search filters (red)` → `feat: search_events (green)`
5. `test: booking rules – ticket count, seats, past events (red)` → `feat: book_tickets (green)`
6. `test: cancellation rules (red)` → `feat: cancel_booking (green)`
7. `test: add-seats (red)` → `feat: add_seats (green)`
8. `feat: React + Tailwind frontend` (auth, events, bookings, admin) – split into several commits
9. `docs: README, screenshots, test report, AI usage`

For every commit where an AI helped, end the message with two blank lines and:

    Co-authored-by: Claude <noreply@anthropic.com>

Commit dates must be after you received the assessment; do not backdate.
