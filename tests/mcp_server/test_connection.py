import json
import socket
import threading
import time

import pytest

from MCP_Server import connection


def _free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("localhost", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class _FakeRemoteScript:
    """A minimal stand-in for the Ableton Remote Script's socket server."""

    def __init__(self, port, responder):
        self.port = port
        self.responder = responder
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind(("localhost", port))
        self.server.listen(1)
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.running = True
        self.thread.start()

    def _run(self):
        self.server.settimeout(1.0)
        while self.running:
            try:
                client, _ = self.server.accept()
            except socket.timeout:
                continue
            try:
                data = client.recv(8192)
                if not data:
                    client.close()
                    continue
                command = json.loads(data.decode("utf-8"))
                response = self.responder(command)
                client.sendall(json.dumps(response).encode("utf-8"))
            finally:
                client.close()

    def stop(self):
        self.running = False
        self.server.close()
        self.thread.join(timeout=1.0)


@pytest.fixture(autouse=True)
def _reset_singleton():
    connection.reset_connection()
    yield
    connection.reset_connection()


def test_send_command_success_roundtrip():
    port = _free_port()
    server = _FakeRemoteScript(
        port, lambda cmd: {"status": "success", "result": {"tempo": 120.0}})
    try:
        conn = connection.AbletonConnection(host="localhost", port=port)
        result = conn.send_command("get_tempo")
        assert result == {"tempo": 120.0}
    finally:
        server.stop()


def test_send_command_error_response_raises():
    port = _free_port()
    server = _FakeRemoteScript(
        port, lambda cmd: {"status": "error", "message": "boom"})
    try:
        conn = connection.AbletonConnection(host="localhost", port=port)
        with pytest.raises(Exception, match="boom"):
            conn.send_command("get_tempo")
    finally:
        server.stop()


def test_send_command_without_connection_raises():
    conn = connection.AbletonConnection(host="localhost", port=1)
    conn.connect = lambda: False
    with pytest.raises(ConnectionError):
        conn.send_command("get_tempo")


def test_disconnect_clears_socket():
    port = _free_port()
    server = _FakeRemoteScript(port, lambda cmd: {"status": "success", "result": {}})
    try:
        conn = connection.AbletonConnection(host="localhost", port=port)
        conn.connect()
        assert conn.sock is not None
        conn.disconnect()
        assert conn.sock is None
    finally:
        server.stop()


def test_get_ableton_connection_validates_and_caches(monkeypatch):
    # Use an isolated ephemeral port rather than DEFAULT_PORT: a real Ableton
    # Live instance with the Remote Script loaded may already be listening on
    # 9877 on the machine running these tests, and this test must not talk to it.
    port = _free_port()
    monkeypatch.setattr(connection, "DEFAULT_PORT", port)
    server = _FakeRemoteScript(
        port, lambda cmd: {"status": "success", "result": {"tempo": 120.0}})
    try:
        first = connection.get_ableton_connection()
        second = connection.get_ableton_connection()
        assert first is second
    finally:
        server.stop()


def test_get_ableton_connection_raises_when_nothing_listening(monkeypatch):
    # Same isolation concern as above: pick a guaranteed-free ephemeral port.
    port = _free_port()
    monkeypatch.setattr(connection, "DEFAULT_PORT", port)
    connection.reset_connection()
    with pytest.raises(Exception, match="Could not connect to Ableton"):
        connection.get_ableton_connection()
