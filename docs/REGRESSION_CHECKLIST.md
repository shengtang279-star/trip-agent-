# Regression Checklist

Updated: 2026-06-04

## 1. Usage

This checklist must be used after every major refactor phase.

Rule:

- no phase is complete until the relevant regression items pass
- if a behavior changes, it must be explicitly documented
- optimization is allowed, capability reduction is not allowed

---

## 2. Global Acceptance Rules

For every refactor batch, verify all of the following:

- no original feature was silently removed
- no endpoint was broken without planned migration
- no visible user flow became worse
- no hardcoded secrets were reintroduced
- code readability and structure improved, not just moved

---

## 3. Core User Flow Checklist

## 3.1 Auth

- user can register
- existing user can log in
- invalid password is rejected correctly
- unauthorized request is rejected correctly
- password update still works
- logout still clears auth state correctly

## 3.2 Trip Generation

- user can submit destination, date range, and preferences
- `/trip` still returns itinerary data
- trip generation failure still returns understandable error feedback
- result data structure still supports frontend rendering

## 3.3 Result Page

- result page opens after trip generation
- weather tab renders
- attractions tab renders
- hotel tab renders
- map tab renders
- summary tab renders

## 3.4 Attraction Selection

- attractions can still be selected by day
- selected attractions still sync into route planning state
- removing attractions still updates the selected list correctly

## 3.5 Hotel Selection

- hotel candidates still render
- selecting a hotel still updates route planning state
- selected hotel still appears in summary-related areas

## 3.6 Route Planning

- `/route` can still be requested
- route result still includes day-level route data
- map still renders route nodes
- map still renders route polylines when available
- switching day still updates the displayed route

## 3.7 RAG

- conversation list can load
- conversation detail can load
- new conversation can be created
- conversation can be deleted
- question can be submitted
- SSE stream still updates answer incrementally
- final answer is persisted

## 3.8 Export

- export request still succeeds
- returned file is still downloadable
- PDF still contains readable core content

---

## 4. Non-Functional Checklist

## 4.1 Configuration

- no runtime secrets are hardcoded in business code
- environment variables are documented
- startup fails clearly when critical config is missing

## 4.2 Logging and Errors

- backend failures are visible in logs
- user-facing error message is still understandable
- stack traces are not leaked to frontend users in normal API responses

## 4.3 Persistence

- user data still persists correctly
- RAG conversation and messages still persist correctly
- no schema change is applied without migration tracking once migration support exists

## 4.4 Frontend Stability

- no page crashes on initial load
- empty states remain usable
- loading states remain understandable
- auth expiry handling still works

---

## 5. Phase-Oriented Checkpoints

## After Phase 0

- new workspace exists
- baseline code exists
- runbook exists
- regression checklist exists

## After Phase 1

- env-based config works
- no critical hardcoded config remains in active runtime path
- core flows still work

## After Phase 2

- migrations are usable
- auth and RAG persistence still work

## After Phase 3

- backend endpoints still behave compatibly
- service split does not break API contracts

## After Phase 4

- auth still works
- logging is clearer
- error handling is more consistent

## After Phase 5

- frontend state remains correct
- result page and RAG flows still work

## After Phase 6

- trip / route / rag still function under normal conditions
- fallback behavior is clearer under dependency failure

## After Phase 7

- app can be started via deployment-oriented workflow
- health checks work

## After Phase 8

- manual regression passes
- automated tests cover the critical path

---

## 6. Bug Classification During Refactor

Treat the following as blocking regressions:

- login or register broken
- trip generation broken
- route generation broken
- RAG flow broken
- export broken
- major response shape mismatch
- user-visible capability removed

Treat the following as non-blocking but required cleanup:

- naming inconsistency
- weak comments
- module placement improvement
- internal duplication

These still need to be fixed, but they should not be confused with critical functional breakage.
