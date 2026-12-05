# Message Format

Every message is **one line of UTF-8 text ending with a newline (`\n`)**.
The first word is the command, the rest of the line is its argument.

TCP delivers a stream of bytes, not separate messages: two quick messages can arrive
in one `recv()`, or one message can be split across two. The newline marks where each
message ends, so both sides read whole lines (`socket.makefile().readline()`).

The commands and the `encode()` / `parse()` helpers are defined once in `protocol.py`
and shared by the server and the client.

## Client → Server

| Message            | Meaning                         | Server reply                                   |
|--------------------|---------------------------------|------------------------------------------------|
| `LOGIN <username>` | Join the chat with a username   | `OK Welcome ...` or `ERROR <reason>`           |
| `MSG <text>`       | Send a public message           | `CHAT` to every logged-in client, or `ERROR`   |
| `LIST`             | Ask who is online               | `USERS <names>`                                |
| `QUIT`             | Leave the chat cleanly          | `OK Goodbye`, then the server closes the socket|

## Server → Client

| Message                  | Meaning                                                    |
|--------------------------|------------------------------------------------------------|
| `OK <info>`              | The last request worked                                    |
| `ERROR <reason>`         | The last request was rejected; the connection stays open   |
| `CHAT <username> <text>` | A public message from `<username>` (sent to all users, including the sender as delivery confirmation) |
| `USERS <name> <name> ...`| The users currently online, separated by spaces            |
| `JOINED <username>`      | Someone joined the chat                                    |
| `LEFT <username>`        | Someone left (with `QUIT` or by disconnecting suddenly)    |

`JOINED` and `LEFT` were added during implementation so that everyone sees people come and go.

## Rules

- A username is 1–16 letters, digits or `_`, and must be unique (not case-sensitive).
- Before `LOGIN`, only `LOGIN` and `QUIT` are accepted; anything else gets `ERROR Please LOGIN first`.
- A message must not be empty and is at most 500 characters.
- Commands are not case-sensitive (`list` = `LIST`).
- Unknown commands get `ERROR Unknown command '<cmd>'`; the server keeps running.

## Example session

```
Client: LOGIN Sarah
Server: OK Welcome Sarah! 1 user(s) online
Server: JOINED Alya                      (Alya logged in from another client)
Client: MSG Hi everyone!
Server: CHAT Sarah Hi everyone!          (sent to Sarah, Alya and everyone else)
Client: LIST
Server: USERS Alya Sarah
Client: HELLO
Server: ERROR Unknown command 'HELLO'
Client: QUIT
Server: OK Goodbye
```
