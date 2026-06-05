# Refactor Progress

Updated: 2026-06-04

## Current Checkpoint

The refactor workspace has reached a stable incremental checkpoint with the
following items completed:

1. Baseline code was copied into `F:\trip-agent(重构版)` without changing the
   original project.
2. Backend and frontend configuration were centralized around environment-based
   settings.
3. Alembic migration scaffolding was added while temporarily keeping
   `create_tables()` for compatibility.
4. Local bootstrap scripts and a `/healthz` endpoint were added so the
   refactor workspace can be started independently.
5. Auth-related backend code was normalized into route, repository, and
   service layers.
6. Key auth nodes now have clearer comments and shared password security logic.
7. Trip and route core flows were further normalized so route handlers now
   delegate orchestration to services instead of mixing in `print(...)`,
   business flow, and fallback responses.
8. A lightweight backend logging entry point was added for the next phase of
   error handling and request tracing work.
9. Global backend exception handling now standardizes 401, 422, and 500
   responses without changing the original endpoint paths.
10. Auth failures now use a single unauthorized path, and runtime debug output
   in active API/agent flow was reduced in favor of logger-based messages.
11. Request-scoped observability was added with `X-Request-ID`, access logs,
    and request ID propagation into exception responses.
12. Backend API contract tests were added for health check, request ID
    propagation, unauthorized responses, and validation error responses.
13. Import-time external dependency initialization was reduced by lazy-loading
    MCP and RAG retrieval resources.
14. Backend dependencies were installed into `backend/.venv`, and backend API
    contract tests now run successfully.
15. FastAPI startup moved from deprecated `on_event` to lifespan while keeping
    the temporary `AUTO_CREATE_TABLES` compatibility behavior.
16. The legacy `hello-agents.MCPTool` path was replaced with an adapter around
    the current LangChain MCP tool flow, and `hello-agents` was removed from
    backend runtime requirements.
17. MCP AMap integration was renamed from the temporary `client1.py` module to
    `amap_client.py`, with `client1.py` left as a compatibility re-export.
18. Validation error handling no longer depends on the deprecated
    `HTTP_422_UNPROCESSABLE_ENTITY` constant while preserving the 422 status
    code.
19. Local debug entrypoints and `print(...)` usage were removed from backend
    agent and MCP modules.
20. Backend service-level tests were added for auth validation, password change
    behavior, route validation, route success assembly, and route failure
    fallback.
21. `bcrypt` was constrained to `<5` because `passlib 1.7.4` is incompatible
    with `bcrypt 5.x`.
22. AMap route segment fetching was extracted from `route_plan_service` into
    `backend/app/integrations/amap_route_client.py`.
23. Trip LLM workflow orchestration now reuses the centralized
    `app.agent.llm.get_llm()` provider factory instead of constructing
    `ChatOpenAI` directly in `llm_agent.py`.
24. Route agent output parsing and normalization were extracted into the pure
    `backend/app/agent/route_plan_normalizer.py` module, with focused tests for
    JSON parsing, numeric coercion, and frontend contract fields.
25. Trip final response assembly was extracted from `llm_agent.py` into the
    deterministic `backend/app/agent/trip_plan_builder.py` module, with tests
    covering weather defaults, hotel/attraction normalization, suggestion
    shortening, and budget totals.
26. Trip draft prompt payload construction was extracted into
    `backend/app/agent/trip_prompt_context.py`, so prompt context changes can
    be tested without invoking LangChain or an LLM provider.
27. Trip service tests now cover validation failure, agent exceptions, empty
    agent results, and the successful response path.
28. Production startup now rejects `APP_ENV=production` with
    `AUTO_CREATE_TABLES=true`, making Alembic the required production schema
    path while preserving local compatibility.
29. Migration tooling now supports `upgrade`, `downgrade`, `current`,
    `history`, and `check` actions through `scripts/run_migrations.ps1`.
