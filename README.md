# Contacts API

Async REST API for contact management built with FastAPI, SQLAlchemy 2.x, PostgreSQL, Alembic, and Pydantic v2.

## Implemented Features

- Async CRUD endpoints for contacts.
- Search endpoint with OR semantics across first name, last name, and email.
- Upcoming birthdays endpoint for a configurable date window.
- Proper HTTP semantics for updates:
  - `PUT` for full resource replacement.
  - `PATCH` for partial updates.
- Database-level unique email with API-level conflict handling (`409 Conflict`).
- Layered architecture: API -> Service -> Repository -> DB/ORM.
- Alembic migration support with a created `contacts` table.

## API Endpoints

- `POST /api/v1/contacts`
- `GET /api/v1/contacts`
- `GET /api/v1/contacts/search`
- `GET /api/v1/contacts/{contact_id}`
- `PUT /api/v1/contacts/{contact_id}`
- `PATCH /api/v1/contacts/{contact_id}`
- `DELETE /api/v1/contacts/{contact_id}`
- `GET /api/v1/contacts/birthdays/upcoming`
- `GET /health`

## Project Structure

```text
app/
  main.py
  api/
    v1/
      endpoints/
        contacts.py
  config/
    config.py
  db/
    base.py
    session.py
    dependencies.py
  models/
    contact.py
  schemas/
    contact.py
  repositories/
    contact.py
  services/
    contact.py
  exceptions.py
migrations/
  env.py
  versions/
docs/
  architecture.md
  MIGRATION_GUIDE.md
```

## Setup

Use project root as the working directory.

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Set a valid `DATABASE_URL` in `.env`, then run migrations:

```bash
alembic upgrade head
```

## Run

Two equivalent options:

```bash
python -m app.main
```

or

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## API Docs

- Swagger UI: `http://127.0.0.1:8000/api/v1/docs`
- ReDoc: `http://127.0.0.1:8000/api/v1/redoc`

## Error Handling

- `404 Not Found` for missing contacts.
- `409 Conflict` for duplicate email.
- `400 Bad Request` for application-level validation errors.
