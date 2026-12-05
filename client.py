"""Chat client.

Run: python client.py [--host 127.0.0.1] [--port 5000]

Type a message and press Enter to send it to everyone.
Commands: /list, /quit, /help, /raw <line> (sends a line exactly as typed).
"""

import argparse
import socket
import threading

import protocol

HELP = """Commands:
  <text>        send a message to everyone
  /list         show who is online
  /quit         leave the chat
  /raw <line>   send a raw protocol line (for testing bad input)
  /help         show this help"""


def format_server_line(line):
    """Turn a protocol line from the server into readable text."""
    command, argument = protocol.parse(line)
    if command == protocol.CHAT:
        sender, _, text = argument.partition(" ")
        return f"[{sender}] {text}"
    if command == protocol.USERS:
        names = argument.split()
        return f"* Online ({len(names)}): {', '.join(names)}"
    if command == protocol.JOINED:
        return f"* {argument} joined the chat"
    if command == protocol.LEFT:
        return f"* {argument} left the chat"
    if command == protocol.OK:
        return f"[server] {argument}"
    if command == protocol.ERROR:
        return f"[error] {argument}"
    return f"[server] {line.strip()}"


class ChatClient:
    def __init__(self, host, port):
        self.sock = socket.create_connection((host, port))
        self.reader = self.sock.makefile("r", encoding=protocol.ENCODING, errors="replace")
        self.connected = threading.Event()
        self.connected.set()

    def send(self, command, argument=""):
        self.sock.sendall(protocol.encode(command, argument))

    def send_raw(self, line):
        self.sock.sendall((line + "\n").encode(protocol.ENCODING))

    def read_line(self):
        return self.reader.readline()

    def try_login(self, username):
        """Send LOGIN and wait for the reply. Returns (accepted, reply_line)."""
        self.send(protocol.LOGIN, username)
        reply = self.read_line()
        if not reply:
            raise ConnectionError("Server closed the connection")
        return protocol.parse(reply)[0] == protocol.OK, reply

    def login(self):
        """Ask for a username until the server accepts one."""
        while True:
            username = input("Enter your username: ").strip()
            accepted, reply = self.try_login(username)
            print(format_server_line(reply))
            if accepted:
                return username

    def receive_loop(self):
        """Runs in a background thread: print everything the server sends."""
        try:
            for line in self.reader:
                print(format_server_line(line))
        except (OSError, ValueError):
            pass
        if self.connected.is_set():
            print("* Disconnected from server. Press Enter to exit.")
        self.connected.clear()

    def input_loop(self):
        while self.connected.is_set():
            try:
                text = input().strip()
            except (EOFError, KeyboardInterrupt):
                text = "/quit"
            if not self.connected.is_set():
                break
            if not text:
                continue
            if text == "/help":
                print(HELP)
            elif text == "/list":
                self.send(protocol.LIST)
            elif text == "/quit":
                self.connected.clear()  # We are leaving on purpose.
                self.send(protocol.QUIT)
                break
            elif text.startswith("/raw "):
                self.send_raw(text[len("/raw "):])
            else:
                self.send(protocol.MSG, text)

    def close(self):
        self.connected.clear()
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.reader.close()
        self.sock.close()


def main():
    parser = argparse.ArgumentParser(description="Simple Chat System client")
    parser.add_argument("--host", default=protocol.DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=protocol.DEFAULT_PORT)
    args = parser.parse_args()

    try:
        client = ChatClient(args.host, args.port)
    except OSError as error:
        print(f"Could not connect to {args.host}:{args.port} ({error})")
        return

    try:
        client.login()
        print("Type a message and press Enter. /help shows the commands.")
        receiver = threading.Thread(target=client.receive_loop, daemon=True)
        receiver.start()
        client.input_loop()
        receiver.join(timeout=2)  # Let the server's "OK Goodbye" print.
    except (ConnectionError, OSError, EOFError, KeyboardInterrupt):
        print("* Connection closed.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
