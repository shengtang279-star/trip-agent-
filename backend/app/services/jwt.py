from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt

from app.core.settings import get_settings


settings = get_settings()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    secret_key = settings.require_secret_key()
    to_encode: dict = data.copy()

    expire: datetime = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, secret_key, algorithm=settings.algorithm)


def verify_access_token(token: str) -> Optional[dict]:
    secret_key = settings.require_secret_key()

    try:
        return jwt.decode(token, secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
