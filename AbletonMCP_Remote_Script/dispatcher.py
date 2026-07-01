# AbletonMCP/dispatcher.py
"""Command registry and dispatch. No `_Framework` imports here, so this
module is importable and unit-testable outside of Ableton Live.
"""
from __future__ import absolute_import, print_function, unicode_literals

import traceback

from .live_api_utils import LiveApiError

COMMANDS = {}


def command(name):
    """Decorator that registers a handler function under `name`.

    Handler signature: handler(ctx, **params) -> dict
    `ctx` exposes `.song`, `.application()`, and `.log(message)`.
    """
    def decorator(func):
        if name in COMMANDS:
            raise ValueError("Command '{0}' is already registered".format(name))
        COMMANDS[name] = func
        return func
    return decorator


def known_commands():
    return sorted(COMMANDS.keys())


class LiveContext(object):
    """Bundles the pieces of the Live API surface handlers need.

    Kept as a thin indirection layer so tests can supply fakes for `song`
    and `application` without needing a real ControlSurface/Live instance.
    """

    def __init__(self, song, application_getter, logger=None):
        self.song = song
        self._application_getter = application_getter
        self._logger = logger

    def application(self):
        return self._application_getter()

    def log(self, message):
        if self._logger:
            self._logger(message)


def dispatch(ctx, command_type, params=None):
    """Look up and invoke the handler for `command_type`.

    Returns a response dict: {"status": "success", "result": ...} or
    {"status": "error", "message": ...}.
    """
    params = params or {}
    handler = COMMANDS.get(command_type)

    if handler is None:
        return {
            "status": "error",
            "message": "Unknown command: {0}".format(command_type),
        }

    try:
        result = handler(ctx, **params)
        return {"status": "success", "result": result}
    except LiveApiError as e:
        ctx.log("LiveApiError handling '{0}': {1}".format(command_type, e))
        return {"status": "error", "message": str(e)}
    except TypeError as e:
        ctx.log("Bad params for '{0}': {1}".format(command_type, e))
        return {"status": "error", "message": "Invalid parameters for '{0}': {1}".format(
            command_type, e)}
    except Exception as e:
        ctx.log("Error handling '{0}': {1}".format(command_type, e))
        ctx.log(traceback.format_exc())
        return {"status": "error", "message": str(e)}
