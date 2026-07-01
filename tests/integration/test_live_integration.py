"""Opt-in end-to-end tests against a real, running Ableton Live instance.

Goal: exercise every Remote Script command at least once against real Live,
not just fakes. Ground rules that keep this safe to run against someone's
real, possibly-unsaved project:

- Anything that creates an object (track/clip/scene/device) uses a clearly
  marked test name and always cleans up in a `finally`/fixture teardown,
  even if an assertion fails mid-test.
- Anything that mutates *global* session state (tempo, time signature,
  metronome, loop, transport flags, master volume, ...) reads the original
  value first and restores it afterward, in a `finally`.
- `undo`/`redo` only ever undoes/redoes an action this test just made
  itself, in the same test, with nothing else run in between -- never the
  user's own prior edit history.
- Anything whose availability depends on the user's Ableton edition/library
  content (e.g. a Drum Rack, a loadable instrument) is discovered at test
  time and the test is skipped (not failed) if nothing suitable is found.

Skipped automatically unless a Remote Script is actually listening on
localhost:9877. Run explicitly with:

    pytest -m integration tests/integration
"""
from __future__ import annotations

import socket

import pytest

from MCP_Server.connection import AbletonConnection, DEFAULT_HOST, DEFAULT_PORT

pytestmark = pytest.mark.integration

_TEST_MARKER = "AbletonMCP E2E Test Track"
_TEST_SCENE_MARKER = "AbletonMCP E2E Test Scene"


def _live_is_reachable():
    try:
        with socket.create_connection((DEFAULT_HOST, DEFAULT_PORT), timeout=0.5):
            return True
    except OSError:
        return False


requires_live = pytest.mark.skipif(
    not _live_is_reachable(),
    reason="No Ableton Live Remote Script reachable on localhost:9877",
)


@pytest.fixture
def conn():
    connection = AbletonConnection(host=DEFAULT_HOST, port=DEFAULT_PORT)
    yield connection
    connection.disconnect()


def _delete_track_if_marked(connection, track_index, expected_name=_TEST_MARKER):
    """Only delete a track if it's still the one we created.

    Guards against ever deleting a real user track if something reordered
    tracks mid-test (e.g. the user manually edited the set concurrently).
    """
    info = connection.send_command("get_track_info", {"track_index": track_index})
    if info.get("name") != expected_name:
        raise AssertionError(
            f"Refusing to delete track {track_index}: expected test track "
            f"'{expected_name}' but found '{info.get('name')}'. "
            "It was not deleted -- please remove it manually if it's a stray test track."
        )
    connection.send_command("delete_track", {"track_index": track_index})


def _make_temp_track(conn_, create_command, name=_TEST_MARKER):
    result = conn_.send_command(create_command, {"index": -1})
    track_index = result["index"]
    conn_.send_command("set_track_name", {"track_index": track_index, "name": name})
    return track_index


@pytest.fixture
def temp_midi_track(conn):
    track_index = _make_temp_track(conn, "create_midi_track")
    try:
        yield track_index
    finally:
        _delete_track_if_marked(conn, track_index)


@pytest.fixture
def temp_audio_track(conn):
    track_index = _make_temp_track(conn, "create_audio_track")
    try:
        yield track_index
    finally:
        _delete_track_if_marked(conn, track_index)


@pytest.fixture
def temp_return_track(conn):
    result = conn.send_command("create_return_track", {"index": -1})
    return_index = result["index"]
    try:
        yield return_index
    finally:
        conn.send_command("delete_return_track", {"return_track_index": return_index})


