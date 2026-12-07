"""A registry server on 127.0.0.1 that answers each frame it reads with the next of its replies."""
import socket
import struct
import threading

ACCEPT_TIMEOUT = 60   # seconds; generous, as the client may connect only after a slow setup on a loaded CI runner


class ScriptedServer:
    """Answers each frame it reads with the next of its replies, on 127.0.0.1."""

    def __init__(self, replies, length_includes_header=True):
        self.replies = list(replies)
        self.offset = 4 if length_includes_header else 0   # what the length prefix of a frame counts besides the payload
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.listener.settimeout(ACCEPT_TIMEOUT)
        self.port = self.listener.getsockname()[1]
        self.thread = threading.Thread(target=self._serve, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc_info):
        try:
            self.listener.shutdown(socket.SHUT_RDWR)   # wakes an accept still waiting for a client that never came
        except OSError:
            pass
        self.thread.join(5)
        self.listener.close()

    def _frame(self, connection) -> bytes:
        header = connection.recv(4)
        size = struct.unpack(">L", header)[0] - self.offset
        data = b""
        while len(data) < size:
            data += connection.recv(size - len(data))
        return data

    def _serve(self):
        try:
            connection, _ = self.listener.accept()
            with connection:
                connection.settimeout(5)
                for answer in self.replies:
                    self._frame(connection)
                    payload = answer.encode()
                    connection.sendall(struct.pack(">L", len(payload) + self.offset) + payload)
        except OSError:
            pass
