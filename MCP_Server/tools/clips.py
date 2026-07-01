# MCP_Server/tools/clips.py
from __future__ import annotations

import json
import logging
from typing import Dict, List, Union

from mcp.server.fastmcp import Context

from ..connection import get_ableton_connection
from ..mcp_instance import mcp

logger = logging.getLogger("AbletonMCPServer")


@mcp.tool()
def create_clip(ctx: Context, track_index: int, clip_index: int, length: float = 4.0) -> str:
    """
    Create a new MIDI clip in the specified track and clip slot.

    Parameters:
    - track_index: The index of the track to create the clip in
    - clip_index: The index of the clip slot to create the clip in
    - length: The length of the clip in beats (default: 4.0)
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("create_clip", {
            "track_index": track_index, "clip_index": clip_index, "length": length})
        return f"Created new clip at track {track_index}, slot {clip_index} with length {length} beats"
    except Exception as e:
        logger.error(f"Error creating clip: {str(e)}")
        return f"Error creating clip: {str(e)}"


@mcp.tool()
def delete_clip(ctx: Context, track_index: int, clip_index: int) -> str:
    """Delete the clip in the given track and slot."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("delete_clip", {"track_index": track_index, "clip_index": clip_index})
        return f"Deleted clip at track {track_index}, slot {clip_index}"
    except Exception as e:
        logger.error(f"Error deleting clip: {str(e)}")
        return f"Error deleting clip: {str(e)}"


@mcp.tool()
def duplicate_clip(ctx: Context, track_index: int, from_clip_index: int, to_clip_index: int) -> str:
    """Duplicate a clip from one slot to an empty slot on the same track."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("duplicate_clip", {
            "track_index": track_index, "from_clip_index": from_clip_index,
            "to_clip_index": to_clip_index})
        return f"Duplicated clip {from_clip_index} to slot {to_clip_index} on track {track_index}"
    except Exception as e:
        logger.error(f"Error duplicating clip: {str(e)}")
        return f"Error duplicating clip: {str(e)}"


@mcp.tool()
def fire_clip(ctx: Context, track_index: int, clip_index: int) -> str:
    """
    Start playing a clip.

    Parameters:
    - track_index: The index of the track containing the clip
    - clip_index: The index of the clip slot containing the clip
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("fire_clip", {"track_index": track_index, "clip_index": clip_index})
        return f"Started playing clip at track {track_index}, slot {clip_index}"
    except Exception as e:
        logger.error(f"Error firing clip: {str(e)}")
        return f"Error firing clip: {str(e)}"


@mcp.tool()
def stop_clip(ctx: Context, track_index: int, clip_index: int) -> str:
    """
    Stop playing a clip.

    Parameters:
    - track_index: The index of the track containing the clip
    - clip_index: The index of the clip slot containing the clip
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("stop_clip", {"track_index": track_index, "clip_index": clip_index})
        return f"Stopped clip at track {track_index}, slot {clip_index}"
    except Exception as e:
        logger.error(f"Error stopping clip: {str(e)}")
        return f"Error stopping clip: {str(e)}"


@mcp.tool()
def stop_all_clips(ctx: Context) -> str:
    """Stop all currently playing clips across the session."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("stop_all_clips")
        return "Stopped all clips"
    except Exception as e:
        logger.error(f"Error stopping all clips: {str(e)}")
        return f"Error stopping all clips: {str(e)}"


@mcp.tool()
def get_clip_info(ctx: Context, track_index: int, clip_index: int) -> str:
    """Get detailed information about a clip."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command(
            "get_clip_info", {"track_index": track_index, "clip_index": clip_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting clip info: {str(e)}")
        return f"Error getting clip info: {str(e)}"


@mcp.tool()
def set_clip_name(ctx: Context, track_index: int, clip_index: int, name: str) -> str:
    """
    Set the name of a clip.

    Parameters:
    - track_index: The index of the track containing the clip
    - clip_index: The index of the clip slot containing the clip
    - name: The new name for the clip
    """
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_clip_name", {
            "track_index": track_index, "clip_index": clip_index, "name": name})
        return f"Renamed clip at track {track_index}, slot {clip_index} to '{name}'"
    except Exception as e:
        logger.error(f"Error setting clip name: {str(e)}")
        return f"Error setting clip name: {str(e)}"


@mcp.tool()
def set_clip_color(ctx: Context, track_index: int, clip_index: int, color_index: int) -> str:
    """Set a clip's color by Live's palette color index."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_clip_color", {
            "track_index": track_index, "clip_index": clip_index, "color_index": color_index})
        return f"Set clip color to index {color_index}"
    except Exception as e:
        logger.error(f"Error setting clip color: {str(e)}")
        return f"Error setting clip color: {str(e)}"


