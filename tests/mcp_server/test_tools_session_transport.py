import json

from MCP_Server.tools import session, transport


def test_get_session_info_returns_pretty_json(fake_connection, ctx):
    fake_connection.responses["get_session_info"] = {"tempo": 128.0, "track_count": 3}
    result = session.get_session_info(ctx)
    assert json.loads(result) == {"tempo": 128.0, "track_count": 3}


def test_set_tempo_sends_correct_command(fake_connection, ctx):
    result = session.set_tempo(ctx, tempo=128.0)
    assert fake_connection.last_command == "set_tempo"
    assert fake_connection.last_params == {"tempo": 128.0}
    assert "128.0" in result


def test_set_tempo_reports_error(fake_connection, ctx):
    fake_connection.responses["set_tempo"] = Exception("Tempo out of range")
    result = session.set_tempo(ctx, tempo=5000.0)
    assert "Error" in result
    assert "Tempo out of range" in result


def test_set_time_signature_params(fake_connection, ctx):
    session.set_time_signature(ctx, numerator=3, denominator=4)
    assert fake_connection.last_command == "set_time_signature"
    assert fake_connection.last_params == {"numerator": 3, "denominator": 4}


def test_undo_redo_can_undo_can_redo(fake_connection, ctx):
    session.undo(ctx)
    assert fake_connection.last_command == "undo"
    session.redo(ctx)
    assert fake_connection.last_command == "redo"

    fake_connection.responses["can_undo"] = {"can_undo": True}
    assert json.loads(session.can_undo(ctx)) == {"can_undo": True}

    fake_connection.responses["can_redo"] = {"can_redo": False}
    assert json.loads(session.can_redo(ctx)) == {"can_redo": False}


def test_start_stop_continue_playback(fake_connection, ctx):
    transport.start_playback(ctx)
    assert fake_connection.last_command == "start_playback"
    transport.stop_playback(ctx)
    assert fake_connection.last_command == "stop_playback"
    transport.continue_playback(ctx)
    assert fake_connection.last_command == "continue_playback"


def test_set_loop_region_params(fake_connection, ctx):
    transport.set_loop_region(ctx, start=4.0, length=8.0)
    assert fake_connection.last_params == {"start": 4.0, "length": 8.0}


def test_jump_to_cue_point_params(fake_connection, ctx):
    transport.jump_to_cue_point(ctx, index=2)
    assert fake_connection.last_command == "jump_to_cue_point"
    assert fake_connection.last_params == {"index": 2}
