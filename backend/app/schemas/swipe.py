"""Swipe request/response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SwipeRequest(BaseModel):
    job_id: UUID
    decision: Literal["yes", "no"]
    needs_cover_letter: bool = False


class SwipeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_id: UUID
    decision: str
    decided_at: datetime
    job_status: str
    application_id: UUID | None = None
