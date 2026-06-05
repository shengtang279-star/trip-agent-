from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request

from app.core.logging import get_logger, reset_request_id, set_request_id


logger = get_logger(__name__)
REQUEST_ID_HEADER = "X-Request-ID"


def register_request_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next):
        request_id = request.headers.get(REQUEST_ID_HEADER) or uuid4().hex
        token = set_request_id(request_id)
        request.state.request_id = request_id
        started_at = perf_counter()

        try:
            response = await call_next(request)
            duration_ms = (perf_counter() - started_at) * 1000
            response.headers[REQUEST_ID_HEADER] = request_id
            logger.info(
                "request completed method=%s path=%s status=%s duration_ms=%.2f",
                request.method,
                request.url.path,
                response.status_code,
                duration_ms,
            )
            return response
        except Exception:
            duration_ms = (perf_counter() - started_at) * 1000
            logger.exception(
                "request failed method=%s path=%s duration_ms=%.2f",
                request.method,
                request.url.path,
                duration_ms,
            )
            raise
        finally:
            reset_request_id(token)
