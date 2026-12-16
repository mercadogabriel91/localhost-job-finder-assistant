"""MCP server instance and tool registrations.

How this fits together
----------------------
Cursor (the MCP *host*) launches this process and speaks JSON-RPC over stdio.
Each `@mcp.tool()` function becomes a callable tool the model can invoke after
`tools/list` discovery. Job ingest/score tools live in ``tools/jobs.py``;
generation tools in ``tools/generation.py`` (SPEC-13).
"""

from __future__ import annotations

from typing import Any

from mcp.server.mcpserver import MCPServer

from mcp_server.config import get_settings
from mcp_server.tools import generation as generation_tools
from mcp_server.tools import jobs as job_tools

# MCPServer is the high-level SDK API (called FastMCP in mcp 1.x).
# @mcp.tool() registers a function the host discovers via tools/list.
mcp = MCPServer("job-swipe")


@mcp.tool()
def ping() -> dict[str, Any]:
    """Health check for the local job-swipe MCP server.

    Returns ok=true and the configured FastAPI base URL (API_BASE_URL).
    Does not invent job or CV content — connectivity only.
    """
    settings = get_settings()
    return {
        "ok": True,
        "api_base": settings.api_base_url.rstrip("/"),
    }


job_tools.register(mcp)
generation_tools.register(mcp)


def main() -> None:
    """Run over stdio (default). Cursor spawns this as a child process."""
    # IMPORTANT: never print() to stdout — that corrupts the JSON-RPC stream.
    # Use stderr for any human-facing logs if you add them later.
    mcp.run(transport="stdio")
