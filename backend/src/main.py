"""FastAPI application entrypoint for FoodIQ Content Studio."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.bible import router as bible_router
from api.calendar import router as calendar_router
from api.creatives import router as creatives_router
from api.jobs import router as jobs_router
from api.media import router as media_router
from api.reels import router as reels_router
from core.db import run_migrations
from core.deps import get_settings


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    settings.ensure_directories()
    run_migrations(settings.db_path)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="FoodIQ Content Studio API",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(media_router)
    app.include_router(bible_router)
    app.include_router(calendar_router)
    app.include_router(creatives_router)
    app.include_router(reels_router)
    app.include_router(jobs_router)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
