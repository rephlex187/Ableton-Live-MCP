import pytest

from AbletonMCP_Remote_Script.dispatcher import dispatch
from tests.fakes.live_objects import make_context


def test_create_clip_and_reject_duplicate():
    ctx = make_context()
    r = dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 8.0})
    assert r["status"] == "success"
    assert r["result"]["length"] == 8.0

    r = dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    assert r["status"] == "error"
    assert "already has a clip" in r["message"]


def test_delete_clip_requires_existing_clip():
    ctx = make_context()
    r = dispatch(ctx, "delete_clip", {"track_index": 0, "clip_index": 0})
    assert r["status"] == "error"

    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    r = dispatch(ctx, "delete_clip", {"track_index": 0, "clip_index": 0})
    assert r["status"] == "success"
    assert ctx.song.tracks[0].clip_slots[0].has_clip is False


def test_duplicate_clip_between_slots():
    ctx = make_context()
    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    r = dispatch(ctx, "duplicate_clip", {
        "track_index": 0, "from_clip_index": 0, "to_clip_index": 1})
    assert r["status"] == "success"
    assert ctx.song.tracks[0].clip_slots[1].has_clip is True

    r = dispatch(ctx, "duplicate_clip", {
        "track_index": 0, "from_clip_index": 0, "to_clip_index": 1})
    assert r["status"] == "error"  # destination already has a clip


def test_fire_and_stop_clip():
    ctx = make_context()
    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    assert dispatch(ctx, "fire_clip", {"track_index": 0, "clip_index": 0})["status"] == "success"
    assert ctx.song.tracks[0].clip_slots[0].fired is True
    assert dispatch(ctx, "stop_clip", {"track_index": 0, "clip_index": 0})["status"] == "success"


def test_fire_clip_without_clip_errors():
    ctx = make_context()
    r = dispatch(ctx, "fire_clip", {"track_index": 0, "clip_index": 0})
    assert r["status"] == "error"


def test_stop_all_clips():
    ctx = make_context()
    r = dispatch(ctx, "stop_all_clips", {})
    assert r["status"] == "success"


def test_clip_name_color_looping_and_loop_region():
    ctx = make_context()
    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})

    assert dispatch(ctx, "set_clip_name", {
        "track_index": 0, "clip_index": 0, "name": "Groove"})["result"]["name"] == "Groove"
    assert dispatch(ctx, "set_clip_color", {
        "track_index": 0, "clip_index": 0, "color_index": 3})["result"]["color_index"] == 3
    assert dispatch(ctx, "set_clip_looping", {
        "track_index": 0, "clip_index": 0, "looping": False})["result"]["looping"] is False
    r = dispatch(ctx, "set_clip_loop_region", {
        "track_index": 0, "clip_index": 0, "start": 1.0, "end": 3.0})
    assert r["result"] == {"loop_start": 1.0, "loop_end": 3.0}


def test_quantize_clip_delegates_to_clip():
    ctx = make_context()
    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    r = dispatch(ctx, "quantize_clip", {
        "track_index": 0, "clip_index": 0, "quantization": 6, "amount": 0.5})
    assert r["status"] == "success"
    clip = ctx.song.tracks[0].clip_slots[0].clip
    assert clip.quantize_calls == [(6, 0.5)]


def test_add_get_remove_notes_roundtrip():
    ctx = make_context()
    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    notes = [
        {"pitch": 60, "start_time": 0.0, "duration": 0.5, "velocity": 100, "mute": False},
        {"pitch": 64, "start_time": 0.5, "duration": 0.5, "velocity": 90, "mute": False},
    ]
    r = dispatch(ctx, "add_notes_to_clip", {"track_index": 0, "clip_index": 0, "notes": notes})
    assert r["result"]["note_count"] == 2

    r = dispatch(ctx, "get_notes_from_clip", {"track_index": 0, "clip_index": 0})
    assert r["result"]["note_count"] == 2
    assert {n["pitch"] for n in r["result"]["notes"]} == {60, 64}

    r = dispatch(ctx, "remove_notes_from_clip", {"track_index": 0, "clip_index": 0})
    assert r["status"] == "success"
    assert dispatch(ctx, "get_notes_from_clip", {
        "track_index": 0, "clip_index": 0})["result"]["note_count"] == 0


def test_duplicate_clip_to_arrangement_and_list():
    ctx = make_context()
    dispatch(ctx, "create_clip", {"track_index": 0, "clip_index": 0, "length": 4.0})
    r = dispatch(ctx, "duplicate_clip_to_arrangement", {
        "track_index": 0, "clip_index": 0, "arrangement_time": 16.0})
    assert r["status"] == "success"
    assert len(ctx.song.tracks[0].arrangement_clips) == 1

    r = dispatch(ctx, "list_arrangement_clips", {"track_index": 0})
    assert len(r["result"]["clips"]) == 1

    r = dispatch(ctx, "delete_arrangement_clip", {"track_index": 0, "clip_index": 0})
    assert r["status"] == "success"
    assert ctx.song.tracks[0].arrangement_clips == []


# --- Scenes ---

def test_list_and_get_scene_info():
    ctx = make_context()
    r = dispatch(ctx, "list_scenes", {})
    assert len(r["result"]["scenes"]) == len(ctx.song.scenes)

    r = dispatch(ctx, "get_scene_info", {"scene_index": 0})
    assert r["result"]["name"] == ctx.song.scenes[0].name


def test_create_delete_duplicate_scene():
    ctx = make_context()
    n_before = len(ctx.song.scenes)
    dispatch(ctx, "create_scene", {"index": -1})
    assert len(ctx.song.scenes) == n_before + 1

    dispatch(ctx, "duplicate_scene", {"scene_index": 0})
    assert len(ctx.song.scenes) == n_before + 2

    dispatch(ctx, "delete_scene", {"scene_index": 0})
    assert len(ctx.song.scenes) == n_before + 1


def test_fire_scene():
    ctx = make_context()
    r = dispatch(ctx, "fire_scene", {"scene_index": 0})
    assert r["status"] == "success"
    assert ctx.song.scenes[0].fired is True


def test_scene_name_and_color():
    ctx = make_context()
    assert dispatch(ctx, "set_scene_name", {
        "scene_index": 0, "name": "Drop"})["result"]["name"] == "Drop"
    assert dispatch(ctx, "set_scene_color", {
        "scene_index": 0, "color_index": 7})["result"]["color_index"] == 7


def test_scene_tempo_enable_and_disable():
    ctx = make_context()
    r = dispatch(ctx, "set_scene_tempo", {"scene_index": 0, "tempo": 90.0, "enabled": True})
    assert r["result"] == {"tempo": 90.0, "enabled": True}
    assert ctx.song.scenes[0].tempo_enabled is True

    r = dispatch(ctx, "set_scene_tempo", {"scene_index": 0, "tempo": 90.0, "enabled": False})
    assert r["result"] == {"tempo": 90.0, "enabled": False}
    assert ctx.song.scenes[0].tempo_enabled is False

    r = dispatch(ctx, "set_scene_tempo", {"scene_index": 0, "tempo": 5000.0, "enabled": True})
    assert r["status"] == "error"
