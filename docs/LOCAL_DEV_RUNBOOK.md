# Local Dev Runbook

Updated: 2026-06-04

## 1. Purpose

This runbook explains how to start the refactor workspace locally without
depending on the legacy project directory.

Workspace root:

- `F:\trip-agent(重构版)`

---

## 2. Prerequisites

Before starting:

- Python 3.10+
- Node.js 18+ recommended
- MySQL reachable from local machine
- valid LLM API key
- valid AMap API key

---

## 3. Bootstrap Environment Files

Run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\copy_env_examples.ps1
```

Then edit:

- `backend/.env`
- `frontend/.env`

Required backend values to fill:

- `DB_PASSWORD`
- `SECRET_KEY`
- `API_KEY`
- `AMAP_API_KEY`

Required frontend values to fill:

- `VITE_API_BASE_URL`
- `VITE_AMAP_WEB_JS_KEY`

---

## 4. Setup Backend

Run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\setup_backend.ps1
```

This will:

- create `backend/.venv` if missing
- upgrade pip
- install backend dependencies

---

## 5. Setup Frontend

Run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\setup_frontend.ps1
```

This will install frontend dependencies in `frontend/node_modules`.

---

## 6. Run Database Migration

Run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\run_migrations.ps1
```

At this stage:

- Alembic is the preferred schema entry point
- startup compatibility still keeps `create_tables()` in place

---

## 7. Start Backend

Run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\run_backend.ps1
```

Expected local backend URL:

- `http://127.0.0.1:8000`

Health endpoint:

- `http://127.0.0.1:8000/healthz`

---

## 8. Start Frontend

Run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\run_frontend.ps1
```

Expected local frontend URL:

- `http://localhost:5173`

---

## 9. Minimum Smoke Check

After both services are running:

1. Open the frontend home page.
2. Register or log in.
3. Submit one trip request.
4. Open the result page.
5. Verify `healthz` returns `{"status":"ok"}`.

If those pass, the workspace is ready for the next refactor stage.

---

## 10. Run Backend Contract Tests

After backend dependencies are installed, run:

```powershell
cd F:\trip-agent(重构版)
.\scripts\run_backend_tests.ps1
```

The test script disables startup table creation with `AUTO_CREATE_TABLES=false`
so the contract tests do not require a live database.
