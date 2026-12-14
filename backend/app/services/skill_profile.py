"""Skill profile queries."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SkillProfile


def get_latest(db: Session) -> SkillProfile | None:
    stmt = select(SkillProfile).order_by(SkillProfile.version.desc()).limit(1)
    return db.scalar(stmt)
