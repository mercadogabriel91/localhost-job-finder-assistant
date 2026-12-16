"""Application request/response schemas."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from app.schemas.jobs import JobOut

ApplicationStatus = Literal["pending_generation", "ready", "applied", "failed"]

_ALLOWED_STATUSES = frozenset({"pending_generation", "ready", "applied", "failed"})


class JobSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    company: str | None
    apply_url: str | None
    match_score: Decimal | None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    status: str
    cv_md_path: str | None
    cv_pdf_path: str | None
    cover_md_path: str | None
    cover_pdf_path: str | None
    needs_cover_letter: bool
    notes: str | None
    created_at: datetime
    updated_at: datetime
    job: JobSummary


class ApplicationDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    status: str
    cv_md_path: str | None
    cv_pdf_path: str | None
    cover_md_path: str | None
    cover_pdf_path: str | None
    needs_cover_letter: bool
    notes: str | None
    created_at: datetime
    updated_at: datetime
    job: JobOut


class ApplicationListResponse(BaseModel):
    items: list[ApplicationOut]


class ApplicationPatch(BaseModel):
    status: ApplicationStatus | None = None
    cv_md_path: str | None = None
    cv_pdf_path: str | None = None
    cover_md_path: str | None = None
    cover_pdf_path: str | None = None
    needs_cover_letter: bool | None = None
    notes: str | None = None

    @field_validator("status")
    @classmethod
    def status_allowed(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if value not in _ALLOWED_STATUSES:
            raise ValueError(f"status must be one of {sorted(_ALLOWED_STATUSES)}")
        return value


class GeneratedDocumentsIn(BaseModel):
    """Markdown produced by the Cursor SDK agent (MCP save_generated_documents)."""

    cv_markdown: str
    cover_markdown: str | None = None


class GenerateAccepted(BaseModel):
    application_id: UUID
    status: str
    detail: str = "generation enqueued"
