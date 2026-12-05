# Architecture

![Architecture diagram](architecture.png)

```mermaid
flowchart LR
    subgraph Clients
        C1["client.py<br/>Sarah"]
        C2["client.py<br/>Alya"]
        C3["client.py<br/>Shaikah"]
    end
    subgraph Server["server.py (port 5000)"]
        L["Listening socket<br/>accept() loop"]
        T1["Thread: Sarah"]
        T2["Thread: Alya"]
        T3["Thread: Shaikah"]
        U[("Online users<br/>dict + lock")]
    end
    C1 <-- TCP --> T1
    C2 <-- TCP --> T2
    C3 <-- TCP --> T3
    L -. starts .-> T1 & T2 & T3
    T1 & T2 & T3 --- U
```

## Components

- **`server.py`** — `ChatServer` accepts connections and starts one thread per client.
  Each thread reads lines, and `_dispatch()` sends each command to its handler
  (`_handle_login`, `_handle_msg`, `_handle_list`). All message handling is in this one place.
- **`client.py`** — `ChatClient` logs in, then runs two loops at once: the main thread reads
  the keyboard and sends commands; a background thread receives and prints server messages,
  so new chat lines appear even while the user is typing.
- **`gui_client.py`** — a Tkinter window that reuses `ChatClient` for the network part. Tkinter
  may only be used from the main thread, so the receive thread puts each server line in a
  `queue.Queue` and the main thread checks the queue every 100 ms and updates the window.
  The online list refreshes automatically when someone joins or leaves.
- **`protocol.py`** — the message format shared by all programs.

## How the server handles multiple clients

The main thread only calls `accept()`. For every new connection it starts a separate
thread running `_serve_client()`, so a client waiting for input never blocks the others.

The online users are kept in a dictionary `username → ClientConnection` shared by all
threads and protected by `threading.Lock`. A thread holds the lock only while it reads or
changes the dictionary. To broadcast, it copies the list of recipients under the lock and
sends **after** releasing it, so one slow client cannot hold up everyone else. Each
connection also has its own small send lock, so two threads broadcasting to the same client
at the same moment cannot mix their lines together.

When a client sends `QUIT`, or its connection breaks, the `try/finally` in
`_serve_client()` removes it from the dictionary, tells the others with `LEFT`, and closes
the socket. Errors in one client's thread never reach the accept loop, so the server keeps
running for everyone else.
