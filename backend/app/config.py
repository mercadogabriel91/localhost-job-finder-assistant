"""Application settings loaded from environment / .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _discover_repo_root() -> Path:
    """Walk up from this file looking for AGENTS.md + mcp_server/."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "AGENTS.md").is_file() and (parent / "mcp_server").is_dir():
            return parent
    return Path.cwd().resolve()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql://postgres:changeme@localhost:5433/jobswipe"
    match_threshold: float = 0.8
    # Container default; compose mounts ./data → /data. Local uvicorn: DATA_DIR=../data
    data_dir: Path = Path("/data")
    # Repo root for Cursor SDK local cwd + spawning mcp_server. Host-run default: auto-discover.
    repo_root: Path | None = None
    # Base URL the SDK-spawned MCP uses to call this API (host-published port).
    api_base_url: str = "http://localhost:8000"
    # Cursor SDK (SPEC-13). Empty placeholder in .env.example; real key only in .env.
    cursor_api_key: str = ""
    cursor_model: str = "composer-2.5"
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
    )

    @field_validator("data_dir", mode="before")
    @classmethod
    def coerce_data_dir(cls, value: object) -> object:
        if isinstance(value, str) and value.strip() == "":
            return Path("/data")
        return value

    @field_validator("repo_root", mode="before")
    @classmethod
    def coerce_repo_root(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, str) and value.strip() == "":
            return None
        return value

    def resolved_data_dir(self) -> Path:
        """Absolute artifact root (no trailing slash semantics)."""
        return self.data_dir.expanduser().resolve()

    def resolved_repo_root(self) -> Path:
        if self.repo_root is not None:
            return self.repo_root.expanduser().resolve()
        return _discover_repo_root()

    def sqlalchemy_url(self) -> str:
        """Normalize DATABASE_URL for SQLAlchemy + psycopg3."""
        url = self.database_url
        if url.startswith("postgresql://"):
            return "postgresql+psycopg://" + url.removeprefix("postgresql://")
        if url.startswith("postgres://"):
            return "postgresql+psycopg://" + url.removeprefix("postgres://")
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()
