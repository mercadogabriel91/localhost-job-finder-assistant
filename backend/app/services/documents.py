"""Persist agent-produced Markdown and render ATS PDFs (SPEC-13)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Application
from app.services import artifacts, applications as applications_service
from app.services.pdf_render import MissingMarkdownError, render_cv_pdf


class DocumentSaveError(Exception):
    """Validation or render failure while saving generated documents."""


def persist_generated_documents(
    db: Session,
    application: Application,
    *,
    cv_markdown: str,
    cover_markdown: str | None = None,
) -> Application:
    """
    Write ``cv.md`` (+ optional cover), render PDFs, set paths and ``status=ready``.

    On failure sets ``status=failed`` with ``notes`` and re-raises ``DocumentSaveError``.
    Does not call any model — stores Markdown the Cursor agent already produced.
    """
    cv_text = (cv_markdown or "").strip()
    if not cv_text:
        _mark_failed(db, application, "cv_markdown is empty")
        raise DocumentSaveError("cv_markdown is empty")

    cover_text = (cover_markdown or "").strip() if cover_markdown else ""
    if application.needs_cover_letter and not cover_text:
        _mark_failed(
            db,
            application,
            "needs_cover_letter is true but cover_markdown was not provided",
        )
        raise DocumentSaveError(
            "needs_cover_letter is true but cover_markdown was not provided"
        )

    app_id = application.id
    try:
        artifacts.ensure_application_dir(app_id)
        cv_md_rel = artifacts.application_artifact_rel(app_id, "cv_md")
        cv_pdf_rel = artifacts.application_artifact_rel(app_id, "cv_pdf")
        cv_md_abs = artifacts.safe_join(cv_md_rel)
        cv_pdf_abs = artifacts.safe_join(cv_pdf_rel)
        cv_md_abs.write_text(cv_text + "\n", encoding="utf-8")
        render_cv_pdf(cv_md_abs, cv_pdf_abs)
        if not cv_pdf_abs.is_file() or cv_pdf_abs.stat().st_size == 0:
            raise DocumentSaveError("cv.pdf render produced an empty file")

        application.cv_md_path = cv_md_rel
        application.cv_pdf_path = cv_pdf_rel

        if application.needs_cover_letter:
            cover_md_rel = artifacts.application_artifact_rel(app_id, "cover_md")
            cover_pdf_rel = artifacts.application_artifact_rel(app_id, "cover_pdf")
            cover_md_abs = artifacts.safe_join(cover_md_rel)
            cover_pdf_abs = artifacts.safe_join(cover_pdf_rel)
            cover_md_abs.write_text(cover_text + "\n", encoding="utf-8")
            render_cv_pdf(cover_md_abs, cover_pdf_abs)
            application.cover_md_path = cover_md_rel
            application.cover_pdf_path = cover_pdf_rel
        else:
            application.cover_md_path = None
            application.cover_pdf_path = None

        application.status = "ready"
        application.notes = None
        db.add(application)
        db.commit()
        db.refresh(application)
        return applications_service.get_application(db, application.id) or application
    except DocumentSaveError:
        raise
    except MissingMarkdownError as exc:
        _mark_failed(db, application, f"PDF render: {exc}")
        raise DocumentSaveError(str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 — surface any render/IO failure to the agent
        _mark_failed(db, application, f"Document save failed: {exc}")
        raise DocumentSaveError(str(exc)) from exc


def _mark_failed(db: Session, application: Application, reason: str) -> None:
    application.status = "failed"
    application.notes = reason[:4000]
    db.add(application)
    db.commit()
    db.refresh(application)


def mark_application_failed(
    db: Session,
    application_id: UUID,
    reason: str,
) -> Application | None:
    application = applications_service.get_application(db, application_id)
    if application is None:
        return None
    _mark_failed(db, application, reason)
    return application
