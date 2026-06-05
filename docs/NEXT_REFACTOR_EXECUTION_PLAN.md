# Next Refactor Execution Plan

Updated: 2026-06-04

## Execution Rules

1. Keep all changes inside `F:\trip-agent(重构版)`.
2. Preserve current product behavior and endpoint paths unless a migration is
   explicitly documented.
3. Add or update tests before risky structural changes.
4. Keep each checkpoint runnable with `scripts/run_backend_tests.ps1`.
5. Prefer small backend slices before frontend and deployment work.

## Checkpoint A: Backend Contract Protection

Goal: make further backend refactor safer.

Tasks:

1. Add service-level tests for auth validation and password flows.
2. Add route response assembly tests for route planning validation/fallback.
3. Add focused tests around request ID and standardized errors when behavior
   changes.

Acceptance:

- backend tests pass
- no endpoint path changes
- no database or external API required for these tests

## Checkpoint B: Backend Core Split

Goal: reduce coupling in trip, route, and AI orchestration.

Tasks:

1. Split AI provider construction from workflow orchestration.
2. Extract route segment fetching into an integration module.
3. Extract deterministic response normalization into pure functions.
4. Keep LLM prompts and external provider calls isolated from route handlers.

Current status:

- done: centralized route/trip LLM provider construction through
  `app.agent.llm.get_llm()`
- done: extracted AMap route segment fetching into
  `app.integrations.amap_route_client`
- done: extracted route response parsing/normalization into
  `app.agent.route_plan_normalizer`
- done: extracted trip final response assembly into
  `app.agent.trip_plan_builder`
- done: extracted trip draft prompt payload preparation into
  `app.agent.trip_prompt_context`
- done: added trip service contract tests for validation, provider failure,
  empty result, and success behavior
- done: current trip/route orchestration boundary is stable enough for
  production-readiness verification

Acceptance:

- `/trip` and `/route` response shapes remain compatible
- backend tests pass
- code paths avoid import-time external dependency initialization

## Checkpoint C: Persistence Hardening

Goal: move persistence closer to production behavior.

Tasks:

1. Make Alembic the documented schema entry point.
2. Keep `AUTO_CREATE_TABLES` only as local compatibility.
3. Add repositories for RAG persistence and future trip history.
4. Add migration verification notes for deployment.

Acceptance:

- migrations can run from scripts
- startup behavior is documented for local and production
- auth and RAG persistence behavior remains compatible

Current status:

- done: production startup rejects `AUTO_CREATE_TABLES=true`
- done: production env example added with migration-first settings
- done: migration script supports upgrade/downgrade/current/history/check
- done: RAG conversation repository boundary added for create/list/load/delete
- done: migration script now fails early with a readable message when required
  database environment variables are missing
- done: RAG streaming writes, commits, and rollbacks go through the repository
  boundary
- next: verify migrations against a real clean MySQL database, then continue
  repository extraction for future trip history

## Checkpoint D: Frontend Request And State Cleanup

Goal: make frontend behavior easier to maintain without changing UX.

Tasks:

1. Centralize token access and unauthorized handling.
2. Remove production-facing `console.log` calls.
3. Standardize request error UI for trip, route, RAG, and export flows.
4. Split server data, user selections, and UI-only state where risk is low.

Acceptance:

- visible page flow remains equivalent or better
- frontend build passes
- no API contract drift

Current status:

- done: token access is centralized in `src/utils/authToken.ts`
- done: production-facing `console.*` calls are isolated behind
  `src/utils/logger.ts`
- done: request/fetch error message extraction is centralized in
  `src/utils/requestError.ts`
- done: login, register, trip generation, password change, RAG, route, and PDF
  export failure paths use standardized error extraction where practical
- done: login/register/password-change submit buttons are guarded against
  duplicate submissions
- done: route-level lazy loading splits the frontend bundle into page chunks
- done: frontend audit reports `0 vulnerabilities`
- next: split larger result-page subcomponents further only if runtime profiling
  shows it is needed

## Checkpoint E: AI Reliability

Goal: make AI and external-provider features safer in production.

Tasks:

1. Add explicit timeouts and retry policy documentation for LLM and AMap calls.
2. Add fallback responses for provider failures.
3. Add latency and failure logs around AI-heavy operations.
4. Revisit local Chroma storage strategy for server deployment.

Acceptance:

- trip, route, and RAG stay available on provider failure paths
- logs contain enough context to debug failures
- tests cover deterministic fallbacks where practical

Current status:

- done: centralized LLM timeout and retry settings
- done: centralized AMap timeout/retry settings
- done: AMap route segment provider failures degrade to empty segments
- done: provider reliability tests cover LLM configuration and AMap fallback
- done: latency/failure logs exist around trip draft LLM, route agent, RAG LLM
  streaming, and AMap route segment calls
- done: RAG Chroma directory, collection, and top-k are environment-driven for
  deployment
- next: validate provider behavior with real server secrets and monitoring

## Checkpoint F: Deployment Skeleton

Goal: prepare for server deployment.

Tasks:

1. Add backend Dockerfile.
2. Add frontend Dockerfile.
3. Add compose file for backend, frontend, MySQL, and reverse proxy.
4. Document production environment variables and migration flow.
5. Add CI-friendly commands for backend tests and frontend build.

Acceptance:

- local container build path is documented
- migration order is explicit
- health endpoint is usable as a deployment probe

Current status:

- done: backend Dockerfile runs Alembic before Uvicorn
- done: frontend Dockerfile builds static assets and serves through Nginx
- done: compose skeleton includes MySQL, backend, frontend, and persistent
  Chroma/MySQL volumes
- done: root `.env.example` documents compose-level secrets
- blocked locally: Docker is not installed on this machine, so compose config
  and image build smoke tests must be run on a Docker-capable host

## Current Immediate Order

1. Checkpoint A: completed for the current backend contract surface
2. Checkpoint B: completed for the current trip/route orchestration boundary
3. Checkpoint C: mostly complete, pending real clean MySQL migration verification
4. Checkpoint D: completed for current request/error-state and bundle baseline
5. Checkpoint E: completed for deterministic timeout/retry/fallback/logging baseline
6. Checkpoint F: skeleton complete, pending Docker-capable host verification
