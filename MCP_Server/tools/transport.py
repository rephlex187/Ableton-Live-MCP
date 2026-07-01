# MCP_Server/tools/transport.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def start_playback(ctx: Context) -> str:
    """Start playing the Ableton session."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("start_playback")
        return "Started playback"
    except Exception as e:
        logger.error(f"Error starting playback: {str(e)}")
        return f"Error starting playback: {str(e)}"


@mcp.tool()
def stop_playback(ctx: Context) -> str:
    """Stop playing the Ableton session."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("stop_playback")
        return "Stopped playback"
    except Exception as e:
        logger.error(f"Error stopping playback: {str(e)}")
        return f"Error stopping playback: {str(e)}"


@mcp.tool()
def continue_playback(ctx: Context) -> str:
    """Resume playback from the current position without resetting it."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("continue_playback")
        return "Continued playback"
    except Exception as e:
        logger.error(f"Error continuing playback: {str(e)}")
        return f"Error continuing playback: {str(e)}"


@mcp.tool()
def set_position(ctx: Context, beats: float) -> str:
    """Move the arrangement playhead to the given position, in beats."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_position", {"beats": beats})
        return f"Set song position to {beats} beats"
    except Exception as e:
        logger.error(f"Error setting position: {str(e)}")
        return f"Error setting position: {str(e)}"


@mcp.tool()
def get_position(ctx: Context) -> str:
    """Get the current arrangement playhead position, in beats."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_position")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting position: {str(e)}")
        return f"Error getting position: {str(e)}"


@mcp.tool()
def set_loop(ctx: Context, enabled: bool) -> str:
    """Enable or disable arrangement loop."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_loop", {"enabled": enabled})
        return f"Loop {'enabled' if result.get('loop') else 'disabled'}"
    except Exception as e:
        logger.error(f"Error setting loop: {str(e)}")
        return f"Error setting loop: {str(e)}"


@mcp.tool()
def get_loop(ctx: Context) -> str:
    """Get the current loop state, start, and length (in beats)."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_loop")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting loop state: {str(e)}")
        return f"Error getting loop state: {str(e)}"


@mcp.tool()
def set_loop_region(ctx: Context, start: float, length: float) -> str:
    """Set the arrangement loop region, in beats."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_loop_region", {"start": start, "length": length})
        return f"Set loop region to start={start}, length={length} beats"
    except Exception as e:
        logger.error(f"Error setting loop region: {str(e)}")
        return f"Error setting loop region: {str(e)}"


@mcp.tool()
def set_punch_in(ctx: Context, enabled: bool) -> str:
    """Enable or disable punch-in recording."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_punch_in", {"enabled": enabled})
        return f"Punch-in {'enabled' if enabled else 'disabled'}"
    except Exception as e:
        logger.error(f"Error setting punch-in: {str(e)}")
        return f"Error setting punch-in: {str(e)}"


@mcp.tool()
def set_punch_out(ctx: Context, enabled: bool) -> str:
    """Enable or disable punch-out recording."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_punch_out", {"enabled": enabled})
        return f"Punch-out {'enabled' if enabled else 'disabled'}"
    except Exception as e:
        logger.error(f"Error setting punch-out: {str(e)}")
        return f"Error setting punch-out: {str(e)}"


@mcp.tool()
def set_overdub(ctx: Context, enabled: bool) -> str:
    """Enable or disable MIDI overdub recording."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_overdub", {"enabled": enabled})
        return f"Overdub {'enabled' if enabled else 'disabled'}"
    except Exception as e:
        logger.error(f"Error setting overdub: {str(e)}")
        return f"Error setting overdub: {str(e)}"


@mcp.tool()
def get_overdub(ctx: Context) -> str:
    """Get the current overdub state."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_overdub")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting overdub state: {str(e)}")
        return f"Error getting overdub state: {str(e)}"


@mcp.tool()
def set_session_record(ctx: Context, enabled: bool) -> str:
    """Arm/disarm session record mode."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_session_record", {"enabled": enabled})
        return f"Session record {'enabled' if enabled else 'disabled'}"
    except Exception as e:
        logger.error(f"Error setting session record: {str(e)}")
        return f"Error setting session record: {str(e)}"


@mcp.tool()
def get_session_record_status(ctx: Context) -> str:
    """Get the current session record status."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_session_record_status")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting session record status: {str(e)}")
        return f"Error getting session record status: {str(e)}"


@mcp.tool()
def list_cue_points(ctx: Context) -> str:
    """List all cue points in the arrangement."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("list_cue_points")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing cue points: {str(e)}")
        return f"Error listing cue points: {str(e)}"


@mcp.tool()
def jump_to_cue_point(ctx: Context, index: int) -> str:
    """Jump the playhead to the cue point at the given index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("jump_to_cue_point", {"index": index})
        return f"Jumped to cue point {index}"
    except Exception as e:
        logger.error(f"Error jumping to cue point: {str(e)}")
        return f"Error jumping to cue point: {str(e)}"


@mcp.tool()
def toggle_cue_point(ctx: Context) -> str:
    """Create or delete a cue point at the current playhead position."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("toggle_cue_point")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error toggling cue point: {str(e)}")
        return f"Error toggling cue point: {str(e)}"
