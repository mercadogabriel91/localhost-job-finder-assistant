"""Applications list/detail/patch/generate/documents HTTP routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.applications import (
    ApplicationDetail,
    ApplicationListResponse,
    ApplicationPatch,
    GenerateAccepted,
    GeneratedDocumentsIn,
)
from app.services import applications as applications_service
from app.services import documents as documents_service
from app.services import generation as generation_service
from app.services.documents import DocumentSaveError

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


@router.post(
    "/{application_id}/documents",
    response_model=ApplicationDetail,
    status_code=status.HTTP_200_OK,
)
def save_documents(
    application_id: UUID,
    body: GeneratedDocumentsIn,
    db: Session = Depends(get_db),
) -> ApplicationDetail:
    """MCP ``save_generated_documents``: store Markdown, render PDFs, set ready/failed."""
    application = applications_service.get_application(db, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    try:
        return documents_service.persist_generated_documents(
            db,
            application,
            cv_markdown=body.cv_markdown,
            cover_markdown=body.cover_markdown,
        )
    except DocumentSaveError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


@router.post(
    "/{application_id}/generate",
    response_model=GenerateAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
def retry_generate(
    application_id: UUID,
    db: Session = Depends(get_db),
) -> GenerateAccepted:
    """Re-run the one-shot Cursor SDK path for ``pending_generation`` or ``failed``."""
    application = applications_service.get_application(db, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    try:
        generation_service.request_retry(application_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    refreshed = applications_service.get_application(db, application_id)
    status_value = refreshed.status if refreshed is not None else "pending_generation"
    return GenerateAccepted(
        application_id=application_id,
        status=status_value,
        detail="generation enqueued",
    )
