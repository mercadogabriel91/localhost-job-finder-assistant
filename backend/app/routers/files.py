"""Application artifact download routes (SPEC-06)."""

from __future__ import annotations

from typing import Literal, get_args
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.services import applications as applications_service
from app.services import artifacts as artifacts_service
from app.services.artifacts import ArtifactKind, PathTraversalError

router = APIRouter(prefix="/api/applications", tags=["files"])

_ALLOWED_KINDS = frozenset(get_args(ArtifactKind))


@router.get("/{application_id}/files/{kind}")
def download_application_file(
    application_id: UUID,
    kind: Literal["cv_pdf", "cv_md", "cover_pdf", "cover_md"],
    db: Session = Depends(get_db),
) -> FileResponse:
    if kind not in _ALLOWED_KINDS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"kind must be one of {sorted(_ALLOWED_KINDS)}",
        )

    application = applications_service.get_application(db, application_id)
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    relative = getattr(application, artifacts_service.field_for(kind), None)
    try:
        path = artifacts_service.resolve_existing(relative)
    except PathTraversalError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid artifact path",
        ) from None

    if path is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    # PDFs are replaced in place at a stable URL. Do not let the browser keep an older render.
    return FileResponse(
        path,
        media_type=artifacts_service.media_type_for(kind),
        filename=path.name,
        headers={"Cache-Control": "no-store"},
    )