def _find_loadable_item(conn_, root_path, prefer_name=None, max_depth=4):
    """Walk down the browser tree looking for a loadable item.

    If `prefer_name` is given, an exact (case-insensitive) name match wins
    over the first-folder walk. Returns None if nothing loadable is found
    within `max_depth` levels -- callers should `pytest.skip` in that case,
    since availability depends on the user's Ableton edition/library.
    """
    path = root_path
    for _ in range(max_depth):
        result = conn_.send_command("get_browser_items_at_path", {"path": path})
        items = result.get("items", [])
        if not items:
            return None

        if prefer_name:
            for item in items:
                if item.get("name", "").lower() == prefer_name.lower() and item.get("is_loadable"):
                    return item

        loadable = [i for i in items if i.get("is_loadable")]
        if loadable:
            return loadable[0]

        folders = [i for i in items if i.get("is_folder")]
        if not folders:
            return None
        path = f"{path}/{folders[0]['name']}"
    return None


@pytest.fixture(scope="module")
def discovered_instrument_uri():
    connection = AbletonConnection(host=DEFAULT_HOST, port=DEFAULT_PORT)
    try:
        item = _find_loadable_item(connection, "instruments")
        if item is None:
            pytest.skip("No loadable instrument found in the browser to test with")
        return item["uri"]
    finally:
        connection.disconnect()


@pytest.fixture(scope="module")
def discovered_drum_rack_uri():
    connection = AbletonConnection(host=DEFAULT_HOST, port=DEFAULT_PORT)
    try:
        item = _find_loadable_item(connection, "drums", prefer_name="Drum Rack")
        return item["uri"] if item else None
    finally:
        connection.disconnect()


# =====================================================================
# Session / application (read-only)
# =====================================================================

@requires_live
def test_get_session_info_against_real_live(conn):
    result = conn.send_command("get_session_info")
    assert "tempo" in result
    assert result["tempo"] > 0


@requires_live
def test_list_tracks_against_real_live(conn):
    result = conn.send_command("list_tracks")
    assert "tracks" in result
    assert "master_track" in result


@requires_live
def test_get_application_info_against_real_live(conn):
    result = conn.send_command("get_application_info")
    assert result["major_version"] >= 10


# =====================================================================
# Session settings (mutate + always restore)
# =====================================================================

@requires_live
def test_get_set_tempo_roundtrip(conn):
    original = conn.send_command("get_tempo")["tempo"]
    try:
        new_value = 110.0 if abs(original - 110.0) > 1.0 else 130.0
        result = conn.send_command("set_tempo", {"tempo": new_value})
        assert abs(result["tempo"] - new_value) < 1e-6
        assert abs(conn.send_command("get_tempo")["tempo"] - new_value) < 1e-6
    finally:
        conn.send_command("set_tempo", {"tempo": original})
    assert abs(conn.send_command("get_tempo")["tempo"] - original) < 1e-6


@requires_live
def test_get_set_time_signature_roundtrip(conn):
    original = conn.send_command("get_time_signature")
    try:
        new_num = 3 if original["signature_numerator"] != 3 else 5
        conn.send_command("set_time_signature", {"numerator": new_num, "denominator": 4})
        result = conn.send_command("get_time_signature")
        assert result["signature_numerator"] == new_num
    finally:
        conn.send_command("set_time_signature", {
            "numerator": original["signature_numerator"],
            "denominator": original["signature_denominator"],
        })
    assert conn.send_command("get_time_signature") == original


@requires_live
def test_get_set_metronome_roundtrip(conn):
    original = conn.send_command("get_metronome")["metronome"]
    try:
        conn.send_command("set_metronome", {"on": not original})
        assert conn.send_command("get_metronome")["metronome"] == (not original)
    finally:
        conn.send_command("set_metronome", {"on": original})
    assert conn.send_command("get_metronome")["metronome"] == original


@requires_live
def test_get_set_clip_trigger_quantization_roundtrip(conn):
    original = conn.send_command("get_clip_trigger_quantization")["clip_trigger_quantization"]
    try:
        new_value = 0 if original != 0 else 4
        conn.send_command("set_clip_trigger_quantization", {"quantization": new_value})
        result = conn.send_command("get_clip_trigger_quantization")
        assert result["clip_trigger_quantization"] == new_value
    finally:
        conn.send_command("set_clip_trigger_quantization", {"quantization": original})


