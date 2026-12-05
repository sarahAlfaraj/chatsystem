"""Graphical chat client (Tkinter, included with Python).

Run: python gui_client.py [--host 127.0.0.1] [--port 5000]

Tkinter widgets may only be touched from the main thread, so the background
receive thread puts each server line in a queue, and the main thread checks
that queue every 100 ms (poll_messages) and updates the window.
"""

import argparse
import queue
import threading
import tkinter as tk
from tkinter import scrolledtext

import protocol
from client import ChatClient, format_server_line

POLL_MS = 100
DISCONNECTED = None  # Put in the queue when the connection ends.


class ChatApp:
    def __init__(self, root, host, port):
        self.root = root
        self.client = None
        self.receiver = None
        self.leaving = False
        self.incoming = queue.Queue()

        root.title("Simple Chat")
        root.minsize(420, 200)
        root.protocol("WM_DELETE_WINDOW", self.leave)
        self.login_frame = self.build_login_frame(host, port)
        self.login_frame.pack(padx=20, pady=20)

    # ---------- login screen ----------

    def build_login_frame(self, host, port):
        frame = tk.Frame(self.root)
        self.host_var = tk.StringVar(value=host)
        self.port_var = tk.StringVar(value=str(port))
        self.name_var = tk.StringVar()
        fields = (("Server", self.host_var), ("Port", self.port_var), ("Username", self.name_var))
        for row, (label, variable) in enumerate(fields):
            tk.Label(frame, text=label).grid(row=row, column=0, sticky="e", pady=3)
            entry = tk.Entry(frame, textvariable=variable, width=24)
            entry.grid(row=row, column=1, pady=3)
            entry.bind("<Return>", lambda _event: self.join())
        tk.Button(frame, text="Join chat", command=self.join).grid(row=3, column=1, sticky="e", pady=8)
        self.status = tk.Label(frame, fg="red", wraplength=300)
        self.status.grid(row=4, column=0, columnspan=2)
        return frame

    def join(self):
        try:
            if self.client is None:
                self.client = ChatClient(self.host_var.get().strip(), int(self.port_var.get()))
            accepted, reply = self.client.try_login(self.name_var.get().strip())
        except ValueError:
            self.status.config(text="Port must be a number")
            return
        except OSError as error:
            self.client = None
            self.status.config(text=f"Could not connect: {error}")
            return
        if not accepted:
            self.status.config(text=protocol.parse(reply)[1])
            return
        self.login_frame.destroy()
        self.show_chat(self.name_var.get().strip(), reply)

    # ---------- chat screen ----------

    def show_chat(self, username, welcome_line):
        self.root.title(f"Simple Chat - {username}")
        self.root.minsize(640, 420)

        bottom = tk.Frame(self.root)
        bottom.pack(side="bottom", fill="x", padx=8, pady=8)
        self.entry = tk.Entry(bottom)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda _event: self.send_message())
        self.entry.focus()
        self.send_button = tk.Button(bottom, text="Send", width=8, command=self.send_message)
        self.send_button.pack(side="left", padx=(6, 0))
        tk.Button(bottom, text="Leave", width=8, command=self.leave).pack(side="left", padx=(6, 0))

        side = tk.Frame(self.root)
        side.pack(side="right", fill="y", padx=(0, 8), pady=(8, 0))
        self.online_label = tk.Label(side, text="Online", font=("TkDefaultFont", 11, "bold"))
        self.online_label.pack(anchor="w")
        self.users_box = tk.Listbox(side, width=18)
        self.users_box.pack(fill="y", expand=True)
        tk.Button(side, text="Refresh", command=self.request_user_list).pack(fill="x", pady=(6, 0))

        self.log = scrolledtext.ScrolledText(self.root, state="disabled", wrap="word", height=20)
        self.log.pack(side="left", fill="both", expand=True, padx=8, pady=(8, 0))
        self.log.tag_config("notice", foreground="gray40")
        self.log.tag_config("error", foreground="red")
        self.log.tag_config("sender", font=("TkDefaultFont", 10, "bold"))

        self.add_to_log(format_server_line(welcome_line), "notice")
        self.receiver = threading.Thread(target=self.receive_loop, daemon=True)
        self.receiver.start()
        self.request_user_list()
        self.root.after(POLL_MS, self.poll_messages)

    def add_to_log(self, text, tag=None):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n", tag)
        self.log.see("end")
        self.log.config(state="disabled")

    def add_chat_line(self, sender, text):
        self.log.config(state="normal")
        self.log.insert("end", sender + ": ", "sender")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def show_users(self, names):
        self.users_box.delete(0, "end")
        for name in names:
            self.users_box.insert("end", name)
        self.online_label.config(text=f"Online ({len(names)})")

    # ---------- network ----------

    def receive_loop(self):
        """Background thread: hand every server line to the main thread."""
        try:
            for line in self.client.reader:
                self.incoming.put(line)
        except (OSError, ValueError):
            pass
        self.incoming.put(DISCONNECTED)

    def poll_messages(self):
        while not self.incoming.empty():
            line = self.incoming.get()
            if line is DISCONNECTED:
                self.on_disconnected()
                return
            self.handle_server_line(line)
        self.root.after(POLL_MS, self.poll_messages)

    def handle_server_line(self, line):
        command, argument = protocol.parse(line)
        if command == protocol.CHAT:
            sender, _, text = argument.partition(" ")
            self.add_chat_line(sender, text)
        elif command == protocol.USERS:
            self.show_users(argument.split())
        elif command in (protocol.JOINED, protocol.LEFT):
            self.add_to_log(format_server_line(line), "notice")
            self.request_user_list()
        elif command == protocol.ERROR:
            self.add_to_log(format_server_line(line), "error")
        else:
            self.add_to_log(format_server_line(line), "notice")

    def send(self, command, argument=""):
        try:
            self.client.send(command, argument)
        except OSError:
            self.on_disconnected()

    def request_user_list(self):
        self.send(protocol.LIST)

    def send_message(self):
        text = self.entry.get().strip()
        self.entry.delete(0, "end")
        if text.startswith("/raw "):
            # Sends a line exactly as typed, to demonstrate bad input.
            try:
                self.client.send_raw(text[len("/raw "):])
            except OSError:
                self.on_disconnected()
        elif text:
            self.send(protocol.MSG, text)

    def on_disconnected(self):
        if self.leaving:
            return
        self.add_to_log("* Disconnected from server", "error")
        self.entry.config(state="disabled")
        self.send_button.config(state="disabled")
        self.show_users([])

    def leave(self):
        self.leaving = True
        if self.client is not None:
            try:
                self.client.send(protocol.QUIT)
            except OSError:
                pass
            if self.receiver is not None:
                self.receiver.join(timeout=1)  # Server replies "OK Goodbye" and closes.
            self.client.close()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description="Simple Chat System GUI client")
    parser.add_argument("--host", default=protocol.DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=protocol.DEFAULT_PORT)
    args = parser.parse_args()

    root = tk.Tk()
    ChatApp(root, args.host, args.port)
    root.mainloop()


if __name__ == "__main__":
    main()
