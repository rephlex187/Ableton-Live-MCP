# AbletonMCP/handlers/browser.py
"""Browser tree navigation and loading instruments/effects/samples onto tracks."""
from __future__ import absolute_import, print_function, unicode_literals

from ..dispatcher import command
from ..live_api_utils import LiveApiError, get_track

STANDARD_CATEGORIES = (
    "instruments", "sounds", "drums", "audio_effects", "midi_effects")


def _browser_attrs(browser):
    return [attr for attr in dir(browser) if not attr.startswith("_")]


def find_item_by_uri(browser_or_item, uri, max_depth=10, current_depth=0):
    if hasattr(browser_or_item, "uri") and browser_or_item.uri == uri:
        return browser_or_item

    if current_depth >= max_depth:
        return None

    if hasattr(browser_or_item, "instruments"):
        for attr in STANDARD_CATEGORIES:
            category = getattr(browser_or_item, attr, None)
            if category is None:
                continue
            found = find_item_by_uri(category, uri, max_depth, current_depth + 1)
            if found:
                return found
        return None

    if getattr(browser_or_item, "children", None):
        for child in browser_or_item.children:
            found = find_item_by_uri(child, uri, max_depth, current_depth + 1)
            if found:
                return found

    return None


def _serialize_item(item):
    return {
        "name": getattr(item, "name", "Unknown"),
        "is_folder": bool(getattr(item, "children", None)),
        "is_device": getattr(item, "is_device", False),
        "is_loadable": getattr(item, "is_loadable", False),
        "uri": getattr(item, "uri", None),
    }


def _resolve_category(browser, root_category):
    if root_category in STANDARD_CATEGORIES and hasattr(browser, root_category):
        return getattr(browser, root_category)
    for attr in _browser_attrs(browser):
        if attr.lower() == root_category:
            return getattr(browser, attr)
    return None


@command("get_browser_item")
def get_browser_item(ctx, uri=None, path=None):
    app = ctx.application()
    result = {"uri": uri, "path": path, "found": False}

    if uri:
        item = find_item_by_uri(app.browser, uri)
        if item:
            result["found"] = True
            result["item"] = _serialize_item(item)
            return result

    if path:
        parts = path.split("/")
        root = parts[0].lower()
        current = _resolve_category(app.browser, root)
        if current is None:
            current = app.browser.instruments
            parts = ["instruments"] + parts
        for part in parts[1:]:
            if not part:
                continue
            match = None
            for child in getattr(current, "children", []):
                if child.name.lower() == part.lower():
                    match = child
                    break
            if match is None:
                result["error"] = "Path part '{0}' not found".format(part)
                return result
            current = match
        result["found"] = True
        result["item"] = _serialize_item(current)

    return result


@command("get_browser_tree")
def get_browser_tree(ctx, category_type="all"):
    app = ctx.application()
    browser = app.browser
    browser_attrs = _browser_attrs(browser)
    result = {"type": category_type, "categories": [], "available_categories": browser_attrs}

    def process(item, name_override=None):
        if item is None:
            return None
        return {
            "name": name_override or getattr(item, "name", "Unknown"),
            "is_folder": bool(getattr(item, "children", None)),
            "is_device": getattr(item, "is_device", False),
            "is_loadable": getattr(item, "is_loadable", False),
            "uri": getattr(item, "uri", None),
            "children": [],
        }

    display_names = {
        "instruments": "Instruments", "sounds": "Sounds", "drums": "Drums",
        "audio_effects": "Audio Effects", "midi_effects": "MIDI Effects",
    }
    for attr in STANDARD_CATEGORIES:
        if category_type in ("all", attr) and hasattr(browser, attr):
            node = process(getattr(browser, attr), display_names[attr])
            if node:
                result["categories"].append(node)

    for attr in browser_attrs:
        if attr in STANDARD_CATEGORIES:
            continue
        if category_type in ("all", attr):
            item = getattr(browser, attr)
            if hasattr(item, "children") or hasattr(item, "name"):
                node = process(item, attr.capitalize())
                if node:
                    result["categories"].append(node)

    return result


@command("get_browser_items_at_path")
def get_browser_items_at_path(ctx, path):
    app = ctx.application()
    browser = app.browser
    browser_attrs = _browser_attrs(browser)

    parts = path.split("/")
    if not parts:
        raise LiveApiError("Invalid path")

    root_category = parts[0].lower()
    current = _resolve_category(browser, root_category)
    if current is None:
        return {
            "path": path,
            "error": "Unknown or unavailable category: {0}".format(root_category),
            "available_categories": browser_attrs,
            "items": [],
        }

    for i, part in enumerate(parts[1:], start=1):
        if not part:
            continue
        if not hasattr(current, "children"):
            return {
                "path": path,
                "error": "Item at '{0}' has no children".format("/".join(parts[:i])),
                "items": [],
            }
        match = None
        for child in current.children:
            if getattr(child, "name", "").lower() == part.lower():
                match = child
                break
        if match is None:
            return {"path": path, "error": "Path part '{0}' not found".format(part), "items": []}
        current = match

    items = [_serialize_item(child) for child in getattr(current, "children", [])]

    return {
        "path": path,
        "name": getattr(current, "name", "Unknown"),
        "uri": getattr(current, "uri", None),
        "is_folder": bool(getattr(current, "children", None)),
        "is_device": getattr(current, "is_device", False),
        "is_loadable": getattr(current, "is_loadable", False),
        "items": items,
    }


@command("load_browser_item")
def load_browser_item(ctx, track_index, item_uri):
    track = get_track(ctx.song, track_index)
    app = ctx.application()

    item = find_item_by_uri(app.browser, item_uri)
    if not item:
        raise LiveApiError("Browser item with URI '{0}' not found".format(item_uri))

    ctx.song.view.selected_track = track
    app.browser.load_item(item)

    return {
        "loaded": True,
        "item_name": item.name,
        "track_name": track.name,
        "uri": item_uri,
    }


@command("preview_browser_item")
def preview_browser_item(ctx, item_uri):
    app = ctx.application()
    item = find_item_by_uri(app.browser, item_uri)
    if not item:
        raise LiveApiError("Browser item with URI '{0}' not found".format(item_uri))
    app.browser.preview_item(item)
    return {"previewing": item.name}


@command("stop_preview")
def stop_preview(ctx):
    app = ctx.application()
    app.browser.stop_preview()
    return {"stopped": True}
