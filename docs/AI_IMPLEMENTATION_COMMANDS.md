# AI Commands for Systematic Implementation

## Purpose

This file contains sequential commands for an AI coding assistant to implement all tasks from `docs/IMPROVEMENT.md` in the current codebase.

Current baseline in this repository:
- Async FastAPI contacts API already implemented.
- Layering already exists: API -> Service -> Repository -> DB.
- Contact entity exists without user ownership.
- No auth, no user model, no email verification, no avatar upload, no rate limiting, no docker-compose.

## How to use

1. Execute commands strictly in order.
2. After each command, run checks and fix errors before moving on.
3. Keep existing architecture and naming style.
4. Do not rewrite working contact logic unless required for user-scoped access.

---

## Command 01 - Preflight and implementation plan

```text
Проаналізуй поточний проєкт і підтверди baseline:
- FastAPI + SQLAlchemy async + Alembic + Pydantic v2
- існуючі шари API/Service/Repository для contacts
Потім створи короткий план реалізації задач з docs/IMPROVEMENT.md по кроках без змін коду.
У плані обов'язково вкажи які файли створиш/зміниш у кожному кроці.
```

## Command 02 - Pipenv migration and dependency setup

```text
Реалізуй міграцію залежностей з requirements.txt у Pipenv:
- створи Pipfile (і Pipfile.lock якщо можливо)
- перенеси всі поточні залежності
- додай необхідні для задач auth/verification/rate-limit/avatar/docker:
  passlib[bcrypt], python-jose[cryptography] (або PyJWT), slowapi, cloudinary
- за потреби додай dev-залежності для тестів
Онови README командами запуску через pipenv.
```

## Command 03 - Settings and environment variables

```text
Онови конфігурацію середовища:
- розшир app/config/config.py новими змінними для JWT, email verification, CORS, Cloudinary, rate limiting
- онови .env.example
- переконайся, що в коді немає hardcoded секретів
Додай безпечні дефолти для development.
```

## Command 04 - User model and migration

```text
Додай модель користувача та Alembic міграцію:
- створи app/models/user.py
- поля мінімум: id, email (unique), hashed_password, is_active, is_verified, avatar_url, created_at, updated_at
- інтегруй модель у SQLAlchemy metadata
- створи нову Alembic migration для таблиці users
Переконайся, що upgrade/downgrade коректні.
```

## Command 05 - Auth schemas, repository, service

```text
Додай шари для користувачів та auth у стилі існуючої архітектури:
- schemas: user create/response, login request, token response, email verify request
- repository: user CRUD/find by email
- service: реєстрація, перевірка пароля, хешування, створення access token
Вимоги:
- пароль зберігати тільки хешем
- при дублюванні email повертати доменну помилку для HTTP 409
```

## Command 06 - Auth endpoints (signup/login)

```text
Реалізуй auth endpoints:
- POST /api/v1/auth/signup -> 201 + дані нового користувача (без пароля)
- POST /api/v1/auth/login -> 200 + access_token
Вимоги:
- неіснуючий юзер або невірний пароль -> 401
- використовувати JWT access token
- дотриматись поточного стилю exception handlers у app/main.py
```

## Command 07 - Current user dependency and /me with rate limit

```text
Додай dependency для поточного користувача з JWT:
- витягувати Bearer token
- валідувати токен, знаходити користувача
- віддавати 401 для невалідного/протермінованого токена
Додай endpoint GET /api/v1/users/me
- повертає профіль поточного користувача
- обмеж кількість запитів до /me через rate limiter (slowapi)
- підключи global limiter handler у FastAPI app
```

## Command 08 - User ownership for contacts

```text
Реалізуй доступ до контактів лише власнику:
1) БД:
- додай user_id у contacts (foreign key -> users.id) через Alembic migration
2) API/Service/Repository:
- усі операції contacts повинні працювати тільки в межах current_user.id
- create contact прив'язує контакт до поточного користувача
- list/search/get/update/patch/delete фільтрують по user_id
- унікальність email контактів зроби в межах користувача (composite unique if needed)
Не ламай наявну бізнес-логіку beyond ownership.
```

## Command 09 - Email verification flow

```text
Реалізуй верифікацію email для зареєстрованого користувача:
- при signup генеруй verification token
- додай endpoint для підтвердження email (наприклад GET/POST /api/v1/auth/verify-email)
- додай endpoint повторного надсилання verification листа
- після успішної верифікації став is_verified=true
- повторна верифікація має бути ідемпотентною
Впровадь email sender abstraction (service), щоб легко замінити реальний SMTP в майбутньому.
```

## Command 10 - CORS configuration

```text
Додай CORS middleware у app/main.py:
- список allowed origins з .env
- підтримка credentials/methods/headers
- безпечний dev-профіль і зрозуміла конфігурація для production
```

## Command 11 - Avatar upload via Cloudinary

```text
Реалізуй оновлення аватара користувача через Cloudinary:
- endpoint PATCH /api/v1/users/avatar
- прийом файлу, валідація типу/розміру
- upload у Cloudinary
- збереження avatar_url у users
- повернення оновленого профілю
Всі Cloudinary credentials брати тільки з environment settings.
```

## Command 12 - Docker Compose for all services

```text
Додай Docker Compose для запуску застосунку і БД:
- створи docker-compose.yml
- сервіси мінімум: api, postgres
- за потреби додай redis (для rate limit storage) і mailhog/mailpit (для локальної перевірки email)
- додай Dockerfile для app
- переконайся, що Alembic migration застосовується перед стартом API
Онови README командами запуску через docker compose.
```

## Command 13 - Validation and test coverage

```text
Додай або онови тести для критичних сценаріїв:
- signup: 201, duplicate email -> 409
- login: success, wrong credentials -> 401
- /users/me: requires auth + rate limiting behavior
- contacts ownership isolation between users
- email verification success/idempotency
- avatar update happy path (mock Cloudinary)
Запусти тести та виправ регресії.
```

## Command 14 - Final hardening and docs

```text
Проведи фінальний прохід:
- перевір HTTP статуси відповідно до вимог
- перевір, що POST create endpoints повертають 201
- перевір, що всі pydantic-схеми сумісні з v2
- перевір Alembic chain і відсутність незафіксованих змін моделей
- онови README: env vars, auth flow, verify email flow, docker, pipenv
Підготуй короткий changelog по файлах.
```

---

## Optional master command (single run)

Use this only if your AI agent can execute a long multi-step task safely.

```text
Виконай повну реалізацію всіх пунктів з docs/IMPROVEMENT.md у цьому репозиторії поетапно:
1) Pipenv migration
2) User/Auth/JWT
3) /users/me + rate limit
4) Contacts ownership per user
5) Email verification
6) CORS
7) Avatar upload via Cloudinary
8) Docker Compose
9) Tests and documentation
Обмеження:
- зберегти наявну архітектуру API -> Service -> Repository
- не ламати існуючий contacts API, лише адаптувати під user ownership
- всі секрети тільки через .env
- усі зміни схеми тільки через Alembic
- Pydantic v2 only
Після кожного етапу запускай перевірки і виправляй помилки, а в кінці дай звіт по файлах та командах запуску.
```
