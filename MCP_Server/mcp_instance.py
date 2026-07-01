# MCP_Server/mcp_instance.py
"""Shared FastMCP instance and lifespan, kept separate from server.py and
tools/* to avoid circular imports (tool modules import `mcp` from here;
server.py imports both `mcp` and the `tools` package)."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator, Dict

from mcp.server.fastmcp import FastMCP

from . import connection

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("AbletonMCPServer")


@asynccontextmanager
async def server_lifespan(server: FastMCP) -> AsyncIterator[Dict[str, Any]]:
    try:
        logger.info("AbletonMCP server starting up")
        try:
            connection.get_ableton_connection()
            logger.info("Successfully connected to Ableton on startup")
        except Exception as e:
            logger.warning(f"Could not connect to Ableton on startup: {str(e)}")
            logger.warning("Make sure the Ableton Remote Script is running")
        yield {}
    finally:
        if connection._ableton_connection:
            logger.info("Disconnecting from Ableton on shutdown")
            connection._ableton_connection.disconnect()
            connection.reset_connection()
        logger.info("AbletonMCP server shut down")


mcp = FastMCP(
    "AbletonMCP",
    instructions="Ableton Live integration through the Model Context Protocol",
    lifespan=server_lifespan,
)
