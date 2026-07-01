# MCP_Server/tools/browser.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


def _format_tree(item, indent=0):
    output = ""
    if item:
        prefix = "  " * indent
        name = item.get("name", "Unknown")
        uri = item.get("uri")
        output += f"{prefix}• {name}"
        if uri:
            output += f" (uri: {uri})"
        output += "\n"
        for child in item.get("children", []):
            output += _format_tree(child, indent + 1)
    return output


def _friendly_error(error_msg: str) -> str:
    if "Browser is not available" in error_msg:
        return "Error: The Ableton browser is not available. Make sure Ableton Live is fully loaded and try again."
    if "Could not access Live application" in error_msg:
        return "Error: Could not access the Ableton Live application. Make sure Ableton Live is running and the Remote Script is loaded."
    return f"Error: {error_msg}"


@mcp.tool()
def get_browser_tree(ctx: Context, category_type: str = "all") -> str:
    """
    Get a hierarchical tree of browser categories from Ableton.

    Parameters:
    - category_type: 'all', 'instruments', 'sounds', 'drums', 'audio_effects', 'midi_effects'
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_browser_tree", {"category_type": category_type})

        if "available_categories" in result and len(result.get("categories", [])) == 0:
            available = result.get("available_categories", [])
            return f"No categories found for '{category_type}'. Available: {', '.join(available)}"

        formatted = f"Browser tree for '{category_type}':\n\n"
        for category in result.get("categories", []):
            formatted += _format_tree(category)
            formatted += "\n"
        return formatted
    except Exception as e:
        logger.error(f"Error getting browser tree: {str(e)}")
        return _friendly_error(str(e))


@mcp.tool()
def get_browser_items_at_path(ctx: Context, path: str) -> str:
    """
    Get browser items at a specific path in Ableton's browser.

    Parameters:
    - path: e.g. "instruments/Bass" or any other available browser category
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_browser_items_at_path", {"path": path})

        if "error" in result and "available_categories" in result:
            available = result.get("available_categories", [])
            return f"Error: {result.get('error')}\nAvailable categories: {', '.join(available)}"

        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting browser items at path: {str(e)}")
        return _friendly_error(str(e))


@mcp.tool()
def get_browser_item(ctx: Context, uri: str = None, path: str = None) -> str:
    """Look up a single browser item by URI or by path."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_browser_item", {"uri": uri, "path": path})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting browser item: {str(e)}")
        return _friendly_error(str(e))


@mcp.tool()
def preview_browser_item(ctx: Context, item_uri: str) -> str:
    """Preview-play a browser item (sample/preset) without loading it onto a track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("preview_browser_item", {"item_uri": item_uri})
        return f"Previewing '{result.get('previewing')}'"
    except Exception as e:
        logger.error(f"Error previewing browser item: {str(e)}")
        return f"Error previewing browser item: {str(e)}"


@mcp.tool()
def stop_preview(ctx: Context) -> str:
    """Stop any currently playing browser preview."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("stop_preview")
        return "Stopped preview"
    except Exception as e:
        logger.error(f"Error stopping preview: {str(e)}")
        return f"Error stopping preview: {str(e)}"
