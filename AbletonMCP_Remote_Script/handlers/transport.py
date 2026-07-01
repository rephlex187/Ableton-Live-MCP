# AbletonMCP/handlers/transport.py
"""Playback, looping, recording and cue point control."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import LiveApiError


@command("start_playback")
def start_playback(ctx):
    ctx.song.start_playing()
    return {"playing": ctx.song.is_playing}


@command("stop_playback")
def stop_playback(ctx):
    ctx.song.stop_playing()
    return {"playing": ctx.song.is_playing}


@command("continue_playback")
def continue_playback(ctx):
    ctx.song.continue_playing()
    return {"playing": ctx.song.is_playing}


@command("set_position")
def set_position(ctx, beats):
    ctx.song.current_song_time = float(beats)
    return {"current_song_time": ctx.song.current_song_time}


@command("get_position")
def get_position(ctx):
    return {"current_song_time": ctx.song.current_song_time}


@command("set_loop")
def set_loop(ctx, enabled):
    ctx.song.loop = bool(enabled)
    return {"loop": ctx.song.loop}


@command("get_loop")
def get_loop(ctx):
    return {
        "loop": ctx.song.loop,
        "loop_start": ctx.song.loop_start,
        "loop_length": ctx.song.loop_length,
    }


@command("set_loop_region")
def set_loop_region(ctx, start, length):
    ctx.song.loop_start = float(start)
    ctx.song.loop_length = float(length)
    return {"loop_start": ctx.song.loop_start, "loop_length": ctx.song.loop_length}


@command("set_punch_in")
def set_punch_in(ctx, enabled):
    ctx.song.punch_in = bool(enabled)
    return {"punch_in": ctx.song.punch_in}


@command("set_punch_out")
def set_punch_out(ctx, enabled):
    ctx.song.punch_out = bool(enabled)
    return {"punch_out": ctx.song.punch_out}


@command("set_overdub")
def set_overdub(ctx, enabled):
    ctx.song.overdub = bool(enabled)
    return {"overdub": ctx.song.overdub}


@command("get_overdub")
def get_overdub(ctx):
    return {"overdub": ctx.song.overdub}


@command("set_session_record")
def set_session_record(ctx, enabled):
    ctx.song.session_record = bool(enabled)
    return {"session_record": ctx.song.session_record}


@command("get_session_record_status")
def get_session_record_status(ctx):
    return {
        "session_record": ctx.song.session_record,
        "session_record_status": getattr(ctx.song, "session_record_status", None),
    }


@command("list_cue_points")
def list_cue_points(ctx):
    return {
        "cue_points": [
            {"index": i, "name": cp.name, "time": cp.time}
            for i, cp in enumerate(ctx.song.cue_points)
        ]
    }


@command("jump_to_cue_point")
def jump_to_cue_point(ctx, index):
    cue_points = ctx.song.cue_points
    index = int(index)
    if index < 0 or index >= len(cue_points):
        raise LiveApiError("Cue point index {0} out of range (0-{1})".format(
            index, len(cue_points) - 1))
    cue_points[index].jump()
    return {"jumped_to": index}


@command("toggle_cue_point")
def toggle_cue_point(ctx):
    ctx.song.set_or_delete_cue()
    return {
        "cue_points": [
            {"index": i, "name": cp.name, "time": cp.time}
            for i, cp in enumerate(ctx.song.cue_points)
        ]
    }
