# AbletonMCP/socket_server.py
"""Generic threaded JSON-over-TCP server. No `_Framework` imports here, so
this module is importable and testable with plain sockets outside of Live.
"""
from __future__ import absolute_import, print_function, unicode_literals

import json
import socket
import threading
import time
import traceback

DEFAULT_PORT = 9877
HOST = "localhost"


class ThreadedJSONServer(object):
    """Accepts TCP connections and dispatches newline-agnostic JSON commands.

    `on_command(command_dict) -> response_dict` is called for every parsed
    JSON message. The response is serialized back to the client.
    """

    def __init__(self, on_command, host=HOST, port=DEFAULT_PORT, logger=None):
        self._on_command = on_command
        self.host = host
        self.port = port
        self._log = logger or (lambda msg: None)

        self.server = None
        self.client_threads = []
        self.server_thread = None
        self.running = False

    def start(self):
        try:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server.bind((self.host, self.port))
            self.server.listen(5)

            self.running = True
            self.server_thread = threading.Thread(target=self._server_loop)
            self.server_thread.daemon = True
            self.server_thread.start()

            self._log("Server started on port {0}".format(self.port))
        except Exception as e:
            self._log("Error starting server: {0}".format(e))
            raise

    def stop(self):
        self.running = False
        if self.server:
            try:
                self.server.close()
            except Exception:
                pass
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join(1.0)
        for t in self.client_threads[:]:
            if t.is_alive():
                self._log("Client thread still alive during shutdown")

    def _server_loop(self):
        try:
            self.server.settimeout(1.0)
            while self.running:
                try:
                    client, address = self.server.accept()
                    self._log("Connection accepted from {0}".format(address))

                    client_thread = threading.Thread(
                        target=self._handle_client, args=(client,))
                    client_thread.daemon = True
                    client_thread.start()

                    self.client_threads.append(client_thread)
                    self.client_threads = [
                        t for t in self.client_threads if t.is_alive()]
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        self._log("Server accept error: {0}".format(e))
                    time.sleep(0.5)
        except Exception as e:
            self._log("Server loop error: {0}".format(e))

    def _handle_client(self, client):
        client.settimeout(None)
        buffer = ""
        try:
            while self.running:
                try:
                    data = client.recv(8192)
                    if not data:
                        break

                    try:
                        buffer += data.decode("utf-8")
                    except AttributeError:
                        buffer += data

                    try:
                        message = json.loads(buffer)
                    except ValueError:
                        continue  # incomplete data, keep buffering

                    buffer = ""
                    response = self._on_command(message)
                    self._send(client, response)
                except Exception as e:
                    self._log("Error handling client data: {0}".format(e))
                    self._log(traceback.format_exc())
                    try:
                        self._send(client, {"status": "error", "message": str(e)})
                    except Exception:
                        break
                    break
        finally:
            try:
                client.close()
            except Exception:
                pass

    @staticmethod
    def _send(client, response):
        payload = json.dumps(response)
        try:
            client.sendall(payload.encode("utf-8"))
        except AttributeError:
            client.sendall(payload)
