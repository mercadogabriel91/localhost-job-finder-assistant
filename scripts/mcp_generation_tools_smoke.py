#!/usr/bin/env python3
"""Acceptance smoke for SPEC-13 generation MCP tools (needs API up).

Does not call the Cursor SDK. Exercises get_application_context +
save_generated_documents (+ optional list_pending_generations) against a
yes-swipe application.

  # API on host (recommended for generation):
  cd backend && set -a && source ../.env && set +a && uv run uvicorn app.main:app --port 8000

  cd mcp_server && uv run python ../scripts/mcp_generation_tools_smoke.py
"""

from __future__ import annotations

import asyncio
import json
import sys
import uuid
from pathlib import Path

import httpx
from mcp import Client
from mcp.client.stdio import StdioServerParameters

MCP_PROJECT = Path(__file__).resolve().parents[1] / "mcp_server"
REPO_ROOT = Path(__file__).resolve().parents[1]
API_BASE = "http://localhost:8000"

EXPECTED_TOOLS = {
    "ping",
    "get_application_context",
    "save_generated_documents",
    "list_pending_generations",
}


def _payload(result) -> dict:
    payload = result.structured_content
    if payload is None and result.content:
        text = getattr(result.content[0], "text", None)
        payload = json.loads(text) if text else None
    if not isinstance(payload, dict):
        raise RuntimeError(f"unexpected tool payload: {result!r}")
    return payload


def _ensure_base_cv() -> Path:
    cv = REPO_ROOT / "data" / "cv" / "base.md"
    if cv.is_file():
        return cv
    example = REPO_ROOT / "data" / "cv" / "base.example.md"
    if not example.is_file():
        raise FileNotFoundError("missing data/cv/base.md and base.example.md")
    cv.parent.mkdir(parents=True, exist_ok=True)
    cv.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"note: copied {example.name} → {cv}")
    return cv


async def main() -> int:
    _ensure_base_cv()
    ext = f"gen-smoke-{uuid.uuid4().hex[:10]}"

    async with httpx.AsyncClient(base_url=API_BASE, timeout=30.0) as http:
        try:
            health = await http.get("/health")
            health.raise_for_status()
        except httpx.HTTPError as exc:
            print(f"FAIL: API unreachable at {API_BASE}: {exc}", file=sys.stderr)
            return 1

        ingest = await http.post(
            "/api/jobs/ingest",
            json=[
                {
                    "source": "smoke",
                    "external_id": ext,
                    "title": "Remote Platform Engineer",
                    "company": "Gen Smoke Co",
                    "location": "Remote",
                    "is_remote": True,
                    "apply_url": "https://example.com/apply",
                    "description_text": "Python, FastAPI, Postgres. Remote SWE.",
                    "match_score": 0.9,
                    "match_rationale": "smoke",
                }
            ],
        )
        if ingest.status_code >= 400:
            print(f"FAIL: ingest {ingest.status_code}: {ingest.text}", file=sys.stderr)
            return 1
        job_id = ingest.json()["ids"][0]

        swipe = await http.post(
            "/api/swipe",
            json={
                "job_id": job_id,
                "decision": "yes",
                "needs_cover_letter": False,
            },
        )
        if swipe.status_code >= 400:
            print(f"FAIL: swipe {swipe.status_code}: {swipe.text}", file=sys.stderr)
            return 1
        application_id = swipe.json()["application_id"]
        if not application_id:
            print("FAIL: swipe did not return application_id", file=sys.stderr)
            return 1
        print("application_id:", application_id)

    params = StdioServerParameters(
        command="uv",
        args=["run", "python", "-m", "mcp_server"],
        cwd=str(MCP_PROJECT),
        env={
            "API_BASE_URL": API_BASE,
            "DATA_DIR": str(REPO_ROOT / "data"),
        },
    )
    async with Client(params) as client:
        listed = await client.list_tools()
        names = {t.name for t in listed.tools}
        missing = EXPECTED_TOOLS - names
        if missing:
            print(f"FAIL: missing tools {sorted(missing)}", file=sys.stderr)
            return 1
        print("tools/list:", sorted(names))

        ctx = _payload(
            await client.call_tool(
                "get_application_context",
                {"application_id": application_id},
            )
        )
        print(
            "get_application_context:",
            json.dumps(
                {
                    "title": ctx.get("title"),
                    "needs_cover_letter": ctx.get("needs_cover_letter"),
                    "cv_len": len(ctx.get("cv_md_contents") or ""),
                    "cv_error": ctx.get("cv_error"),
                },
                indent=2,
            ),
        )
        if not ctx.get("cv_md_contents"):
            print("FAIL: empty cv_md_contents", file=sys.stderr)
            return 1
        if ctx.get("needs_cover_letter"):
            print("FAIL: expected needs_cover_letter false", file=sys.stderr)
            return 1

        pending = _payload(await client.call_tool("list_pending_generations", {}))
        print("list_pending_generations count:", pending.get("count"))
        for item in pending.get("items") or []:
            if "description" in item or "description_text" in item:
                print("FAIL: pending summary leaked JD body", file=sys.stderr)
                return 1

        # Minimal truthful rewrite: reuse base CV markdown as-is (no invent).
        saved = _payload(
            await client.call_tool(
                "save_generated_documents",
                {
                    "application_id": application_id,
                    "cv_markdown": ctx["cv_md_contents"],
                },
            )
        )
        print("save_generated_documents:", json.dumps(saved, indent=2))
        if saved.get("status") != "ready":
            print("FAIL: expected status ready", file=sys.stderr)
            return 1
        if not saved.get("cv_pdf_path"):
            print("FAIL: missing cv_pdf_path", file=sys.stderr)
            return 1
        if saved.get("cover_pdf_path"):
            print("FAIL: cover should not exist when needs_cover_letter=false", file=sys.stderr)
            return 1

        pdf = REPO_ROOT / "data" / saved["cv_pdf_path"]
        if not pdf.is_file() or pdf.stat().st_size == 0:
            print(f"FAIL: empty or missing pdf at {pdf}", file=sys.stderr)
            return 1
        print("cv.pdf bytes:", pdf.stat().st_size)

    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
