import pytest

from MCP_Server.tools import (
    application,
    automation,
    browser,
    clips,
    devices,
    mixer,
    scenes,
    session,
    tracks,
    transport,
)

TOOL_MODULES = [
    application, session, transport, tracks, mixer, clips, scenes, devices,
    automation, browser,
]


class FakeConnection:
    """Records every send_command call and replays canned responses."""

    def __init__(self, responses=None):
        self.responses = responses or {}
        self.calls = []

    def send_command(self, command_type, params=None):
        self.calls.append((command_type, params or {}))
        response = self.responses.get(command_type, {})
        if isinstance(response, Exception):
            raise response
        return response

    @property
    def last_command(self):
        return self.calls[-1][0]

    @property
    def last_params(self):
        return self.calls[-1][1]


@pytest.fixture
def fake_connection(monkeypatch):
    conn = FakeConnection()
    for module in TOOL_MODULES:
        monkeypatch.setattr(module, "get_ableton_connection", lambda: conn)
    return conn


class DummyContext:
    """Stand-in for mcp.server.fastmcp.Context; tools never touch it."""
    pass


@pytest.fixture
def ctx():
    return DummyContext()
