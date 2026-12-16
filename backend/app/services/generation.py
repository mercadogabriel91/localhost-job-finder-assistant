"""Start one Cursor SDK ``Agent.prompt`` per application (SPEC-13).

Each yes-swipe enqueues a fresh local agent. The agent loads the JD + base CV
via MCP (no paste). The run is not resumed; ``Agent.prompt`` disposes itself.
"""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

from app.config import Settings, get_settings
from app.db import SessionLocal
from app.services import applications as applications_service
from app.services import artifacts
from app.services.documents import mark_application_failed

logger = logging.getLogger(__name__)

# Long SDK runs must not block the FastAPI event loop.
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="cv-gen")

_GENERATION_PROMPT = """\
You are generating application documents for exactly one job.

application_id: {application_id}

Steps (stop when done — do not touch any other application):
1. Call get_application_context once with this application_id.
2. Rewrite the CV as truthful Markdown: rephrase/reorder only. Never add skills,
   employers, dates, or years that are not in the base CV. Mirror JD keywords
   only where the base CV already supports them.
   Put contact details on their own labeled lines directly under the name
   (Location, Phone, Email, LinkedIn, Website). Do not join them with pipes.
   Keep the base CV's section order and length. One fact per bullet, and no
   blank lines between bullets. The PDF template fits that length on one page;
   do not add sections or bullets that would spill onto a second page.
3. Write a cover letter only when needs_cover_letter is true.
4. Call save_generated_documents with application_id, cv_markdown, and
   cover_markdown when a cover letter was required.
5. Stop.
"""


def enqueue_generation(application_id: UUID) -> None:
    """Fire-and-forget: run generation on a worker thread after the HTTP response."""
    _executor.submit(_run_generation_safe, application_id)


def _run_generation_safe(application_id: UUID) -> None:
    try:
        run_generation(application_id)
    except Exception:  # noqa: BLE001 — last-resort logging; failures also stored in DB
        logger.exception("Unhandled generation failure for %s", application_id)


def run_generation(application_id: UUID) -> None:
    """
    One-shot Cursor SDK agent for ``application_id``.

    Missing key / base CV / SDK errors → ``status=failed`` + ``notes``.
    Does not roll back the swipe.
    """
    settings = get_settings()

    with SessionLocal() as db:
        application = applications_service.get_application(db, application_id)
        if application is None:
            logger.warning("Generation skipped: application %s not found", application_id)
            return
        if application.status not in {"pending_generation", "failed"}:
            logger.info(
                "Generation skipped: application %s status=%s",
                application_id,
                application.status,
            )
            return
        # Retry path: reset to pending before the long SDK call.
        if application.status == "failed":
            application.status = "pending_generation"
            application.notes = None
            db.add(application)
            db.commit()

    api_key = (settings.cursor_api_key or "").strip()
    if not api_key:
        _fail(application_id, "CURSOR_API_KEY is missing (set it in .env)")
        return

    base_cv = artifacts.safe_join(artifacts.BASE_CV_MD_REL, settings=settings)
    if not base_cv.is_file():
        _fail(
            application_id,
            f"Missing base CV at {base_cv} (place your real CV at data/cv/base.md)",
        )
        return

    try:
        _invoke_cursor_agent(application_id, settings=settings, api_key=api_key)
    except Exception as exc:  # noqa: BLE001 — any SDK/startup failure → failed row
        logger.exception("Cursor SDK generation failed for %s", application_id)
        _fail(application_id, f"Cursor SDK error: {exc}")
        return

    # Agent should have called save_generated_documents. If still pending, mark failed.
    with SessionLocal() as db:
        application = applications_service.get_application(db, application_id)
        if application is not None and application.status == "pending_generation":
            mark_application_failed(
                db,
                application_id,
                "Agent finished without saving documents (save_generated_documents not called)",
            )


def _fail(application_id: UUID, reason: str) -> None:
    with SessionLocal() as db:
        mark_application_failed(db, application_id, reason)


def _invoke_cursor_agent(
    application_id: UUID,
    *,
    settings: Settings,
    api_key: str,
) -> None:
    from cursor_sdk import (  # lazy: keep API import light when SDK unused
        Agent,
        AgentOptions,
        LocalAgentOptions,
        ModelParameterValue,
        ModelSelection,
        StdioMcpServerConfig,
    )

    repo_root = settings.resolved_repo_root()
    mcp_cwd = repo_root / "mcp_server"
    if not mcp_cwd.is_dir():
        raise FileNotFoundError(f"mcp_server not found at {mcp_cwd}")

    data_dir = str(settings.resolved_data_dir())
    api_base = settings.api_base_url.rstrip("/")

    model = ModelSelection(
        id=(settings.cursor_model or "composer-2.5").strip() or "composer-2.5",
        params=[ModelParameterValue(id="fast", value="false")],
    )

    prompt = _GENERATION_PROMPT.format(application_id=str(application_id))
    result = Agent.prompt(
        prompt,
        AgentOptions(
            api_key=api_key,
            model=model,
            local=LocalAgentOptions(cwd=str(repo_root)),
            mcp_servers={
                "job-swipe": StdioMcpServerConfig(
                    command="uv",
                    args=["run", "python", "-m", "mcp_server"],
                    cwd=str(mcp_cwd),
                    env={
                        "API_BASE_URL": api_base,
                        "DATA_DIR": data_dir,
                    },
                ),
            },
        ),
    )

    if getattr(result, "status", None) == "error":
        raise RuntimeError(
            f"Agent run status=error id={getattr(result, 'id', None)}"
        )


def request_retry(application_id: UUID) -> None:
    """Validate status then enqueue the same one-shot path (pending or failed)."""
    with SessionLocal() as db:
        application = applications_service.get_application(db, application_id)
        if application is None:
            raise LookupError("application not found")
        if application.status not in {"pending_generation", "failed"}:
            raise ValueError(
                f"cannot retry generation when status={application.status}"
            )
        if application.status == "failed":
            application.status = "pending_generation"
            application.notes = None
            db.add(application)
            db.commit()
    enqueue_generation(application_id)
