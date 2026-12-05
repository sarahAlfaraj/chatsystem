"""Shared message format for the Simple Chat System.

Every message is one line of UTF-8 text ending with a newline ("\\n").
The first word is the command; the rest of the line is its argument.
Because TCP is a byte stream (not a message stream), the newline is what
tells the receiver where one message ends and the next one begins.
"""

import re

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000
ENCODING = "utf-8"

MAX_MESSAGE_LENGTH = 500
USERNAME_RULE = re.compile(r"^[A-Za-z0-9_]{1,16}$")

# Client -> Server
LOGIN = "LOGIN"   # LOGIN <username>
MSG = "MSG"       # MSG <text>
LIST = "LIST"     # LIST
QUIT = "QUIT"     # QUIT

# Server -> Client
OK = "OK"         # OK <info>
ERROR = "ERROR"   # ERROR <reason>
CHAT = "CHAT"     # CHAT <username> <text>
USERS = "USERS"   # USERS <name1> <name2> ...
JOINED = "JOINED" # JOINED <username>
LEFT = "LEFT"     # LEFT <username>


def encode(command, argument=""):
    """Build one protocol line, ready to send over the socket."""
    line = f"{command} {argument}" if argument else command
    return (line + "\n").encode(ENCODING)


def parse(line):
    """Split a received line into (COMMAND, argument)."""
    command, _, argument = line.strip().partition(" ")
    return command.upper(), argument.strip()


def is_valid_username(name):
    return bool(USERNAME_RULE.match(name))
