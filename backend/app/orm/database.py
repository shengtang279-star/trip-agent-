from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.settings import get_settings
from app.orm.model import Base


settings = get_settings()

# The baseline project created the engine at import time. This refactor keeps
# that behavior for compatibility, but removes hardcoded credentials.
engine = create_async_engine(
    settings.database_url,
    echo=settings.db_echo,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
)

SessionLocal = async_sessionmaker(
    class_=AsyncSession,
    expire_on_commit=False,
    bind=engine,
)


async def create_tables():
    # This compatibility hook remains for now so startup behavior stays intact.
    # A later migration phase will replace it with Alembic-managed schema setup.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
