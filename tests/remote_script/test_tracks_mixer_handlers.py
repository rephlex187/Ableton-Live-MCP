import pytest

from AbletonMCP_Remote_Script.dispatcher import dispatch
from tests.fakes.live_objects import FakeParameter, FakeSong, make_context


def test_list_tracks_includes_regular_return_and_master():
    ctx = make_context()
    r = dispatch(ctx, "list_tracks", {})["result"]
    assert len(r["tracks"]) == len(ctx.song.tracks)
    assert len(r["return_tracks"]) == len(ctx.song.return_tracks)
    assert r["master_track"]["track_type"] == "master"


def test_get_track_info_out_of_range():
    ctx = make_context()
    r = dispatch(ctx, "get_track_info", {"track_index": 42})
    assert r["status"] == "error"


def test_create_midi_and_audio_and_return_tracks():
    ctx = make_context()
    n_before = len(ctx.song.tracks)
    r = dispatch(ctx, "create_midi_track", {"index": -1})
    assert r["result"]["index"] == n_before
    assert len(ctx.song.tracks) == n_before + 1

    r = dispatch(ctx, "create_audio_track", {"index": -1})
    assert len(ctx.song.tracks) == n_before + 2

    n_returns = len(ctx.song.return_tracks)
    dispatch(ctx, "create_return_track", {"index": -1})
    assert len(ctx.song.return_tracks) == n_returns + 1


def test_delete_return_track():
    ctx = make_context()
    n_returns = len(ctx.song.return_tracks)
    r = dispatch(ctx, "delete_return_track", {"return_track_index": 0})
    assert r["status"] == "success"
    assert len(ctx.song.return_tracks) == n_returns - 1

    r = dispatch(ctx, "delete_return_track", {"return_track_index": 99})
    assert r["status"] == "error"


def test_delete_and_duplicate_track():
    ctx = make_context()
    n_before = len(ctx.song.tracks)
    dispatch(ctx, "duplicate_track", {"track_index": 0})
    assert len(ctx.song.tracks) == n_before + 1

    dispatch(ctx, "delete_track", {"track_index": 0})
    assert len(ctx.song.tracks) == n_before


def test_set_track_name_color_mute_solo_arm():
    ctx = make_context()
    assert dispatch(ctx, "set_track_name", {"track_index": 0, "name": "Bass"})["result"]["name"] == "Bass"
    assert dispatch(ctx, "set_track_color", {"track_index": 0, "color_index": 5})["result"]["color_index"] == 5
    assert dispatch(ctx, "set_track_mute", {"track_index": 0, "mute": True})["result"]["mute"] is True
    assert dispatch(ctx, "set_track_solo", {"track_index": 0, "solo": True})["result"]["solo"] is True
    assert dispatch(ctx, "set_track_arm", {"track_index": 0, "arm": True})["result"]["arm"] is True


def test_set_track_arm_rejects_unarmable_track():
    ctx = make_context()
    ctx.song.tracks[0].can_be_armed = False
    r = dispatch(ctx, "set_track_arm", {"track_index": 0, "arm": True})
    assert r["status"] == "error"


@pytest.mark.parametrize("state", [0, 1, 2])
def test_set_track_monitoring_state_valid(state):
    ctx = make_context()
    r = dispatch(ctx, "set_track_monitoring_state", {"track_index": 0, "state": state})
    assert r["result"]["current_monitoring_state"] == state


def test_set_track_monitoring_state_invalid():
    ctx = make_context()
    r = dispatch(ctx, "set_track_monitoring_state", {"track_index": 0, "state": 9})
    assert r["status"] == "error"


def test_track_routing_get_and_set():
    ctx = make_context()
    routing = dispatch(ctx, "get_track_routing", {"track_index": 0})["result"]
    assert "Ext. In" in routing["available_input_routing_types"]

    r = dispatch(ctx, "set_track_input_routing_type", {"track_index": 0, "routing_type_name": "No Input"})
    assert r["result"]["input_routing_type"] == "No Input"

    r = dispatch(ctx, "set_track_input_routing_type", {"track_index": 0, "routing_type_name": "Nonexistent"})
    assert r["status"] == "error"


def test_fold_state_requires_group_track():
    ctx = make_context()
    r = dispatch(ctx, "set_track_fold_state", {"track_index": 0, "folded": True})
    assert r["status"] == "error"

    ctx.song.tracks[0].is_foldable = True
    r = dispatch(ctx, "set_track_fold_state", {"track_index": 0, "folded": True})
    assert r["result"]["fold_state"] is True


def test_volume_panning_clamped():
    ctx = make_context()
    r = dispatch(ctx, "set_track_volume", {"track_index": 0, "volume": 5.0})
    assert r["result"]["volume"] == ctx.song.tracks[0].mixer_device.volume.max

    r = dispatch(ctx, "set_track_panning", {"track_index": 0, "panning": -5.0})
    assert r["result"]["panning"] == ctx.song.tracks[0].mixer_device.panning.min


def test_get_track_volume_and_panning():
    ctx = make_context()
    assert dispatch(ctx, "get_track_volume", {"track_index": 0})["result"]["volume"] == \
        ctx.song.tracks[0].mixer_device.volume.value
    assert dispatch(ctx, "get_track_panning", {"track_index": 0})["result"]["panning"] == \
        ctx.song.tracks[0].mixer_device.panning.value


def test_output_routing_type_and_channel_setters():
    ctx = make_context()
    r = dispatch(ctx, "set_track_output_routing_type", {
        "track_index": 0, "routing_type_name": "Sends Only"})
    assert r["result"]["output_routing_type"] == "Sends Only"

    r = dispatch(ctx, "set_track_input_routing_channel", {"track_index": 0, "channel_name": "2"})
    assert r["result"]["input_routing_channel"] == "2"

    r = dispatch(ctx, "set_track_output_routing_channel", {
        "track_index": 0, "channel_name": "3/4"})
    assert r["result"]["output_routing_channel"] == "3/4"


def test_sends_get_and_set():
    ctx = make_context(song=FakeSong(num_return_tracks=2))
    ctx.song.tracks[0].mixer_device.sends = [FakeParameter() for _ in range(2)]
    r = dispatch(ctx, "get_track_sends", {"track_index": 0})["result"]
    assert len(r["sends"]) == 2

    r = dispatch(ctx, "set_track_send", {"track_index": 0, "send_index": 0, "value": 0.5})
    assert r["result"]["value"] == 0.5

    r = dispatch(ctx, "set_track_send", {"track_index": 0, "send_index": 9, "value": 0.5})
    assert r["status"] == "error"


def test_crossfader_assign_validates_value():
    ctx = make_context()
    r = dispatch(ctx, "set_track_crossfader_assign", {"track_index": 0, "assign": "A"})
    assert r["result"]["crossfade_assign"] == "A"

    r = dispatch(ctx, "set_track_crossfader_assign", {"track_index": 0, "assign": "invalid"})
    assert r["status"] == "error"


def test_master_volume_and_crossfader():
    ctx = make_context()
    r = dispatch(ctx, "set_master_volume", {"volume": 0.5})
    assert r["result"]["volume"] == 0.5
    assert dispatch(ctx, "get_master_volume", {})["result"]["volume"] == 0.5

    r = dispatch(ctx, "set_crossfader", {"value": 1.0})
    assert r["result"]["crossfader"] == 1.0
    assert dispatch(ctx, "get_crossfader", {})["result"]["crossfader"] == 1.0
