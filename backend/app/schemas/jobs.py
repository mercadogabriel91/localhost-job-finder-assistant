"""Job request/response schemas."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class JobIngestItem(BaseModel):
    source: str
    external_id: str
    title: str
    company: str | None = None
    location: str | None = None
    is_remote: bool | None = None
    apply_url: str | None = None
    description_text: str | None = None
    description_html: str | None = None
    raw_json: dict[str, Any] | None = None
    match_score: Decimal | None = None
    match_rationale: str | None = None

    @field_validator("match_score")
    @classmethod
    def score_in_range(cls, value: Decimal | None) -> Decimal | None:
        if value is None:
            return value
        if value < 0 or value > 1:
            raise ValueError("match_score must be between 0 and 1")
        return value


class JobIngestResult(BaseModel):
    created: int
    updated: int
    ids: list[UUID]


class JobPatch(BaseModel):
    match_score: Decimal | None = None
    match_rationale: str | None = None
    status: str | None = None

    @field_validator("match_score")
    @classmethod
    def score_in_range(cls, value: Decimal | None) -> Decimal | None:
        if value is None:
            return value
        if value < 0 or value > 1:
            raise ValueError("match_score must be between 0 and 1")
        return value

    @field_validator("status")
    @classmethod
    def status_allowed(cls, value: str | None) -> str | None:
        if value is None:
            return value
        allowed = {"ingested", "queued", "rejected", "shortlisted", "archived"}
        if value not in allowed:
            raise ValueError(f"status must be one of {sorted(allowed)}")
        return value


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source: str
    external_id: str
    title: str
    company: str | None
    location: str | None
    is_remote: bool | None
    apply_url: str | None
    description_text: str | None
    description_html: str | None
    raw_json: dict[str, Any] | None
    match_score: Decimal | None
    match_rationale: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class JobQueueResponse(BaseModel):
    items: list[JobOut]
    limit: int = Field(ge=1)


class JobListResponse(BaseModel):
    items: list[JobOut]
    limit: int = Field(ge=1)
    unscored: bool = False
