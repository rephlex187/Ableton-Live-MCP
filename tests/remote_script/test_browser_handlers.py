from AbletonMCP_Remote_Script.dispatcher import dispatch
from AbletonMCP_Remote_Script.handlers.browser import find_item_by_uri
from tests.fakes.live_objects import make_context


def test_find_item_by_uri_locates_nested_item():
    ctx = make_context()
    app = ctx.application()
    item = find_item_by_uri(app.browser, "Drums/Drum Rack")
    assert item is not None
    assert item.name == "Drum Rack"


def test_find_item_by_uri_returns_none_when_missing():
    ctx = make_context()
    app = ctx.application()
    assert find_item_by_uri(app.browser, "does-not-exist") is None


def test_get_browser_item_by_uri():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_item", {"uri": "Drums/Drum Rack"})
    assert r["result"]["found"] is True
    assert r["result"]["item"]["name"] == "Drum Rack"


def test_get_browser_item_by_path():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_item", {"path": "instruments/Bass"})
    assert r["result"]["found"] is True
    assert r["result"]["item"]["name"] == "Bass"


def test_get_browser_item_path_not_found():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_item", {"path": "instruments/Nope"})
    assert "error" in r["result"]


def test_get_browser_tree_all_categories():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_tree", {"category_type": "all"})
    names = {c["name"] for c in r["result"]["categories"]}
    assert {"Instruments", "Sounds", "Drums", "Audio Effects", "MIDI Effects"} <= names


def test_get_browser_tree_single_category():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_tree", {"category_type": "drums"})
    assert [c["name"] for c in r["result"]["categories"]] == ["Drums"]


def test_get_browser_items_at_path():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_items_at_path", {"path": "instruments"})
    assert r["result"]["items"][0]["name"] == "Bass"


def test_get_browser_items_at_path_unknown_category():
    ctx = make_context()
    r = dispatch(ctx, "get_browser_items_at_path", {"path": "not_a_category"})
    assert "error" in r["result"]
    assert "available_categories" in r["result"]


def test_load_browser_item_selects_track_and_loads():
    ctx = make_context()
    r = dispatch(ctx, "load_browser_item", {"track_index": 0, "item_uri": "Drums/Drum Rack"})
    assert r["result"]["loaded"] is True
    assert ctx.song.view.selected_track is ctx.song.tracks[0]
    assert len(ctx.application().browser.loaded_items) == 1


def test_load_browser_item_missing_uri_errors():
    ctx = make_context()
    r = dispatch(ctx, "load_browser_item", {"track_index": 0, "item_uri": "nope"})
    assert r["status"] == "error"


def test_preview_and_stop_preview():
    ctx = make_context()
    r = dispatch(ctx, "preview_browser_item", {"item_uri": "Drums/Drum Rack"})
    assert r["result"]["previewing"] == "Drum Rack"

    r = dispatch(ctx, "stop_preview", {})
    assert r["status"] == "success"
    assert ctx.application().browser.preview_stopped is True
