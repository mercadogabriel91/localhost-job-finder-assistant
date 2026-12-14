"""MCP tools: ingest + score jobs (SPEC-11).

Cursor uses HiringCafe MCP for search; these tools write/read our API.
Do not invent skills when scoring. Prefer remote SWE roles.
Default queue threshold is MATCH_THRESHOLD (env, default 0.8).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from mcp_server.api_client import ApiError, api_request
from mcp_server.config import get_settings

# Relative to DATA_DIR — same convention as backend artifacts.
_BASE_CV_REL = Path("cv/base.md")


def register(mcp: MCPServer) -> None:
    """Attach job tooling to the shared MCPServer instance."""

    @mcp.tool()
    def ingest_jobs(jobs: list[dict[str, Any]]) -> dict[str, Any]:
        """Upsert jobs into the local DB via POST /api/jobs/ingest.

        Pass an array of job objects with the same shape as the API ingest body:
        source, external_id, title, company, location, is_remote, apply_url,
        description_text, optional description_html/raw_json/match_score/match_rationale.

        Idempotent on (source, external_id). Prefer remote SWE roles when choosing
        what to ingest. Do not invent skills or fabricate job content.
        Returns created/updated counts and ids.
        """
        if not jobs:
            raise ApiError("jobs array must not be empty")
        return api_request("POST", "/api/jobs/ingest", json=jobs)

    @mcp.tool()
    def update_job_score(
        job_id: str,
        match_score: float,
        match_rationale: str,
        status: str | None = None,
    ) -> dict[str, Any]:
        """Write a match score for a job via PATCH /api/jobs/{id}.

        match_score must be 0–1. match_rationale should explain fit using only
        skills present in the CV / skill_profile — do not invent skills.

        Prefer remote SWE roles. Default queue threshold is 0.8: when score ≥
        threshold and status is omitted, the API sets status=queued so the job
        appears in the swipe queue. Pass status only to force a specific value
        (ingested|queued|rejected|shortlisted|archived).
        """
        if match_score < 0 or match_score > 1:
            raise ApiError("match_score must be between 0 and 1")
        body: dict[str, Any] = {
            "match_score": match_score,
            "match_rationale": match_rationale,
        }
        if status is not None:
            body["status"] = status
        return api_request("PATCH", f"/api/jobs/{job_id}", json=body)

    @mcp.tool()
    def list_unscored_jobs(limit: int = 20) -> dict[str, Any]:
        """List jobs with match_score IS NULL that have not been swiped yet.

        Use after ingest to score fresh jobs. Prefer remote SWE roles when
        prioritizing. Do not invent skills. Default queue threshold for later
        scoring is 0.8.
        """
        if limit < 1 or limit > 100:
            raise ApiError("limit must be between 1 and 100")
        return api_request(
            "GET",
            "/api/jobs",
            params={"unscored": "true", "limit": limit},
        )

    @mcp.tool()
    def get_job(job_id: str) -> dict[str, Any]:
        """Fetch full job detail (including description) for scoring context.

        Use before update_job_score. Do not invent skills when scoring against
        this JD. Prefer remote SWE roles. Queue threshold default 0.8.
        """
        return api_request("GET", f"/api/jobs/{job_id}")

    @mcp.tool()
    def get_skill_profile() -> dict[str, Any]:
        """Return the latest skill_profile row (if any) plus base CV Markdown.

        Reads data/cv/base.md from DATA_DIR and GET /api/skill-profile.
        Use this as the sole skill source when scoring — do not invent skills.
        Prefer remote SWE roles. Default queue threshold 0.8.
        """
        settings = get_settings()
        profile_payload = api_request("GET", "/api/skill-profile")
        cv_path = settings.resolved_data_dir() / _BASE_CV_REL
        cv_contents: str | None
        cv_error: str | None = None
        if not cv_path.is_file():
            cv_contents = None
            cv_error = f"Missing CV at {cv_path} (place your real CV at data/cv/base.md)"
        else:
            cv_contents = cv_path.read_text(encoding="utf-8")

        return {
            "profile": (profile_payload or {}).get("profile"),
            "cv_md_path": str(_BASE_CV_REL),
            "cv_md_absolute": str(cv_path),
            "cv_md_contents": cv_contents,
            "cv_error": cv_error,
            "match_threshold": settings.match_threshold,
        }
