#!/usr/bin/env python3
"""Call tools/list + ping over stdio against the local MCP server.

Run from repo root or mcp_server/:

  cd mcp_server && uv run python ../scripts/mcp_ping_smoke.py
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

MCP_PROJECT = Path(__file__).resolve().parents[1] / "mcp_server"


async def main() -> int:
    params = StdioServerParameters(
        command="uv",
        args=["run", "python", "-m", "mcp_server"],
        cwd=str(MCP_PROJECT),
    )
    async with Client(params) as client:
        listed = await client.list_tools()
        names = [t.name for t in listed.tools]
        print("tools/list:", names)
        if "ping" not in names:
            print("FAIL: ping not listed", file=sys.stderr)
            return 1

        result = await client.call_tool("ping", {})
        payload = result.structured_content
        if payload is None and result.content:
            # Fallback if host only returns text content
            text = getattr(result.content[0], "text", None)
            payload = json.loads(text) if text else None

        print("ping:", json.dumps(payload, indent=2))
        if not isinstance(payload, dict) or payload.get("ok") is not True:
            print("FAIL: unexpected ping payload", file=sys.stderr)
            return 1
        if "api_base" not in payload:
            print("FAIL: missing api_base", file=sys.stderr)
            return 1

    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
