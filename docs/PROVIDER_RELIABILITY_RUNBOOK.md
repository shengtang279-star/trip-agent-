# Provider Reliability Runbook

Updated: 2026-06-04

## Current Policy

External providers should not crash an entire user-facing flow when a
deterministic fallback is available.

Current backend behavior:

- LLM client construction uses centralized timeout/retry settings.
- AMap route segment requests use centralized timeout/retry settings.
- AMap HTTP failures degrade to an empty route segment instead of throwing
  through the whole route response.

## Environment Variables

LLM:

- `LLM_TIMEOUT_SECONDS`
- `LLM_MAX_RETRIES`

AMap:

- `AMAP_TIMEOUT_SECONDS`
- `AMAP_MAX_RETRIES`
- `AMAP_RETRY_DELAY_SECONDS`

## Remaining Reliability Work

1. Add latency logging around LLM and AMap calls.
2. Add deterministic fallback text for trip LLM draft failures where useful.
3. Add route-level provider failure metrics once monitoring is introduced.
4. Decide whether Chroma/RAG retrieval should use local disk, mounted volume,
   or an external vector store for production deployment.
