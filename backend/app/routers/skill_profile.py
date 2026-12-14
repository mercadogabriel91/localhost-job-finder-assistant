"""Skill profile HTTP routes (MCP scoring context)."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.skill_profile import SkillProfileOut, SkillProfileResponse
from app.services import skill_profile as skill_profile_service

router = APIRouter(prefix="/api/skill-profile", tags=["skill-profile"])


@router.get("", response_model=SkillProfileResponse)
def get_skill_profile(db: Session = Depends(get_db)) -> SkillProfileResponse:
    row = skill_profile_service.get_latest(db)
    if row is None:
        return SkillProfileResponse(profile=None)
    return SkillProfileResponse(profile=SkillProfileOut.model_validate(row))
