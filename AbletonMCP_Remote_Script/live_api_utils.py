# AbletonMCP/live_api_utils.py
"""Pure helper functions for working with the Live Object Model (LOM).

Nothing in this module imports `_Framework`, so it can be imported and unit
tested outside of Ableton Live using fake stand-ins for Live's objects
(see tests/fakes/live_objects.py).
"""
from __future__ import absolute_import, print_function, unicode_literals


class LiveApiError(Exception):
    """Raised for user-facing errors (bad index, missing clip, etc.)."""
    pass


def clamp(value, lo, hi):
    return max(lo, min(hi, value))


def get_track(song, track_index):
    tracks = song.tracks
    if track_index < 0 or track_index >= len(tracks):
        raise LiveApiError("Track index {0} out of range (0-{1})".format(
            track_index, len(tracks) - 1))
    return tracks[track_index]


def get_return_track(song, return_track_index):
    tracks = song.return_tracks
    if return_track_index < 0 or return_track_index >= len(tracks):
        raise LiveApiError("Return track index {0} out of range (0-{1})".format(
            return_track_index, len(tracks) - 1))
    return tracks[return_track_index]


def get_any_track(song, track_index, track_type="regular"):
    """track_type: 'regular', 'return', or 'master'."""
    if track_type == "return":
        return get_return_track(song, track_index)
    if track_type == "master":
        return song.master_track
    return get_track(song, track_index)


def get_clip_slot(track, clip_index):
    slots = track.clip_slots
    if clip_index < 0 or clip_index >= len(slots):
        raise LiveApiError("Clip index {0} out of range (0-{1})".format(
            clip_index, len(slots) - 1))
    return slots[clip_index]


def get_clip(track, clip_index):
    slot = get_clip_slot(track, clip_index)
    if not slot.has_clip:
        raise LiveApiError("No clip in slot {0}".format(clip_index))
    return slot.clip


def get_device(track, device_index):
    devices = track.devices
    if device_index < 0 or device_index >= len(devices):
        raise LiveApiError("Device index {0} out of range (0-{1})".format(
            device_index, len(devices) - 1))
    return devices[device_index]


def get_chain(device, chain_index):
    if not getattr(device, "can_have_chains", False):
        raise LiveApiError("Device '{0}' does not have chains".format(
            getattr(device, "name", "?")))
    chains = device.chains
    if chain_index < 0 or chain_index >= len(chains):
        raise LiveApiError("Chain index {0} out of range (0-{1})".format(
            chain_index, len(chains) - 1))
    return chains[chain_index]


def get_scene(song, scene_index):
    scenes = song.scenes
    if scene_index < 0 or scene_index >= len(scenes):
        raise LiveApiError("Scene index {0} out of range (0-{1})".format(
            scene_index, len(scenes) - 1))
    return scenes[scene_index]


def find_device_parameter(device, parameter):
    """Locate a DeviceParameter by name (str) or index (int)."""
    parameters = device.parameters
    if isinstance(parameter, bool):
        raise LiveApiError("Parameter must be a name or an index, not a bool")
    if isinstance(parameter, int):
        if parameter < 0 or parameter >= len(parameters):
            raise LiveApiError("Parameter index {0} out of range (0-{1})".format(
                parameter, len(parameters) - 1))
        return parameters[parameter]

    for param in parameters:
        if param.name == parameter:
            return param
    raise LiveApiError("No parameter named '{0}' on device '{1}'".format(
        parameter, getattr(device, "name", "?")))


def get_device_type(device):
    try:
        if getattr(device, "can_have_drum_pads", False):
            return "drum_machine"
        if getattr(device, "can_have_chains", False):
            return "rack"
        class_display_name = getattr(device, "class_display_name", "") or ""
        class_name = getattr(device, "class_name", "") or ""
        if "instrument" in class_display_name.lower():
            return "instrument"
        if "audio_effect" in class_name.lower():
            return "audio_effect"
        if "midi_effect" in class_name.lower():
            return "midi_effect"
        return "unknown"
    except Exception:
        return "unknown"


