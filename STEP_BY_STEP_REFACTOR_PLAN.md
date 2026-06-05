# Step-by-Step Refactor Plan

Updated: 2026-06-04

## 1. Core Rules

This refactor will follow these hard rules:

1. The current project at `F:\智能旅行助手\helloagents-trip-planner` must remain unchanged.
2. All refactor code must be written under `F:\trip-agent(重构版)`.
3. Refactor is incremental, not a one-shot rewrite.
4. Existing functionality must not regress.
5. Performance, stability, maintainability, and deployment readiness may improve, but capability must not be reduced.
6. The refactored codebase must be more standardized than the current codebase.

---

## 2. Refactor Goal

The target is to build a production-grade version of the current project while preserving the current product capability:

- login / register
- trip generation
- result page display
- attraction selection
- hotel selection
- route planning and map rendering
- RAG assistant
- PDF export

The new codebase should be:

- easier to deploy
- easier to test
- easier to operate
- safer in production
- clearer in structure and naming

---

## 3. Workspace Strategy

The refactor workspace should be treated as a new delivery line.

Recommended structure under `F:\trip-agent(重构版)`:

```txt
F:\trip-agent(重构版)
├─ docs
├─ frontend
├─ backend
├─ infra
├─ scripts
└─ tests
```

Important:

- do not modify the existing repo in place
- copy or migrate code into the new directory in controlled phases
- only move one concern at a time

---

## 4. Execution Strategy

The refactor should be executed in 8 phases.

Each phase has:

- target
- scope
- expected output
- regression requirement

Do not start the next phase before the current one reaches a stable checkpoint.

---

## 5. Phase 0: Freeze Baseline and Build New Workspace

## Target

Create a safe refactor starting point without touching the current project.

## Tasks

1. Create clean directory structure in `F:\trip-agent(重构版)`.
2. Copy the current project into the new workspace as the baseline source.
3. Record baseline behavior before any refactor:
   - login flow
   - trip generation
   - route generation
   - RAG flow
   - export flow
4. Write down environment requirements:
   - database
   - AMAP keys
   - LLM keys
   - frontend env
5. Define a regression checklist.

## Output

- new workspace initialized
- original project untouched
- baseline behavior documented

## Regression requirement

- copied baseline in the new directory must still run before any structural refactor begins

---

## 6. Phase 1: Configuration and Environment Standardization

## Target

Remove hardcoded runtime assumptions and make the new project environment-driven.

## Scope

- backend config
- frontend API config
- secrets handling
- environment examples

## Tasks

1. Centralize backend settings:
   - DB config
   - JWT config
   - AMAP config
   - LLM config
   - RAG config
2. Remove hardcoded values from code.
3. Centralize frontend environment config:
   - API base URL
   - map key
4. Add `.env.example`.
5. Add startup validation for required variables.

## Output

- standardized config system
- clearer dev/staging/prod separation

## Regression requirement

- all original core flows still work with env-based config

---

## 7. Phase 2: Database and Persistence Refactor

## Target

Make persistence production-safe.

## Scope

- DB engine setup
- ORM layout
- migrations
- persistence boundaries

## Tasks

1. Introduce migration management with Alembic.
2. Replace startup schema creation as the production mechanism.
3. Normalize ORM model placement.
4. Split repository responsibilities:
   - user repository
   - RAG repository
   - trip history repository
5. Prepare future persistence for:
   - trip history
   - export records
   - user profile

## Output

- migration-driven schema management
- clearer DB access structure

## Regression requirement

- login, register, password update, RAG conversation persistence still work

---

## 8. Phase 3: Backend Architecture Split

## Target

Reduce backend coupling without changing product behavior.

## Scope

- API layer
- service layer
- domain models
- integrations

## Tasks

1. Split route handlers from business logic more cleanly.
2. Refactor large mixed files into focused modules.
3. Separate:
   - request validation
   - business use case orchestration
   - external API integration
   - response assembly
4. Normalize error handling and response shape.
5. Standardize naming and module layout.

## Output

- backend becomes easier to test and maintain

## Regression requirement

- API contract must remain compatible unless explicitly versioned
- `/trip`, `/route`, `/rag`, `/export`, `/login`, `/register` behavior must not break

---

## 9. Phase 4: Auth, Security, and Logging Hardening

## Target

