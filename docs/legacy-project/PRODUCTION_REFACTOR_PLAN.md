# Production Refactor Plan

Updated: 2026-06-04

## 1. Objective

This document defines a practical refactor path for turning the current trip planner project from an MVP into a production-ready system.

The target is not only "deployable", but also:

- secure enough for internet-facing use
- maintainable under ongoing feature development
- observable in production
- stable under third-party dependency failures
- easy to operate on a real server

Additional hard constraints for this refactor:

- functional behavior must not regress during refactor
- performance, stability, and maintainability may improve, but user-visible capability must not be reduced
- code quality after refactor must be more standardized than the current codebase
- existing non-standard naming, structure, and error-handling patterns should be normalized incrementally during refactor

This plan is based on the current repository structure:

- frontend: `frontend_ts`
- backend: `backend_ts`
- main backend framework: FastAPI
- main frontend framework: React + Vite + TypeScript
- database: MySQL via SQLAlchemy async ORM
- AI layer: LangChain / LangGraph / OpenAI-compatible APIs / AMap MCP
- RAG: local knowledge files + ChromaDB

---

## 2. Current Project Status

The project already has a complete main flow:

1. user login/register
2. user submits travel preferences
3. backend generates itinerary data
4. frontend displays weather / attractions / hotel / map / summary
5. user can re-select attractions and hotel
6. frontend requests route planning
7. backend returns route segments with real map polyline
8. user can use RAG assistant and export PDF

This means the project is no longer a prototype shell. It already has a usable business skeleton.

However, it is still in MVP state, not production state.

---

## 3. Main Problems That Block Production

## 3.1 Security and Configuration

Current risks:

- database credentials are hardcoded in backend code
- frontend API base URL is hardcoded
- some pages contain hardcoded user information
- token is stored in `localStorage`
- there is no full production-grade secrets strategy

Impact:

- cannot safely deploy to real servers
- difficult to separate dev / staging / prod environments
- higher risk of credential leakage

## 3.2 Database and Schema Management

Current risks:

- table creation relies on startup behavior
- no migration system is in place
- schema evolution is not controlled

Impact:

- unsafe database changes
- difficult rollback
- high deployment risk

## 3.3 Backend Architecture Coupling

Current risks:

- orchestration, model calling, external data fetching, parsing, and response assembly are mixed in large service files
- route and trip flows are not yet separated into stable domain layers
- error handling is inconsistent

Impact:

- hard to test
- hard to debug
- easy to introduce regression during feature changes

## 3.4 Frontend State and API Coupling

Current risks:

- initial mock data still exists in state initialization
- view state and domain state are partially mixed
- some account/history pages are still UI shells

Impact:

- unclear source of truth
- hard to reason about rendering bugs
- difficult to support persistence and real user data

## 3.5 AI and Third-Party Dependency Reliability

Current risks:

- heavy reliance on AMap, MCP, LLM, embeddings, and Chroma
- retry/timeout/degrade behavior is not consistently standardized
- long-running requests are still handled as direct HTTP request-response

Impact:

- fragile user experience when external services fail
- unpredictable latency
- weak production stability

## 3.6 Observability and Operations

Current risks:

- `print`-style debugging still exists
- no request ID tracing
- no structured metrics and alerts
- no clear deployment topology in repo

Impact:

- hard to locate production failures
- hard to monitor performance and cost
- difficult server operations

---

## 4. Refactor Principles

The refactor should follow these principles:

1. stabilize the foundation before expanding features
2. reduce hidden coupling before rewriting behavior
3. define stable contracts before optimizing UI
4. separate domain logic from orchestration logic
5. make deployment and rollback first-class concerns
6. prefer measurable progress over big-bang rewrites
7. preserve existing functional behavior unless there is explicit product approval for change
8. any optimization must be additive, not capability-reducing
9. use refactor to improve code standardization, not just move files around

The recommended strategy is incremental refactor, not full rewrite.

---

## 4.1 Refactor Guardrails

The following guardrails must be respected throughout the refactor:

### Functional guardrails

- existing main flows must continue to work:
  - login/register
  - trip generation
  - result page display
  - attraction selection
  - hotel selection
  - route generation and map rendering
  - RAG conversation flow
  - PDF export
- if behavior changes are unavoidable, they must be documented and explicitly approved
- for each refactor batch, regression scope must be identified before code changes

### Performance guardrails

- refactor may improve latency, reliability, and resource usage
- refactor must not introduce slower critical-path behavior without a clear technical reason
- external API calls, LLM calls, and route generation must be measured before and after major refactors where possible

