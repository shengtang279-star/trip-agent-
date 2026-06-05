from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL


BACKEND_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = BACKEND_ROOT / ".env"

# Load backend-local environment variables once so the rest of the codebase can
# depend on a single configuration entry point instead of repeating dotenv logic.
load_dotenv(ENV_PATH)


def _get_int_env(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value in (None, ""):
        return default
    return int(raw_value)


def _get_bool_env(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value in (None, ""):
        return default
    return raw_value.strip().lower() in {"1", "true", "yes", "on"}


def _get_list_env(name: str, default: list[str]) -> list[str]:
    raw_value = os.getenv(name)
    if raw_value in (None, ""):
        return default

    values = [item.strip() for item in raw_value.split(",")]
    return [item for item in values if item]


def _require_non_empty(name: str, value: str | None) -> str:
    if value and value.strip():
        return value.strip()
    raise RuntimeError(f"Missing required environment variable: {name}")


@dataclass(frozen=True)
class Settings:
    backend_root: Path
    env_path: Path
    app_env: str
    api_host: str
    api_port: int
    db_driver: str
    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    db_echo: bool
    db_pool_size: int
    db_max_overflow: int
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    llm_api_key: str
    llm_base_url: str
    llm_model_name: str
    llm_timeout_seconds: int
    llm_max_retries: int
    amap_api_key: str
    amap_maps_api_key: str
    amap_timeout_seconds: int
    amap_max_retries: int
    amap_retry_delay_seconds: int
    embedding_model: str
    rag_chroma_dir: str
    rag_collection_name: str
    rag_top_k: int
    cors_origins: list[str]
    auto_create_tables: bool

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() in {"prod", "production"}

    @property
    def database_url(self) -> URL:
        # DB connection assembly is centralized here so later migration/test
        # phases can override one place instead of editing every consumer.
        return URL.create(
            drivername=self.db_driver,
            username=self.db_user,
            password=_require_non_empty("DB_PASSWORD", self.db_password),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )

    @property
    def sync_database_url(self) -> URL:
        # Alembic runs through SQLAlchemy's synchronous engine path, so we keep
        # a dedicated sync URL here instead of scattering driver conversion code.
        sync_driver = self.db_driver.replace("+aiomysql", "+pymysql")
        return URL.create(
            drivername=sync_driver,
            username=self.db_user,
            password=_require_non_empty("DB_PASSWORD", self.db_password),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )

    @property
    def llm_base_url_or_none(self) -> str | None:
        return self.llm_base_url.strip() or None

    @property
    def uv_cache_dir(self) -> Path:
        return self.backend_root / ".uv-cache"

    @property
    def rag_chroma_path(self) -> Path:
        configured = Path(self.rag_chroma_dir)
        return configured if configured.is_absolute() else self.backend_root / configured

    def require_secret_key(self) -> str:
        return _require_non_empty("SECRET_KEY", self.secret_key)

    def require_llm_api_key(self) -> str:
        return _require_non_empty("API_KEY", self.llm_api_key)

    def require_amap_api_key(self) -> str:
        amap_key = self.amap_maps_api_key or self.amap_api_key
        return _require_non_empty("AMAP_API_KEY", amap_key)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        backend_root=BACKEND_ROOT,
        env_path=ENV_PATH,
        app_env=os.getenv("APP_ENV", "local"),
        api_host=os.getenv("APP_HOST", "127.0.0.1"),
        api_port=_get_int_env("APP_PORT", 8000),
        db_driver=os.getenv("DB_DRIVER", "mysql+aiomysql"),
        db_host=os.getenv("DB_HOST", "127.0.0.1"),
        db_port=_get_int_env("DB_PORT", 3306),
        db_user=os.getenv("DB_USER", "root"),
        db_password=os.getenv("DB_PASSWORD", ""),
        db_name=os.getenv("DB_NAME", "User"),
        db_echo=_get_bool_env("DB_ECHO", True),
        db_pool_size=_get_int_env("DB_POOL_SIZE", 10),
        db_max_overflow=_get_int_env("DB_MAX_OVERFLOW", 20),
        secret_key=os.getenv("SECRET_KEY", ""),
        algorithm=os.getenv("ALGORITHM", "HS256"),
        access_token_expire_minutes=_get_int_env("ACCESS_TOKEN_EXPIRE_MINUTES", 1440),
        llm_api_key=os.getenv("API_KEY", ""),
        llm_base_url=os.getenv("BASE_URL", ""),
        llm_model_name=os.getenv("MODEL_NAME", "gpt-4o-mini"),
        llm_timeout_seconds=_get_int_env("LLM_TIMEOUT_SECONDS", 60),
        llm_max_retries=_get_int_env("LLM_MAX_RETRIES", 2),
        amap_api_key=os.getenv("AMAP_API_KEY", ""),
        amap_maps_api_key=os.getenv("AMAP_MAPS_API_KEY", ""),
        amap_timeout_seconds=_get_int_env("AMAP_TIMEOUT_SECONDS", 30),
        amap_max_retries=_get_int_env("AMAP_MAX_RETRIES", 1),
        amap_retry_delay_seconds=_get_int_env("AMAP_RETRY_DELAY_SECONDS", 1),
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        rag_chroma_dir=os.getenv("RAG_CHROMA_DIR", "app/rag/chroma_db"),
        rag_collection_name=os.getenv("RAG_COLLECTION_NAME", "travel_knowledge"),
        rag_top_k=_get_int_env("RAG_TOP_K", 4),
        cors_origins=_get_list_env(
            "CORS_ORIGINS",
            ["http://localhost:5173", "http://127.0.0.1:5173"],
        ),
        auto_create_tables=_get_bool_env("AUTO_CREATE_TABLES", True),
    )
