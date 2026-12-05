# Wireshark Capture

Goal: show that the chat messages really travel over TCP, in our plain-text format.

## Capturing

1. The server and clients use `127.0.0.1`, so capture on the **loopback** interface:
   - Windows: "Adapter for loopback traffic capture" (install Npcap with loopback support,
     which is the default in the Wireshark installer).
   - macOS: `lo0`. Linux: `lo`.
2. Start the capture, then start `server.py` and three clients.
3. Log in, send a few messages, run `/list`, then `/quit` from one client.
4. Stop the capture and enter the display filter: `tcp.port == 5000`

## What to screenshot and explain

1. **Three-way handshake** — `SYN`, `SYN, ACK`, `ACK` between a client port (e.g. 54321)
   and port 5000 when a client connects. Each client has its own source port, which is how
   the server tells the three connections apart.
2. **A chat message** — click the packet whose data starts with `MSG Hi everyone!`
   and expand **Data** in the details pane: the bytes are our plain-text command ending in
   `0a` (the `\n` newline that marks the end of a message).
3. **The broadcast** — shortly after, three packets from port 5000 to the three different
   client ports, each carrying `CHAT Sarah Hi everyone!`. This is the server forwarding one
   message to every client.
4. **Follow → TCP Stream** on one client's connection — shows the whole conversation in
   order: `LOGIN`, `OK Welcome...`, `JOINED`, `MSG`, `CHAT`, `LIST`, `USERS`, `QUIT`, `OK Goodbye`
   (client lines in one colour, server lines in another).
5. **Clean disconnect** — the `FIN` packets after `QUIT` / `OK Goodbye`.

## Sample explanation for the report

> The capture was taken on the loopback interface with the filter `tcp.port == 5000`.
> When Sarah's client connected, a TCP three-way handshake was made between port 54321
> and the server's port 5000. Her message was sent as one TCP segment containing the text
> `MSG Hi everyone!\n`. The server then sent three segments, one to each client's port,
> each containing `CHAT Sarah Hi everyone!\n`, which shows the broadcast working. Since we
> use plain text with no encryption, the messages can be read directly in Wireshark; a real
> chat application would use TLS to protect them.
