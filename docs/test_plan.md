# Test Plan and Results

Tested with one server and three clients (Sarah, Alya, Shaikah) in separate terminals.
"Result" was filled in from our test run; re-run before submission and update it if anything changes.

## Manual checklist

| #  | What we tried                                         | What we expected                                              | Result |
|----|-------------------------------------------------------|---------------------------------------------------------------|--------|
| 1  | Start `server.py`                                     | "Server listening on 127.0.0.1:5000"                          | Pass   |
| 2  | Start 3 clients, log in as Sarah, Alya, Shaikah       | Each gets "Welcome ..."; others see "X joined the chat"       | Pass   |
| 3  | Log in as `sarah` while Sarah is online               | `ERROR Username 'sarah' is already taken`; asked again        | Pass   |
| 4  | Log in as `bad name!`                                 | `ERROR Username must be 1-16 letters, digits or _`            | Pass   |
| 5  | Sarah sends "Hi everyone!"                            | All three clients show `[Sarah] Hi everyone!`                 | Pass   |
| 6  | Shaikah types `/list`                                 | `Online (3): Alya, Sarah, Shaikah`                            | Pass   |
| 7  | Alya sends `/raw HELLO` (unknown command)             | `ERROR Unknown command 'HELLO'`; server keeps running         | Pass   |
| 8  | Alya sends `/raw MSG` (empty message)                 | `ERROR Message cannot be empty`                               | Pass   |
| 9  | Alya sends `/raw LOGIN Alya` again                    | `ERROR Already logged in`                                     | Pass   |
| 10 | Alya types `/quit`                                    | Alya sees "Goodbye"; others see "Alya left the chat"          | Pass   |
| 11 | Close Shaikah's terminal without `/quit`              | Server logs the disconnect; Sarah sees "Shaikah left the chat"| Pass   |
| 12 | Sarah types `/list` after both left                   | `Online (1): Sarah` — server still running                    | Pass   |
| 13 | A new client logs in as Alya after Alya left          | Login accepted (name is free again)                           | Pass   |
| 14 | Stop server with Ctrl+C while clients are connected   | Server prints "Server stopped"; clients print "Disconnected"  | Pass   |
| 15 | GUI: log in with a taken name                         | Red "already taken" message under the login form             | Pass   |
| 16 | GUI: send messages, others join/leave                 | Messages appear with bold sender; online list updates itself  | Pass   |
| 17 | GUI: click Leave / close the window                   | Others see "left the chat"; server keeps running              | Pass   |

## Automated tests

`python -m unittest -v` runs `tests/test_chat.py`, which starts a real server on a free port
and connects scripted clients. It covers: three logins and `LIST`, broadcasting to all
clients, `JOINED` notices, duplicate and invalid usernames, commands before login, unknown
commands, empty and over-long messages, `QUIT`, sudden disconnects, and reusing a username
after leaving. Result: **11 tests, all pass**.
