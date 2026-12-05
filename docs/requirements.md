# Requirements

## Functional requirements

1. A client can connect to the server over TCP.
2. A client must log in with a username (`LOGIN`) before using the chat.
3. The server rejects empty, invalid or already-used usernames with an `ERROR` reply.
4. A logged-in user can send a public message (`MSG`).
5. The server forwards each message to every logged-in client (`CHAT`).
6. A user can ask for the list of online users (`LIST` → `USERS`).
7. Users are told when someone joins (`JOINED`) or leaves (`LEFT`).
8. A user can leave cleanly (`QUIT`); the server confirms with `OK Goodbye`.
9. The server replies `ERROR` to unknown commands, commands sent before login, empty
   messages and messages longer than 500 characters.

## Non-functional requirements

1. The server supports at least 3 clients connected at the same time.
2. The server keeps running when a client disconnects suddenly or sends invalid input.
3. Messages are delivered whole and in order (newline-framed lines over TCP).
4. Shared server data (the online-user list) is protected by a lock.
5. The server stops cleanly with Ctrl+C.
6. Only the Python standard library is used; the system runs on Windows, macOS and Linux.
