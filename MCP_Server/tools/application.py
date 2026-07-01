# MCP_Server/tools/application.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def get_application_info(ctx: Context) -> str:
    """Get the running Ableton Live application version."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_application_info")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting application info: {str(e)}")
        return f"Error getting application info: {str(e)}"
