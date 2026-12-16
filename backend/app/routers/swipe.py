"""Swipe yes/no HTTP routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.swipe import SwipeOut, SwipeRequest
from app.services import generation as generation_service
from app.services import swipe as swipe_service

router = APIRouter(prefix="/api/swipe", tags=["swipe"])


@router.post("", response_model=SwipeOut, status_code=status.HTTP_201_CREATED)
def create_swipe(body: SwipeRequest, db: Session = Depends(get_db)) -> SwipeOut:
    try:
        swipe, job, application = swipe_service.record_swipe(
            db,
            job_id=body.job_id,
            decision=body.decision,
            needs_cover_letter=body.needs_cover_letter,
        )
    except swipe_service.JobNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    except swipe_service.AlreadySwipedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Job already has a swipe decision",
        )

    # Enqueue after commit (record_swipe already committed). Response does not wait.
    if application is not None:
        generation_service.enqueue_generation(application.id)

    return SwipeOut(
        id=swipe.id,
        job_id=swipe.job_id,
        decision=swipe.decision,
        decided_at=swipe.decided_at,
        job_status=job.status,
        application_id=application.id if application else None,
    )
