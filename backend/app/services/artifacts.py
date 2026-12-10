"""On-disk CV/cover artifact paths under DATA_DIR (SPEC-06)."""

from __future__ import annotations

from pathlib import Path
from typing import Literal
from uuid import UUID

from app.config import Settings, get_settings

ArtifactKind = Literal["cv_pdf", "cv_md", "cover_pdf", "cover_md"]

KIND_FIELD: dict[ArtifactKind, str] = {
    "cv_pdf": "cv_pdf_path",
    "cv_md": "cv_md_path",
    "cover_pdf": "cover_pdf_path",
    "cover_md": "cover_md_path",
}

KIND_MEDIA_TYPE: dict[ArtifactKind, str] = {
    "cv_pdf": "application/pdf",
    "cv_md": "text/markdown; charset=utf-8",
    "cover_pdf": "application/pdf",
    "cover_md": "text/markdown; charset=utf-8",
}

KIND_FILENAME: dict[ArtifactKind, str] = {
    "cv_pdf": "cv.pdf",
    "cv_md": "cv.md",
    "cover_pdf": "cover.pdf",
    "cover_md": "cover.md",
}

BASE_CV_MD_REL = "cv/base.md"
BASE_CV_SCREENSHOT_REL = "cv/base.screenshot.png"


class PathTraversalError(ValueError):
    """Raised when a stored or requested path escapes DATA_DIR."""


def data_root(settings: Settings | None = None) -> Path:
    return (settings or get_settings()).resolved_data_dir()


def application_dir_rel(application_id: UUID | str) -> str:
    """Relative directory for one application's artifacts."""
    return f"applications/{application_id}"


def application_artifact_rel(application_id: UUID | str, kind: ArtifactKind) -> str:
    """Canonical relative path, e.g. ``applications/<id>/cv.pdf``."""
    return f"{application_dir_rel(application_id)}/{KIND_FILENAME[kind]}"


def expected_application_paths(application_id: UUID | str) -> dict[str, str]:
    """Map DB column names → relative paths for a new application packet."""
    return {
        field: application_artifact_rel(application_id, kind)
        for kind, field in KIND_FIELD.items()
    }


def safe_join(relative: str, *, settings: Settings | None = None) -> Path:
    """
    Resolve ``relative`` under DATA_DIR.

    Paths stored in the DB should be relative (e.g. ``applications/<id>/cv.pdf``).
    Absolute paths and ``..`` segments are rejected.
    """
    if not relative or not relative.strip():
        raise PathTraversalError("empty path")

    rel = Path(relative.strip())
    if rel.is_absolute():
        raise PathTraversalError("path must be relative to DATA_DIR")
    if any(part == ".." for part in rel.parts):
        raise PathTraversalError("path traversal rejected")

    root = data_root(settings)
    full = (root / rel).resolve()
    if not full.is_relative_to(root):
        raise PathTraversalError("path traversal rejected")
    return full


def ensure_application_dir(application_id: UUID | str, *, settings: Settings | None = None) -> Path:
    """Create ``applications/<id>/`` under DATA_DIR; return absolute path."""
    directory = safe_join(application_dir_rel(application_id), settings=settings)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def resolve_existing(relative: str | None, *, settings: Settings | None = None) -> Path | None:
    """Return absolute path if ``relative`` is set and the file exists; else None."""
    if relative is None or not str(relative).strip():
        return None
    try:
        path = safe_join(relative, settings=settings)
    except PathTraversalError:
        raise
    if not path.is_file():
        return None
    return path


def media_type_for(kind: ArtifactKind) -> str:
    return KIND_MEDIA_TYPE[kind]


def field_for(kind: ArtifactKind) -> str:
    return KIND_FIELD[kind]
