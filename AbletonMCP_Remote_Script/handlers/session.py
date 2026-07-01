# AbletonMCP/handlers/session.py
"""Global song-level settings: tempo, time signature, metronome, undo/redo."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import LiveApiError


@command("get_session_info")
def get_session_info(ctx):
    song = ctx.song
    master = song.master_track
    return {
        "tempo": song.tempo,
        "signature_numerator": song.signature_numerator,
        "signature_denominator": song.signature_denominator,
        "metronome": song.metronome,
        "clip_trigger_quantization": int(song.clip_trigger_quantization),
        "is_playing": song.is_playing,
        "current_song_time": song.current_song_time,
        "loop": song.loop,
        "loop_start": song.loop_start,
        "loop_length": song.loop_length,
        "track_count": len(song.tracks),
        "return_track_count": len(song.return_tracks),
        "scene_count": len(song.scenes),
        "master_track": {
            "name": "Master",
            "volume": master.mixer_device.volume.value,
            "panning": master.mixer_device.panning.value,
        },
    }


@command("set_tempo")
def set_tempo(ctx, tempo):
    tempo = float(tempo)
    if tempo < 20.0 or tempo > 999.0:
        raise LiveApiError("Tempo {0} out of range (20-999)".format(tempo))
    ctx.song.tempo = tempo
    return {"tempo": ctx.song.tempo}


@command("get_tempo")
def get_tempo(ctx):
    return {"tempo": ctx.song.tempo}


@command("set_time_signature")
def set_time_signature(ctx, numerator, denominator):
    ctx.song.signature_numerator = int(numerator)
    ctx.song.signature_denominator = int(denominator)
    return {
        "signature_numerator": ctx.song.signature_numerator,
        "signature_denominator": ctx.song.signature_denominator,
    }


@command("get_time_signature")
def get_time_signature(ctx):
    return {
        "signature_numerator": ctx.song.signature_numerator,
        "signature_denominator": ctx.song.signature_denominator,
    }


@command("set_metronome")
def set_metronome(ctx, on):
    ctx.song.metronome = bool(on)
    return {"metronome": ctx.song.metronome}


@command("get_metronome")
def get_metronome(ctx):
    return {"metronome": ctx.song.metronome}


@command("set_clip_trigger_quantization")
def set_clip_trigger_quantization(ctx, quantization):
    quantization = int(quantization)
    if quantization < 0 or quantization > 8:
        raise LiveApiError(
            "clip_trigger_quantization {0} out of range (0-8)".format(quantization))
    ctx.song.clip_trigger_quantization = quantization
    return {"clip_trigger_quantization": int(ctx.song.clip_trigger_quantization)}


@command("get_clip_trigger_quantization")
def get_clip_trigger_quantization(ctx):
    return {"clip_trigger_quantization": int(ctx.song.clip_trigger_quantization)}


@command("undo")
def undo(ctx):
    if not ctx.song.can_undo:
        raise LiveApiError("Nothing to undo")
    ctx.song.undo()
    return {"undone": True}


@command("redo")
def redo(ctx):
    if not ctx.song.can_redo:
        raise LiveApiError("Nothing to redo")
    ctx.song.redo()
    return {"redone": True}


@command("can_undo")
def can_undo(ctx):
    return {"can_undo": ctx.song.can_undo}


@command("can_redo")
def can_redo(ctx):
    return {"can_redo": ctx.song.can_redo}
