# ARTH Project Management Platform

A lightweight Jira/Trello-inspired project management application built with FastAPI, React, PostgreSQL, SQLAlchemy, and Docker.

## Features

- JWT registration, login, logout, and protected APIs
- Project creation, updates, deletion, and member management
- Project cards showing owners, member/task counts, and creation dates
- Task creation, assignment, updates, deletion, search, filtering, and server-side pagination
- Dedicated task detail pages with policy-appropriate edit, status, and delete actions
- Centralized PBAC with project and task policies
- Dashboard statistics scoped to visible projects
- Responsive React interface
- Alembic migrations and Docker Compose startup

## Architecture

- `backend/app/routers`: REST endpoint definitions
- `backend/app/models`: SQLAlchemy entities
- `backend/app/authorization`: centralized policy engine and policies
- `backend/app/schemas`: Pydantic request/response validation
- `frontend/src`: React pages, context, components, and API integration

## PBAC decisions

All protected operations call `authorize(user, action, resource)`. Mandatory policies are:

1. Project visibility requires project membership.
2. Project updates and deletion require ownership.
3. Task creation requires project membership.
4. Task updates require task creation or assignment.
5. Task deletion requires Todo status and project ownership.
6. Completion requires an assignee plus a non-empty title and description.
7. Membership management requires project ownership.

The project owner is created as a project member automatically.

## Running with Docker

Create environment files optionally, then run:

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Swagger: http://localhost:8000/docs
- Backend: http://localhost:8000

Docker Compose applies Alembic migrations before starting FastAPI.

## Local backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

The default local database URL in the sample uses SQLite. Set `DATABASE_URL` to PostgreSQL for production.

## Local frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` to `http://localhost:8000/api` when running outside Docker.

## Tests

```bash
cd backend
pytest -q
```

The tests cover registration/login, project visibility, project update authorization, task creation, task updates, task deletion, completion, and filtering.

## Environment variables

Backend:

- `DATABASE_URL`
- `SECRET_KEY`
- `JWT_ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `CORS_ALLOWED_ORIGINS`
- `ENVIRONMENT`

Frontend:

- `VITE_API_BASE_URL`

Docker Compose also uses `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_PORT`.

## Assumptions and trade-offs

- Logout clears frontend JWT state because the assignment implementation uses short-lived stateless bearer tokens.
- Owners are members and may add/remove other members.
- Assignees must be project members.
- Removing a member clears that member's assignments; tasks themselves remain.
- Deleting a project cascades its memberships and tasks.
- Active projects contain at least one non-Completed task.
- Pending tasks are tasks whose status is not Completed.
- Task completion requires an assignee and non-empty title and description.
