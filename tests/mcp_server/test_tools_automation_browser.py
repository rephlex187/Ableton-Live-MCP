import json

from MCP_Server.tools import application, automation, browser


def test_get_application_info(fake_connection, ctx):
    fake_connection.responses["get_application_info"] = {
        "major_version": 12, "minor_version": 0, "bugfix_version": 5}
    result = application.get_application_info(ctx)
    assert json.loads(result)["major_version"] == 12


def test_insert_envelope_point_params(fake_connection, ctx):
    automation.insert_envelope_point(
        ctx, track_index=0, clip_index=0, device_index=1,
        parameter="Cutoff", time=2.0, value=0.5)
    assert fake_connection.last_command == "insert_envelope_point"
    assert fake_connection.last_params == {
        "track_index": 0, "clip_index": 0, "device_index": 1,
        "parameter": "Cutoff", "time": 2.0, "value": 0.5,
    }


def test_insert_envelope_points_batch(fake_connection, ctx):
    points = [{"time": 0.0, "value": 0.0}, {"time": 1.0, "value": 1.0}]
    result = automation.insert_envelope_points(
        ctx, track_index=0, clip_index=0, device_index=1, parameter="Cutoff", points=points)
    assert fake_connection.last_params["points"] == points
    assert "2 automation points" in result


def test_clear_clip_envelope_params(fake_connection, ctx):
    automation.clear_clip_envelope(
        ctx, track_index=0, clip_index=0, device_index=1, parameter=2)
    assert fake_connection.last_params == {
        "track_index": 0, "clip_index": 0, "device_index": 1, "parameter": 2}


def test_get_browser_tree_lists_available_categories_when_empty(fake_connection, ctx):
    fake_connection.responses["get_browser_tree"] = {
        "categories": [], "available_categories": ["instruments", "sounds"]}
    result = browser.get_browser_tree(ctx, category_type="bogus")
    assert "No categories found" in result
    assert "instruments" in result


def test_get_browser_tree_formats_nested_items(fake_connection, ctx):
    fake_connection.responses["get_browser_tree"] = {
        "categories": [
            {"name": "Instruments", "uri": None, "children": [
                {"name": "Bass", "uri": "query:Bass", "children": []},
            ]},
        ]
    }
    result = browser.get_browser_tree(ctx, category_type="instruments")
    assert "Instruments" in result
    assert "Bass" in result
    assert "query:Bass" in result


def test_get_browser_items_at_path_surfaces_available_categories(fake_connection, ctx):
    fake_connection.responses["get_browser_items_at_path"] = {
        "error": "Unknown or unavailable category: bogus",
        "available_categories": ["instruments"],
    }
    result = browser.get_browser_items_at_path(ctx, path="bogus")
    assert "Unknown or unavailable category" in result
    assert "instruments" in result


def test_preview_and_stop_preview(fake_connection, ctx):
    fake_connection.responses["preview_browser_item"] = {"previewing": "Bass"}
    result = browser.preview_browser_item(ctx, item_uri="query:Bass")
    assert "Bass" in result

    browser.stop_preview(ctx)
    assert fake_connection.last_command == "stop_preview"


def test_friendly_error_messages_for_browser_unavailability(fake_connection, ctx):
    fake_connection.responses["get_browser_tree"] = Exception("Browser is not available right now")
    result = browser.get_browser_tree(ctx)
    assert "browser is not available" in result.lower()
