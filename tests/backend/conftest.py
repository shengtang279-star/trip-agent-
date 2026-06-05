import os
import sys
from pathlib import Path

import pytest


WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = WORKSPACE_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

os.environ.setdefault("DB_PASSWORD", "test-password")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("API_KEY", "test-api-key")
os.environ.setdefault("AMAP_API_KEY", "test-amap-key")
os.environ.setdefault("AUTO_CREATE_TABLES", "false")


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
