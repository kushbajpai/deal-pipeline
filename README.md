# Deal Pipeline

![ci](https://github.com/kushbajpai/deals_pipeline_project/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/Python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-SQLAlchemy%202-009688) ![React](https://img.shields.io/badge/React%2019-TypeScript-3178C6) ![License: MIT](https://img.shields.io/badge/License-MIT-blue)

A full-stack deal-flow tool for a venture or private-equity team. Deals move across a Kanban pipeline from **Sourced** to **Invested** or **Passed**. Each deal carries an **Investment Committee (IC) memo** with full version history, and every stage change is written to an audit log with the user's role. Admins manage the team's roles.

![Kanban board](docs/screenshots/kanban.png)

## Why it's interesting

- **Layered backend:** FastAPI routers → services → repositories → SQLAlchemy 2 models, wired through a small DI container, with Pydantic v2 schemas validating every request.
- **Versioned documents:** every IC memo save creates a new immutable version, so the committee can see exactly what changed between drafts.
- **Audit trail:** stage moves are recorded as activities with old value, new value, user and role.
- **Auth done properly:** bcrypt password hashing, short-lived JWT access tokens plus refresh tokens, and role checks on the server, not only in the UI.
- **Tested against a throwaway database:** each test gets its own SQLite file, covering deals, stage moves, IC memo versions, auth and admin-only access.

## Screens

| IC memo with versions | User management |
| --- | --- |
| ![IC memo](docs/screenshots/ic-memo.png) | ![User management](docs/screenshots/users.png) |

## Architecture

```mermaid
flowchart LR
  UI["React 19 + Vite<br/>React Query, dnd-kit"] -- "JWT over REST" --> API["FastAPI routers<br/>/auth /deals /users"]
  API --> S["Services<br/>deals, IC memos, auth"]
  S --> R["Repositories"]
  R --> DB[("SQLAlchemy 2<br/>SQLite by default")]
```

## Roles

| Capability | Admin | Analyst | Partner |
| --- | :---: | :---: | :---: |
| View pipeline, deals and activity log | ✓ | ✓ | ✓ |
| Create, edit and move deals | ✓ | ✓ | ✓ |
| Write and version IC memos | ✓ | ✓ | ✓ |
| Manage users and roles | ✓ | | |

The API enforces admin-only user management. New sign-ups get the `user` role and can't open the app's pages until an admin assigns them a role. The server keeps at least one admin, so you can't remove or deactivate the last one.

## Quick start

With Docker:

```bash
make up      # API on http://localhost:8000 (docs at /docs), UI on http://localhost:5173
make seed    # optional: 8 demo deals, an IC memo, and demo analyst/partner users
```

**Demo login (local use only):** `admin@default.com` / `admin123`. The API seeds this account on startup so a fresh clone is usable. Set `SEED_DEMO_ADMIN=false` to turn it off.

Without Docker:

```bash
cd deals_processor && pip install -e ".[dev]" && uvicorn deals_processor.main:app --port 8000
cd deal-pipeline-ui && npm ci && npm run dev      # http://localhost:5173
```

The API reads `DATABASE_URL` (default `sqlite:///./deals_processor.db`). The UI reads `VITE_API_URL` (default `http://localhost:8000`).

## Tests

```bash
make test    # pytest for the API, ESLint and a type-checked build for the UI
```

CI runs the same checks on every push, and also builds both Docker images.

## Project structure

```
deals_processor/        FastAPI backend
  src/deals_processor/
    api/                routers: auth, deals, ic_memo, users, health
    services/           business logic
    repositories/       data access
    models/  schemas/   SQLAlchemy models and Pydantic schemas
    core/               config, database, security, DI container
  tests/                unit and integration tests
  scripts/seed_demo.py  demo data for a running stack
deal-pipeline-ui/       React + TypeScript frontend
docker-compose.yml      API + UI
```

## Roadmap

- PostgreSQL in docker-compose, with Alembic migrations
- Partner approval step before a deal can move to Invested
- Clear the full ruff rule set (CI currently gates on syntax errors and undefined names)

---

Built by [Kushagra Bajpai](https://kushagrabajpai.lovable.app/) · [GitHub](https://github.com/kushbajpai) · [LinkedIn](https://www.linkedin.com/in/kushbajpai/)
