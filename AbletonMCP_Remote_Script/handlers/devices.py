# AbletonMCP/handlers/devices.py
"""Device listing, activation, parameters, and rack chains/drum pads."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import (
    LiveApiError,
    clamp,
    get_track,
    get_device,
    get_chain,
    find_device_parameter,
    serialize_device,
    serialize_device_parameter,
)


@command("list_devices")
def list_devices(ctx, track_index):
    track = get_track(ctx.song, track_index)
    return {"devices": [serialize_device(d, i) for i, d in enumerate(track.devices)]}


@command("get_device_info")
def get_device_info(ctx, track_index, device_index):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    return serialize_device(device, device_index)


@command("delete_device")
def delete_device(ctx, track_index, device_index):
    track = get_track(ctx.song, track_index)
    get_device(track, device_index)  # validate index
    track.delete_device(device_index)
    return {"deleted": True}


@command("set_device_active")
def set_device_active(ctx, track_index, device_index, active):
    # Device.is_active is read-only in real Live -- the actual on/off
    # toggle is exposed as the device's first parameter ("Device On").
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    if not device.parameters:
        raise LiveApiError("Device '{0}' has no parameters to toggle".format(device.name))
    device.parameters[0].value = 1.0 if active else 0.0
    return {"is_active": device.parameters[0].value >= 0.5}


@command("list_device_parameters")
def list_device_parameters(ctx, track_index, device_index):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    return {
        "parameters": [
            serialize_device_parameter(p, i) for i, p in enumerate(device.parameters)
        ]
    }


@command("get_device_parameter")
def get_device_parameter(ctx, track_index, device_index, parameter):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    param = find_device_parameter(device, parameter)
    return serialize_device_parameter(param)


@command("set_device_parameter")
def set_device_parameter(ctx, track_index, device_index, parameter, value):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    param = find_device_parameter(device, parameter)
    param.value = clamp(float(value), param.min, param.max)
    return serialize_device_parameter(param)


@command("list_rack_chains")
def list_rack_chains(ctx, track_index, device_index):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    if not getattr(device, "can_have_chains", False):
        raise LiveApiError("Device '{0}' does not have chains".format(device.name))
    return {
        "chains": [
            {"index": i, "name": chain.name, "mute": getattr(chain, "mute", False)}
            for i, chain in enumerate(device.chains)
        ]
    }


@command("get_chain_info")
def get_chain_info(ctx, track_index, device_index, chain_index):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    chain = get_chain(device, chain_index)
    return {
        "index": chain_index,
        "name": chain.name,
        "mute": getattr(chain, "mute", False),
        "solo": getattr(chain, "solo", False),
        "devices": [serialize_device(d, i) for i, d in enumerate(chain.devices)],
    }


@command("list_drum_pads")
def list_drum_pads(ctx, track_index, device_index):
    track = get_track(ctx.song, track_index)
    device = get_device(track, device_index)
    if not getattr(device, "can_have_drum_pads", False):
        raise LiveApiError("Device '{0}' does not have drum pads".format(device.name))
    pads = []
    for pad in device.drum_pads:
        if pad.chains:
            pads.append({
                "note": pad.note,
                "name": pad.name,
                "mute": getattr(pad, "mute", False),
                "solo": getattr(pad, "solo", False),
                "chain_count": len(pad.chains),
            })
    return {"drum_pads": pads}
