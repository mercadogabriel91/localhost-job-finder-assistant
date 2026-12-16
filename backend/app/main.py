"""FastAPI application entrypoint."""

from __future__ import annotations

from fastapi import FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db import check_db
from app.routers import applications, files, jobs, skill_profile, swipe

settings = get_settings()

app = FastAPI(title="job-swipe API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)
app.include_router(swipe.router)
app.include_router(applications.router)
app.include_router(files.router)
app.include_router(skill_profile.router)


@app.get("/")
def root() -> dict[str, str]:
    """Friendly probe target (browsers/devtools hit `/`; UI lives on Vite :5173)."""
    return {
        "service": "job-swipe API",
        "health": "/health",
        "ready": "/ready",
        "docs": "/docs",
        "ui": "http://localhost:5173",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready(response: Response) -> dict[str, str]:
    try:
        check_db()
    except Exception:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable"}
    return {"status": "ready"}
