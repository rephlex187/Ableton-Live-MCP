# AbletonMCP/handlers/tracks.py
"""Track lifecycle, properties, and routing."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import (
    LiveApiError,
    get_track,
    get_return_track,
    serialize_track,
)


@command("list_tracks")
def list_tracks(ctx):
    song = ctx.song
    return {
        "tracks": [serialize_track(t, i, "regular") for i, t in enumerate(song.tracks)],
        "return_tracks": [
            serialize_track(t, i, "return") for i, t in enumerate(song.return_tracks)
        ],
        "master_track": serialize_track(song.master_track, 0, "master"),
    }


@command("get_track_info")
def get_track_info(ctx, track_index):
    track = get_track(ctx.song, track_index)
    return serialize_track(track, track_index, "regular")


@command("get_return_track_info")
def get_return_track_info(ctx, return_track_index):
    track = get_return_track(ctx.song, return_track_index)
    return serialize_track(track, return_track_index, "return")


@command("get_master_track_info")
def get_master_track_info(ctx):
    return serialize_track(ctx.song.master_track, 0, "master")


@command("create_midi_track")
def create_midi_track(ctx, index=-1):
    ctx.song.create_midi_track(index)
    new_index = len(ctx.song.tracks) - 1 if index == -1 else index
    track = ctx.song.tracks[new_index]
    return {"index": new_index, "name": track.name}


@command("create_audio_track")
def create_audio_track(ctx, index=-1):
    ctx.song.create_audio_track(index)
    new_index = len(ctx.song.tracks) - 1 if index == -1 else index
    track = ctx.song.tracks[new_index]
    return {"index": new_index, "name": track.name}


@command("create_return_track")
def create_return_track(ctx, index=-1):
    # Real Live's Song.create_return_track() takes no arguments at all --
    # unlike create_midi_track/create_audio_track, new return tracks are
    # always appended at the end. `index` is accepted for API symmetry but
    # has no effect beyond selecting which arg gets used to report the index.
    ctx.song.create_return_track()
    new_index = len(ctx.song.return_tracks) - 1
    track = ctx.song.return_tracks[new_index]
    return {"index": new_index, "name": track.name}


@command("delete_track")
def delete_track(ctx, track_index):
    get_track(ctx.song, track_index)  # validate index
    ctx.song.delete_track(track_index)
    return {"deleted": True, "index": track_index}


@command("delete_return_track")
def delete_return_track(ctx, return_track_index):
    get_return_track(ctx.song, return_track_index)  # validate index
    ctx.song.delete_return_track(return_track_index)
    return {"deleted": True, "index": return_track_index}


@command("duplicate_track")
def duplicate_track(ctx, track_index):
    get_track(ctx.song, track_index)  # validate index
    ctx.song.duplicate_track(track_index)
    new_index = track_index + 1
    return {"index": new_index, "name": ctx.song.tracks[new_index].name}


@command("set_track_name")
def set_track_name(ctx, track_index, name):
    track = get_track(ctx.song, track_index)
    track.name = name
    return {"name": track.name}


@command("set_track_color")
def set_track_color(ctx, track_index, color_index):
    track = get_track(ctx.song, track_index)
    track.color_index = int(color_index)
    return {"color_index": track.color_index}


@command("set_track_mute")
def set_track_mute(ctx, track_index, mute):
    track = get_track(ctx.song, track_index)
    track.mute = bool(mute)
    return {"mute": track.mute}


@command("set_track_solo")
def set_track_solo(ctx, track_index, solo):
    track = get_track(ctx.song, track_index)
    track.solo = bool(solo)
    return {"solo": track.solo}


@command("set_track_arm")
def set_track_arm(ctx, track_index, arm):
    track = get_track(ctx.song, track_index)
    if not getattr(track, "can_be_armed", True):
        raise LiveApiError("Track '{0}' cannot be armed".format(track.name))
    track.arm = bool(arm)
    return {"arm": track.arm}


@command("set_track_monitoring_state")
def set_track_monitoring_state(ctx, track_index, state):
    state = int(state)
    if state not in (0, 1, 2):
        raise LiveApiError(
            "Monitoring state must be 0 (in), 1 (auto), or 2 (off), got {0}".format(state))
    track = get_track(ctx.song, track_index)
    track.current_monitoring_state = state
    return {"current_monitoring_state": track.current_monitoring_state}


@command("get_track_routing")
def get_track_routing(ctx, track_index):
    track = get_track(ctx.song, track_index)

    def type_name(routing_type):
        return routing_type.display_name if routing_type is not None else None

    def names(routing_types):
        return [rt.display_name for rt in (routing_types or [])]

    return {
        "input_routing_type": type_name(getattr(track, "input_routing_type", None)),
        "output_routing_type": type_name(getattr(track, "output_routing_type", None)),
        "input_routing_channel": type_name(getattr(track, "input_routing_channel", None)),
        "output_routing_channel": type_name(getattr(track, "output_routing_channel", None)),
        "available_input_routing_types": names(
            getattr(track, "available_input_routing_types", [])),
        "available_output_routing_types": names(
            getattr(track, "available_output_routing_types", [])),
        "available_input_routing_channels": names(
            getattr(track, "available_input_routing_channels", [])),
        "available_output_routing_channels": names(
            getattr(track, "available_output_routing_channels", [])),
    }


def _select_routing(available, name):
    for routing in available:
        if routing.display_name == name:
            return routing
    raise LiveApiError("Routing option '{0}' not available".format(name))


@command("set_track_input_routing_type")
def set_track_input_routing_type(ctx, track_index, routing_type_name):
    track = get_track(ctx.song, track_index)
    track.input_routing_type = _select_routing(
        track.available_input_routing_types, routing_type_name)
    return {"input_routing_type": track.input_routing_type.display_name}


@command("set_track_output_routing_type")
def set_track_output_routing_type(ctx, track_index, routing_type_name):
    track = get_track(ctx.song, track_index)
    track.output_routing_type = _select_routing(
        track.available_output_routing_types, routing_type_name)
    return {"output_routing_type": track.output_routing_type.display_name}


@command("set_track_input_routing_channel")
def set_track_input_routing_channel(ctx, track_index, channel_name):
    track = get_track(ctx.song, track_index)
    track.input_routing_channel = _select_routing(
        track.available_input_routing_channels, channel_name)
    return {"input_routing_channel": track.input_routing_channel.display_name}


@command("set_track_output_routing_channel")
def set_track_output_routing_channel(ctx, track_index, channel_name):
    track = get_track(ctx.song, track_index)
    track.output_routing_channel = _select_routing(
        track.available_output_routing_channels, channel_name)
    return {"output_routing_channel": track.output_routing_channel.display_name}


@command("set_track_fold_state")
def set_track_fold_state(ctx, track_index, folded):
    track = get_track(ctx.song, track_index)
    if not getattr(track, "is_foldable", False):
        raise LiveApiError("Track '{0}' is not a group track".format(track.name))
    track.fold_state = bool(folded)
    return {"fold_state": track.fold_state}
