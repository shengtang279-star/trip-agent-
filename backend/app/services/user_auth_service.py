from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password
from app.orm.model import User
from app.repositories.user_repository import user_repository
from app.schemas.datatype import LoginResponse, RegisterData, RegisterResponse, TokenData
from app.services.check_data import check_register_data
from app.services.jwt import create_access_token


class UserAuthService:
    async def login(self, db: AsyncSession, payload: RegisterData) -> LoginResponse:
        email = payload.email.strip()
        password = payload.password.strip()

        if not email:
            return LoginResponse(success=False, message="邮箱不能为空")

        if not password:
            return LoginResponse(success=False, message="密码不能为空")

        user = await user_repository.get_by_email(db, email)
        if not user:
            return LoginResponse(success=False, message="该邮箱还没有注册")

        if not verify_password(password, user.password):
            return LoginResponse(success=False, message="密码错误")

        access_token = create_access_token(data={"sub": email})
        return LoginResponse(
            success=True,
            message="登录成功",
            data=TokenData(access_token=access_token),
        )

    async def register(self, db: AsyncSession, payload: RegisterData) -> RegisterResponse:
        validation_result = check_register_data(payload)
        if not validation_result.success:
            return validation_result

        email = payload.email.strip()
        password = payload.password.strip()

        existing_user = await user_repository.get_by_email(db, email)
        if existing_user:
            return RegisterResponse(success=False, message="该邮箱已被注册")

        await user_repository.create(db, email, hash_password(password))
        await db.commit()
        return RegisterResponse(success=True, message="注册成功", data=payload)

    async def change_password(
        self,
        db: AsyncSession,
        current_user: User,
        old_password: str,
        new_password: str,
        confirm_new_password: str,
    ) -> tuple[bool, str]:
        if not old_password or not new_password or not confirm_new_password:
            return False, "请完整填写所有密码字段"

        if len(new_password) < 6:
            return False, "新密码长度必须至少为 6 个字符"

        if new_password != confirm_new_password:
            return False, "新密码和确认新密码不匹配"

        if not verify_password(old_password, current_user.password):
            return False, "旧密码错误"

        # Update the loaded entity in-place so the current request keeps a
        # single transaction boundary for account changes.
        current_user.password = hash_password(new_password)
        await db.commit()
        return True, "密码修改成功"


user_auth_service = UserAuthService()