@requires_live
def test_undo_redo_commands_execute_cleanly(conn):
    """Verifies undo/redo/can_undo/can_redo are wired correctly and don't
    error. Note: changes made via the Live API are generally NOT added to
    Live's undo history the way UI edits are (confirmed empirically -- a
    `create_midi_track` here was not reverted by a following `undo`), so
    this deliberately does not assert that undo/redo revert our own
    `create_midi_track` call. It always cleans up via an explicit
    `delete_track` in `finally`, regardless of what undo/redo actually did.
    """
    tracks_before = len(conn.send_command("list_tracks")["tracks"])
    result = conn.send_command("create_midi_track", {"index": -1})
    track_index = result["index"]
    conn.send_command("set_track_name", {"track_index": track_index, "name": _TEST_MARKER})

    try:
        assert isinstance(conn.send_command("can_undo")["can_undo"], bool)
        conn.send_command("undo")
        assert isinstance(conn.send_command("can_redo")["can_redo"], bool)
        conn.send_command("redo")
    finally:
        tracks_now = conn.send_command("list_tracks")["tracks"]
        for t in tracks_now:
            if t["name"] == _TEST_MARKER:
                _delete_track_if_marked(conn, t["index"])

    tracks_after = conn.send_command("list_tracks")["tracks"]
    assert len(tracks_after) == tracks_before
    assert all(t["name"] != _TEST_MARKER for t in tracks_after)


# =====================================================================
# Transport
# =====================================================================

@requires_live
def test_start_stop_continue_playback(conn):
    was_playing = conn.send_command("get_session_info")["is_playing"]
    try:
        conn.send_command("start_playback")
        assert conn.send_command("get_session_info")["is_playing"] is True
        conn.send_command("continue_playback")
        assert conn.send_command("get_session_info")["is_playing"] is True
    finally:
        conn.send_command("stop_playback")
    assert conn.send_command("get_session_info")["is_playing"] is False
    if was_playing:
        conn.send_command("start_playback")


@requires_live
def test_set_get_position_roundtrip(conn):
    # Position only holds still while stopped -- make sure playback is off
    # first so this can't be flaky if a previous test left it running.
    conn.send_command("stop_playback")
    original = conn.send_command("get_position")["current_song_time"]
    try:
        conn.send_command("set_position", {"beats": original + 8.0})
        assert conn.send_command("get_position")["current_song_time"] == original + 8.0
    finally:
        conn.send_command("set_position", {"beats": original})


@requires_live
def test_loop_and_loop_region_roundtrip(conn):
    original = conn.send_command("get_loop")
    try:
        conn.send_command("set_loop", {"enabled": True})
        conn.send_command("set_loop_region", {"start": 0.0, "length": 8.0})
        result = conn.send_command("get_loop")
        assert result == {"loop": True, "loop_start": 0.0, "loop_length": 8.0}
    finally:
        conn.send_command("set_loop_region", {
            "start": original["loop_start"], "length": original["loop_length"]})
        conn.send_command("set_loop", {"enabled": original["loop"]})


@requires_live
def test_punch_in_out_roundtrip(conn):
    # There's no get_punch_in/get_punch_out command to read the original
    # state (Live's LOM doesn't expose one), so this just verifies the
    # commands succeed and explicitly restores to the common default (off).
    conn.send_command("set_punch_in", {"enabled": True})
    conn.send_command("set_punch_out", {"enabled": True})
    conn.send_command("set_punch_in", {"enabled": False})
    conn.send_command("set_punch_out", {"enabled": False})


@requires_live
def test_overdub_roundtrip(conn):
    original = conn.send_command("get_overdub")["overdub"]
    try:
        conn.send_command("set_overdub", {"enabled": not original})
        assert conn.send_command("get_overdub")["overdub"] == (not original)
    finally:
        conn.send_command("set_overdub", {"enabled": original})


