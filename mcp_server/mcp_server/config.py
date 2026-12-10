"""Shared settings for the local MCP server.

Prefer calling the FastAPI API (`API_BASE_URL`) over opening the DB directly.
That keeps business logic in one place (the backend) and lets Cursor tools stay thin.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Repo-root `.env` when running from mcp_server/, or cwd `.env`.
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Host-published FastAPI base (not the compose service hostname).
    api_base_url: str = "http://localhost:8000"


@lru_cache
def get_settings() -> Settings:
    return Settings()
