# AbletonMCP/handlers/clips.py
"""Session-view clip slots, MIDI notes, and arrangement clip helpers."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import (
    LiveApiError,
    get_track,
    get_clip,
    get_clip_slot,
    serialize_clip,
)


@command("create_clip")
def create_clip(ctx, track_index, clip_index, length=4.0):
    track = get_track(ctx.song, track_index)
    slot = get_clip_slot(track, clip_index)
    if slot.has_clip:
        raise LiveApiError("Clip slot {0} already has a clip".format(clip_index))
    slot.create_clip(float(length))
    return {"name": slot.clip.name, "length": slot.clip.length}


@command("delete_clip")
def delete_clip(ctx, track_index, clip_index):
    track = get_track(ctx.song, track_index)
    slot = get_clip_slot(track, clip_index)
    if not slot.has_clip:
        raise LiveApiError("No clip in slot {0}".format(clip_index))
    slot.delete_clip()
    return {"deleted": True}


@command("duplicate_clip")
def duplicate_clip(ctx, track_index, from_clip_index, to_clip_index):
    track = get_track(ctx.song, track_index)
    from_slot = get_clip_slot(track, from_clip_index)
    to_slot = get_clip_slot(track, to_clip_index)
    if not from_slot.has_clip:
        raise LiveApiError("No clip in slot {0}".format(from_clip_index))
    if to_slot.has_clip:
        raise LiveApiError("Destination slot {0} already has a clip".format(to_clip_index))
    from_slot.duplicate_clip_to(to_slot)
    return serialize_clip(to_slot.clip)


@command("fire_clip")
def fire_clip(ctx, track_index, clip_index):
    track = get_track(ctx.song, track_index)
    slot = get_clip_slot(track, clip_index)
    if not slot.has_clip:
        raise LiveApiError("No clip in slot {0}".format(clip_index))
    slot.fire()
    return {"fired": True}


@command("stop_clip")
def stop_clip(ctx, track_index, clip_index):
    track = get_track(ctx.song, track_index)
    slot = get_clip_slot(track, clip_index)
    slot.stop()
    return {"stopped": True}


@command("stop_all_clips")
def stop_all_clips(ctx):
    ctx.song.stop_all_clips()
    return {"stopped": True}


@command("get_clip_info")
def get_clip_info(ctx, track_index, clip_index):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    return serialize_clip(clip)


@command("set_clip_name")
def set_clip_name(ctx, track_index, clip_index, name):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    clip.name = name
    return {"name": clip.name}


@command("set_clip_color")
def set_clip_color(ctx, track_index, clip_index, color_index):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    clip.color_index = int(color_index)
    return {"color_index": clip.color_index}


@command("set_clip_looping")
def set_clip_looping(ctx, track_index, clip_index, looping):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    clip.looping = bool(looping)
    return {"looping": clip.looping}


@command("set_clip_loop_region")
def set_clip_loop_region(ctx, track_index, clip_index, start, end):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    clip.loop_start = float(start)
    clip.loop_end = float(end)
    return {"loop_start": clip.loop_start, "loop_end": clip.loop_end}


@command("quantize_clip")
def quantize_clip(ctx, track_index, clip_index, quantization, amount=1.0):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    clip.quantize(int(quantization), float(amount))
    return {"quantized": True}


@command("add_notes_to_clip")
def add_notes_to_clip(ctx, track_index, clip_index, notes):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)

    new_notes = [
        (
            note.get("pitch", 60),
            note.get("start_time", 0.0),
            note.get("duration", 0.25),
            note.get("velocity", 100),
            note.get("mute", False),
        )
        for note in notes
    ]

    # `add_new_notes`/the "extended" note API takes a native Live struct, not
    # a plain dict, and what that struct type is has proven inconsistent
    # across Live versions/builds. `get_notes`/`set_notes` take plain tuples
    # of primitives and are stable, so additive behavior is implemented by
    # reading the existing notes and writing back the union.
    existing_notes = list(clip.get_notes(0.0, 0, 1000000.0, 128))
    clip.set_notes(tuple(existing_notes + new_notes))

    return {"note_count": len(notes)}


@command("get_notes_from_clip")
def get_notes_from_clip(ctx, track_index, clip_index, from_pitch=0, pitch_span=128,
                         from_time=0.0, time_span=1000000.0):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)

    if hasattr(clip, "get_notes_extended"):
        raw_notes = clip.get_notes_extended(
            from_pitch=int(from_pitch), pitch_span=int(pitch_span),
            from_time=float(from_time), time_span=float(time_span))
        notes = [
            {
                "pitch": n.pitch,
                "start_time": n.start_time,
                "duration": n.duration,
                "velocity": n.velocity,
                "mute": n.mute,
                "probability": getattr(n, "probability", 1.0),
            }
            for n in raw_notes
        ]
    else:
        raw_notes = clip.get_notes(
            float(from_time), int(from_pitch), float(time_span), int(pitch_span))
        notes = [
            {
                "pitch": n[0],
                "start_time": n[1],
                "duration": n[2],
                "velocity": n[3],
                "mute": bool(n[4]),
            }
            for n in raw_notes
        ]

    return {"notes": notes, "note_count": len(notes)}


@command("remove_notes_from_clip")
def remove_notes_from_clip(ctx, track_index, clip_index, from_pitch=0, pitch_span=128,
                            from_time=0.0, time_span=1000000.0):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)

    if hasattr(clip, "remove_notes_extended"):
        clip.remove_notes_extended(
            from_pitch=int(from_pitch), pitch_span=int(pitch_span),
            from_time=float(from_time), time_span=float(time_span))
    else:
        clip.remove_notes(
            float(from_time), int(from_pitch), float(time_span), int(pitch_span))

    return {"removed": True}


@command("duplicate_clip_to_arrangement")
def duplicate_clip_to_arrangement(ctx, track_index, clip_index, arrangement_time):
    # duplicate_clip_to_arrangement lives on Track, not Song.
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    track.duplicate_clip_to_arrangement(clip, float(arrangement_time))
    return {"duplicated": True, "arrangement_time": float(arrangement_time)}


@command("list_arrangement_clips")
def list_arrangement_clips(ctx, track_index):
    track = get_track(ctx.song, track_index)
    clips = list(track.arrangement_clips)
    return {
        "clips": [
            dict(serialize_clip(c), index=i, start_time=c.start_time)
            for i, c in enumerate(clips)
        ]
    }


@command("delete_arrangement_clip")
def delete_arrangement_clip(ctx, track_index, clip_index):
    track = get_track(ctx.song, track_index)
    clips = list(track.arrangement_clips)
    if clip_index < 0 or clip_index >= len(clips):
        raise LiveApiError("Arrangement clip index {0} out of range (0-{1})".format(
            clip_index, len(clips) - 1))
    track.delete_clip(clips[clip_index])
    return {"deleted": True}
