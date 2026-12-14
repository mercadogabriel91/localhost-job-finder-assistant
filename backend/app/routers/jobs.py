"""Jobs ingest and queue HTTP routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.jobs import (
    JobIngestItem,
    JobIngestResult,
    JobListResponse,
    JobOut,
    JobPatch,
    JobQueueResponse,
)
from app.services import jobs as jobs_service

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("/ingest", response_model=JobIngestResult)
def ingest_jobs(
    body: JobIngestItem | list[JobIngestItem],
    db: Session = Depends(get_db),
) -> JobIngestResult:
    items = body if isinstance(body, list) else [body]
    if not items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one job is required",
        )
    created, updated, ids = jobs_service.ingest_jobs(db, items)
    return JobIngestResult(created=created, updated=updated, ids=ids)


@router.get("/queue", response_model=JobQueueResponse)
def get_queue(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> JobQueueResponse:
    items = jobs_service.list_queue(db, limit=limit)
    return JobQueueResponse(items=items, limit=limit)


@router.get("", response_model=JobListResponse)
def list_jobs(
    unscored: bool = Query(default=False),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> JobListResponse:
    """List jobs. Currently only `unscored=true` is supported (MCP scoring)."""
    if not unscored:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pass unscored=true to list jobs without a match_score",
        )
    items = jobs_service.list_unscored(db, limit=limit)
    return JobListResponse(items=items, limit=limit, unscored=True)


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: UUID, db: Session = Depends(get_db)) -> JobOut:
    job = jobs_service.get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.patch("/{job_id}", response_model=JobOut)
def patch_job(
    job_id: UUID,
    body: JobPatch,
    db: Session = Depends(get_db),
) -> JobOut:
    job = jobs_service.get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    if not body.model_dump(exclude_unset=True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )
    return jobs_service.patch_job(db, job, body)
