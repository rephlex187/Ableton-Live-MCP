from AbletonMCP_Remote_Script.dispatcher import dispatch
from tests.fakes.live_objects import (
    FakeChain,
    FakeDevice,
    FakeDrumPad,
    FakeParameter,
    make_context,
)


def _track_with_device(ctx, device):
    ctx.song.tracks[0].devices.append(device)
    return 0


def test_list_and_get_device_info():
    ctx = make_context()
    idx = _track_with_device(ctx, FakeDevice(name="Operator"))
    r = dispatch(ctx, "list_devices", {"track_index": idx})
    assert r["result"]["devices"][0]["name"] == "Operator"

    r = dispatch(ctx, "get_device_info", {"track_index": idx, "device_index": 0})
    assert r["result"]["name"] == "Operator"

    r = dispatch(ctx, "get_device_info", {"track_index": idx, "device_index": 5})
    assert r["status"] == "error"


def test_delete_and_toggle_device():
    ctx = make_context()
    idx = _track_with_device(ctx, FakeDevice(name="EQ Eight"))
    r = dispatch(ctx, "set_device_active", {"track_index": idx, "device_index": 0, "active": False})
    assert r["result"]["is_active"] is False

    r = dispatch(ctx, "delete_device", {"track_index": idx, "device_index": 0})
    assert r["status"] == "success"
    assert ctx.song.tracks[idx].devices == []


def test_list_and_get_and_set_device_parameter():
    ctx = make_context()
    params = [FakeParameter(name="Cutoff", value=0.5, min=0.0, max=1.0)]
    idx = _track_with_device(ctx, FakeDevice(name="Auto Filter", parameters=params))

    r = dispatch(ctx, "list_device_parameters", {"track_index": idx, "device_index": 0})
    assert r["result"]["parameters"][0]["name"] == "Cutoff"

    r = dispatch(ctx, "get_device_parameter", {
        "track_index": idx, "device_index": 0, "parameter": "Cutoff"})
    assert r["result"]["value"] == 0.5

    r = dispatch(ctx, "set_device_parameter", {
        "track_index": idx, "device_index": 0, "parameter": "Cutoff", "value": 2.0})
    assert r["result"]["value"] == 1.0  # clamped to max

    r = dispatch(ctx, "set_device_parameter", {
        "track_index": idx, "device_index": 0, "parameter": "Missing", "value": 1.0})
    assert r["status"] == "error"

    r = dispatch(ctx, "get_device_parameter", {
        "track_index": idx, "device_index": 0, "parameter": 0})
    assert r["result"]["name"] == "Cutoff"


def test_rack_chains_require_rack_device():
    ctx = make_context()
    idx = _track_with_device(ctx, FakeDevice(name="Operator"))
    r = dispatch(ctx, "list_rack_chains", {"track_index": idx, "device_index": 0})
    assert r["status"] == "error"

    rack = FakeDevice(name="Instrument Rack", can_have_chains=True,
                       chains=[FakeChain(name="Chain 1")])
    idx = _track_with_device(ctx, rack)
    r = dispatch(ctx, "list_rack_chains", {"track_index": idx, "device_index": 1})
    assert r["result"]["chains"][0]["name"] == "Chain 1"

    r = dispatch(ctx, "get_chain_info", {"track_index": idx, "device_index": 1, "chain_index": 0})
    assert r["result"]["name"] == "Chain 1"

    r = dispatch(ctx, "get_chain_info", {"track_index": idx, "device_index": 1, "chain_index": 9})
    assert r["status"] == "error"


def test_list_drum_pads_only_returns_populated_pads():
    ctx = make_context()
    pads = [
        FakeDrumPad(note=36, name="Kick", chains=[FakeChain()]),
        FakeDrumPad(note=38, name="Empty", chains=[]),
    ]
    rack = FakeDevice(name="Drum Rack", can_have_drum_pads=True, drum_pads=pads)
    idx = _track_with_device(ctx, rack)

    r = dispatch(ctx, "list_drum_pads", {"track_index": idx, "device_index": 0})
    assert len(r["result"]["drum_pads"]) == 1
    assert r["result"]["drum_pads"][0]["name"] == "Kick"

    non_drum = FakeDevice(name="Operator")
    idx2 = _track_with_device(ctx, non_drum)
    r = dispatch(ctx, "list_drum_pads", {"track_index": idx2, "device_index": 1})
    assert r["status"] == "error"


def test_automation_envelope_clear_and_insert_points():
    ctx = make_context()
    params = [FakeParameter(name="Cutoff", value=0.5)]
    idx = _track_with_device(ctx, FakeDevice(name="Auto Filter", parameters=params))
    dispatch(ctx, "create_clip", {"track_index": idx, "clip_index": 0, "length": 4.0})

    r = dispatch(ctx, "insert_envelope_point", {
        "track_index": idx, "clip_index": 0, "device_index": 0,
        "parameter": "Cutoff", "time": 1.0, "value": 0.8})
    assert r["status"] == "success"

    r = dispatch(ctx, "insert_envelope_points", {
        "track_index": idx, "clip_index": 0, "device_index": 0, "parameter": "Cutoff",
        "points": [{"time": 2.0, "value": 0.2}, {"time": 3.0, "value": 0.9}]})
    assert r["result"]["inserted"] == 2

    clip = ctx.song.tracks[idx].clip_slots[0].clip
    envelope = clip.automation_envelope(params[0])
    assert len(envelope.points) == 3

    r = dispatch(ctx, "clear_clip_envelope", {
        "track_index": idx, "clip_index": 0, "device_index": 0, "parameter": "Cutoff"})
    assert r["status"] == "success"
    assert envelope.cleared is True
