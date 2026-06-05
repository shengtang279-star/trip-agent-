from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.orm.database import get_db
from app.schemas.datatype import LoginResponse, RegisterData
from app.services.user_auth_service import user_auth_service


login_route = APIRouter()


@login_route.post("/login")
async def login(
    data: RegisterData,
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    return await user_auth_service.login(db, data)
