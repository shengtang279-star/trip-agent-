# Baseline Runbook

Updated: 2026-06-04

## 1. Purpose

This document describes how the refactor workspace baseline was created and how it should be run before any real refactor begins.

The goal of this baseline is:

- preserve current project behavior in a separate workspace
- avoid modifying the original project
- establish a stable comparison point for later refactor phases

---

## 2. Source and Destination

Source project:

- `F:\智能旅行助手\helloagents-trip-planner`

Refactor workspace:

- `F:\trip-agent(重构版)`

---

## 3. What Was Copied

The following baseline content was copied into the refactor workspace:

- root `README.md`
- root `.gitignore`
- backend source from `backend_ts/app` to `backend/app`
- frontend source from `frontend_ts/src` to `frontend/src`
- frontend static assets from `frontend_ts/public` to `frontend/public`
- frontend config files:
  - `package.json`
  - `package-lock.json`
  - `vite.config.ts`
  - `tsconfig*.json`
  - `eslint.config.js`
  - `index.html`
  - `README.md`
  - `RESULT_PAGE_BUILD_GUIDE.md`
- original docs copied to `docs/legacy-project`

After baseline copy, the following refactor-only bootstrap files were added:

- `backend/requirements.txt`
- `backend/.env.example`
- `frontend/.env.example`
- centralized backend settings module under `backend/app/core/settings.py`
- centralized frontend env module under `frontend/src/config/env.ts`

---

## 4. What Was Intentionally Not Copied

The following content was excluded on purpose:

- `.git`
- backend `.env`
- frontend `.env`
- `.venv`
- `.uv-cache`
- `node_modules`
- `dist`
- local log files
- `__pycache__`
- `*.pyc`
- generated local Chroma DB files

Reason:

- do not carry secrets into the refactor workspace
- do not carry machine-specific runtime state
- do not carry build outputs or cache artifacts

---

## 5. Current Workspace Structure

```txt
F:\trip-agent(重构版)
├─ backend
├─ docs
├─ frontend
├─ infra
├─ scripts
├─ tests
├─ README.md
└─ STEP_BY_STEP_REFACTOR_PLAN.md
```

Current usage of top-level folders:

- `backend`: copied backend baseline
- `frontend`: copied frontend baseline
- `docs`: refactor docs and legacy reference docs
- `infra`: deployment and infrastructure files to be added later
- `scripts`: migration/setup/helper scripts to be added later
- `tests`: automated tests to be added later

---

## 6. Baseline Environment Notes

The current legacy project has runtime dependencies, but the backend dependency manifest is not fully formalized in the copied baseline.

That means:

- frontend can be restored from `package-lock.json`
- backend dependencies still need to be reconstructed into a standard manifest during refactor

Known runtime requirements based on the legacy project:

- Python 3.10+
- Node.js 18+ recommended
- MySQL
- AMap API key
- OpenAI-compatible API key and model config

Known backend runtime areas:

- FastAPI
- SQLAlchemy async
- aiomysql
- passlib / bcrypt
- jose
- LangChain / LangGraph
- OpenAI-compatible SDK
- ChromaDB
- reportlab

The refactor workspace now also has:

- a first-pass backend dependency manifest at `backend/requirements.txt`
- env templates for frontend and backend
- PowerShell setup/run scripts under `scripts`
- a local dev runbook under `docs/LOCAL_DEV_RUNBOOK.md`

---

## 7. Baseline Config To Recreate Manually

Since `.env` files were not copied, the following config families must be recreated manually in the refactor workspace before runtime verification:

Backend:

- database host / port / username / password / database
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `API_KEY`
- `BASE_URL`
- `MODEL_NAME`
- `AMAP_API_KEY` or `AMAP_MAPS_API_KEY`
- `EMBEDDING_MODEL` if needed

Frontend:

- backend API base URL
- AMap web JS key

Recommended setup in the refactor workspace:

- copy `backend/.env.example` to `backend/.env`
- copy `frontend/.env.example` to `frontend/.env`
- use `scripts/copy_env_examples.ps1` for initial bootstrap

---

## 8. Baseline Verification Goal

Before Phase 1 starts, the copied baseline in this new workspace should be verified against the original project behavior.

Target verification scope:

1. frontend builds and runs
2. backend starts
3. login/register still work
4. trip generation still works
5. result page still renders
6. route planning still works
7. RAG conversation flow still works
8. PDF export still works

---

## 9. Temporary Baseline Startup Guidance

These are baseline-oriented startup directions, not the final production approach.

Frontend:

```powershell
cd F:\trip-agent(重构版)\frontend
npm install
npm run dev
```

Backend:

```powershell
cd F:\trip-agent(重构版)\backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Important note:

- if backend dependencies are incomplete, Phase 0 must first add a dependency manifest before baseline verification can be completed cleanly
- the refactor workspace now has dedicated setup/run scripts, so future local startup should follow `docs/LOCAL_DEV_RUNBOOK.md`

---

## 10. Exit Criteria For Phase 0

Phase 0 baseline setup is only considered complete when:

1. the copied code is organized in the new workspace
2. excluded secrets/caches are not present
3. baseline runtime requirements are documented
4. regression checklist exists
5. there is a clear path to verify current behavior before structural refactor starts