@requires_live
def test_session_record_roundtrip(conn):
    original = conn.send_command("get_session_record_status")["session_record"]
    try:
        conn.send_command("set_session_record", {"enabled": not original})
        assert conn.send_command("get_session_record_status")["session_record"] == (not original)
    finally:
        conn.send_command("set_session_record", {"enabled": original})


@requires_live
def test_cue_points_list_jump_and_toggle(conn):
    before = conn.send_command("list_cue_points")["cue_points"]

    if before:
        conn.send_command("jump_to_cue_point", {"index": 0})

    # Toggle twice at the same, static position so the two toggles cleanly
    # add then remove the same one, netting zero change either way. Position
    # is clamped to the arrangement's current length, so this picks a small,
    # fractional beat position -- unlikely to already have a cue point --
    # rather than an arbitrarily large one.
    conn.send_command("stop_playback")
    existing_times = {cp["time"] for cp in before}
    candidate_time = 1.5
    while candidate_time in existing_times:
        candidate_time += 0.5
    conn.send_command("set_position", {"beats": candidate_time})

    after_first_toggle = conn.send_command("toggle_cue_point")["cue_points"]
    assert len(after_first_toggle) == len(before) + 1
    after_second_toggle = conn.send_command("toggle_cue_point")["cue_points"]
    assert len(after_second_toggle) == len(before)


# =====================================================================
# Tracks
# =====================================================================

@requires_live
def test_create_rename_and_delete_midi_track_roundtrip(conn):
    result = conn.send_command("create_midi_track", {"index": -1})
    track_index = result["index"]
    try:
        renamed = conn.send_command(
            "set_track_name", {"track_index": track_index, "name": _TEST_MARKER})
        assert renamed["name"] == _TEST_MARKER

        info = conn.send_command("get_track_info", {"track_index": track_index})
        assert info["name"] == _TEST_MARKER
        assert info["is_midi_track"] is True
    finally:
        _delete_track_if_marked(conn, track_index)

    tracks_after = conn.send_command("list_tracks")
    assert all(t["name"] != _TEST_MARKER for t in tracks_after["tracks"])


@requires_live
def test_create_and_delete_audio_track_roundtrip(conn):
    track_index = _make_temp_track(conn, "create_audio_track")
    try:
        info = conn.send_command("get_track_info", {"track_index": track_index})
        assert info["name"] == _TEST_MARKER
        assert info["is_audio_track"] is True
    finally:
        _delete_track_if_marked(conn, track_index)


@requires_live
def test_create_and_delete_return_track_roundtrip(conn):
    returns_before = len(conn.send_command("list_tracks")["return_tracks"])
    result = conn.send_command("create_return_track", {"index": -1})
    return_index = result["index"]
    try:
        info = conn.send_command("get_return_track_info", {"return_track_index": return_index})
        assert info["track_type"] == "return"
    finally:
        conn.send_command("delete_return_track", {"return_track_index": return_index})

    returns_after = len(conn.send_command("list_tracks")["return_tracks"])
    assert returns_after == returns_before


@requires_live
def test_duplicate_track_roundtrip(conn, temp_midi_track):
    result = conn.send_command("duplicate_track", {"track_index": temp_midi_track})
    duplicate_index = result["index"]
    try:
        info = conn.send_command("get_track_info", {"track_index": duplicate_index})
        assert info["name"].startswith(_TEST_MARKER)
    finally:
        conn.send_command("set_track_name", {
            "track_index": duplicate_index, "name": _TEST_MARKER})
        _delete_track_if_marked(conn, duplicate_index)


@requires_live
def test_set_track_color_roundtrip(conn, temp_midi_track):
    result = conn.send_command(
        "set_track_color", {"track_index": temp_midi_track, "color_index": 5})
    assert result["color_index"] == 5


@requires_live
def test_set_track_monitoring_state_roundtrip(conn, temp_midi_track):
    for state in (0, 1, 2):
        result = conn.send_command(
            "set_track_monitoring_state", {"track_index": temp_midi_track, "state": state})
        assert result["current_monitoring_state"] == state


