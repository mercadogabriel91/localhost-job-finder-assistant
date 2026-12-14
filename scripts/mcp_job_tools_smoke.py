#!/usr/bin/env python3
"""Acceptance smoke for SPEC-11 job MCP tools (needs API up).

  cd mcp_server && uv run python ../scripts/mcp_job_tools_smoke.py
"""

from __future__ import annotations

import asyncio
import json
import sys
import uuid
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

MCP_PROJECT = Path(__file__).resolve().parents[1] / "mcp_server"
REPO_ROOT = Path(__file__).resolve().parents[1]

EXPECTED_TOOLS = {
    "ping",
    "ingest_jobs",
    "update_job_score",
    "list_unscored_jobs",
    "get_job",
    "get_skill_profile",
}


def _payload(result) -> dict:
    payload = result.structured_content
    if payload is None and result.content:
        text = getattr(result.content[0], "text", None)
        payload = json.loads(text) if text else None
    if not isinstance(payload, dict):
        raise RuntimeError(f"unexpected tool payload: {result!r}")
    return payload


async def main() -> int:
    ext = f"smoke-{uuid.uuid4().hex[:10]}"
    params = StdioServerParameters(
        command="uv",
        args=["run", "python", "-m", "mcp_server"],
        cwd=str(MCP_PROJECT),
        env={
            "API_BASE_URL": "http://localhost:8000",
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

        ingest = _payload(
            await client.call_tool(
                "ingest_jobs",
                {
                    "jobs": [
                        {
                            "source": "smoke",
                            "external_id": ext,
                            "title": "Remote Senior SWE",
                            "company": "Smoke Co",
                            "location": "Remote",
                            "is_remote": True,
                            "apply_url": "https://example.com/apply",
                            "description_text": "Python FastAPI remote role.",
                        }
                    ]
                },
            )
        )
        print("ingest_jobs:", json.dumps(ingest, indent=2))
        if ingest.get("created", 0) < 1 or not ingest.get("ids"):
            print("FAIL: ingest did not create a job", file=sys.stderr)
            return 1
        job_id = ingest["ids"][0]

        unscored = _payload(
            await client.call_tool("list_unscored_jobs", {"limit": 50})
        )
        unscored_ids = {item["id"] for item in unscored.get("items", [])}
        if job_id not in unscored_ids:
            print("FAIL: ingested job not in unscored list", file=sys.stderr)
            return 1
        print("list_unscored_jobs: found", job_id)

        detail = _payload(await client.call_tool("get_job", {"job_id": job_id}))
        if detail.get("id") != job_id:
            print("FAIL: get_job mismatch", file=sys.stderr)
            return 1

        scored = _payload(
            await client.call_tool(
                "update_job_score",
                {
                    "job_id": job_id,
                    "match_score": 0.9,
                    "match_rationale": "Remote SWE fit for smoke test (no invented skills).",
                },
            )
        )
        print("update_job_score:", json.dumps(scored, indent=2))
        if scored.get("status") != "queued":
            print("FAIL: score ≥ 0.8 should queue", file=sys.stderr)
            return 1

        profile = _payload(await client.call_tool("get_skill_profile", {}))
        print(
            "get_skill_profile:",
            json.dumps(
                {
                    "has_profile": profile.get("profile") is not None,
                    "cv_md_path": profile.get("cv_md_path"),
                    "cv_error": profile.get("cv_error"),
                    "cv_len": len(profile.get("cv_md_contents") or "") or None,
                },
                indent=2,
            ),
        )
        if profile.get("cv_error") and not profile.get("cv_md_contents"):
            print(
                "WARN: base.md missing — scoring tools still work; place data/cv/base.md",
                file=sys.stderr,
            )

    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
