# MCP_Server/tools/scenes.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def list_scenes(ctx: Context) -> str:
    """List all scenes in the session."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("list_scenes")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing scenes: {str(e)}")
        return f"Error listing scenes: {str(e)}"


@mcp.tool()
def get_scene_info(ctx: Context, scene_index: int) -> str:
    """Get detailed information about a scene."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_scene_info", {"scene_index": scene_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting scene info: {str(e)}")
        return f"Error getting scene info: {str(e)}"


@mcp.tool()
def create_scene(ctx: Context, index: int = -1) -> str:
    """Create a new scene (index=-1 appends at the end)."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("create_scene", {"index": index})
        return f"Created scene '{result.get('name')}' at index {result.get('index')}"
    except Exception as e:
        logger.error(f"Error creating scene: {str(e)}")
        return f"Error creating scene: {str(e)}"


@mcp.tool()
def delete_scene(ctx: Context, scene_index: int) -> str:
    """Delete the scene at the given index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("delete_scene", {"scene_index": scene_index})
        return f"Deleted scene {scene_index}"
    except Exception as e:
        logger.error(f"Error deleting scene: {str(e)}")
        return f"Error deleting scene: {str(e)}"


@mcp.tool()
def duplicate_scene(ctx: Context, scene_index: int) -> str:
    """Duplicate the scene at the given index."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("duplicate_scene", {"scene_index": scene_index})
        return f"Duplicated scene {scene_index} -> new scene '{result.get('name')}' at index {result.get('index')}"
    except Exception as e:
        logger.error(f"Error duplicating scene: {str(e)}")
        return f"Error duplicating scene: {str(e)}"


@mcp.tool()
def fire_scene(ctx: Context, scene_index: int) -> str:
    """Fire (launch) the scene at the given index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("fire_scene", {"scene_index": scene_index})
        return f"Fired scene {scene_index}"
    except Exception as e:
        logger.error(f"Error firing scene: {str(e)}")
        return f"Error firing scene: {str(e)}"


@mcp.tool()
def set_scene_name(ctx: Context, scene_index: int, name: str) -> str:
    """Rename a scene."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_scene_name", {"scene_index": scene_index, "name": name})
        return f"Renamed scene {scene_index} to '{result.get('name')}'"
    except Exception as e:
        logger.error(f"Error setting scene name: {str(e)}")
        return f"Error setting scene name: {str(e)}"


@mcp.tool()
def set_scene_color(ctx: Context, scene_index: int, color_index: int) -> str:
    """Set a scene's color by Live's palette color index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_scene_color", {"scene_index": scene_index, "color_index": color_index})
        return f"Set scene {scene_index} color to index {color_index}"
    except Exception as e:
        logger.error(f"Error setting scene color: {str(e)}")
        return f"Error setting scene color: {str(e)}"


@mcp.tool()
def set_scene_tempo(ctx: Context, scene_index: int, tempo: float, enabled: bool = True) -> str:
    """Set (or clear, if enabled=False) a scene's tempo lock."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "set_scene_tempo", {"scene_index": scene_index, "tempo": tempo, "enabled": enabled})
        if result.get("enabled"):
            return f"Set scene {scene_index} tempo to {result.get('tempo')}"
        return f"Cleared scene {scene_index} tempo lock"
    except Exception as e:
        logger.error(f"Error setting scene tempo: {str(e)}")
        return f"Error setting scene tempo: {str(e)}"
