from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.middleware import REQUEST_ID_HEADER
from app.core.logging import get_logger, get_request_id


logger = get_logger(__name__)


def _build_error_payload(
    message: str,
    error_code: str,
    detail: Any | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "success": False,
        "message": message,
        "error_code": error_code,
    }
    if detail is not None:
        payload["detail"] = detail
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    def _error_response(status_code: int, payload: dict[str, Any], headers: dict[str, str] | None = None) -> JSONResponse:
        response = JSONResponse(
            status_code=status_code,
            content=payload,
            headers=headers,
        )
        request_id = get_request_id()
        if request_id and request_id != "-":
            response.headers[REQUEST_ID_HEADER] = request_id
        return response

    @app.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            payload = _build_error_payload(
                message="Authentication failed",
                error_code="unauthorized",
                detail=exc.detail,
            )
        else:
            message = exc.detail if isinstance(exc.detail, str) and exc.detail else HTTPStatus(exc.status_code).phrase
            payload = _build_error_payload(
                message=message,
                error_code="http_error",
                detail=exc.detail,
            )

        logger.warning(
            "http exception status=%s method=%s path=%s",
            exc.status_code,
            request.method,
            request.url.path,
        )
        return _error_response(exc.status_code, payload, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_exception(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        logger.warning(
            "request validation failed method=%s path=%s errors=%s",
            request.method,
            request.url.path,
            len(exc.errors()),
        )
        return _error_response(
            422,
            _build_error_payload(
                message="Request validation failed",
                error_code="validation_error",
                detail=exc.errors(),
            ),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "unhandled exception method=%s path=%s",
            request.method,
            request.url.path,
        )
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            _build_error_payload(
                message="Internal server error",
                error_code="internal_error",
            ),
        )