Make the backend production-safe from an operational and security perspective.

## Scope

- auth flow
- token lifecycle
- logging
- error handling
- rate limiting

## Tasks

1. Standardize auth middleware and unauthorized responses.
2. Review token strategy for production.
3. Add structured logging.
4. Add request ID tracing.
5. Add global exception handling.
6. Add basic rate limits for critical endpoints.
7. Clean up CORS for production config.

## Output

- safer API behavior
- production debugging becomes realistic

## Regression requirement

- existing login-protected flows must still work end-to-end

---

## 10. Phase 5: Frontend Structure and State Refactor

## Target

Keep the current UI capability, but make the code easier to maintain and safer to evolve.

## Scope

- route-level pages
- feature boundaries
- state shape
- request layer

## Tasks

1. Remove development-only state assumptions and embedded demo data.
2. Separate:
   - server data
   - user selections
   - local UI state
3. Standardize API request handling and error UI.
4. Normalize component and file naming.
5. Make account and history pages ready for real data.

## Output

- cleaner frontend architecture
- more predictable state updates

## Regression requirement

- page flow and visible product behavior must remain equivalent or better

---

## 11. Phase 6: AI / RAG / Route Reliability Refactor

## Target

Keep current AI features while making them safer and more controllable in production.

## Scope

- LLM usage
- route planning
- RAG retrieval
- external dependency reliability

## Tasks

1. Standardize timeout, retry, and fallback behavior.
2. Clarify responsibility boundaries:
   - deterministic code
   - LLM-generated logic
   - external provider data
3. Add better handling for third-party failures.
4. Prepare usage metrics:
   - latency
   - token cost
   - failure rate
5. Re-evaluate Chroma local storage strategy for deployment.

## Output

- more stable AI-related behavior
- lower operational uncertainty

## Regression requirement

- trip generation, route planning, and RAG behavior must remain available

---

## 12. Phase 7: Deployment and Operations

## Target

Make the refactored project deployable and operable on a real server.

## Scope

- containerization
- startup commands
- reverse proxy
- health checks
- CI/CD preparation

## Tasks

1. Add Dockerfiles for frontend and backend.
2. Define deployment topology.
3. Add health check endpoints.
4. Add deployment scripts or compose files.
5. Define migration execution flow during deploy.
6. Document required production services:
   - MySQL
   - Redis if introduced
   - object storage if needed
   - reverse proxy

## Output

- deployment-ready project skeleton

## Regression requirement

- deployed environment must match local functional behavior

---

## 13. Phase 8: Testing, Regression Protection, and Final Stabilization

## Target

Turn the refactored code into a safe release candidate.

## Scope

- automated tests
- regression checklist
- release readiness

## Tasks

1. Add backend automated tests for core APIs.
2. Add frontend tests for critical flows.
3. Build a regression checklist for manual verification.
4. Add smoke test procedure for deployment.
5. Freeze interfaces before release.

## Output

- production candidate with measurable confidence

## Regression requirement

- no release without passing regression checklist

---

## 14. What Not To Do

The following mistakes should be avoided:

1. Do not rewrite frontend and backend at the same time without a stable checkpoint.
2. Do not redesign APIs and UI behavior in the same phase.
3. Do not optimize prompts before fixing configuration, persistence, and architecture.
4. Do not move code into a new directory without first confirming the copied baseline still runs.
5. Do not use refactor as an excuse to silently remove current functionality.

---

## 15. First Concrete Execution Order

This is the exact recommended next order:

1. initialize new workspace structure
2. copy current project into the new workspace
3. verify the copied baseline runs
4. refactor config first
5. introduce migration support
6. split backend structure gradually
7. clean frontend state gradually
8. add deployment skeleton
9. add tests and regression protection

This keeps risk under control and avoids a big-bang rewrite.

---

## 16. Acceptance Standard for Each Phase

Each phase should only be considered complete when:

1. the targeted files are reorganized and standardized
2. the main related feature still works
3. no capability has been removed
4. logs and errors remain understandable
5. the next phase has a stable base to build on

---

## 17. Immediate Next Step

The next actual implementation step should be:

### Start Phase 0

1. create new project skeleton in `F:\trip-agent(重构版)`
2. copy current project into it
3. document baseline run steps
4. create regression checklist

Only after that should the first real refactor begin.
