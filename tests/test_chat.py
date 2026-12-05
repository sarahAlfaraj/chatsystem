"""Automated checks: start a real server and connect several fake clients.

Run from the project folder:  python -m unittest -v
"""

import socket
import threading
import unittest

import protocol
from server import ChatServer

TIMEOUT = 3


class FakeClient:
    """A tiny scripted client that speaks the raw protocol."""

    def __init__(self, port):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=TIMEOUT)
        self.reader = self.sock.makefile("r", encoding=protocol.ENCODING)

    def send(self, line):
        self.sock.sendall((line + "\n").encode(protocol.ENCODING))

    def expect(self, command):
        """Read lines until one starts with `command`; return its argument."""
        while True:
            line = self.reader.readline()
            if not line:
                raise AssertionError(f"Connection closed while waiting for {command}")
            received, argument = protocol.parse(line)
            if received == command:
                return argument

    def login(self, username):
        self.send(f"LOGIN {username}")
        return self.expect(protocol.OK)

    def close(self):
        self.reader.close()
        self.sock.close()


class ChatServerTest(unittest.TestCase):
    def setUp(self):
        self.server = ChatServer("127.0.0.1", 0)  # Port 0 = any free port.
        self.server.start()
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.clients = []

    def tearDown(self):
        for client in self.clients:
            client.close()
        self.server.shutdown()

    def connect(self, username=None):
        client = FakeClient(self.server.port)
        self.clients.append(client)
        if username:
            client.login(username)
        return client

    def test_three_clients_login_and_appear_in_list(self):
        sarah, alya, shaikah = (self.connect(n) for n in ("Sarah", "Alya", "Shaikah"))
        alya.send("LIST")
        self.assertEqual(alya.expect(protocol.USERS).split(), ["Alya", "Sarah", "Shaikah"])

    def test_message_is_broadcast_to_every_client(self):
        sarah, alya, shaikah = (self.connect(n) for n in ("Sarah", "Alya", "Shaikah"))
        sarah.send("MSG Hi everyone")
        for client in (sarah, alya, shaikah):
            self.assertEqual(client.expect(protocol.CHAT), "Sarah Hi everyone")

    def test_others_are_told_when_someone_joins(self):
        sarah = self.connect("Sarah")
        self.connect("Alya")
        self.assertEqual(sarah.expect(protocol.JOINED), "Alya")

    def test_duplicate_username_is_rejected(self):
        self.connect("Sarah")
        other = self.connect()
        other.send("LOGIN sarah")
        self.assertIn("already taken", other.expect(protocol.ERROR))

    def test_invalid_username_is_rejected(self):
        client = self.connect()
        client.send("LOGIN bad name!")
        self.assertIn("Username", client.expect(protocol.ERROR))

    def test_commands_before_login_are_rejected(self):
        client = self.connect()
        client.send("MSG hello")
        self.assertEqual(client.expect(protocol.ERROR), "Please LOGIN first")

    def test_bad_input_gets_error_and_server_keeps_working(self):
        sarah, alya = self.connect("Sarah"), self.connect("Alya")
        sarah.send("HELLO???")
        self.assertIn("Unknown command", sarah.expect(protocol.ERROR))
        sarah.send("MSG")
        self.assertEqual(sarah.expect(protocol.ERROR), "Message cannot be empty")
        sarah.send("MSG still here")
        self.assertEqual(alya.expect(protocol.CHAT), "Sarah still here")

    def test_too_long_message_is_rejected(self):
        client = self.connect("Sarah")
        client.send("MSG " + "x" * (protocol.MAX_MESSAGE_LENGTH + 1))
        self.assertIn("longer than", client.expect(protocol.ERROR))

    def test_quit_disconnects_cleanly_and_updates_list(self):
        sarah, alya = self.connect("Sarah"), self.connect("Alya")
        alya.send("QUIT")
        self.assertEqual(alya.expect(protocol.OK), "Goodbye")
        self.assertEqual(sarah.expect(protocol.LEFT), "Alya")
        sarah.send("LIST")
        self.assertEqual(sarah.expect(protocol.USERS), "Sarah")

    def test_sudden_disconnect_does_not_stop_server(self):
        sarah, alya = self.connect("Sarah"), self.connect("Alya")
        alya.close()  # No QUIT: simulates a crashed client.
        self.assertEqual(sarah.expect(protocol.LEFT), "Alya")
        newcomer = self.connect("Shaikah")
        newcomer.send("MSG I can still join")
        self.assertEqual(sarah.expect(protocol.CHAT), "Shaikah I can still join")

    def test_username_is_free_again_after_leaving(self):
        alya = self.connect("Alya")
        alya.send("QUIT")
        alya.expect(protocol.OK)
        self.assertIn("Welcome", self.connect().login("Alya"))


if __name__ == "__main__":
    unittest.main()
