# Simple Chat System — SE239 Network Programming

A TCP client–server chat in Python. Several users connect to one server, choose a
username, send public messages, see who is online, and leave without stopping the server.

**Team:** Shaikah Binahmed (Server Lead) · Sarah Alfaraj (Client Lead) · Alya Alrayes (Messages, Testing & Demo)
**Instructor:** Dr. Ahmad Sawalmeh

## Requirements

Python 3.8 or newer. No extra packages (only the standard library: `socket`, `threading`, `tkinter`, ...).

## How to run

Open one terminal for the server and one terminal per client (VS Code: **Terminal → Split Terminal**).

```bash
python server.py
```

```bash
python client.py
```

Run `client.py` in at least three terminals and enter a different username in each.

**GUI client** (window with chat, online list, Send and Leave buttons):

```bash
python gui_client.py
```

On macOS use `python3` instead of `python`. Terminal and GUI clients can be mixed in the same chat.

To chat across different computers on the same network, start the server with
`python server.py --host 0.0.0.0` and connect with `python client.py --host <server-IP>`.

### Client commands

| Type          | What happens                                         |
|---------------|------------------------------------------------------|
| `<text>`      | Sends the message to everyone (`MSG <text>`)         |
| `/list`       | Shows who is online (`LIST`)                         |
| `/quit`       | Leaves the chat cleanly (`QUIT`)                     |
| `/raw <line>` | Sends a raw protocol line, used to test bad input    |
| `/help`       | Shows the commands                                   |

Stop the server with **Ctrl+C**.

## Automated tests

```bash
python -m unittest -v
```

The tests start a real server on a free port and connect several scripted clients
(login, broadcast, list, bad input, quit, sudden disconnect).

## Project layout

| Path                    | Contents                                              |
|-------------------------|-------------------------------------------------------|
| `server.py`             | Chat server, one thread per client                    |
| `client.py`             | Terminal chat client, separate thread for receiving   |
| `gui_client.py`         | Tkinter GUI chat client (reuses `ChatClient`)         |
| `protocol.py`           | Shared message format (commands, encode/parse)        |
| `tests/test_chat.py`    | Automated tests                                       |
| `week6/`                | Week 6 milestone: first one-client connection         |
| `docs/requirements.md`  | Functional and non-functional requirements            |
| `docs/architecture.md`  | Architecture diagram and how multiple clients work    |
| `docs/message_format.md`| Every message type and what it means                  |
| `docs/test_plan.md`     | Manual test checklist and results                     |
| `docs/wireshark.md`     | How to capture and explain the traffic                |
| `docs/video_script.md`  | Script for the recorded demo video                    |

## AI use

Parts of this code and documentation were drafted with help from an AI assistant
(Claude), as allowed by the course AI Use Policy. All team members have reviewed,
tested and can explain the code.
