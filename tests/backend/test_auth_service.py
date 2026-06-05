from types import SimpleNamespace

import pytest

from app.core.security import hash_password, verify_password
from app.schemas.datatype import RegisterData
from app.services.check_data import check_register_data
from app.services.user_auth_service import UserAuthService


class FakeDb:
    def __init__(self) -> None:
        self.commit_count = 0

    async def commit(self) -> None:
        self.commit_count += 1


def test_register_validation_rejects_invalid_email() -> None:
    result = check_register_data(
        RegisterData(
            email="invalid-email",
            password="password123",
            repassword="password123",
        )
    )

    assert result.success is False


@pytest.mark.anyio
async def test_change_password_rejects_mismatched_confirmation() -> None:
    service = UserAuthService()
    db = FakeDb()
    user = SimpleNamespace(password=hash_password("old-password"))

    success, _ = await service.change_password(
        db=db,
        current_user=user,
        old_password="old-password",
        new_password="new-password",
        confirm_new_password="different-password",
    )

    assert success is False
    assert db.commit_count == 0
    assert verify_password("old-password", user.password)


@pytest.mark.anyio
async def test_change_password_updates_hash_and_commits() -> None:
    service = UserAuthService()
    db = FakeDb()
    user = SimpleNamespace(password=hash_password("old-password"))

    success, _ = await service.change_password(
        db=db,
        current_user=user,
        old_password="old-password",
        new_password="new-password",
        confirm_new_password="new-password",
    )

    assert success is True
    assert db.commit_count == 1
    assert verify_password("new-password", user.password)
