from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.orm.database import get_db
from app.schemas.datatype import RegisterData, RegisterResponse
from app.services.user_auth_service import user_auth_service


register_route = APIRouter()


@register_route.post("/register")
async def register(
    user_data: RegisterData,
    db: AsyncSession = Depends(get_db),
) -> RegisterResponse:
    return await user_auth_service.register(db, user_data)
