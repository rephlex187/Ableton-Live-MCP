# MCP_Server/tools/tracks.py
from __future__ import annotations

import json
import logging

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def list_tracks(ctx: Context) -> str:
    """List all regular tracks, return tracks, and the master track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("list_tracks")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing tracks: {str(e)}")
        return f"Error listing tracks: {str(e)}"


@mcp.tool()
def get_track_info(ctx: Context, track_index: int) -> str:
    """
    Get detailed information about a specific track in Ableton.

    Parameters:
    - track_index: The index of the track to get information about
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_track_info", {"track_index": track_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting track info from Ableton: {str(e)}")
        return f"Error getting track info: {str(e)}"


@mcp.tool()
def get_return_track_info(ctx: Context, return_track_index: int) -> str:
    """Get detailed information about a return track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "get_return_track_info", {"return_track_index": return_track_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting return track info: {str(e)}")
        return f"Error getting return track info: {str(e)}"


@mcp.tool()
def get_master_track_info(ctx: Context) -> str:
    """Get detailed information about the master track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_master_track_info")
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting master track info: {str(e)}")
        return f"Error getting master track info: {str(e)}"


@mcp.tool()
def create_midi_track(ctx: Context, index: int = -1) -> str:
    """
    Create a new MIDI track in the Ableton session.

    Parameters:
    - index: The index to insert the track at (-1 = end of list)
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("create_midi_track", {"index": index})
        return f"Created new MIDI track: {result.get('name', 'unknown')}"
    except Exception as e:
        logger.error(f"Error creating MIDI track: {str(e)}")
        return f"Error creating MIDI track: {str(e)}"


@mcp.tool()
def create_audio_track(ctx: Context, index: int = -1) -> str:
    """
    Create a new audio track in the Ableton session.

    Parameters:
    - index: The index to insert the track at (-1 = end of list)
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("create_audio_track", {"index": index})
        return f"Created new audio track: {result.get('name', 'unknown')}"
    except Exception as e:
        logger.error(f"Error creating audio track: {str(e)}")
        return f"Error creating audio track: {str(e)}"


@mcp.tool()
def create_return_track(ctx: Context, index: int = -1) -> str:
    """
    Create a new return track in the Ableton session.

    Parameters:
    - index: The index to insert the return track at (-1 = end of list)
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("create_return_track", {"index": index})
        return f"Created new return track: {result.get('name', 'unknown')}"
    except Exception as e:
        logger.error(f"Error creating return track: {str(e)}")
        return f"Error creating return track: {str(e)}"


@mcp.tool()
def delete_track(ctx: Context, track_index: int) -> str:
    """Delete the track at the given index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("delete_track", {"track_index": track_index})
        return f"Deleted track {track_index}"
    except Exception as e:
        logger.error(f"Error deleting track: {str(e)}")
        return f"Error deleting track: {str(e)}"


@mcp.tool()
def delete_return_track(ctx: Context, return_track_index: int) -> str:
    """Delete the return track at the given index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("delete_return_track", {"return_track_index": return_track_index})
        return f"Deleted return track {return_track_index}"
    except Exception as e:
        logger.error(f"Error deleting return track: {str(e)}")
        return f"Error deleting return track: {str(e)}"


@mcp.tool()
def duplicate_track(ctx: Context, track_index: int) -> str:
    """Duplicate the track at the given index."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("duplicate_track", {"track_index": track_index})
        return f"Duplicated track {track_index} -> new track '{result.get('name')}' at index {result.get('index')}"
    except Exception as e:
        logger.error(f"Error duplicating track: {str(e)}")
        return f"Error duplicating track: {str(e)}"


@mcp.tool()
def set_track_name(ctx: Context, track_index: int, name: str) -> str:
    """
    Set the name of a track.

    Parameters:
    - track_index: The index of the track to rename
    - name: The new name for the track
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_name", {"track_index": track_index, "name": name})
        return f"Renamed track to: {result.get('name', name)}"
    except Exception as e:
        logger.error(f"Error setting track name: {str(e)}")
        return f"Error setting track name: {str(e)}"


@mcp.tool()
def set_track_color(ctx: Context, track_index: int, color_index: int) -> str:
    """Set a track's color by Live's palette color index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_color", {"track_index": track_index, "color_index": color_index})
        return f"Set track {track_index} color to index {color_index}"
    except Exception as e:
        logger.error(f"Error setting track color: {str(e)}")
        return f"Error setting track color: {str(e)}"


