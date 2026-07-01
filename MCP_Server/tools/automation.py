# MCP_Server/tools/automation.py
from __future__ import annotations

import logging
from typing import Dict, List, Union

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def clear_clip_envelope(
    ctx: Context, track_index: int, clip_index: int, device_index: int, parameter: Union[str, int]
) -> str:
    """Clear all automation for a device parameter within a clip."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("clear_clip_envelope", {
            "track_index": track_index, "clip_index": clip_index,
            "device_index": device_index, "parameter": parameter})
        return f"Cleared automation envelope for parameter '{parameter}'"
    except Exception as e:
        logger.error(f"Error clearing clip envelope: {str(e)}")
        return f"Error clearing clip envelope: {str(e)}"


@mcp.tool()
def insert_envelope_point(
    ctx: Context,
    track_index: int,
    clip_index: int,
    device_index: int,
    parameter: Union[str, int],
    time: float,
    value: float,
) -> str:
    """Insert a single automation breakpoint for a device parameter within a clip."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("insert_envelope_point", {
            "track_index": track_index, "clip_index": clip_index, "device_index": device_index,
            "parameter": parameter, "time": time, "value": value})
        return f"Inserted automation point at {time} beats, value={value}"
    except Exception as e:
        logger.error(f"Error inserting envelope point: {str(e)}")
        return f"Error inserting envelope point: {str(e)}"


@mcp.tool()
def insert_envelope_points(
    ctx: Context,
    track_index: int,
    clip_index: int,
    device_index: int,
    parameter: Union[str, int],
    points: List[Dict[str, float]],
) -> str:
    """
    Insert multiple automation breakpoints for a device parameter within a clip.

    Parameters:
    - points: List of {"time": beats, "value": value} dicts
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("insert_envelope_points", {
            "track_index": track_index, "clip_index": clip_index, "device_index": device_index,
            "parameter": parameter, "points": points})
        return f"Inserted {len(points)} automation points for parameter '{parameter}'"
    except Exception as e:
        logger.error(f"Error inserting envelope points: {str(e)}")
        return f"Error inserting envelope points: {str(e)}"
