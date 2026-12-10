"""Application list/get/patch queries."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Application
from app.schemas.applications import ApplicationPatch


def list_applications(db: Session, *, status: str | None = None) -> list[Application]:
    stmt = select(Application).options(joinedload(Application.job)).order_by(
        Application.created_at.desc()
    )
    if status is not None:
        stmt = stmt.where(Application.status == status)
    return list(db.scalars(stmt).unique().all())


def get_application(db: Session, application_id: UUID) -> Application | None:
    return db.scalar(
        select(Application)
        .options(joinedload(Application.job))
        .where(Application.id == application_id)
    )


def patch_application(
    db: Session,
    application: Application,
    patch: ApplicationPatch,
) -> Application:
    data = patch.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(application, key, value)
    db.add(application)
    db.commit()
    db.refresh(application)
    # Re-load job relationship for response serialization
    return get_application(db, application.id) or application
