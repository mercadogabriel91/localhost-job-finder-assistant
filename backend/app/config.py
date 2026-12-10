"""Application settings loaded from environment / .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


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

    def resolved_data_dir(self) -> Path:
        """Absolute artifact root (no trailing slash semantics)."""
        return self.data_dir.expanduser().resolve()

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
