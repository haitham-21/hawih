from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.middleware import TenantContextMiddleware
from app.core.redis import close_redis
from app.modules.auth.router import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):  # type: ignore[type-arg]
    # Startup
    yield
    # Shutdown
    await close_redis()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        description="Multi-tenant SaaS e-commerce platform API",
        contact={"name": "hawih.App Team", "email": "dev@hawih.app"},
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    # NOTE: Starlette applies middlewares in reverse order;
    # TenantContextMiddleware must run BEFORE route handlers
    # and AFTER CORSMiddleware (outermost), so it's added second.
    app.add_middleware(TenantContextMiddleware)

    app.include_router(auth_router, prefix=settings.API_V1_PREFIX)

    @app.get("/health", tags=["health"])
    async def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
