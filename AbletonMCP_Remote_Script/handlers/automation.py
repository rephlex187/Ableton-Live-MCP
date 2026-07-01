# AbletonMCP/handlers/automation.py
"""Clip envelope automation for device parameters."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import LiveApiError, get_track, get_clip, get_device, find_device_parameter

try:
    import Live.Envelope
    _EnvelopeEvent = Live.Envelope.EnvelopeEvent
except ImportError:  # pragma: no cover - exercised only inside Live
    class _EnvelopeEvent(object):
        """Stand-in used when `Live.Envelope` is unavailable (e.g. tests)."""

        def __init__(self, time, value):
            self.time = time
            self.value = value


def _existing_envelope(clip, param):
    """Clip.automation_envelope() is a getter: it returns an envelope only
    if one already exists (e.g. drawn in via the UI), and None otherwise --
    it does not create one."""
    return clip.automation_envelope(param)


def _get_or_create_envelope(clip, param):
    envelope = _existing_envelope(clip, param)
    if envelope is not None:
        return envelope
    # Clip.create_automation_envelope() is the actual creation call.
    envelope = clip.create_automation_envelope(param)
    if envelope is None:
        raise LiveApiError(
            "Could not create an automation envelope for parameter '{0}'".format(param.name))
    return envelope


def _make_event(time, value):
    # Envelope.create_event() expects a native Live.Envelope.EnvelopeEvent,
    # not plain floats/dicts/tuples -- only its positional constructor works.
    return _EnvelopeEvent(float(time), float(value))


@command("clear_clip_envelope")
def clear_clip_envelope(ctx, track_index, clip_index, device_index, parameter):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    device = get_device(track, device_index)
    param = find_device_parameter(device, parameter)
    envelope = _existing_envelope(clip, param)
    if envelope is not None:
        envelope.delete_events_in_range(0.0, 1000000.0)
    return {"cleared": True, "parameter": param.name}


@command("insert_envelope_point")
def insert_envelope_point(ctx, track_index, clip_index, device_index, parameter, time, value):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    device = get_device(track, device_index)
    param = find_device_parameter(device, parameter)
    envelope = _get_or_create_envelope(clip, param)
    envelope.create_event(_make_event(time, value))
    return {"inserted": True, "parameter": param.name, "time": time, "value": value}


@command("insert_envelope_points")
def insert_envelope_points(ctx, track_index, clip_index, device_index, parameter, points):
    track = get_track(ctx.song, track_index)
    clip = get_clip(track, clip_index)
    device = get_device(track, device_index)
    param = find_device_parameter(device, parameter)
    envelope = _get_or_create_envelope(clip, param)
    for point in points:
        envelope.create_event(_make_event(point["time"], point["value"]))
    return {"inserted": len(points), "parameter": param.name}
