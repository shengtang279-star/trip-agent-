from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.api.exception_handlers import register_exception_handlers
from app.api.middleware import REQUEST_ID_HEADER, register_request_middleware
from app.api.routes.export_plan import exportPlanRoute
from app.api.routes.health import health_router
from app.api.routes.login import login_route
from app.api.routes.rag import rag_router
from app.api.routes.register import register_route
from app.api.routes.route_plan import route_planRouter
from app.api.routes.set_passward import set_password_router
from app.api.routes.trip import tripRouter
from app.core.logging import setup_logging
from app.core.settings import get_settings
from app.orm.database import create_tables


setup_logging()
settings = get_settings()


def validate_startup_settings(active_settings) -> None:
    if active_settings.is_production and active_settings.auto_create_tables:
        raise RuntimeError(
            "AUTO_CREATE_TABLES must be false in production. "
            "Run Alembic migrations before starting the backend."
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    validate_startup_settings(settings)

    # Startup table creation is a local compatibility path only. Production
    # should run `scripts/run_migrations.ps1 -Action upgrade` before startup.
    if settings.auto_create_tables:
        await create_tables()
    yield


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app)
register_request_middleware(app)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[REQUEST_ID_HEADER],
)

app.include_router(tripRouter)
app.include_router(route_planRouter)
app.include_router(exportPlanRoute)
app.include_router(health_router)
app.include_router(register_route)
app.include_router(login_route)
app.include_router(set_password_router)
app.include_router(rag_router)


if __name__ == "__main__":
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
