# Deployment Runbook

Updated: 2026-06-04

## Compose Stack

The refactor workspace includes a first production-oriented container skeleton:

- `.env.example`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `frontend/nginx.conf`
- `docker-compose.yml`

Services:

- MySQL 8.4
- FastAPI backend
- Nginx-hosted frontend

Persistent volumes:

- `mysql-data`
- `chroma-data`

## Required Secrets

Copy the root example file and replace every placeholder:

```powershell
Copy-Item .env.example .env
```

At minimum, set strong values for `DB_PASSWORD`, `MYSQL_ROOT_PASSWORD`,
`SECRET_KEY`, `API_KEY`, `AMAP_API_KEY`, and `VITE_AMAP_WEB_JS_KEY`.

For non-compose deployments, use `backend/.env.production.example` as the
backend-only reference.

## Verify Before Start

On a Docker-capable host:

```powershell
docker compose config
```

In the current local environment Docker is not installed, so this command still
needs to be run on the target server or a CI runner with Docker.

## Start

```powershell
docker compose up --build
```

The backend container runs `alembic upgrade head` before `uvicorn`.
`AUTO_CREATE_TABLES=false` is enforced in production.

Default URLs:

- frontend: `http://localhost:8080`
- backend health: `http://localhost:8000/healthz`
- frontend proxied API: `http://localhost:8080/api/healthz`

## Post-Start Checks

```powershell
Invoke-WebRequest http://localhost:8000/healthz
Invoke-WebRequest http://localhost:8080/api/healthz
```

Confirm both responses succeed and include `X-Request-ID` on backend responses.

## Migration Checks

For host-based migration verification, load the production database environment
variables first, then run:

```powershell
.\scripts\run_migrations.ps1 history
.\scripts\run_migrations.ps1 upgrade
.\scripts\run_migrations.ps1 check
```

`history` does not require database credentials. `upgrade`, `current`,
`downgrade`, and `check` require `DB_HOST`, `DB_USER`, `DB_PASSWORD`, and
`DB_NAME`.

## Notes

This is a deployment skeleton, not the final hardening layer. Before public
internet exposure, add HTTPS termination, real secret management, backup policy,
and monitoring.
