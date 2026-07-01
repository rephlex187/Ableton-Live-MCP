# MCP_Server/tools/mixer.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def set_track_volume(ctx: Context, track_index: int, volume: float, track_type: str = "regular") -> str:
    """
    Set a track's volume.

    Parameters:
    - track_index: Index of the track
    - volume: Volume value (0.0-1.0, where ~0.85 is 0dB)
    - track_type: 'regular', 'return', or 'master'
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_volume", {
            "track_index": track_index, "volume": volume, "track_type": track_type})
        return f"Set track {track_index} volume to {result.get('volume')}"
    except Exception as e:
        logger.error(f"Error setting track volume: {str(e)}")
        return f"Error setting track volume: {str(e)}"


@mcp.tool()
def get_track_volume(ctx: Context, track_index: int, track_type: str = "regular") -> str:
    """Get a track's current volume."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "get_track_volume", {"track_index": track_index, "track_type": track_type})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting track volume: {str(e)}")
        return f"Error getting track volume: {str(e)}"


@mcp.tool()
def set_track_panning(ctx: Context, track_index: int, panning: float, track_type: str = "regular") -> str:
    """
    Set a track's pan position.

    Parameters:
    - panning: -1.0 (full left) to 1.0 (full right)
    - track_type: 'regular', 'return', or 'master'
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_panning", {
            "track_index": track_index, "panning": panning, "track_type": track_type})
        return f"Set track {track_index} panning to {result.get('panning')}"
    except Exception as e:
        logger.error(f"Error setting track panning: {str(e)}")
        return f"Error setting track panning: {str(e)}"


@mcp.tool()
def get_track_panning(ctx: Context, track_index: int, track_type: str = "regular") -> str:
    """Get a track's current pan position."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "get_track_panning", {"track_index": track_index, "track_type": track_type})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting track panning: {str(e)}")
        return f"Error getting track panning: {str(e)}"


@mcp.tool()
def get_track_sends(ctx: Context, track_index: int, track_type: str = "regular") -> str:
    """List a track's send levels to each return track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "get_track_sends", {"track_index": track_index, "track_type": track_type})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting track sends: {str(e)}")
        return f"Error getting track sends: {str(e)}"


@mcp.tool()
def set_track_send(
    ctx: Context, track_index: int, send_index: int, value: float, track_type: str = "regular"
) -> str:
    """
    Set a track's send level to a return track.

    Parameters:
    - send_index: Index of the send (matches the return track's index)
    - value: Send level (0.0-1.0)
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_send", {
            "track_index": track_index, "send_index": send_index,
            "value": value, "track_type": track_type})
        return f"Set track {track_index} send {send_index} to {result.get('value')}"
    except Exception as e:
        logger.error(f"Error setting track send: {str(e)}")
        return f"Error setting track send: {str(e)}"


@mcp.tool()
def set_track_crossfader_assign(
    ctx: Context, track_index: int, assign: str, track_type: str = "regular"
) -> str:
    """
    Assign a track to a crossfader side.

    Parameters:
    - assign: 'A', 'B', or 'None'
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_crossfader_assign", {
            "track_index": track_index, "assign": assign, "track_type": track_type})
        return f"Set track {track_index} crossfader assign to {result.get('crossfade_assign')}"
    except Exception as e:
        logger.error(f"Error setting crossfader assign: {str(e)}")
        return f"Error setting crossfader assign: {str(e)}"


@mcp.tool()
def set_master_volume(ctx: Context, volume: float) -> str:
    """Set the master track's volume (0.0-1.0)."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_master_volume", {"volume": volume})
        return f"Set master volume to {result.get('volume')}"
    except Exception as e:
        logger.error(f"Error setting master volume: {str(e)}")
        return f"Error setting master volume: {str(e)}"


@mcp.tool()
def get_master_volume(ctx: Context) -> str:
    """Get the master track's current volume."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_master_volume")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting master volume: {str(e)}")
        return f"Error getting master volume: {str(e)}"


@mcp.tool()
def set_crossfader(ctx: Context, value: float) -> str:
    """Set the crossfader position (-1.0 = full A, 1.0 = full B)."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_crossfader", {"value": value})
        return f"Set crossfader to {result.get('crossfader')}"
    except Exception as e:
        logger.error(f"Error setting crossfader: {str(e)}")
        return f"Error setting crossfader: {str(e)}"


@mcp.tool()
def get_crossfader(ctx: Context) -> str:
    """Get the current crossfader position."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_crossfader")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting crossfader: {str(e)}")
        return f"Error getting crossfader: {str(e)}"
