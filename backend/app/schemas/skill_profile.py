"""Skill profile response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SkillProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    version: int
    cv_md_path: str
    skills_json: dict[str, Any]
    created_at: datetime


class SkillProfileResponse(BaseModel):
    """Latest skill_profile row, or null when none has been seeded yet."""

    profile: SkillProfileOut | None
