#!/usr/bin/env python3
"""Seed 3–5 high-score remote SWE jobs + 1 low-score job via POST /api/jobs/ingest.

Usage (API must be up):
  python3 scripts/seed_demo.py
  API_BASE_URL=http://localhost:8000 python3 scripts/seed_demo.py

Exits non-zero on HTTP/ingest failure. Idempotent upserts on (source, external_id).
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000").rstrip("/")

# Fictional demo roles only — not real postings.
DEMO_JOBS: list[dict[str, Any]] = [
    {
        "source": "demo",
        "external_id": "demo-remote-fastapi-01",
        "title": "Senior Backend Engineer (Python / FastAPI)",
        "company": "Northstar Platforms",
        "location": "Remote (US)",
        "is_remote": True,
        "apply_url": "https://example.com/jobs/demo-remote-fastapi-01",
        "description_text": (
            "Build and operate FastAPI services backed by PostgreSQL. Own API design, "
            "observability, and CI. Stack: Python, FastAPI, Postgres, Docker, Redis."
        ),
        "match_score": 0.92,
        "match_rationale": "Strong overlap with Python/FastAPI/Postgres/Docker from example CV.",
    },
    {
        "source": "demo",
        "external_id": "demo-remote-fullstack-02",
        "title": "Full-Stack Engineer (TypeScript + React)",
        "company": "Harborline Softworks",
        "location": "Remote",
        "is_remote": True,
        "apply_url": "https://example.com/jobs/demo-remote-fullstack-02",
        "description_text": (
            "Ship product features across a React/Vite frontend and Node/TypeScript APIs. "
            "Comfortable with SQL, code review, and small well-tested PRs."
        ),
        "match_score": 0.88,
        "match_rationale": "TypeScript/React + backend API experience aligns with example CV.",
    },
    {
        "source": "demo",
        "external_id": "demo-remote-platform-03",
        "title": "Platform Engineer",
        "company": "Cascade Tools",
        "location": "Remote (Americas)",
        "is_remote": True,
        "apply_url": "https://example.com/jobs/demo-remote-platform-03",
        "description_text": (
            "Improve developer tooling and internal platforms. Docker, GitHub Actions, "
            "Terraform basics, structured logging, and on-call hygiene."
        ),
        "match_score": 0.85,
        "match_rationale": "Infra/tooling keywords match Docker/Actions/Terraform on example CV.",
    },
    {
        "source": "demo",
        "external_id": "demo-remote-api-04",
        "title": "Software Engineer — API Integrations",
        "company": "Parcelpath Labs",
        "location": "Remote",
        "is_remote": True,
        "apply_url": "https://example.com/jobs/demo-remote-api-04",
        "description_text": (
            "Design idempotent partner webhooks and replay-safe consumers. Python or Go; "
            "Postgres; clear interfaces and incident response."
        ),
        "match_score": 0.81,
        "match_rationale": "Webhook/idempotency themes match recent Northwind work on example CV.",
    },
    {
        "source": "demo",
        "external_id": "demo-onsite-cobol-low",
        "title": "Mainframe COBOL Maintainer",
        "company": "Legacy Ledger Corp",
        "location": "On-site · Des Moines, IA",
        "is_remote": False,
        "apply_url": "https://example.com/jobs/demo-onsite-cobol-low",
        "description_text": (
            "Maintain COBOL batch jobs on z/OS. No remote. JCL, CICS, and VSAM required. "
            "No modern web stack."
        ),
        "match_score": 0.15,
        "match_rationale": "No COBOL/mainframe overlap; intentionally below MATCH_THRESHOLD.",
    },
]


def _post_ingest(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    url = f"{API_BASE_URL}/api/jobs/ingest"
    body = json.dumps(jobs).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"FAIL: ingest HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"FAIL: cannot reach {url}: {exc}") from exc


def main() -> int:
    high = sum(1 for j in DEMO_JOBS if float(j["match_score"]) >= 0.8)
    low = len(DEMO_JOBS) - high
    if high < 3 or high > 5 or low < 1:
        print("FAIL: demo fixture shape invalid", file=sys.stderr)
        return 1

    result = _post_ingest(DEMO_JOBS)
    created = int(result.get("created", 0))
    updated = int(result.get("updated", 0))
    ids = result.get("ids") or []
    print(
        f"seed_demo: created={created} updated={updated} ids={len(ids)} "
        f"(high≥0.8={high}, low={low}) → {API_BASE_URL}"
    )
    if created + updated < len(DEMO_JOBS) or len(ids) < len(DEMO_JOBS):
        print(f"FAIL: unexpected ingest result: {result}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
