"""FastAPI application entry point."""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import auth as auth_router
from .routers import journey as journey_router
from .routers import questions as questions_router
from .routers import rag as rag_router
from .seed_data import ensure_seed_data

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def _startup() -> None:
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            ensure_seed_data(db)
        logger.info("Startup complete - database ready.")

    app.include_router(auth_router.router, prefix=settings.api_v1_prefix)
    app.include_router(questions_router.router, prefix=settings.api_v1_prefix)
    app.include_router(journey_router.router, prefix=settings.api_v1_prefix)
    app.include_router(rag_router.router, prefix=settings.api_v1_prefix)

    @app.get("/health", tags=["health"])
    def healthcheck():
        return {"status": "ok"}

    return app


app = create_app()