def serialize_device_parameter(param, index=None):
    is_quantized = getattr(param, "is_quantized", False)
    result = {
        "name": param.name,
        "value": param.value,
        "min": param.min,
        "max": param.max,
        "is_quantized": is_quantized,
    }
    if index is not None:
        result["index"] = index
    # param.value_items raises (rather than being merely absent) on
    # non-quantized parameters, so only read it when it's actually valid.
    if is_quantized:
        value_items = getattr(param, "value_items", None)
        if value_items:
            result["value_items"] = list(value_items)
    return result


def serialize_device(device, index=None):
    result = {
        "name": device.name,
        "class_name": getattr(device, "class_name", ""),
        "class_display_name": getattr(device, "class_display_name", ""),
        "type": get_device_type(device),
        "is_active": getattr(device, "is_active", True),
        "can_have_chains": getattr(device, "can_have_chains", False),
        "can_have_drum_pads": getattr(device, "can_have_drum_pads", False),
        "parameter_count": len(device.parameters),
    }
    if index is not None:
        result["index"] = index
    return result


def serialize_clip_slot(slot, index):
    clip_info = None
    if slot.has_clip:
        clip_info = serialize_clip(slot.clip)
    return {
        "index": index,
        "has_clip": slot.has_clip,
        "has_stop_button": getattr(slot, "has_stop_button", True),
        "clip": clip_info,
    }


def serialize_clip(clip):
    return {
        "name": clip.name,
        "length": clip.length,
        "is_playing": getattr(clip, "is_playing", False),
        "is_recording": getattr(clip, "is_recording", False),
        "is_audio_clip": getattr(clip, "is_audio_clip", False),
        "is_midi_clip": getattr(clip, "is_midi_clip", False),
        "looping": getattr(clip, "looping", False),
        "loop_start": getattr(clip, "loop_start", 0.0),
        "loop_end": getattr(clip, "loop_end", 0.0),
        "start_marker": getattr(clip, "start_marker", 0.0),
        "end_marker": getattr(clip, "end_marker", 0.0),
        "muted": getattr(clip, "muted", False),
        "color": getattr(clip, "color", None),
        "signature_numerator": getattr(clip, "signature_numerator", 4),
        "signature_denominator": getattr(clip, "signature_denominator", 4),
    }


def serialize_track(track, index, track_type="regular"):
    devices = [serialize_device(d, i) for i, d in enumerate(track.devices)]
    mixer = track.mixer_device
    result = {
        "index": index,
        "track_type": track_type,
        "name": track.name,
        "is_audio_track": getattr(track, "has_audio_input", False),
        "is_midi_track": getattr(track, "has_midi_input", False),
        # The master track has no mute/solo property at all (accessing it
        # raises, rather than being merely absent), so it's excluded here
        # the same way arm already was.
        "mute": track.mute if track_type != "master" else False,
        "solo": track.solo if track_type != "master" else False,
        "arm": getattr(track, "arm", False) if track_type == "regular" else False,
        "volume": mixer.volume.value,
        "panning": mixer.panning.value,
        "devices": devices,
    }
    if track_type != "master":
        result["color_index"] = getattr(track, "color_index", None)
    if track_type == "regular":
        result["clip_slots"] = [
            serialize_clip_slot(s, i) for i, s in enumerate(track.clip_slots)
        ]
        is_foldable = getattr(track, "is_foldable", False)
        result["is_foldable"] = is_foldable
        # track.fold_state raises (rather than just being absent) on tracks
        # that aren't foldable, so only read it when it's actually valid.
        result["fold_state"] = track.fold_state if is_foldable else False
    return result


def serialize_scene(scene, index):
    return {
        "index": index,
        "name": scene.name,
        "color": getattr(scene, "color", None),
        "is_empty": getattr(scene, "is_empty", True),
        "tempo": getattr(scene, "tempo", -1),
        "tempo_enabled": getattr(scene, "tempo_enabled", False),
        "is_triggered": getattr(scene, "is_triggered", False),
    }
