import pytest

from AbletonMCP_Remote_Script.dispatcher import dispatch
from tests.fakes.live_objects import make_context


def test_get_session_info():
    ctx = make_context()
    r = dispatch(ctx, "get_session_info", {})
    assert r["status"] == "success"
    assert r["result"]["tempo"] == 120.0
    assert r["result"]["track_count"] == len(ctx.song.tracks)
    assert r["result"]["master_track"]["name"] == "Master"


def test_set_tempo_success():
    ctx = make_context()
    r = dispatch(ctx, "set_tempo", {"tempo": 140.0})
    assert r["status"] == "success"
    assert ctx.song.tempo == 140.0


@pytest.mark.parametrize("bad_tempo", [10.0, 1200.0])
def test_set_tempo_out_of_range(bad_tempo):
    ctx = make_context()
    r = dispatch(ctx, "set_tempo", {"tempo": bad_tempo})
    assert r["status"] == "error"
    assert "out of range" in r["message"]


def test_set_and_get_time_signature():
    ctx = make_context()
    dispatch(ctx, "set_time_signature", {"numerator": 3, "denominator": 4})
    r = dispatch(ctx, "get_time_signature", {})
    assert r["result"] == {"signature_numerator": 3, "signature_denominator": 4}


def test_metronome_toggle():
    ctx = make_context()
    r = dispatch(ctx, "set_metronome", {"on": True})
    assert r["result"]["metronome"] is True
    assert dispatch(ctx, "get_metronome", {})["result"]["metronome"] is True


def test_clip_trigger_quantization_validates_range():
    ctx = make_context()
    assert dispatch(ctx, "set_clip_trigger_quantization", {"quantization": 3})["status"] == "success"
    r = dispatch(ctx, "set_clip_trigger_quantization", {"quantization": 99})
    assert r["status"] == "error"


def test_undo_redo_respect_can_flags():
    ctx = make_context()
    ctx.song.can_undo = False
    r = dispatch(ctx, "undo", {})
    assert r["status"] == "error"

    ctx.song.can_redo = True
    r = dispatch(ctx, "redo", {})
    assert r["status"] == "success"
    assert ctx.song._redo_called is True


def test_can_undo_can_redo_report_state():
    ctx = make_context()
    assert dispatch(ctx, "can_undo", {})["result"] == {"can_undo": True}
    assert dispatch(ctx, "can_redo", {})["result"] == {"can_redo": False}


def test_transport_start_stop_continue():
    ctx = make_context()
    assert dispatch(ctx, "start_playback", {})["result"]["playing"] is True
    assert dispatch(ctx, "stop_playback", {})["result"]["playing"] is False
    assert dispatch(ctx, "continue_playback", {})["result"]["playing"] is True


def test_set_get_position():
    ctx = make_context()
    dispatch(ctx, "set_position", {"beats": 32.0})
    assert dispatch(ctx, "get_position", {})["result"]["current_song_time"] == 32.0


def test_loop_controls():
    ctx = make_context()
    dispatch(ctx, "set_loop", {"enabled": True})
    dispatch(ctx, "set_loop_region", {"start": 8.0, "length": 16.0})
    r = dispatch(ctx, "get_loop", {})["result"]
    assert r == {"loop": True, "loop_start": 8.0, "loop_length": 16.0}


def test_punch_and_overdub():
    ctx = make_context()
    dispatch(ctx, "set_punch_in", {"enabled": True})
    dispatch(ctx, "set_punch_out", {"enabled": True})
    dispatch(ctx, "set_overdub", {"enabled": True})
    assert ctx.song.punch_in and ctx.song.punch_out
    assert dispatch(ctx, "get_overdub", {})["result"]["overdub"] is True


def test_session_record():
    ctx = make_context()
    dispatch(ctx, "set_session_record", {"enabled": True})
    r = dispatch(ctx, "get_session_record_status", {})["result"]
    assert r["session_record"] is True


def test_cue_points_list_jump_and_toggle():
    ctx = make_context()
    listed = dispatch(ctx, "list_cue_points", {})["result"]["cue_points"]
    assert len(listed) == 2

    r = dispatch(ctx, "jump_to_cue_point", {"index": 1})
    assert r["status"] == "success"
    assert ctx.song.cue_points[1].jumped is True

    bad = dispatch(ctx, "jump_to_cue_point", {"index": 99})
    assert bad["status"] == "error"

    r = dispatch(ctx, "toggle_cue_point", {})
    assert len(r["result"]["cue_points"]) == 3
