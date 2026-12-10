"""Applications list/detail/patch HTTP routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.applications import (
    ApplicationDetail,
    ApplicationListResponse,
    ApplicationOut,
    ApplicationPatch,
)
from app.services import applications as applications_service

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.get("", response_model=ApplicationListResponse)
def list_applications(
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
) -> ApplicationListResponse:
    items = applications_service.list_applications(db, status=status_filter)
    return ApplicationListResponse(items=items)


@router.get("/{application_id}", response_model=ApplicationDetail)
def get_application(
    application_id: UUID,
    db: Session = Depends(get_db),
) -> ApplicationDetail:
    application = applications_service.get_application(db, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return application


@router.patch("/{application_id}", response_model=ApplicationDetail)
def patch_application(
    application_id: UUID,
    body: ApplicationPatch,
    db: Session = Depends(get_db),
) -> ApplicationDetail:
    application = applications_service.get_application(db, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    if not body.model_dump(exclude_unset=True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update",
        )
    return applications_service.patch_application(db, application, body)
