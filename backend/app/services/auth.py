from typing import NoReturn

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.orm.database import get_db
from app.orm.model import User
from app.repositories.user_repository import user_repository
from app.services.jwt import verify_access_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def _raise_unauthorized(detail: str) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    # Resolve the database user after token verification so downstream routes
    # operate on a real persisted account, not token claims alone.
    payload = verify_access_token(token)
    if not payload:
        _raise_unauthorized("Invalid or expired login state")

    email: str | None = payload.get("sub")
    if not email:
        _raise_unauthorized("Token is missing user identity")

    user = await user_repository.get_by_email(db, email)
    if not user:
        _raise_unauthorized("User does not exist")

    return user