@mcp.tool()
def set_clip_looping(ctx: Context, track_index: int, clip_index: int, looping: bool) -> str:
    """Enable or disable looping for a clip."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("set_clip_looping", {
            "track_index": track_index, "clip_index": clip_index, "looping": looping})
        return f"Clip looping set to {result.get('looping')}"
    except Exception as e:
        logger.error(f"Error setting clip looping: {str(e)}")
        return f"Error setting clip looping: {str(e)}"


@mcp.tool()
def set_clip_loop_region(ctx: Context, track_index: int, clip_index: int, start: float, end: float) -> str:
    """Set a clip's loop start/end points, in beats."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("set_clip_loop_region", {
            "track_index": track_index, "clip_index": clip_index, "start": start, "end": end})
        return f"Set clip loop region to {start}-{end} beats"
    except Exception as e:
        logger.error(f"Error setting clip loop region: {str(e)}")
        return f"Error setting clip loop region: {str(e)}"


@mcp.tool()
def quantize_clip(
    ctx: Context, track_index: int, clip_index: int, quantization: int, amount: float = 1.0
) -> str:
    """
    Quantize the notes in a MIDI clip.

    Parameters:
    - quantization: 4=1 Bar, 5=1/2, 6=1/4, 7=1/8, 8=1/16 (Live's quantization enum)
    - amount: 0.0-1.0, how strongly to snap notes to the grid
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("quantize_clip", {
            "track_index": track_index, "clip_index": clip_index,
            "quantization": quantization, "amount": amount})
        return f"Quantized clip at track {track_index}, slot {clip_index}"
    except Exception as e:
        logger.error(f"Error quantizing clip: {str(e)}")
        return f"Error quantizing clip: {str(e)}"


@mcp.tool()
def add_notes_to_clip(
    ctx: Context,
    track_index: int,
    clip_index: int,
    notes: List[Dict[str, Union[int, float, bool]]]
) -> str:
    """
    Add MIDI notes to a clip.

    Parameters:
    - track_index: The index of the track containing the clip
    - clip_index: The index of the clip slot containing the clip
    - notes: List of note dicts, each with pitch, start_time, duration, velocity, mute
      (and optionally probability, velocity_deviation)
    """
    try:
        ableton = get_ableton_connection()
        ableton.send_command("add_notes_to_clip", {
            "track_index": track_index, "clip_index": clip_index, "notes": notes})
        return f"Added {len(notes)} notes to clip at track {track_index}, slot {clip_index}"
    except Exception as e:
        logger.error(f"Error adding notes to clip: {str(e)}")
        return f"Error adding notes to clip: {str(e)}"


@mcp.tool()
def get_notes_from_clip(
    ctx: Context,
    track_index: int,
    clip_index: int,
    from_pitch: int = 0,
    pitch_span: int = 128,
    from_time: float = 0.0,
    time_span: float = 1000000.0,
) -> str:
    """Get the MIDI notes in a clip within the given pitch/time window."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("get_notes_from_clip", {
            "track_index": track_index, "clip_index": clip_index,
            "from_pitch": from_pitch, "pitch_span": pitch_span,
            "from_time": from_time, "time_span": time_span})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error getting notes from clip: {str(e)}")
        return f"Error getting notes from clip: {str(e)}"


@mcp.tool()
def remove_notes_from_clip(
    ctx: Context,
    track_index: int,
    clip_index: int,
    from_pitch: int = 0,
    pitch_span: int = 128,
    from_time: float = 0.0,
    time_span: float = 1000000.0,
) -> str:
    """Remove MIDI notes from a clip within the given pitch/time window."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("remove_notes_from_clip", {
            "track_index": track_index, "clip_index": clip_index,
            "from_pitch": from_pitch, "pitch_span": pitch_span,
            "from_time": from_time, "time_span": time_span})
        return f"Removed notes from clip at track {track_index}, slot {clip_index}"
    except Exception as e:
        logger.error(f"Error removing notes from clip: {str(e)}")
        return f"Error removing notes from clip: {str(e)}"


@mcp.tool()
def duplicate_clip_to_arrangement(
    ctx: Context, track_index: int, clip_index: int, arrangement_time: float
) -> str:
    """Duplicate a session clip into the arrangement view at the given time (beats)."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command("duplicate_clip_to_arrangement", {
            "track_index": track_index, "clip_index": clip_index,
            "arrangement_time": arrangement_time})
        return f"Duplicated clip to arrangement at {arrangement_time} beats"
    except Exception as e:
        logger.error(f"Error duplicating clip to arrangement: {str(e)}")
        return f"Error duplicating clip to arrangement: {str(e)}"


@mcp.tool()
def list_arrangement_clips(ctx: Context, track_index: int) -> str:
    """List the clips placed in the arrangement view for a track."""
    try:
        ableton = get_ableton_connection()
        result = ableton.send_command("list_arrangement_clips", {"track_index": track_index})
        return json.dumps(result, indent=2)
    except Exception as e:
        logger.error(f"Error listing arrangement clips: {str(e)}")
        return f"Error listing arrangement clips: {str(e)}"


@mcp.tool()
def delete_arrangement_clip(ctx: Context, track_index: int, clip_index: int) -> str:
    """Delete a clip from the arrangement view by its index (see list_arrangement_clips)."""
    try:
        ableton = get_ableton_connection()
        ableton.send_command(
            "delete_arrangement_clip", {"track_index": track_index, "clip_index": clip_index})
        return f"Deleted arrangement clip {clip_index} on track {track_index}"
    except Exception as e:
        logger.error(f"Error deleting arrangement clip: {str(e)}")
        return f"Error deleting arrangement clip: {str(e)}"