30. RAG conversation persistence now has a repository boundary in
    `backend/app/repositories/rag_repository.py`, and service tests cover
    create/list/delete repository usage.
31. Production persistence documentation was added in
    `docs/PRODUCTION_PERSISTENCE_RUNBOOK.md`.
32. RAG streaming message writes, commits, and rollback now go through the RAG
    repository boundary instead of directly calling the database session in the
    service.
33. LLM provider construction now uses centralized `LLM_TIMEOUT_SECONDS` and
    `LLM_MAX_RETRIES` settings.
34. AMap route segment fetching now uses centralized timeout/retry settings and
    degrades provider HTTP failures to empty route segments instead of failing
    the whole route response.
35. Provider reliability documentation was added in
    `docs/PROVIDER_RELIABILITY_RUNBOOK.md`.
36. RAG Chroma storage is configurable through deployment environment variables:
    directory, collection name, and retrieval top-k.
37. Frontend token access and development-only logging are centralized in
    `src/utils/authToken.ts` and `src/utils/logger.ts`.
38. Frontend request error extraction is centralized in
    `src/utils/requestError.ts`, covering axios and fetch/SSE failure paths.
39. Login, registration, password change, trip generation, RAG, route planning,
    and PDF export now surface standardized failure messages where practical.
40. Login, registration, and password change flows now guard against duplicate
    submissions without changing the visible page flow.
41. Frontend routing now uses page-level lazy loading with Suspense, removing
    the prior large single-bundle production warning.
42. Frontend dependency audit was remediated with non-forced `npm audit fix`;
    `npm audit --audit-level=moderate` now reports zero vulnerabilities.
43. Deployment skeleton now includes a root `.env.example` for compose secrets
    and runtime keys.
44. Migration script now validates required database environment variables
    before database-backed Alembic actions and returns a readable PowerShell
    error instead of a Python stack trace.

## Completed Files In The Latest Step

- `backend/app/core/security.py`
- `backend/app/repositories/user_repository.py`
- `backend/app/services/user_auth_service.py`
- `backend/app/services/auth.py`
- `backend/app/services/check_data.py`
- `backend/app/api/routes/login.py`
- `backend/app/api/routes/register.py`
- `backend/app/api/routes/set_passward.py`
- `backend/app/core/logging.py`
- `backend/app/schemas/route_plan.py`
- `backend/app/services/tripservice.py`
- `backend/app/services/route_plan_service.py`
- `backend/app/api/routes/trip.py`
- `backend/app/api/routes/route_plan.py`
- `backend/app/api/routes/export_plan.py`
- `backend/app/main.py`
- `backend/app/api/exception_handlers.py`
- `backend/app/services/auth.py`
- `backend/app/agent/agent_attractions.py`
- `backend/app/agent/llm_agent.py`
- `backend/app/api/middleware.py`
- `backend/app/core/settings.py`
- `backend/.env.example`
- `backend/app/rag/retriever.py`
- `backend/app/mcp/client.py`
- `backend/app/mcp/amap_client.py`
- `backend/app/mcp/client1.py`
- `backend/app/agent/agent_attractions.py`
- `backend/app/agent/agent_hotel.py`
- `backend/app/agent/agent_route_plan.py`
- `backend/app/agent/agent_weather.py`
- `backend/app/agent/llm_agent.py`
- `backend/requirements.txt`
- `tests/backend/test_api_contracts.py`
- `scripts/run_backend_tests.ps1`
- backend agent and MCP modules no longer match `if __name__ ==`,
  `async def main(`, or `print(`
