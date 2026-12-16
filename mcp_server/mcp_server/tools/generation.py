"""MCP tools: CV / cover generation context + save (SPEC-13).

The Cursor SDK agent calls these for exactly one application_id per run.
Do not invent skills, employers, dates, or years absent from the base CV.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from mcp_server.api_client import ApiError, api_request
from mcp_server.config import get_settings

_BASE_CV_REL = Path("cv/base.md")


def register(mcp: MCPServer) -> None:
    """Attach generation tooling to the shared MCPServer instance."""

    @mcp.tool()
    def get_application_context(application_id: str) -> dict[str, Any]:
        """Load one application's job + base CV for document generation.

        Pass exactly one application_id (this run handles only that id).
        Returns title, company, description, needs_cover_letter, and the
        contents of data/cv/base.md.

        Rules for the rewrite that follows:
        - Never add skills, employers, dates, or years not in the base CV.
        - Mirror JD keywords only where the base CV already supports them.
        - Put contact details on their own labeled lines under the name
          (Location, Phone, Email, LinkedIn, Website). Do not join them with pipes.
        - Keep the base CV's section order and length so the PDF stays one page.
          One fact per bullet, and no blank lines between bullets.
        - Write a cover letter only when needs_cover_letter is true.
        """
        if not application_id or not str(application_id).strip():
            raise ApiError("application_id is required")

        detail = api_request("GET", f"/api/applications/{application_id}")
        job = detail.get("job") or {}
        settings = get_settings()
        cv_path = settings.resolved_data_dir() / _BASE_CV_REL
        cv_contents: str | None
        cv_error: str | None = None
        if not cv_path.is_file():
            cv_contents = None
            cv_error = f"Missing CV at {cv_path} (place your real CV at data/cv/base.md)"
        else:
            cv_contents = cv_path.read_text(encoding="utf-8")

        return {
            "application_id": detail.get("id"),
            "title": job.get("title"),
            "company": job.get("company"),
            "description_text": job.get("description_text"),
            "needs_cover_letter": bool(detail.get("needs_cover_letter")),
            "status": detail.get("status"),
            "cv_md_path": str(_BASE_CV_REL),
            "cv_md_contents": cv_contents,
            "cv_error": cv_error,
        }

    @mcp.tool()
    def save_generated_documents(
        application_id: str,
        cv_markdown: str,
        cover_markdown: str | None = None,
    ) -> dict[str, Any]:
        """Persist rewritten CV (+ cover when requested) and render PDFs.

        Pass the same application_id this run was started for. Provide
        cover_markdown only when needs_cover_letter was true.
        Never invent content — store only truthful Markdown you produced
        from get_application_context. Does not call another model.
        """
        if not application_id or not str(application_id).strip():
            raise ApiError("application_id is required")
        if not (cv_markdown or "").strip():
            raise ApiError("cv_markdown must not be empty")

        body: dict[str, Any] = {"cv_markdown": cv_markdown}
        if cover_markdown is not None:
            body["cover_markdown"] = cover_markdown

        result = api_request(
            "POST",
            f"/api/applications/{application_id}/documents",
            json=body,
        )
        return {
            "application_id": result.get("id"),
            "status": result.get("status"),
            "cv_pdf_path": result.get("cv_pdf_path"),
            "cover_pdf_path": result.get("cover_pdf_path"),
            "notes": result.get("notes"),
        }

    @mcp.tool()
    def list_pending_generations() -> dict[str, Any]:
        """List applications with status pending_generation (summaries only).

        Returns id, job title/company, needs_cover_letter — no JD bodies.
        Prefer get_application_context for the single id this run handles.
        """
        payload = api_request(
            "GET",
            "/api/applications",
            params={"status": "pending_generation"},
        )
        items = []
        for row in payload.get("items") or []:
            job = row.get("job") or {}
            items.append(
                {
                    "application_id": row.get("id"),
                    "status": row.get("status"),
                    "needs_cover_letter": bool(row.get("needs_cover_letter")),
                    "title": job.get("title"),
                    "company": job.get("company"),
                    "created_at": row.get("created_at"),
                }
            )
        return {"items": items, "count": len(items)}
