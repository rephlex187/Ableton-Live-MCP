# AbletonMCP/handlers/mixer.py
"""Volume, panning, sends, and crossfader control."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import LiveApiError, clamp, get_any_track


@command("set_track_volume")
def set_track_volume(ctx, track_index, volume, track_type="regular"):
    track = get_any_track(ctx.song, track_index, track_type)
    mixer = track.mixer_device
    mixer.volume.value = clamp(float(volume), mixer.volume.min, mixer.volume.max)
    return {"volume": mixer.volume.value}


@command("get_track_volume")
def get_track_volume(ctx, track_index, track_type="regular"):
    track = get_any_track(ctx.song, track_index, track_type)
    return {"volume": track.mixer_device.volume.value}


@command("set_track_panning")
def set_track_panning(ctx, track_index, panning, track_type="regular"):
    track = get_any_track(ctx.song, track_index, track_type)
    mixer = track.mixer_device
    mixer.panning.value = clamp(float(panning), mixer.panning.min, mixer.panning.max)
    return {"panning": mixer.panning.value}


@command("get_track_panning")
def get_track_panning(ctx, track_index, track_type="regular"):
    track = get_any_track(ctx.song, track_index, track_type)
    return {"panning": track.mixer_device.panning.value}


@command("get_track_sends")
def get_track_sends(ctx, track_index, track_type="regular"):
    track = get_any_track(ctx.song, track_index, track_type)
    sends = track.mixer_device.sends
    return_names = [rt.name for rt in ctx.song.return_tracks]
    return {
        "sends": [
            {
                "index": i,
                "return_track_name": return_names[i] if i < len(return_names) else None,
                "value": send.value,
            }
            for i, send in enumerate(sends)
        ]
    }


@command("set_track_send")
def set_track_send(ctx, track_index, send_index, value, track_type="regular"):
    track = get_any_track(ctx.song, track_index, track_type)
    sends = track.mixer_device.sends
    send_index = int(send_index)
    if send_index < 0 or send_index >= len(sends):
        raise LiveApiError("Send index {0} out of range (0-{1})".format(
            send_index, len(sends) - 1))
    send = sends[send_index]
    send.value = clamp(float(value), send.min, send.max)
    return {"index": send_index, "value": send.value}


@command("set_track_crossfader_assign")
def set_track_crossfader_assign(ctx, track_index, assign, track_type="regular"):
    mapping = {"A": 0, "NONE": 1, "B": 2}
    canonical_names = {0: "A", 1: "None", 2: "B"}
    key = str(assign).upper()
    if key not in mapping:
        raise LiveApiError("crossfader assign must be 'A', 'B', or 'None', got '{0}'".format(assign))
    track = get_any_track(ctx.song, track_index, track_type)
    value = mapping[key]
    track.mixer_device.crossfade_assign = value
    return {"crossfade_assign": canonical_names[value]}


@command("set_master_volume")
def set_master_volume(ctx, volume):
    mixer = ctx.song.master_track.mixer_device
    mixer.volume.value = clamp(float(volume), mixer.volume.min, mixer.volume.max)
    return {"volume": mixer.volume.value}


@command("get_master_volume")
def get_master_volume(ctx):
    return {"volume": ctx.song.master_track.mixer_device.volume.value}


@command("set_crossfader")
def set_crossfader(ctx, value):
    mixer = ctx.song.master_track.mixer_device
    mixer.crossfader.value = clamp(float(value), mixer.crossfader.min, mixer.crossfader.max)
    return {"crossfader": mixer.crossfader.value}


@command("get_crossfader")
def get_crossfader(ctx):
    return {"crossfader": ctx.song.master_track.mixer_device.crossfader.value}