@mcp.tool()
def set_track_mute(ctx: Context, track_index: int, mute: bool) -> str:
    """Mute or unmute a track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_mute", {"track_index": track_index, "mute": mute})
        return f"Track {track_index} mute set to {result.get('mute')}"
    except Exception as e:
        logger.error(f"Error setting track mute: {str(e)}")
        return f"Error setting track mute: {str(e)}"


@mcp.tool()
def set_track_solo(ctx: Context, track_index: int, solo: bool) -> str:
    """Solo or unsolo a track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_solo", {"track_index": track_index, "solo": solo})
        return f"Track {track_index} solo set to {result.get('solo')}"
    except Exception as e:
        logger.error(f"Error setting track solo: {str(e)}")
        return f"Error setting track solo: {str(e)}"


@mcp.tool()
def set_track_arm(ctx: Context, track_index: int, arm: bool) -> str:
    """Arm or disarm a track for recording."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_track_arm", {"track_index": track_index, "arm": arm})
        return f"Track {track_index} arm set to {result.get('arm')}"
    except Exception as e:
        logger.error(f"Error setting track arm: {str(e)}")
        return f"Error setting track arm: {str(e)}"


@mcp.tool()
def set_track_monitoring_state(ctx: Context, track_index: int, state: int) -> str:
    """
    Set a track's input monitoring state.

    Parameters:
    - state: 0 = In, 1 = Auto, 2 = Off
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_monitoring_state", {"track_index": track_index, "state": state})
        return f"Set track {track_index} monitoring state to {state}"
    except Exception as e:
        logger.error(f"Error setting monitoring state: {str(e)}")
        return f"Error setting monitoring state: {str(e)}"


@mcp.tool()
def get_track_routing(ctx: Context, track_index: int) -> str:
    """Get a track's input/output routing types, channels, and available options."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_track_routing", {"track_index": track_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting track routing: {str(e)}")
        return f"Error getting track routing: {str(e)}"


@mcp.tool()
def set_track_input_routing_type(ctx: Context, track_index: int, routing_type_name: str) -> str:
    """Set a track's input routing type by display name (see get_track_routing)."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_input_routing_type",
            {"track_index": track_index, "routing_type_name": routing_type_name})
        return f"Set track {track_index} input routing to '{routing_type_name}'"
    except Exception as e:
        logger.error(f"Error setting input routing type: {str(e)}")
        return f"Error setting input routing type: {str(e)}"


@mcp.tool()
def set_track_output_routing_type(ctx: Context, track_index: int, routing_type_name: str) -> str:
    """Set a track's output routing type by display name (see get_track_routing)."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_output_routing_type",
            {"track_index": track_index, "routing_type_name": routing_type_name})
        return f"Set track {track_index} output routing to '{routing_type_name}'"
    except Exception as e:
        logger.error(f"Error setting output routing type: {str(e)}")
        return f"Error setting output routing type: {str(e)}"


@mcp.tool()
def set_track_input_routing_channel(ctx: Context, track_index: int, channel_name: str) -> str:
    """Set a track's input routing channel by display name (see get_track_routing)."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_input_routing_channel",
            {"track_index": track_index, "channel_name": channel_name})
        return f"Set track {track_index} input routing channel to '{channel_name}'"
    except Exception as e:
        logger.error(f"Error setting input routing channel: {str(e)}")
        return f"Error setting input routing channel: {str(e)}"


@mcp.tool()
def set_track_output_routing_channel(ctx: Context, track_index: int, channel_name: str) -> str:
    """Set a track's output routing channel by display name (see get_track_routing)."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_output_routing_channel",
            {"track_index": track_index, "channel_name": channel_name})
        return f"Set track {track_index} output routing channel to '{channel_name}'"
    except Exception as e:
        logger.error(f"Error setting output routing channel: {str(e)}")
        return f"Error setting output routing channel: {str(e)}"


@mcp.tool()
def set_track_fold_state(ctx: Context, track_index: int, folded: bool) -> str:
    """Expand or collapse a group track."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "set_track_fold_state", {"track_index": track_index, "folded": folded})
        return f"Set track {track_index} fold state to {folded}"
    except Exception as e:
        logger.error(f"Error setting fold state: {str(e)}")
        return f"Error setting fold state: {str(e)}"
