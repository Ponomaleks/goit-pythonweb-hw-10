# Architecture

## Goal

Provide a production-ready async REST API for contacts management with clear separation of concerns and predictable error handling.

## Stack

- FastAPI (HTTP API)
- SQLAlchemy 2.x async ORM/session
- PostgreSQL
- Alembic migrations
- Pydantic v2 schemas

## Implemented Layering

1. API layer
   - FastAPI routers in `app/api/v1/endpoints/contacts.py`
   - Request/response validation with Pydantic schemas
   - HTTP transport concerns only
2. Service layer
   - Business rules in `app/services/contact.py`
   - Transaction boundaries (`commit`/`refresh`/`rollback`)
   - Domain exceptions (`ContactNotFoundError`, `ContactAlreadyExistsError`)
3. Repository layer
   - Data access in `app/repositories/contact.py`
   - Query composition and persistence operations
   - `flush()` without `commit()`
4. ORM layer
   - SQLAlchemy model in `app/models/contact.py`
   - `email` unique constraint at DB level
5. Infrastructure layer
   - Settings in `app/config/config.py`
   - DB engine/session in `app/db/session.py`
   - Alembic configuration in `migrations/env.py`

## Package Structure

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

## API Surface

- `POST /api/v1/contacts`
- `GET /api/v1/contacts`
- `GET /api/v1/contacts/search`
- `GET /api/v1/contacts/{contact_id}`
- `PUT /api/v1/contacts/{contact_id}` (full replacement)
- `PATCH /api/v1/contacts/{contact_id}` (partial update)
- `DELETE /api/v1/contacts/{contact_id}`
- `GET /api/v1/contacts/birthdays/upcoming`
- `GET /health`

## Data and Validation Rules

- `email` is unique and required.
- `birthday` is required and cannot be in the future.
- `additional_data` is stored as JSON and optional.
- Search supports first name, last name, and email with OR matching.
- Pagination limits are constrained to `skip >= 0` and `1 <= limit <= 100`.

## Error Handling Model

- Repository raises DB exceptions upward.
- Service converts DB uniqueness violations into domain errors.
- FastAPI app-level handlers map domain errors to HTTP responses:
  - `ContactNotFoundError -> 404`
  - `ContactAlreadyExistsError -> 409`
  - `ApplicationError -> 400`

## Scope Notes

- Authentication/authorization is out of scope.
- Automated tests are not yet included and should be added before production deployment.
