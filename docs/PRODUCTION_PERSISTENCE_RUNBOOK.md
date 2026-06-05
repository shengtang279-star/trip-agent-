# Production Persistence Runbook

Updated: 2026-06-04

## Rules

Production schema changes must go through Alembic. Do not rely on FastAPI
startup table creation outside local development.

Required production settings:

- `APP_ENV=production`
- `AUTO_CREATE_TABLES=false`
- `DB_ECHO=false`
- `DB_PASSWORD` set to a non-empty secret

The backend now fails fast if `APP_ENV=production` and
`AUTO_CREATE_TABLES=true`.

## Migration Commands

Run all commands from the refactor workspace root:

```powershell
.\scripts\run_migrations.ps1 upgrade head
```

Other supported commands:

```powershell
.\scripts\run_migrations.ps1 current
.\scripts\run_migrations.ps1 history
.\scripts\run_migrations.ps1 check
.\scripts\run_migrations.ps1 downgrade -1
```

## Deployment Order

1. Fill `backend/.env` from `backend/.env.production.example`.
2. Install backend dependencies.
3. Run `.\scripts\run_migrations.ps1 upgrade head`.
4. Start the backend.
5. Verify `/healthz`.

## Local Compatibility

Local development may keep `AUTO_CREATE_TABLES=true` while the refactor is in
transition. New production schema changes should still be added as Alembic
migrations first.