### Code quality guardrails

- naming should become clearer and more consistent
- mixed responsibilities inside large files should be reduced
- duplicated logic should be extracted where appropriate
- error handling should be explicit and consistent
- configuration access should be centralized
- comments should explain non-obvious logic, not restate trivial code
- new code should follow a stricter standard than the legacy code around it

### Incremental normalization rule

The current project contains non-standard patterns in naming, structure, and formatting.
The refactor should gradually normalize these areas, including:

- clearer module boundaries
- more consistent variable and function naming
- reduced hardcoded values
- cleaner API contracts
- more predictable state management

The goal is not cosmetic cleanup only.
The goal is to make the codebase easier to read, test, extend, and deploy without breaking existing behavior.

---

## 5. Target Architecture

## 5.1 Backend Target Layers

Recommended backend structure:

- `api`
  - HTTP layer only
  - request validation
  - response mapping
  - auth dependency injection
- `services`
  - business use cases
  - orchestrates domain operations
- `domain`
  - core business models
  - business rules
  - stable output contracts
- `repositories`
  - database access
  - conversation storage
  - trip persistence
- `integrations`
  - AMap REST
  - MCP tool access
  - LLM provider
  - embeddings / vector store
- `infra`
  - config
  - logging
  - db engine / session
  - cache / queue / monitoring utilities

## 5.2 Frontend Target Layers

Recommended frontend structure:

- `pages`
  - route-level pages only
- `features`
  - trip planning
  - route planning
  - auth
  - rag
  - export
- `entities`
  - trip
  - route
  - user
  - conversation
- `shared`
  - request client
  - UI primitives
  - helpers
  - config

The frontend should have clear separation between:

- server data state
- user editing state
- UI-only local state

---

## 6. Refactor Roadmap

## P0: Foundation Hardening

Goal: make the project safe to run in real environments.

### P0.1 Configuration System

Tasks:

- introduce centralized settings management for backend
- move DB / JWT / API keys / model configs to env-based settings
- add startup validation for required env vars
- add `.env.example` for backend and frontend
- remove hardcoded email/account placeholders from core flows

Expected result:

- one source of truth for runtime configuration
- clean separation of dev / staging / prod

### P0.2 Database Migration

Tasks:

- introduce Alembic
- generate initial migration from current ORM models
- stop relying on `create_all()` as the production schema mechanism
- define migration workflow for deploy and rollback

Expected result:

- controlled schema evolution
- deploy-safe DB changes

### P0.3 Security Baseline

Tasks:

- review auth flow and token lifecycle
- evaluate migration from localStorage token to cookie-based auth or access+refresh token strategy
- standardize unauthorized responses
- add basic rate limiting for auth and AI-heavy endpoints
- audit CORS settings for production domains

Expected result:

- safer auth behavior
- reduced abuse risk

### P0.4 Logging and Error Handling

Tasks:

- replace `print` with structured logger
- add request ID middleware
- add global exception handling
- standardize API error response shape
- separate user-facing error messages from internal error details

Expected result:

- better production debugging
- better monitoring integration

### P0.5 Deployment Skeleton

Tasks:

- add backend Dockerfile
- add frontend Dockerfile
- define production startup commands
- add health check endpoints
- define reverse proxy expectations

Expected result:

- repo becomes deployable in a repeatable way

---

## P1: Business Architecture Refactor

Goal: make the core codebase maintainable.

### P1.1 Domain Contract Stabilization

Tasks:

- formalize stable contracts for:
  - trip generation response
  - route planning response
  - rag conversation/message models
  - export payload
- align frontend and backend naming where possible
- remove implicit field assumptions

Expected result:

- fewer frontend-backend mismatches
- easier refactor later

### P1.2 Backend Service Split

Tasks:

- split itinerary generation flow into:
  - input validation
  - external data fetch
  - LLM prompt assembly
  - LLM response parsing
  - final response assembly
- isolate RAG persistence from streaming logic
- wrap AMap and MCP access behind clear integration interfaces

Expected result:

- smaller files
- easier unit testing
- lower coupling

### P1.3 Persist Real Business Data

Tasks:

- add persistent trip history storage
- store generated trip plans
- store user final attraction/hotel selections if required by product
- store export records and operation logs if needed

Expected result:

- history page can use real data
- operations become traceable

### P1.4 Frontend State Refactor

Tasks:

- remove embedded demo/mock initialization from production state
- separate:
  - backend original trip data
  - user modified route planning data
  - UI-only view state
- standardize loading / empty / error state handling

