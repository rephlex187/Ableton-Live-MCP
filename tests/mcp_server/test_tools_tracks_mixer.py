import json

from MCP_Server.tools import mixer, tracks


def test_create_midi_track_reports_name(fake_connection, ctx):
    fake_connection.responses["create_midi_track"] = {"index": 2, "name": "New MIDI"}
    result = tracks.create_midi_track(ctx, index=-1)
    assert fake_connection.last_command == "create_midi_track"
    assert fake_connection.last_params == {"index": -1}
    assert "New MIDI" in result


def test_delete_track_params(fake_connection, ctx):
    tracks.delete_track(ctx, track_index=2)
    assert fake_connection.last_command == "delete_track"
    assert fake_connection.last_params == {"track_index": 2}


def test_delete_return_track_params(fake_connection, ctx):
    tracks.delete_return_track(ctx, return_track_index=1)
    assert fake_connection.last_command == "delete_return_track"
    assert fake_connection.last_params == {"return_track_index": 1}


def test_set_track_arm_params(fake_connection, ctx):
    fake_connection.responses["set_track_arm"] = {"arm": True}
    result = tracks.set_track_arm(ctx, track_index=0, arm=True)
    assert fake_connection.last_params == {"track_index": 0, "arm": True}
    assert "True" in result


def test_get_track_routing_returns_json(fake_connection, ctx):
    fake_connection.responses["get_track_routing"] = {"input_routing_type": "Ext. In"}
    result = tracks.get_track_routing(ctx, track_index=0)
    assert json.loads(result) == {"input_routing_type": "Ext. In"}


def test_set_track_input_routing_type_params(fake_connection, ctx):
    tracks.set_track_input_routing_type(ctx, track_index=1, routing_type_name="No Input")
    assert fake_connection.last_command == "set_track_input_routing_type"
    assert fake_connection.last_params == {"track_index": 1, "routing_type_name": "No Input"}


def test_set_track_volume_defaults_to_regular_track_type(fake_connection, ctx):
    fake_connection.responses["set_track_volume"] = {"volume": 0.7}
    mixer.set_track_volume(ctx, track_index=0, volume=0.7)
    assert fake_connection.last_params == {"track_index": 0, "volume": 0.7, "track_type": "regular"}


def test_set_track_volume_accepts_return_track_type(fake_connection, ctx):
    mixer.set_track_volume(ctx, track_index=0, volume=0.7, track_type="return")
    assert fake_connection.last_params["track_type"] == "return"


def test_set_track_send_params(fake_connection, ctx):
    fake_connection.responses["set_track_send"] = {"index": 1, "value": 0.3}
    mixer.set_track_send(ctx, track_index=0, send_index=1, value=0.3)
    assert fake_connection.last_command == "set_track_send"
    assert fake_connection.last_params == {
        "track_index": 0, "send_index": 1, "value": 0.3, "track_type": "regular"}


def test_set_master_volume_and_crossfader(fake_connection, ctx):
    fake_connection.responses["set_master_volume"] = {"volume": 0.5}
    mixer.set_master_volume(ctx, volume=0.5)
    assert fake_connection.last_command == "set_master_volume"

    fake_connection.responses["set_crossfader"] = {"crossfader": -1.0}
    mixer.set_crossfader(ctx, value=-1.0)
    assert fake_connection.last_command == "set_crossfader"
    assert fake_connection.last_params == {"value": -1.0}
