"""Shared settings for the local MCP server.

Prefer calling the FastAPI API (`API_BASE_URL`) over opening the DB directly.
That keeps business logic in one place (the backend) and lets Cursor tools stay thin.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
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
    # Artifact root for reading `cv/base.md` (host path; same as backend DATA_DIR).
    # Default assumes cwd is mcp_server/ (see scripts/run-mcp.sh).
    data_dir: Path = Path("../data")
    match_threshold: float = 0.8

    @field_validator("data_dir", mode="before")
    @classmethod
    def coerce_data_dir(cls, value: object) -> object:
        if isinstance(value, str) and value.strip() == "":
            return Path("../data")
        return value

    def resolved_data_dir(self) -> Path:
        return self.data_dir.expanduser().resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
