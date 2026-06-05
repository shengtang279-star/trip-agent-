import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient


WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = WORKSPACE_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

os.environ.setdefault("DB_PASSWORD", "test-password")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("API_KEY", "test-api-key")
os.environ.setdefault("AMAP_API_KEY", "test-amap-key")
os.environ.setdefault("AUTO_CREATE_TABLES", "false")

from app.api.middleware import REQUEST_ID_HEADER  # noqa: E402
from app.main import app  # noqa: E402


def test_health_check_returns_request_id() -> None:
    with TestClient(app) as client:
        response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers[REQUEST_ID_HEADER]


def test_inbound_request_id_is_preserved() -> None:
    request_id = "test-request-id"

    with TestClient(app) as client:
        response = client.get("/healthz", headers={REQUEST_ID_HEADER: request_id})

    assert response.status_code == 200
    assert response.headers[REQUEST_ID_HEADER] == request_id


def test_missing_auth_token_uses_standard_error_shape() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/setPassword",
            json={
                "oldPassword": "old-password",
                "newPassword": "new-password",
                "confirmNewPassword": "new-password",
            },
        )

    payload = response.json()

    assert response.status_code == 401
    assert response.headers[REQUEST_ID_HEADER]
    assert payload["success"] is False
    assert payload["error_code"] == "unauthorized"
    assert payload["message"] == "Authentication failed"


def test_request_validation_uses_standard_error_shape() -> None:
    with TestClient(app) as client:
        response = client.post("/register", json={})

    payload = response.json()

    assert response.status_code == 422
    assert response.headers[REQUEST_ID_HEADER]
    assert payload["success"] is False
    assert payload["error_code"] == "validation_error"
    assert payload["message"] == "Request validation failed"
    assert payload["detail"]
