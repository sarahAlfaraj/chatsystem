# Demo Video Script (target: about 8 minutes, limit 5–10)

The course requires, in this order: start the server → connect 3+ clients → log in →
main feature → something going wrong on purpose → Wireshark → stop the server.
Every member must appear (camera on) and explain the part **they** built.

## Before recording

- [ ] Close other apps and notifications; set the VS Code font size to 18+ so text is readable.
- [ ] In VS Code, open the project and split the terminal into 4 panes:
      **Server | Sarah | Alya | Shaikah** (Sarah and Alya will open GUI windows from their panes).
- [ ] Open Wireshark on the loopback interface (see `docs/wireshark.md`), **not capturing yet**.
- [ ] Record with OBS, Zoom (record a meeting with screen share) or Teams.
      Each member can record their talking segment on their own laptop; join the clips afterwards.
- [ ] Do one full practice run with a timer.

---

## 1. Introduction — Alya (0:00–0:40, camera on)

> "Hello, we are Alya Alrayes, Sarah Alfaraj and Shaikah Binahmed, and this is our SE239
> project: a Simple Chat System. It is a TCP client–server application in Python. Several
> users connect to one server, choose a username, send messages that everyone sees, check
> who is online and leave without stopping the server. Shaikah built the server, Sarah built
> the client, and I designed the message format and did the testing."

## 2. Server — Shaikah (0:40–2:10)

**Camera on (about 30 s):**
> "I was the Server Lead. I wrote `server.py`, which accepts connections and handles many
> clients at the same time."

**Screen: `server.py`**, scroll to each part as you mention it:

> "`start()` creates a TCP socket, binds it to port 5000 and listens.
> `serve_forever()` loops on `accept()`. For every new client it starts a new thread
> running `_serve_client()`, so each client is handled separately and one client waiting
> never blocks the others.
> Inside `_serve_client()` the thread reads one line at a time and `_dispatch()` sends
> each command to its handler — LOGIN, MSG or LIST — so all message handling is in one place.
> The online users are stored in a dictionary shared by all threads, protected by a lock so
> two threads can't change it at the same time. When we broadcast, we copy the list under the
> lock and send after releasing it, so a slow client can't block the others.
> The `try/finally` makes sure that when a client quits or crashes, it is removed, everyone
> gets a LEFT message, and the server keeps running."

**Screen: Server terminal** — start Wireshark capturing first, then type:
```
python server.py
```
> "The server is now listening on port 5000."

## 3. Client — Sarah (2:10–3:40)

**Camera on (about 30 s):**
> "I was the Client Lead. I wrote `client.py`, which connects to the server, lets the user
> type messages and shows what other users send."

**Screen: `client.py`:**
> "The client connects with `socket.create_connection`. `login()` asks for a username,
> sends `LOGIN`, and keeps asking until the server replies `OK`.
> After login we use two threads: the main thread reads the keyboard in `input_loop()` and
> turns what you type into commands — normal text becomes `MSG`, `/list` becomes `LIST`,
> `/quit` becomes `QUIT`. A background thread runs `receive_loop()` and prints everything the
> server sends, so new messages appear even while you are typing.
> `format_server_line()` turns protocol lines into readable text, for example
> `CHAT Sarah Hi` is shown as `[Sarah] Hi`."

> "We also made a GUI client, `gui_client.py`. It uses the same `ChatClient` class for the
> network. Tkinter can only be updated from the main thread, so the receive thread puts
> messages in a queue and the window checks it every 100 milliseconds."

**Screen: two GUI windows + one terminal.** Run `python3 gui_client.py` twice (Sarah, Alya)
and `python3 client.py` in the Shaikah pane, then:

| Pane    | Type      | Say                                                         |
|---------|-----------|-------------------------------------------------------------|
| Sarah   | `Sarah`   | "I log in as Sarah. The server welcomes me."                |
| Alya    | `sarah`   | "If Alya tries a name that's already taken, she gets an error and is asked again." |
| Alya    | `Alya`    | "Sarah sees 'Alya joined the chat'."                        |
| Shaikah | `Shaikah` | "Now three clients are connected; the server log shows 3 online." |

## 4. Messages and testing — Alya (3:40–6:00)

**Camera on (about 30 s):**
> "My part was the message format in `protocol.py`, the testing, and this demo."

**Screen: `docs/message_format.md` (or `protocol.py`):**
> "Every message is one line of text ending in a newline. The first word is the command.
> The newline is important because TCP is a stream: two messages could arrive together or
> one could be split, so the receiver reads up to each newline to get whole messages.
> Clients send LOGIN, MSG, LIST and QUIT; the server sends OK, ERROR, CHAT, USERS, JOINED and LEFT."

**Main feature:**

| Pane    | Type                | Say                                                     |
|---------|---------------------|---------------------------------------------------------|
| Sarah   | `Hi everyone!`      | "Sarah's message appears in all three windows."         |
| Alya    | `Hello Sarah`       | "Alya replies and everyone sees it too."                |
| Shaikah | `/list`             | "Shaikah checks who is online: Alya, Sarah and Shaikah."|

**Something goes wrong on purpose:**

| Pane    | Type               | Say                                                                 |
|---------|--------------------|---------------------------------------------------------------------|
| Alya (GUI) | `/raw HELLO`    | "`/raw` sends a line exactly as typed. HELLO isn't a command, so the server replies ERROR and keeps running." |
| Alya (GUI) | `/raw MSG`      | "An empty message is rejected too."                                 |
| Alya (GUI) | click **Leave** | "A clean exit: the window closes and the others see 'Alya left'." |
| Shaikah | *click the trash-can icon to kill the terminal* | "Now a sudden disconnect, without QUIT. The server notices, removes Shaikah and tells Sarah." |
| Sarah   | `/list`            | "The server is still running: only Sarah is online."                |

**Screen: a new terminal:**
```
python -m unittest -v
```
> "We also wrote 11 automated tests that start a real server and connect fake clients to
> check login, broadcasting, bad input and disconnects. All of them pass."

## 5. Wireshark — Alya (6:00–7:10)

Stop the capture, filter `tcp.port == 5000`.
> "Here is the traffic we captured on the loopback interface.
> These three packets are the TCP handshake when a client connects — SYN, SYN-ACK, ACK.
> This packet carries `MSG Hi everyone!` — you can see our plain text in the data, ending in
> `0a`, the newline.
> Right after it, the server sends three packets to three different client ports with
> `CHAT Sarah Hi everyone!` — that's the broadcast.
> Follow TCP Stream shows the whole conversation of one client, from LOGIN to QUIT."

## 6. Stop the server — Shaikah (7:10–7:30)

In the server pane press **Ctrl+C**.
> "Ctrl+C stops the server cleanly: it closes the listening socket and all client
> connections. Sarah's client shows that it was disconnected."

## 7. Conclusion — Sarah (7:30–8:00, camera on)

> "To sum up, our chat system supports at least three clients at once, usernames, public
> messages, an online list and clean or sudden disconnects without crashing the server.
> With more time we would add private messages, chat rooms, a graphical interface and
> TLS encryption. Thank you for watching."

---

## Questions each member should be ready to answer

- Why does the server use one thread per client? What would happen without threads?
- Why is the lock needed, and why do we send *after* releasing it?
- Why do messages end with `\n`? What goes wrong with plain `recv(1024)`?
- What happens, step by step, when a client closes its window suddenly?
- Why does the client need a separate receiving thread?
- What is the difference between `127.0.0.1` and `0.0.0.0` for the server?
