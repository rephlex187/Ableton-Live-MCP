# AbletonMCP/__init__.py
"""Ableton Live Control Surface entry point.

This module is intentionally thin: all business logic lives in
`live_api_utils.py`, `dispatcher.py`, and `handlers/*.py`, none of which
import `_Framework`. That split lets the whole command surface be unit
tested outside of Ableton Live (see tests/remote_script/).

`_Framework` is only importable when running inside Live's Python
interpreter, so the import below is guarded to keep this module importable
(for tooling/tests) in a plain Python environment.
"""
from __future__ import absolute_import, print_function, unicode_literals

import traceback

try:
    from _Framework.ControlSurface import ControlSurface
except ImportError:  # pragma: no cover - exercised only inside Live
    class ControlSurface(object):
        """Stand-in used when `_Framework` is unavailable (e.g. in tests)."""

        def __init__(self, c_instance):
            self._c_instance = c_instance

        def log_message(self, message):
            pass

        def show_message(self, message):
            pass

        def schedule_message(self, delay, callback):
            raise AssertionError("schedule_message unavailable outside Live")

        def song(self):
            raise NotImplementedError

        def application(self):
            raise NotImplementedError

        def disconnect(self):
            pass

try:
    import Queue as queue  # Python 2
except ImportError:
    import queue  # Python 3

from . import handlers  # noqa: F401 -- registers all commands
from .dispatcher import LiveContext, dispatch
from .socket_server import ThreadedJSONServer, DEFAULT_PORT

MAIN_THREAD_TIMEOUT_SECONDS = 10.0


def create_instance(c_instance):
    return AbletonMCP(c_instance)


class AbletonMCP(ControlSurface):
    """Ableton MCP Remote Script: exposes the Live API over a JSON/TCP socket."""

    def __init__(self, c_instance):
        ControlSurface.__init__(self, c_instance)
        self.log_message("AbletonMCP Remote Script initializing...")

        self._song = self.song()
        self._context = LiveContext(
            song=self._song,
            application_getter=self.application,
            logger=self.log_message,
        )

        self._server = ThreadedJSONServer(
            on_command=self._handle_command,
            port=DEFAULT_PORT,
            logger=self.log_message,
        )
        self._server.start()

        self.log_message("AbletonMCP initialized")
        self.show_message("AbletonMCP: Listening for commands on port " + str(DEFAULT_PORT))

    def disconnect(self):
        self.log_message("AbletonMCP disconnecting...")
        self._server.stop()
        ControlSurface.disconnect(self)
        self.log_message("AbletonMCP disconnected")

    def _handle_command(self, command):
        """Called from a client-handler thread; hops to Live's main thread."""
        command_type = command.get("type", "")
        params = command.get("params", {}) or {}

        response_queue = queue.Queue()

        def main_thread_task():
            try:
                response_queue.put(dispatch(self._context, command_type, params))
            except Exception as e:  # dispatch() already catches handler errors;
                self.log_message("Unexpected dispatch failure: " + str(e))
                self.log_message(traceback.format_exc())
                response_queue.put({"status": "error", "message": str(e)})

        try:
            self.schedule_message(0, main_thread_task)
        except AssertionError:
            # Already on the main thread (or no scheduler available).
            main_thread_task()

        try:
            return response_queue.get(timeout=MAIN_THREAD_TIMEOUT_SECONDS)
        except queue.Empty:
            return {"status": "error", "message": "Timeout waiting for operation to complete"}