- `tests/backend/conftest.py`
- `tests/backend/test_auth_service.py`
- `tests/backend/test_route_plan_service.py`
- `backend/app/integrations/__init__.py`
- `backend/app/integrations/amap_route_client.py`
- `backend/app/services/route_plan_service.py`
- `backend/app/agent/llm_agent.py`
- `backend/app/agent/agent_route_plan.py`
- `backend/app/agent/route_plan_normalizer.py`
- `tests/backend/test_route_plan_normalizer.py`
- `backend/app/agent/trip_plan_builder.py`
- `tests/backend/test_trip_plan_builder.py`
- `backend/app/agent/trip_prompt_context.py`
- `tests/backend/test_trip_prompt_context.py`
- `tests/backend/test_trip_service.py`
- `backend/app/core/settings.py`
- `backend/app/main.py`
- `backend/.env.example`
- `backend/.env.production.example`
- `scripts/run_migrations.ps1`
- `backend/app/repositories/rag_repository.py`
- `backend/app/services/rag_service.py`
- `tests/backend/test_startup_settings.py`
- `tests/backend/test_rag_service.py`
- `docs/PRODUCTION_PERSISTENCE_RUNBOOK.md`
- `docs/DB_MIGRATION_RUNBOOK.md`
- `backend/app/agent/llm.py`
- `backend/app/integrations/amap_route_client.py`
- `tests/backend/test_provider_reliability.py`
- `docs/PROVIDER_RELIABILITY_RUNBOOK.md`
- `frontend/src/utils/requestError.ts`
- `frontend/src/service/request.ts`
- `frontend/src/pages/login/index.tsx`
- `frontend/src/pages/homepage/HomePage.tsx`
- `frontend/src/pages/homepage/safeCenter/index.tsx`
- `frontend/src/pages/homepage/rag/index.tsx`
- `frontend/src/pages/resultpage/ResultPage.tsx`
- `frontend/src/pages/resultpage/map/index.tsx`
- `frontend/src/router/index.tsx`
- `frontend/package.json`
- `frontend/package-lock.json`
- `.env.example`
- `scripts/run_migrations.ps1`
- `docs/NEXT_REFACTOR_EXECUTION_PLAN.md`
- `docs/REFACTOR_PROGRESS.md`

## Verification Status

The latest backend refactor checkpoint passed:

- `python -m compileall backend/app`
- `python -m compileall tests`
- `python -m compileall backend/app tests`
- `scripts/run_backend_tests.ps1`
- `scripts/run_migrations.ps1 history`

Backend contract test result:

- 35 passed
- 1 warning

Migration script smoke result:

- `scripts/run_migrations.ps1 history` passed and listed
  `20260604_0001 (head)`
- `scripts/run_migrations.ps1 check` now fails early in this local environment
  with a readable missing-variable message because no real database environment
  variables are loaded.

Frontend verification passed:

- `npm run lint`
- `npm run build`
- `npm audit --audit-level=moderate`
- audit result: `0 vulnerabilities`
- production build now emits page-level chunks instead of one oversized app
  chunk.

Warnings to address in later cleanup:

- FastAPI TestClient warns about Starlette's `httpx` compatibility path.
- Docker is not installed on this machine, so `docker compose config` and image
  build smoke tests still need to be run on a Docker-capable host.

End-to-end runtime verification is still required once environment variables
and database access are available.

Request-level smoke verification should include:

1. call `/healthz`
2. confirm the response includes `X-Request-ID`
3. confirm the backend log line contains the same `request_id`
4. call an authenticated endpoint without a token and confirm the 401 response
   still includes `X-Request-ID`

Remaining `print(...)` usage under `backend/app` is now limited to local
debugging entrypoints such as `if __name__ == "__main__"` blocks and MCP
inspection helpers.

## Next Recommended Step

Continue according to `docs/NEXT_REFACTOR_EXECUTION_PLAN.md`.

Immediate priority:

1. run Alembic upgrade/current/check against a clean MySQL database with real
   production-style environment variables
2. run `docker compose config` and image build smoke tests on a Docker-capable
   host
3. add real trip-history persistence only after migration verification is done

## Constraints To Keep

- do not modify `F:\智能旅行助手\helloagents-trip-planner`
- keep endpoint paths and core behavior stable
- add comments only at important logic nodes
- prefer small checkpoints over broad rewrites
