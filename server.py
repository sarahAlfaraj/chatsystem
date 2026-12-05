"""Chat server: one thread per connected client.

Run:  python server.py [--host 0.0.0.0] [--port 5000]
Stop: Ctrl+C
"""

import argparse
import logging
import socket
import threading

import protocol

log = logging.getLogger("server")


class ClientConnection:
    """One connected client: its socket, reader and (after LOGIN) username."""

    def __init__(self, sock, address):
        self.sock = sock
        self.address = address
        self.username = None
        self.reader = sock.makefile("r", encoding=protocol.ENCODING, errors="replace")
        # Several threads may send to the same client (e.g. two broadcasts at
        # once), so each send is locked to keep lines from mixing together.
        self._send_lock = threading.Lock()

    @property
    def name(self):
        return self.username or f"{self.address[0]}:{self.address[1]}"

    def send(self, command, argument=""):
        try:
            with self._send_lock:
                self.sock.sendall(protocol.encode(command, argument))
        except OSError:
            pass  # The client is gone; its own thread will clean it up.

    def close(self):
        try:
            # shutdown() also wakes up a thread that is blocked reading.
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        for resource in (self.reader, self.sock):
            try:
                resource.close()
            except OSError:
                pass


class ChatServer:
    def __init__(self, host=protocol.DEFAULT_HOST, port=protocol.DEFAULT_PORT):
        self.host = host
        self.port = port
        self._clients = {}              # username -> ClientConnection
        self._clients_lock = threading.Lock()
        self._running = threading.Event()
        self._listener = None
        self._handlers = {
            protocol.LOGIN: self._handle_login,
            protocol.MSG: self._handle_msg,
            protocol.LIST: self._handle_list,
        }

    # ---------- lifecycle ----------

    def start(self):
        self._listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._listener.bind((self.host, self.port))
        self._listener.listen()
        # A short timeout lets the accept loop notice Ctrl+C / shutdown().
        self._listener.settimeout(1.0)
        self.port = self._listener.getsockname()[1]
        self._running.set()
        log.info("Server listening on %s:%d", self.host, self.port)

    def serve_forever(self):
        while self._running.is_set():
            try:
                sock, address = self._listener.accept()
            except socket.timeout:
                continue
            except OSError:
                break  # Listener was closed by shutdown().
            sock.settimeout(None)
            client = ClientConnection(sock, address)
            log.info("New connection from %s", client.name)
            threading.Thread(target=self._serve_client, args=(client,), daemon=True).start()

    def shutdown(self):
        self._running.clear()
        if self._listener:
            self._listener.close()
        with self._clients_lock:
            clients = list(self._clients.values())
            self._clients.clear()
        for client in clients:
            client.close()
        log.info("Server stopped")

    # ---------- per-client thread ----------

    def _serve_client(self, client):
        try:
            for line in client.reader:
                if not line.strip():
                    continue
                command, argument = protocol.parse(line)
                log.info("%s -> %s", client.name, line.strip())
                if command == protocol.QUIT:
                    self._log_out(client)
                    client.send(protocol.OK, "Goodbye")
                    break
                self._dispatch(client, command, argument)
        except (OSError, ValueError):
            pass  # Sudden disconnect, or the server closed the socket on shutdown.
        finally:
            self._log_out(client)
            client.close()
            log.info("%s disconnected", client.name)

    def _dispatch(self, client, command, argument):
        handler = self._handlers.get(command)
        if handler is None:
            client.send(protocol.ERROR, f"Unknown command '{command}'")
        elif client.username is None and command != protocol.LOGIN:
            client.send(protocol.ERROR, "Please LOGIN first")
        else:
            handler(client, argument)

    def _log_out(self, client):
        """Remove a client from the online list and tell everyone (once)."""
        with self._clients_lock:
            if self._clients.get(client.username) is not client:
                return  # Never logged in, or already removed.
            del self._clients[client.username]
            online = len(self._clients)
        log.info("%s left the chat (%d online)", client.username, online)
        self._broadcast(protocol.LEFT, client.username)

    # ---------- command handlers ----------

    def _handle_login(self, client, username):
        if client.username is not None:
            client.send(protocol.ERROR, "Already logged in")
            return
        if not protocol.is_valid_username(username):
            client.send(protocol.ERROR, "Username must be 1-16 letters, digits or _")
            return
        with self._clients_lock:
            taken = username.lower() in (name.lower() for name in self._clients)
            if not taken:
                self._clients[username] = client
                client.username = username
            online = len(self._clients)
        if taken:
            client.send(protocol.ERROR, f"Username '{username}' is already taken")
            return
        client.send(protocol.OK, f"Welcome {username}! {online} user(s) online")
        self._broadcast(protocol.JOINED, username, exclude=client)
        log.info("%s logged in (%d online)", username, online)

    def _handle_msg(self, client, text):
        if not text:
            client.send(protocol.ERROR, "Message cannot be empty")
        elif len(text) > protocol.MAX_MESSAGE_LENGTH:
            client.send(protocol.ERROR, f"Message longer than {protocol.MAX_MESSAGE_LENGTH} characters")
        else:
            self._broadcast(protocol.CHAT, f"{client.username} {text}")

    def _handle_list(self, client, _argument):
        with self._clients_lock:
            names = sorted(self._clients, key=str.lower)
        client.send(protocol.USERS, " ".join(names))

    # ---------- helpers ----------

    def _broadcast(self, command, argument, exclude=None):
        # Copy the list under the lock, then send outside it, so one slow
        # client never blocks other threads from logging in or leaving.
        with self._clients_lock:
            recipients = [c for c in self._clients.values() if c is not exclude]
        for recipient in recipients:
            recipient.send(command, argument)


def main():
    parser = argparse.ArgumentParser(description="Simple Chat System server")
    parser.add_argument("--host", default=protocol.DEFAULT_HOST,
                        help="address to listen on (use 0.0.0.0 for other machines)")
    parser.add_argument("--port", type=int, default=protocol.DEFAULT_PORT)
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    server = ChatServer(args.host, args.port)
    server.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Ctrl+C received, shutting down...")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