@requires_live
def test_get_and_set_track_routing_roundtrip(conn, temp_midi_track):
    routing = conn.send_command("get_track_routing", {"track_index": temp_midi_track})
    original_output_type = routing["output_routing_type"]
    available_outputs = routing["available_output_routing_types"]

    alternative = next(
        (name for name in available_outputs if name != original_output_type), None)
    if alternative is None:
        pytest.skip("Only one output routing type available to test with")

    try:
        result = conn.send_command("set_track_output_routing_type", {
            "track_index": temp_midi_track, "routing_type_name": alternative})
        assert result["output_routing_type"] == alternative
    finally:
        conn.send_command("set_track_output_routing_type", {
            "track_index": temp_midi_track, "routing_type_name": original_output_type})


@requires_live
def test_set_track_fold_state_roundtrip(conn):
    tracks = conn.send_command("list_tracks")["tracks"]
    foldable = [t for t in tracks if t.get("is_foldable")]
    if not foldable:
        pytest.skip("No group (foldable) track in this Live set to test with")

    track_index = foldable[0]["index"]
    original = foldable[0]["fold_state"]
    try:
        result = conn.send_command(
            "set_track_fold_state", {"track_index": track_index, "folded": not original})
        assert result["fold_state"] == (not original)
    finally:
        conn.send_command(
            "set_track_fold_state", {"track_index": track_index, "folded": original})


# =====================================================================
# Mixer
# =====================================================================

@requires_live
def test_mixer_volume_and_panning_roundtrip(conn, temp_midi_track):
    track_index = temp_midi_track

    set_result = conn.send_command(
        "set_track_volume", {"track_index": track_index, "volume": 0.5})
    assert abs(set_result["volume"] - 0.5) < 1e-6
    assert abs(conn.send_command(
        "get_track_volume", {"track_index": track_index})["volume"] - 0.5) < 1e-6

    conn.send_command("set_track_panning", {"track_index": track_index, "panning": -0.5})
    panning = conn.send_command("get_track_panning", {"track_index": track_index})
    assert abs(panning["panning"] - (-0.5)) < 1e-6


@requires_live
def test_mute_solo_arm_roundtrip(conn, temp_midi_track):
    track_index = temp_midi_track

    assert conn.send_command(
        "set_track_mute", {"track_index": track_index, "mute": True})["mute"] is True
    assert conn.send_command(
        "set_track_solo", {"track_index": track_index, "solo": True})["solo"] is True
    conn.send_command("set_track_solo", {"track_index": track_index, "solo": False})

    info = conn.send_command("get_track_info", {"track_index": track_index})
    assert info["mute"] is True
    assert info["solo"] is False


@requires_live
def test_track_sends_roundtrip(conn, temp_midi_track, temp_return_track):
    sends = conn.send_command("get_track_sends", {"track_index": temp_midi_track})["sends"]
    assert len(sends) >= 1

    result = conn.send_command("set_track_send", {
        "track_index": temp_midi_track, "send_index": 0, "value": 0.25})
    assert abs(result["value"] - 0.25) < 1e-6


@requires_live
def test_track_crossfader_assign_roundtrip(conn, temp_midi_track):
    for assign in ("A", "B", "None"):
        result = conn.send_command("set_track_crossfader_assign", {
            "track_index": temp_midi_track, "assign": assign})
        assert result["crossfade_assign"] == assign


@requires_live
def test_master_volume_roundtrip(conn):
    original = conn.send_command("get_master_volume")["volume"]
    try:
        new_value = 0.6 if abs(original - 0.6) > 1e-3 else 0.7
        conn.send_command("set_master_volume", {"volume": new_value})
        assert abs(conn.send_command("get_master_volume")["volume"] - new_value) < 1e-6
    finally:
        conn.send_command("set_master_volume", {"volume": original})


