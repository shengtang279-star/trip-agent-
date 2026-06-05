from fastapi import APIRouter


health_router = APIRouter(tags=["health"])


@health_router.get("/healthz", summary="Health check")
async def healthz() -> dict[str, str]:
    # Keep the health endpoint intentionally simple in this phase so local
    # startup and later container probes have a stable low-risk target.
    return {"status": "ok"}
