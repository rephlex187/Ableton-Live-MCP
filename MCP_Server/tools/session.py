# MCP_Server/tools/session.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def get_session_info(ctx: Context) -> str:
    """Get detailed information about the current Ableton session."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_session_info")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting session info from Ableton: {str(e)}")
        return f"Error getting session info: {str(e)}"


@mcp.tool()
def set_tempo(ctx: Context, tempo: float) -> str:
    """
    Set the tempo of the Ableton session.

    Parameters:
    - tempo: The new tempo in BPM (20-999)
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_tempo", {"tempo": tempo})
        return f"Set tempo to {tempo} BPM"
    except Exception as e:
        logger.error(f"Error setting tempo: {str(e)}")
        return f"Error setting tempo: {str(e)}"


@mcp.tool()
def get_tempo(ctx: Context) -> str:
    """Get the current tempo of the Ableton session."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_tempo")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting tempo: {str(e)}")
        return f"Error getting tempo: {str(e)}"


@mcp.tool()
def set_time_signature(ctx: Context, numerator: int, denominator: int) -> str:
    """
    Set the time signature of the Ableton session.

    Parameters:
    - numerator: Beats per bar (e.g. 4)
    - denominator: Beat unit (e.g. 4)
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_time_signature", {"numerator": numerator, "denominator": denominator})
        return f"Set time signature to {numerator}/{denominator}"
    except Exception as e:
        logger.error(f"Error setting time signature: {str(e)}")
        return f"Error setting time signature: {str(e)}"


@mcp.tool()
def get_time_signature(ctx: Context) -> str:
    """Get the current time signature of the Ableton session."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_time_signature")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting time signature: {str(e)}")
        return f"Error getting time signature: {str(e)}"


@mcp.tool()
def set_metronome(ctx: Context, on: bool) -> str:
    """Turn the metronome on or off."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_metronome", {"on": on})
        return f"Metronome {'on' if result.get('metronome') else 'off'}"
    except Exception as e:
        logger.error(f"Error setting metronome: {str(e)}")
        return f"Error setting metronome: {str(e)}"


@mcp.tool()
def get_metronome(ctx: Context) -> str:
    """Get the metronome on/off state."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_metronome")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting metronome state: {str(e)}")
        return f"Error getting metronome state: {str(e)}"


@mcp.tool()
def set_clip_trigger_quantization(ctx: Context, quantization: int) -> str:
    """
    Set the global clip trigger quantization.

    Parameters:
    - quantization: 0=None, 1=8 Bars, 2=4 Bars, 3=2 Bars, 4=1 Bar,
      5=1/2, 6=1/4, 7=1/8, 8=1/16
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "set_clip_trigger_quantization", {"quantization": quantization})
        return f"Set clip trigger quantization to {result.get('clip_trigger_quantization')}"
    except Exception as e:
        logger.error(f"Error setting clip trigger quantization: {str(e)}")
        return f"Error setting clip trigger quantization: {str(e)}"


@mcp.tool()
def get_clip_trigger_quantization(ctx: Context) -> str:
    """Get the global clip trigger quantization."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_clip_trigger_quantization")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting clip trigger quantization: {str(e)}")
        return f"Error getting clip trigger quantization: {str(e)}"


@mcp.tool()
def undo(ctx: Context) -> str:
    """Undo the last action in Ableton Live."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("undo")
        return "Undid last action"
    except Exception as e:
        logger.error(f"Error undoing: {str(e)}")
        return f"Error undoing: {str(e)}"


@mcp.tool()
def redo(ctx: Context) -> str:
    """Redo the last undone action in Ableton Live."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("redo")
        return "Redid last undone action"
    except Exception as e:
        logger.error(f"Error redoing: {str(e)}")
        return f"Error redoing: {str(e)}"


@mcp.tool()
def can_undo(ctx: Context) -> str:
    """Check whether there is an action available to undo."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("can_undo")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error checking can_undo: {str(e)}")
        return f"Error checking can_undo: {str(e)}"


@mcp.tool()
def can_redo(ctx: Context) -> str:
    """Check whether there is an action available to redo."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("can_redo")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error checking can_redo: {str(e)}")
        return f"Error checking can_redo: {str(e)}"
