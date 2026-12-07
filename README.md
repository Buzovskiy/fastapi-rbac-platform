# Full Stack FastAPI Template

[![Test Docker Compose](../../actions/workflows/test-docker-compose.yml/badge.svg)](../../actions/workflows/test-docker-compose.yml)
[![Test Backend](../../actions/workflows/test-backend.yml/badge.svg)](../../actions/workflows/test-backend.yml)

## RBAC Implementation

Implemented for the Ender Turing assignment, preserving the existing JWT authentication flow.

| Permission | Admin | Manager | Member |
| --- | --- | --- | --- |
| View/update own profile and change own password | Yes | Yes | Yes |
| View users and metrics | Yes | Yes | No |
| Create, update, or delete other users | Yes | No | No |
| Change roles or activate/deactivate users | Yes | No | No |

Public registration creates Members; registration and profile updates cannot change roles or active status. Admin self-deletion remains forbidden. Existing Items functionality is preserved: all roles can manage their own items, and only Admin can bypass ownership checks.

### Local quick start

Requires Docker Compose; local backend tests also require uv. Run from the repository root, using only the root `.env` file (no frontend environment file is needed for this Docker workflow):

```bash
cp .env.example .env
# Review the local settings in .env before starting.
docker compose build backend playwright
docker compose up -d --wait db mailpit
docker compose run --rm backend bash scripts/prestart.sh
docker compose up -d --wait backend
```

Open <http://localhost:8000>. Sign in with `FIRST_SUPERUSER` and `FIRST_SUPERUSER_PASSWORD` from `.env`. The prestart script runs `alembic upgrade head` followed by `python app/initial_data.py`, creating the initial Admin if absent. Do not commit `.env` or real credentials.

Create optional demo accounts:

```bash
docker compose run --rm backend python -m app.demo_users
```

Enter a password when prompted. This creates `manager@example.com` and `member@example.com` if absent, leaving existing accounts unchanged. It requires development mode (set by the local Compose override) and never runs automatically in production. See [development.md](./development.md) for the alternative local FastAPI/Vite workflow and configuration details.

### Tests

Use a disposable local database: backend tests delete users and items during cleanup. With the supporting services above running, run Pytest locally through the existing uv workspace:

```bash
cd backend
uv sync
FASTAPI_ENV=development uv run pytest tests/ -q
cd ..
```

Restore the initial Admin after backend tests, then run Playwright in Docker:

```bash
docker compose run --rm backend bash scripts/prestart.sh
docker compose up -d --wait backend mailpit
docker compose run --rm playwright bunx playwright test
```

### Migration and authorization

The new migration backfills `is_superuser=True` as `admin` and `False` as `member`, then removes `is_superuser`. The non-nullable `role` defaults to `member`; existing IDs, passwords, active statuses, and relationships are preserved. Downgrading restores the boolean flag, mapping Managers to ordinary users and losing that role distinction.

Every protected request resolves the JWT's user identity against the database and checks the current role and active status. Role changes and deactivation therefore apply to existing JWT sessions on subsequent requests; JWT role claims are not trusted.

Verified results: **62 backend tests passed**, **62 Playwright tests passed**, migration tested against populated PostgreSQL, and clean installation verified. Authentication using JWTs issued before the actual migration was **not directly tested**; tests cover already-issued JWTs after role changes and deactivation.

## Technology Stack and Features

- ⚡ [**FastAPI**](https://fastapi.tiangolo.com) for the Python backend API.
  - 🧰 [SQLModel](https://sqlmodel.tiangolo.com) for the Python SQL database interactions (ORM).
  - 🔍 [Pydantic](https://docs.pydantic.dev), used by FastAPI, for the data validation and settings management.
  - 💾 [PostgreSQL](https://www.postgresql.org) as the SQL database.
- 🚀 [React](https://react.dev) for the frontend.
  - 🧩 Built into the backend application and served by FastAPI on the same domain as the API.
  - 💃 Using TypeScript, hooks, [Vite](https://vitejs.dev), and other parts of a modern frontend stack.
  - 🎨 [Tailwind CSS](https://tailwindcss.com) and [shadcn/ui](https://ui.shadcn.com) for the frontend components.
  - 🤖 An automatically generated frontend client.
  - 🧪 [Playwright](https://playwright.dev) for end-to-end testing.
  - 🦇 Dark mode support.
- ☁️ [FastAPI Cloud](https://fastapicloud.com) for deployment.
- 🐋 [Docker Compose](https://www.docker.com) for local services and self-hosted deployment.
  - 📞 [Traefik](https://traefik.io) as a reverse proxy with automatic HTTPS.
- 🔒 Secure password hashing by default.
- 🔑 JWT (JSON Web Token) authentication.
- 📫 Email-based password recovery.
- ✉️ [React Email](https://react.email) for email templates.
- 📬 [Mailpit](https://mailpit.axllent.org) for local email testing during development.
- ✅ Tests with [Pytest](https://pytest.org).
- 🏭 CI (continuous integration) and CD (continuous deployment) based on GitHub Actions.

### Dashboard Login

![Dashboard login screenshot](img/login.png)

### Dashboard - Admin

![Admin dashboard screenshot](img/dashboard.png)

### Dashboard - Items

![Items dashboard screenshot](img/dashboard-items.png)

### Dashboard - Dark Mode

![Dark mode dashboard screenshot](img/dashboard-dark.png)

### React Email Templates

![Email templates screenshot](img/react-email.png)

### Mailpit - Local Email Testing

![Mailpit screenshot](img/mailpit.png)

### Interactive API Documentation

![API docs](img/docs.png)

## How to Use It

Click the **Use this template** button at the top of this page to create a new repository.

## Backend Development

Backend docs: [backend/README.md](./backend/README.md).

## Frontend Development

Frontend docs: [frontend/README.md](./frontend/README.md).

## Deployment

FastAPI Cloud deployment: [deployment.md](./deployment.md).

Self-hosted deployment with Docker Compose: [deployment-docker-compose.md](./deployment-docker-compose.md).

## Development

General development docs: [development.md](./development.md).

This includes the local FastAPI and Vite workflow, Docker Compose services, `.env` configuration, and more.

## Release Notes

Check the file [release-notes.md](./release-notes.md).

## License

The Full Stack FastAPI Template is licensed under the terms of the MIT license.
