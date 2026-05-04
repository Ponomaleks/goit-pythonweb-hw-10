# Development Plan - Contacts API

## Project Overview
This is an async REST API for contact management built with FastAPI, SQLAlchemy 2.x, PostgreSQL, Alembic, and Pydantic v2.

## Development Environment Setup

### Prerequisites
- Docker and Docker Compose installed
- Git
- VS Code (optional)

### Quick Start

1. **Clone/Navigate to project:**
   ```bash
   cd goit-pythonweb-hw-10
   ```

2. **Copy environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Build and start containers:**
   ```bash
   docker-compose up --build
   ```

   This will:
   - Build the API container from Dockerfile.dev
   - Start PostgreSQL database container
   - Run database migrations automatically (alembic upgrade head)
   - Start the FastAPI application with hot reload

4. **Access the application:**
   - API: http://localhost:8000
   - Swagger UI: http://localhost:8000/api/v1/docs
   - ReDoc: http://localhost:8000/api/v1/redoc
   - Health check: http://localhost:8000/health

5. **Stop containers:**
   ```bash
   docker-compose down
   ```

## Local Development (without Docker)

If you prefer local development:

1. **Install dependencies:**
   ```bash
   pipenv install --dev
   ```

2. **Start PostgreSQL locally:**
   - Ensure PostgreSQL is running on localhost:5432

3. **Run migrations:**
   ```bash
   alembic upgrade head
   ```

4. **Start the application:**
   ```bash
   uvicorn app.main:app --reload
   ```

## Project Structure

```
app/
  ├── main.py           # FastAPI app creation and configuration
  ├── exceptions.py     # Custom exceptions
  ├── api/
  │   └── v1/
  │       └── endpoints/
  │           └── contacts.py   # Contact routes
  ├── config/
  │   └── config.py     # Settings from environment
  ├── db/
  │   ├── base.py       # SQLAlchemy declarative base
  │   ├── session.py    # Database session management
  │   └── dependencies.py # FastAPI dependencies
  ├── models/
  │   ├── contact.py    # Contact SQLAlchemy model
  │   └── user.py       # User model (planned)
  ├── repositories/
  │   └── contact.py    # Data access layer
  ├── schemas/
  │   └── contact.py    # Pydantic request/response schemas
  └── services/
      └── contact.py    # Business logic layer

migrations/          # Alembic migration scripts
docs/               # Documentation
```

## Current Features

### Implemented
- ✅ Async CRUD endpoints for contacts
- ✅ Search endpoint (OR semantics across first name, last name, email)
- ✅ Upcoming birthdays endpoint
- ✅ Proper HTTP semantics (PUT for full replacement, PATCH for partial updates)
- ✅ Database-level unique email with 409 Conflict handling
- ✅ Layered architecture (API → Service → Repository → DB)
- ✅ Alembic migrations
- ✅ Docker & Docker Compose setup

### API Endpoints
- `POST /api/v1/contacts` - Create contact
- `GET /api/v1/contacts` - List all contacts
- `GET /api/v1/contacts/search?q=value` - Search contacts
- `GET /api/v1/contacts/{contact_id}` - Get single contact
- `PUT /api/v1/contacts/{contact_id}` - Full update
- `PATCH /api/v1/contacts/{contact_id}` - Partial update
- `DELETE /api/v1/contacts/{contact_id}` - Delete contact
- `GET /api/v1/contacts/birthdays/upcoming` - Upcoming birthdays
- `GET /health` - Health check

## Next Steps

### Phase 1: Foundation (Current)
1. ✅ Set up Docker & Docker Compose
2. ⏳ Run and test the application
3. ⏳ Create users table migration

### Phase 2: User Management
- Create User model
- Implement authentication (JWT)
- User registration endpoint
- User login endpoint

### Phase 3: Contact Ownership
- Link contacts to users
- User can only access their own contacts
- Row-level security

### Phase 4: Advanced Features
- Rate limiting (slowapi)
- Image uploads (Cloudinary)
- Caching
- Email notifications for upcoming birthdays

## Database Migrations

### Running migrations
```bash
# Inside container (docker-compose)
docker-compose exec api alembic upgrade head

# Locally
alembic upgrade head
```

### Creating new migrations
```bash
# Inside container
docker-compose exec api alembic revision --autogenerate -m "description"

# Locally
alembic revision --autogenerate -m "description"
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker-compose logs -f api
docker-compose logs -f db

# Rebuild
docker-compose down
docker-compose up --build
```

### Database connection issues
```bash
# Verify db container is healthy
docker-compose ps

# Check database directly
docker-compose exec db psql -U postgres -d contacts_db -c "\dt"
```

### Port already in use
Change in docker-compose.yml:
```yaml
ports:
  - "8001:8000"  # Use 8001 instead of 8000
```

## Environment Variables

See `.env` for all available options:
- `APP_NAME` - Application name
- `APP_ENV` - Environment (development/staging/production)
- `DATABASE_URL` - Database connection string
- `API_V1_PREFIX` - API prefix path
- `LOG_LEVEL` - Logging level
- `POSTGRES_USER` - PostgreSQL user
- `POSTGRES_PASSWORD` - PostgreSQL password
- `POSTGRES_DB` - PostgreSQL database name

## References
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy 2.0](https://docs.sqlalchemy.org/)
- [Alembic Migrations](https://alembic.sqlalchemy.org/)
- [Docker & Docker Compose](https://docs.docker.com/)