@requires_live
def test_crossfader_roundtrip(conn):
    original = conn.send_command("get_crossfader")["crossfader"]
    try:
        new_value = 0.5 if abs(original - 0.5) > 1e-3 else -0.5
        conn.send_command("set_crossfader", {"value": new_value})
        assert abs(conn.send_command("get_crossfader")["crossfader"] - new_value) < 1e-6
    finally:
        conn.send_command("set_crossfader", {"value": original})


# =====================================================================
# Clips
# =====================================================================

@requires_live
def test_create_clip_add_notes_and_get_them_back(conn, temp_midi_track):
    track_index = temp_midi_track

    created = conn.send_command(
        "create_clip", {"track_index": track_index, "clip_index": 0, "length": 4.0})
    assert created["length"] == 4.0

    notes = [
        {"pitch": 60, "start_time": 0.0, "duration": 0.5, "velocity": 100, "mute": False},
        {"pitch": 64, "start_time": 0.5, "duration": 0.5, "velocity": 90, "mute": False},
    ]
    added = conn.send_command(
        "add_notes_to_clip", {"track_index": track_index, "clip_index": 0, "notes": notes})
    assert added["note_count"] == 2

    fetched = conn.send_command(
        "get_notes_from_clip", {"track_index": track_index, "clip_index": 0})
    assert fetched["note_count"] == 2
    assert {n["pitch"] for n in fetched["notes"]} == {60, 64}

    conn.send_command("delete_clip", {"track_index": track_index, "clip_index": 0})
    info = conn.send_command("get_track_info", {"track_index": track_index})
    assert info["clip_slots"][0]["has_clip"] is False


@requires_live
def test_clip_name_color_looping_and_loop_region(conn, temp_midi_track):
    track_index = temp_midi_track
    conn.send_command("create_clip", {"track_index": track_index, "clip_index": 0, "length": 4.0})

    assert conn.send_command("set_clip_name", {
        "track_index": track_index, "clip_index": 0, "name": "E2E Clip"})["name"] == "E2E Clip"
    assert conn.send_command("set_clip_color", {
        "track_index": track_index, "clip_index": 0, "color_index": 3})["color_index"] == 3
    assert conn.send_command("set_clip_looping", {
        "track_index": track_index, "clip_index": 0, "looping": False})["looping"] is False

    region = conn.send_command("set_clip_loop_region", {
        "track_index": track_index, "clip_index": 0, "start": 1.0, "end": 3.0})
    assert region == {"loop_start": 1.0, "loop_end": 3.0}


@requires_live
def test_quantize_clip(conn, temp_midi_track):
    track_index = temp_midi_track
    conn.send_command("create_clip", {"track_index": track_index, "clip_index": 0, "length": 4.0})
    conn.send_command("add_notes_to_clip", {
        "track_index": track_index, "clip_index": 0,
        "notes": [{"pitch": 60, "start_time": 0.03, "duration": 0.5, "velocity": 100, "mute": False}],
    })
    result = conn.send_command("quantize_clip", {
        "track_index": track_index, "clip_index": 0, "quantization": 4, "amount": 1.0})
    assert result["quantized"] is True


@requires_live
def test_duplicate_clip_roundtrip(conn, temp_midi_track):
    track_index = temp_midi_track
    conn.send_command("create_clip", {"track_index": track_index, "clip_index": 0, "length": 4.0})
    result = conn.send_command("duplicate_clip", {
        "track_index": track_index, "from_clip_index": 0, "to_clip_index": 1})
    assert result["length"] == 4.0

    info = conn.send_command("get_track_info", {"track_index": track_index})
    assert info["clip_slots"][1]["has_clip"] is True


@requires_live
def test_duplicate_clip_to_arrangement_list_and_delete(conn, temp_midi_track):
    track_index = temp_midi_track
    conn.send_command("create_clip", {"track_index": track_index, "clip_index": 0, "length": 4.0})

    conn.send_command("duplicate_clip_to_arrangement", {
        "track_index": track_index, "clip_index": 0, "arrangement_time": 16.0})

    listed = conn.send_command("list_arrangement_clips", {"track_index": track_index})
    assert len(listed["clips"]) == 1

    conn.send_command("delete_arrangement_clip", {"track_index": track_index, "clip_index": 0})
    listed_after = conn.send_command("list_arrangement_clips", {"track_index": track_index})
    assert len(listed_after["clips"]) == 0


