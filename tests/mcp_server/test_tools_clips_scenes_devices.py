import json

from MCP_Server.tools import clips, devices, scenes


def test_create_clip_params_and_message(fake_connection, ctx):
    result = clips.create_clip(ctx, track_index=0, clip_index=1, length=8.0)
    assert fake_connection.last_command == "create_clip"
    assert fake_connection.last_params == {"track_index": 0, "clip_index": 1, "length": 8.0}
    assert "8.0" in result


def test_add_notes_to_clip_passes_notes_through(fake_connection, ctx):
    notes = [{"pitch": 60, "start_time": 0.0, "duration": 0.5, "velocity": 100, "mute": False}]
    result = clips.add_notes_to_clip(ctx, track_index=0, clip_index=0, notes=notes)
    assert fake_connection.last_params == {"track_index": 0, "clip_index": 0, "notes": notes}
    assert "1 notes" in result


def test_get_notes_from_clip_defaults(fake_connection, ctx):
    fake_connection.responses["get_notes_from_clip"] = {"notes": [], "note_count": 0}
    clips.get_notes_from_clip(ctx, track_index=0, clip_index=0)
    assert fake_connection.last_params == {
        "track_index": 0, "clip_index": 0, "from_pitch": 0, "pitch_span": 128,
        "from_time": 0.0, "time_span": 1000000.0,
    }


def test_duplicate_clip_to_arrangement_params(fake_connection, ctx):
    clips.duplicate_clip_to_arrangement(ctx, track_index=0, clip_index=0, arrangement_time=16.0)
    assert fake_connection.last_command == "duplicate_clip_to_arrangement"
    assert fake_connection.last_params == {
        "track_index": 0, "clip_index": 0, "arrangement_time": 16.0}


def test_fire_scene_and_create_scene(fake_connection, ctx):
    scenes.fire_scene(ctx, scene_index=1)
    assert fake_connection.last_command == "fire_scene"
    assert fake_connection.last_params == {"scene_index": 1}

    fake_connection.responses["create_scene"] = {"index": 3, "name": "Scene 3"}
    result = scenes.create_scene(ctx, index=-1)
    assert "Scene 3" in result


def test_set_scene_tempo_enabled_and_disabled_messages(fake_connection, ctx):
    fake_connection.responses["set_scene_tempo"] = {"tempo": 90.0, "enabled": True}
    result = scenes.set_scene_tempo(ctx, scene_index=0, tempo=90.0, enabled=True)
    assert "90.0" in result

    fake_connection.responses["set_scene_tempo"] = {"tempo": -1, "enabled": False}
    result = scenes.set_scene_tempo(ctx, scene_index=0, tempo=90.0, enabled=False)
    assert "Cleared" in result


def test_load_instrument_or_effect_success_and_failure(fake_connection, ctx):
    fake_connection.responses["load_browser_item"] = {"loaded": True, "item_name": "Bass"}
    result = devices.load_instrument_or_effect(ctx, track_index=0, uri="query:Bass")
    assert fake_connection.last_command == "load_browser_item"
    assert fake_connection.last_params == {"track_index": 0, "item_uri": "query:Bass"}
    assert "Bass" in result

    fake_connection.responses["load_browser_item"] = {"loaded": False}
    result = devices.load_instrument_or_effect(ctx, track_index=0, uri="query:Bass")
    assert "Failed" in result


def test_load_drum_kit_composes_multiple_commands(fake_connection, ctx):
    fake_connection.responses["load_browser_item"] = {"loaded": True, "item_name": "Drum Rack"}
    fake_connection.responses["get_browser_items_at_path"] = {
        "items": [{"name": "808 Kit", "uri": "drums/808", "is_loadable": True}]
    }
    result = devices.load_drum_kit(
        ctx, track_index=0, rack_uri="Drums/Drum Rack", kit_path="drums/808")

    command_sequence = [c for c, _ in fake_connection.calls]
    assert command_sequence == [
        "load_browser_item", "get_browser_items_at_path", "load_browser_item"]
    assert "808 Kit" in result


def test_load_drum_kit_stops_early_if_rack_fails(fake_connection, ctx):
    fake_connection.responses["load_browser_item"] = {"loaded": False}
    result = devices.load_drum_kit(
        ctx, track_index=0, rack_uri="Drums/Drum Rack", kit_path="drums/808")
    assert len(fake_connection.calls) == 1
    assert "Failed" in result


def test_set_device_parameter_params(fake_connection, ctx):
    fake_connection.responses["set_device_parameter"] = {"name": "Cutoff", "value": 0.5}
    result = devices.set_device_parameter(
        ctx, track_index=0, device_index=1, parameter="Cutoff", value=0.5)
    assert fake_connection.last_params == {
        "track_index": 0, "device_index": 1, "parameter": "Cutoff", "value": 0.5}
    assert "Cutoff" in result
