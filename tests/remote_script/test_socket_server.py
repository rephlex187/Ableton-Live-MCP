import json
import socket
import time

from AbletonMCP_Remote_Script.socket_server import ThreadedJSONServer


def _free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("localhost", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _send_and_receive(port, payload):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("localhost", port))
    client.sendall(json.dumps(payload).encode("utf-8"))
    client.settimeout(5.0)
    data = client.recv(8192)
    client.close()
    return json.loads(data.decode("utf-8"))


def test_server_dispatches_command_and_returns_response():
    port = _free_port()
    received = []

    def on_command(command):
        received.append(command)
        return {"status": "success", "result": {"echo": command["type"]}}

    server = ThreadedJSONServer(on_command=on_command, port=port)
    server.start()
    try:
        time.sleep(0.1)
        response = _send_and_receive(port, {"type": "ping", "params": {}})
        assert response == {"status": "success", "result": {"echo": "ping"}}
        assert received == [{"type": "ping", "params": {}}]
    finally:
        server.stop()


def test_server_returns_error_response_when_handler_raises():
    port = _free_port()

    def on_command(command):
        raise RuntimeError("handler exploded")

    server = ThreadedJSONServer(on_command=on_command, port=port)
    server.start()
    try:
        time.sleep(0.1)
        response = _send_and_receive(port, {"type": "whatever"})
        assert response["status"] == "error"
        assert "handler exploded" in response["message"]
    finally:
        server.stop()


def test_server_handles_multiple_sequential_clients():
    port = _free_port()
    server = ThreadedJSONServer(
        on_command=lambda cmd: {"status": "success", "result": cmd}, port=port)
    server.start()
    try:
        time.sleep(0.1)
        for i in range(3):
            response = _send_and_receive(port, {"type": "cmd{0}".format(i)})
            assert response["result"]["type"] == "cmd{0}".format(i)
    finally:
        server.stop()