# =====================================================================
# Scenes
# =====================================================================

@requires_live
def test_scene_create_rename_and_delete_roundtrip(conn):
    before = conn.send_command("list_scenes")
    n_before = len(before["scenes"])

    created = conn.send_command("create_scene", {"index": -1})
    scene_index = created["index"]
    try:
        renamed = conn.send_command(
            "set_scene_name", {"scene_index": scene_index, "name": _TEST_SCENE_MARKER})
        assert renamed["name"] == _TEST_SCENE_MARKER
    finally:
        conn.send_command("delete_scene", {"scene_index": scene_index})

    after = conn.send_command("list_scenes")
    assert len(after["scenes"]) == n_before


@requires_live
def test_scene_duplicate_fire_color_and_tempo(conn):
    created = conn.send_command("create_scene", {"index": -1})
    scene_index = created["index"]
    duplicate_index = None
    try:
        conn.send_command("set_scene_name", {
            "scene_index": scene_index, "name": _TEST_SCENE_MARKER})

        conn.send_command("fire_scene", {"scene_index": scene_index})

        color_result = conn.send_command(
            "set_scene_color", {"scene_index": scene_index, "color_index": 4})
        assert color_result["color_index"] == 4

        tempo_result = conn.send_command(
            "set_scene_tempo", {"scene_index": scene_index, "tempo": 100.0, "enabled": True})
        assert tempo_result["enabled"] is True
        conn.send_command(
            "set_scene_tempo", {"scene_index": scene_index, "tempo": 100.0, "enabled": False})

        duplicated = conn.send_command("duplicate_scene", {"scene_index": scene_index})
        duplicate_index = duplicated["index"]
    finally:
        if duplicate_index is not None:
            conn.send_command("delete_scene", {"scene_index": duplicate_index})
        conn.send_command("delete_scene", {"scene_index": scene_index})

    conn.send_command("stop_all_clips")


# =====================================================================
# Devices, automation, and browser
# =====================================================================

@requires_live
def test_get_browser_tree_and_items_at_path(conn):
    tree = conn.send_command("get_browser_tree", {"category_type": "all"})
    names = {c["name"] for c in tree["categories"]}
    assert "Instruments" in names

    items = conn.send_command("get_browser_items_at_path", {"path": "instruments"})
    assert "items" in items


@requires_live
def test_get_browser_item_by_uri(conn, discovered_instrument_uri):
    result = conn.send_command("get_browser_item", {"uri": discovered_instrument_uri})
    assert result["found"] is True


@requires_live
def test_preview_and_stop_preview(conn, discovered_instrument_uri):
    result = conn.send_command("preview_browser_item", {"item_uri": discovered_instrument_uri})
    assert "previewing" in result
    conn.send_command("stop_preview")


@requires_live
def test_load_instrument_list_devices_and_parameters(conn, temp_midi_track, discovered_instrument_uri):
    track_index = temp_midi_track

    load_result = conn.send_command("load_browser_item", {
        "track_index": track_index, "item_uri": discovered_instrument_uri})
    assert load_result["loaded"] is True

    devices = conn.send_command("list_devices", {"track_index": track_index})["devices"]
    assert len(devices) >= 1
    device_index = 0

    info = conn.send_command(
        "get_device_info", {"track_index": track_index, "device_index": device_index})
    assert "name" in info

    params = conn.send_command("list_device_parameters", {
        "track_index": track_index, "device_index": device_index})["parameters"]
    assert len(params) >= 1
    param_index = 0

    got = conn.send_command("get_device_parameter", {
        "track_index": track_index, "device_index": device_index, "parameter": param_index})
    original_value = got["value"]

    try:
        target = got["min"] if abs(got["value"] - got["max"]) < 1e-9 else got["max"]
        set_result = conn.send_command("set_device_parameter", {
            "track_index": track_index, "device_index": device_index,
            "parameter": param_index, "value": target})
        assert abs(set_result["value"] - target) < 1e-6
    finally:
        conn.send_command("set_device_parameter", {
            "track_index": track_index, "device_index": device_index,
            "parameter": param_index, "value": original_value})

    active_result = conn.send_command("set_device_active", {
        "track_index": track_index, "device_index": device_index, "active": False})
    assert active_result["is_active"] is False
    conn.send_command("set_device_active", {
        "track_index": track_index, "device_index": device_index, "active": True})

    conn.send_command("delete_device", {"track_index": track_index, "device_index": device_index})
    devices_after = conn.send_command("list_devices", {"track_index": track_index})["devices"]
    assert len(devices_after) == len(devices) - 1


