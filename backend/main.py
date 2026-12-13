
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from backend.config import get_settings
from database.connection import init_db, engine
from backend.api import router

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Defensive cybersecurity analytics and incident investigation platform.",
    lifespan=lifespan
)

app.include_router(router)


@app.get("/health", tags=["System"])
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "application": settings.app_name,
            "version": settings.app_version,
            "database": "connected"
        }

    except Exception:
        return {
            "status": "degraded",
            "application": settings.app_name,
            "version": settings.app_version,
            "database": "unavailable"
        }


@app.get("/", tags=["System"])
def root():
    return {
        "message": "CyberShield AI API",
        "docs": "/docs",
        "health": "/health"
    }


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        *settings.cors_origin_list,
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)
