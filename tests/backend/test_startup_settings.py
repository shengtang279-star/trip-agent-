from types import SimpleNamespace

import pytest

from app.main import validate_startup_settings


def test_startup_rejects_auto_create_tables_in_production() -> None:
    settings = SimpleNamespace(is_production=True, auto_create_tables=True)

    with pytest.raises(RuntimeError, match="AUTO_CREATE_TABLES must be false"):
        validate_startup_settings(settings)


def test_startup_allows_local_auto_create_tables() -> None:
    settings = SimpleNamespace(is_production=False, auto_create_tables=True)

    validate_startup_settings(settings)


def test_startup_allows_production_with_migrations_only() -> None:
    settings = SimpleNamespace(is_production=True, auto_create_tables=False)

    validate_startup_settings(settings)
