# DB Migration Runbook

Updated: 2026-06-04

## 1. Purpose

This document defines how database schema changes should be handled in the
refactor workspace.

Current state:

- the baseline backend still keeps `create_tables()` for compatibility
- Alembic has now been added as the migration entry point

That means the project is in a transitional stage:

- current runtime behavior remains compatible
- future schema changes should move into migrations instead of startup table creation

---

## 2. Files Added

Migration support now lives in:

- [alembic.ini](</F:/trip-agent(重构版)/backend/alembic.ini:1>)
- [alembic/env.py](</F:/trip-agent(重构版)/backend/alembic/env.py:1>)
- [alembic/script.py.mako](</F:/trip-agent(重构版)/backend/alembic/script.py.mako:1>)
- [alembic/versions/20260604_0001_initial_schema.py](</F:/trip-agent(重构版)/backend/alembic/versions/20260604_0001_initial_schema.py:1>)

Supporting config:

- [settings.py](</F:/trip-agent(重构版)/backend/app/core/settings.py:1>)
- [requirements.txt](</F:/trip-agent(重构版)/backend/requirements.txt:1>)

---

## 3. Why The Project Still Keeps `create_tables()`

The current refactor rule is:

- preserve functionality first
- remove compatibility behaviors only after the replacement path is stable

So for now:

- startup still calls `create_tables()`
- Alembic is introduced in parallel

This avoids breaking the current baseline while the migration workflow is being established.

In a later phase, once migration usage is verified, startup table creation
should be removed from normal runtime.

---

## 4. Required Backend Env

Alembic reads the same backend env values as the app.

At minimum:

- `DB_DRIVER`
- `DB_HOST`
- `DB_PORT`
- `DB_USER`
- `DB_PASSWORD`
- `DB_NAME`

Note:

- the app uses the async DB driver for runtime
- Alembic automatically converts the URL to a sync driver for migrations

---

## 5. Install Dependencies

```powershell
cd F:\trip-agent(重构版)\backend
pip install -r requirements.txt
```

---

## 6. Run Migrations

Upgrade to latest:

```powershell
cd F:\trip-agent(重构版)\backend
alembic upgrade head
```

Show current revision:

```powershell
alembic current
```

Show history:

```powershell
alembic history
```

Downgrade one step:

```powershell
alembic downgrade -1
```

---

## 7. Create A New Migration

After changing ORM models:

```powershell
cd F:\trip-agent(重构版)\backend
alembic revision -m "describe_the_change"
```

Then edit the new version file manually.

At this stage, manual review is preferred over trying to automate everything too early.

---

## 8. Recommended Refactor Rule For Future DB Changes

From this point onward:

1. change ORM models
2. create a migration
3. review migration content
4. run upgrade locally
5. verify the affected feature
6. keep regression checklist updated if needed

Do not rely on startup auto-creation for new schema evolution once the migration
workflow is in active use.

---

## 9. Next Migration-Related Refactor Step

The next DB-related cleanup after this stage should be:

1. verify the initial migration against a clean database
2. remove dependence on startup table creation in normal environments
3. introduce repository boundaries for DB access

---

## 10. Production Update

Production startup now enforces the migration-first rule:

- set `APP_ENV=production`
- set `AUTO_CREATE_TABLES=false`
- run Alembic before starting the backend

Use the workspace script instead of calling Alembic directly:

```powershell
.\scripts\run_migrations.ps1 upgrade head
.\scripts\run_migrations.ps1 current
.\scripts\run_migrations.ps1 history
.\scripts\run_migrations.ps1 check
.\scripts\run_migrations.ps1 downgrade -1
```

See `docs/PRODUCTION_PERSISTENCE_RUNBOOK.md` for the production deployment
order.