Expected result:

- cleaner rendering logic
- fewer hidden state bugs

### P1.5 Automated Tests

Tasks:

- add backend tests for:
  - auth
  - trip API
  - route API
  - rag APIs
  - export API
- add frontend tests for:
  - login flow
  - trip submit flow
  - route selection logic
  - RAG streaming state updates

Expected result:

- safer iteration speed

---

## P2: Production Optimization

Goal: make the system robust under real traffic and external failure.

### P2.1 Long-Running Task Strategy

Tasks:

- evaluate background job architecture for:
  - trip generation
  - PDF export
  - heavy RAG workflows
- consider Redis + worker queue
- keep SSE only where it improves UX and is operationally manageable

Expected result:

- fewer request timeout risks
- better user experience for heavy jobs

### P2.2 Caching and Degradation

Tasks:

- cache weather / route / attraction detail where appropriate
- define fallback behavior when:
  - AMap fails
  - LLM fails
  - embedding service fails
  - vector search fails
- define partial-result strategies instead of all-or-nothing failure

Expected result:

- better availability
- lower cost

### P2.3 Cost and Performance Control

Tasks:

- record token usage and latency by model call
- track embedding usage
- identify expensive endpoints
- define caching and batching strategies

Expected result:

- measurable AI cost profile
- better scaling decisions

### P2.4 Observability and Alerting

Tasks:

- expose metrics for:
  - request count
  - error rate
  - latency
  - queue depth
  - LLM token usage
  - route planning failures
- integrate log aggregation and alerting

Expected result:

- real operational visibility

---

## 7. Module-Specific Refactor Notes

## 7.1 Auth Module

Must improve:

- token storage strategy
- password update flow
- auth failure response consistency
- user profile retrieval endpoint

Suggested additions:

- `/user/me`
- refresh token strategy
- login attempt rate limits

## 7.2 Trip Generation Module

Current issue:

- itinerary generation mixes real fetch, LLM generation, and deterministic assembly

Refactor direction:

- external data fetch should produce normalized raw input
- LLM should generate planning suggestions and structured intent
- code should assemble final stable response
- route/day budgeting should be deterministic where possible

## 7.3 Route Planning Module

Current issue:

- transportation preference is not fully reflected end-to-end
- route planning depends heavily on immediate external availability

Refactor direction:

- make transportation mode an explicit domain input
- standardize route fallback when polyline is unavailable
- cache route segments if user repeats the same selection

## 7.4 RAG Module

Current issue:

- local Chroma is acceptable for single-node development, but deployment topology is not yet clearly defined

Refactor direction:

- decide whether RAG remains single-node local storage or moves to shared vector infrastructure
- version knowledge ingestion workflow
- define rebuild process for embeddings
- make SSE behavior production-friendly through proxy config

## 7.5 Export Module

Current issue:

- export is synchronous and server-side only

Refactor direction:

- define whether export remains inline or becomes background task
- add export history if product needs auditability
- improve failure reporting

---

## 8. Deployment Target Recommendation

Recommended first production topology:

- `Nginx`
- `frontend static app`
- `FastAPI app`
- `MySQL`
- `Redis`
- `background worker`

Optional depending on scale:

- separate vector store service
- object storage for exported PDF files
- centralized log system

Deployment recommendations:

- containerize frontend and backend
- separate config by environment
- run DB migrations during deployment pipeline
- add readiness and liveness checks
- define rollback steps before first release

---

## 9. Delivery Order

Recommended execution order:

1. config refactor
2. DB migration support
3. logging + exception handling
4. Docker/deployment skeleton
5. auth hardening
6. backend layer split
7. frontend state cleanup
8. trip history persistence
9. test coverage baseline
10. async task / caching / monitoring optimization

Do not start with visual refactor or prompt tuning before steps 1-4 are complete.

---

## 10. Definition of Done

The project can be considered production-ready only when all of the following are true:

- no secrets are hardcoded in source code
- database schema is migration-driven
- backend has structured logs and global error handling
- frontend and backend use stable contracts
- core APIs have automated tests
- deployment is containerized and documented
- external service failures have fallback behavior
- auth flow is production-safe
- trip history and core user data use real persistence
- basic monitoring and alerting exist

---

## 11. Suggested Immediate Next Step

The next practical move is:

### Phase 1 kickoff

Start with a "foundation hardening" branch and implement only:

1. centralized backend settings
2. frontend env-based API config
3. Alembic setup
4. structured logging
5. Docker skeleton

This is the minimum refactor batch that turns the project from local-demo-first into deploy-first.
