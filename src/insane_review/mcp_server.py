"""stdio MCP server exposing insane-review as asynchronous jobs.

Requires the optional extra `mcp` (see README for the install command). `mcp` is imported lazily.
"""
from __future__ import annotations

import sys
from typing import Any, Optional

from . import jobs


def build_server():
    # lazy: the CLI works without mcp. mcp 2.x renamed FastMCP to MCPServer.
    try:
        from mcp.server.mcpserver import MCPServer as _Server
    except ImportError:
        from mcp.server.fastmcp import FastMCP as _Server

    mcp = _Server("insane-review")

    @mcp.tool()
    def insane_review_start(prompt: str, target: Optional[str] = None, include: Optional[str] = None,
                            ignore: Optional[str] = None, model: Optional[str] = None,
                            max_wait: Optional[int] = None,
                            force_answer_after: Optional[int] = None) -> dict[str, Any]:
        """Start a GPT Pro review in the background and return a job_id immediately.
        target: folder to pack with repomix (omit for prompt-only opinion). include/ignore: repomix globs.
        model: engine effort/model choice (omitted = engine default). Only one job runs at a time."""
        return jobs.start(prompt, target, include, ignore, model, max_wait, force_answer_after)

    @mcp.tool()
    def insane_review_status(job_id: str) -> dict[str, Any]:
        """running / done / failed, elapsed seconds, and the stderr tail of a job."""
        return jobs.job_state(job_id)

    @mcp.tool()
    def insane_review_result(job_id: str) -> dict[str, Any]:
        """The finished job's answer (stdout of the engine). Not ok while still running or failed."""
        return jobs.result(job_id)

    @mcp.tool()
    def insane_review_check_env() -> dict[str, Any]:
        """Check node/repomix, playwright, the 9222 browser and the ChatGPT login."""
        return jobs.check_env()

    return mcp


def main() -> None:
    try:
        server = build_server()
    except ImportError as e:
        sys.exit(f"insane-review-mcp needs the MCP SDK ({e}); run: pip install 'insane-review[mcp] @ git+https://github.com/fivetaku/insane-review'")
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
