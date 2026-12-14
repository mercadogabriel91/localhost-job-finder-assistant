"""Job ingest, update, and queue queries."""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.models import Job, SwipeDecision
from app.schemas.jobs import JobIngestItem, JobPatch

_MUTABLE_INGEST_STATUSES = frozenset({"ingested", "queued"})


def _status_for_score(match_score: Decimal | None, threshold: float) -> str:
    if match_score is not None and float(match_score) >= threshold:
        return "queued"
    return "ingested"


def ingest_jobs(
    db: Session,
    items: list[JobIngestItem],
    settings: Settings | None = None,
) -> tuple[int, int, list[UUID]]:
    settings = settings or get_settings()
    threshold = settings.match_threshold
    created = 0
    updated = 0
    ids: list[UUID] = []

    for item in items:
        existing = db.scalar(
            select(Job).where(
                Job.source == item.source,
                Job.external_id == item.external_id,
            )
        )
        payload = item.model_dump()
        desired_status = _status_for_score(item.match_score, threshold)

        if existing is None:
            job = Job(**payload, status=desired_status)
            db.add(job)
            db.flush()
            created += 1
            ids.append(job.id)
            continue

        for key, value in payload.items():
            setattr(existing, key, value)
        if existing.status in _MUTABLE_INGEST_STATUSES:
            existing.status = desired_status
        updated += 1
        ids.append(existing.id)

    db.commit()
    return created, updated, ids


def get_job(db: Session, job_id: UUID) -> Job | None:
    return db.get(Job, job_id)


def patch_job(
    db: Session,
    job: Job,
    patch: JobPatch,
    settings: Settings | None = None,
) -> Job:
    """Update score/status. When match_score is set without an explicit status,
    promote/demote between ingested↔queued using MATCH_THRESHOLD (default 0.8).
    """
    settings = settings or get_settings()
    data = patch.model_dump(exclude_unset=True)
    status_forced = "status" in data
    for key, value in data.items():
        setattr(job, key, value)
    if not status_forced and "match_score" in data and job.status in _MUTABLE_INGEST_STATUSES:
        job.status = _status_for_score(job.match_score, settings.match_threshold)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def list_queue(db: Session, *, limit: int = 20) -> list[Job]:
    stmt = (
        select(Job)
        .outerjoin(SwipeDecision, SwipeDecision.job_id == Job.id)
        .where(Job.status == "queued", SwipeDecision.id.is_(None))
        .order_by(Job.match_score.desc().nulls_last(), Job.created_at.asc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def list_unscored(db: Session, *, limit: int = 20) -> list[Job]:
    """Jobs with no match_score yet and no swipe decision (MCP scoring queue)."""
    stmt = (
        select(Job)
        .outerjoin(SwipeDecision, SwipeDecision.job_id == Job.id)
        .where(Job.match_score.is_(None), SwipeDecision.id.is_(None))
        .order_by(Job.created_at.asc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())