@requires_live
def test_rack_chains_and_drum_pads(conn, temp_midi_track, discovered_drum_rack_uri):
    if discovered_drum_rack_uri is None:
        pytest.skip("No Drum Rack found in the browser to test rack chains/drum pads with")

    track_index = temp_midi_track
    conn.send_command("load_browser_item", {
        "track_index": track_index, "item_uri": discovered_drum_rack_uri})
    device_index = 0

    chains = conn.send_command("list_rack_chains", {
        "track_index": track_index, "device_index": device_index})["chains"]
    assert isinstance(chains, list)

    if chains:
        chain_info = conn.send_command("get_chain_info", {
            "track_index": track_index, "device_index": device_index, "chain_index": 0})
        assert "devices" in chain_info

    pads = conn.send_command("list_drum_pads", {
        "track_index": track_index, "device_index": device_index})["drum_pads"]
    assert isinstance(pads, list)


@requires_live
def test_clip_envelope_automation_roundtrip(conn, temp_midi_track, discovered_instrument_uri):
    track_index = temp_midi_track
    conn.send_command("load_browser_item", {
        "track_index": track_index, "item_uri": discovered_instrument_uri})
    device_index = 0
    param_index = 1  # a continuous parameter, e.g. "Voices" on Analog

    conn.send_command("create_clip", {"track_index": track_index, "clip_index": 0, "length": 4.0})

    conn.send_command("insert_envelope_point", {
        "track_index": track_index, "clip_index": 0, "device_index": device_index,
        "parameter": param_index, "time": 0.0, "value": 0.0})

    result = conn.send_command("insert_envelope_points", {
        "track_index": track_index, "clip_index": 0, "device_index": device_index,
        "parameter": param_index,
        "points": [{"time": 1.0, "value": 1.0}, {"time": 2.0, "value": 0.5}]})
    assert result["inserted"] == 2

    cleared = conn.send_command("clear_clip_envelope", {
        "track_index": track_index, "clip_index": 0, "device_index": device_index,
        "parameter": param_index})
    assert cleared["cleared"] is True

    conn.send_command("delete_device", {"track_index": track_index, "device_index": device_index})


@requires_live
def test_load_drum_kit_composite_tool(conn, temp_midi_track, discovered_drum_rack_uri):
    """Exercises the MCP-level `load_drum_kit` tool itself (not just the
    underlying commands), since it composes three remote-script calls."""
    if discovered_drum_rack_uri is None:
        pytest.skip("No Drum Rack found in the browser to test load_drum_kit with")

    from MCP_Server import connection as connection_module
    from MCP_Server.tools import devices as devices_tools

    class DummyContext:
        pass

    connection_module.reset_connection()
    try:
        result = devices_tools.load_drum_kit(
            DummyContext(), track_index=temp_midi_track,
            rack_uri=discovered_drum_rack_uri, kit_path="drums")
        assert "Error" not in result
    finally:
        devices = conn.send_command("list_devices", {"track_index": temp_midi_track})["devices"]
        for i in reversed(range(len(devices))):
            conn.send_command("delete_device", {"track_index": temp_midi_track, "device_index": i})
        connection_module.reset_connection()
