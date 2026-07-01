# MCP_Server/server.py
"""Entry point: wires up the shared FastMCP instance and registers all tools."""
from __future__ import annotations

from . import tools  # noqa: F401 -- registers every @mcp.tool
from .mcp_instance import mcp


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
