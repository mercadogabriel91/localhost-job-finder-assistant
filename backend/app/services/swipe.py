"""Swipe decisions and shortlist → application creation."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Application, Job, SwipeDecision


class JobNotFoundError(Exception):
    pass


class AlreadySwipedError(Exception):
    pass


def record_swipe(
    db: Session,
    *,
    job_id: UUID,
    decision: str,
    needs_cover_letter: bool = False,
) -> tuple[SwipeDecision, Job, Application | None]:
    """Record a swipe in one transaction (decision + job status + optional application)."""
    job = db.get(Job, job_id)
    if job is None:
        raise JobNotFoundError

    existing = db.scalar(select(SwipeDecision).where(SwipeDecision.job_id == job_id))
    if existing is not None:
        raise AlreadySwipedError

    swipe = SwipeDecision(job_id=job_id, decision=decision)
    db.add(swipe)

    application: Application | None = None
    if decision == "no":
        job.status = "rejected"
    else:
        job.status = "shortlisted"
        application = Application(
            job_id=job_id,
            status="pending_generation",
            needs_cover_letter=needs_cover_letter,
        )
        db.add(application)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AlreadySwipedError from exc

    db.refresh(swipe)
    db.refresh(job)
    if application is not None:
        db.refresh(application)
    return swipe, job, application
