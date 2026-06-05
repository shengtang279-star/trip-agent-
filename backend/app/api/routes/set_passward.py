from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.orm.database import get_db
from app.orm.model import User
from app.services.auth import get_current_user
from app.services.user_auth_service import user_auth_service


set_password_router = APIRouter()


class SetPasswordRequest(BaseModel):
    oldPassword: str
    newPassword: str
    confirmNewPassword: str


class SetPasswordResponse(BaseModel):
    success: bool
    message: str


@set_password_router.post("/setPassword", response_model=SetPasswordResponse)
async def set_password(
    request: SetPasswordRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SetPasswordResponse:
    success, message = await user_auth_service.change_password(
        db=db,
        current_user=current_user,
        old_password=request.oldPassword,
        new_password=request.newPassword,
        confirm_new_password=request.confirmNewPassword,
    )
    return SetPasswordResponse(success=success, message=message)
