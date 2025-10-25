from customtkinter import *
import threading
from PIL import Image
import socket

# --- глобальні змінні ---
sock = None
nickname = None
host = None
port = None
running = False
entry = None
user_list = None
text_area = None

set_appearance_mode("dark")


# --- функції мережі ---
def receive_messages():
    global running, sock, text_area, user_list
    while running:
        try:
            msg = sock.recv(4096).decode("utf-8")
            if not msg:
                break

            if msg.startswith("USERS:"):
                # оновлення списку користувачів
                users = msg[6:].split(",")
                user_list.configure(state="normal")
                user_list.delete("1.0", "end")
                for u in users:
                    if u.strip():
                        user_list.insert("end", f"{u}\n")
                user_list.configure(state="disabled")

            elif msg.startswith("MSG:"):
                # відображення повідомлень
                message = msg[4:]
                text_area.configure(state="normal")
                text_area.insert("end", message + "\n")
                text_area.configure(state="disabled")
                text_area.see("end")

        except Exception as e:
            print("Receive error:", e)
            break



def send_message():
    global sock, entry
    message = entry.get()
    if message.strip() != "":
        sock.send(message.encode("utf-8"))
        entry.delete(0, "end")


def connect_to_server():
    global sock, nickname, host, port, running

    nickname = nickname_entry.get().strip() or "Anon"
    host = host_entry.get().strip() or "127.0.0.1"
    port = int(port_entry.get().strip() or 12345)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, port))
        sock.send(nickname.encode("utf-8"))
        running = True
        threading.Thread(target=receive_messages, daemon=True).start()
        open_chat_window()
    except Exception as e:
        print(f"Connection failed: {e}")


def disconnect():
    global running, sock
    running = False
    try:
        sock.close()
    except:
        pass
    open_login_window()


# --- чат ---
def open_chat_window():
    global text_area, entry, user_list

    for w in win.winfo_children():
        w.destroy()

    win.title("Чат")
    win.geometry("750x520")

    # left side (messages)
    main_frame = CTkFrame(win, fg_color="#111827")
    main_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

    text_area = CTkTextbox(main_frame, wrap="word", state="disabled", fg_color="#1f2937", text_color="white")
    text_area.pack(fill="both", expand=True, pady=5)

    entry_frame = CTkFrame(main_frame, fg_color="#111827")
    entry_frame.pack(fill="x")

    entry = CTkEntry(entry_frame, placeholder_text="Введіть повідомлення...", width=500)
    entry.pack(side="left", fill="x", expand=True, padx=5, pady=5)

    send_btn = CTkButton(entry_frame, text="▶", width=60, fg_color="#1e40af", hover_color="#1d4ed8", command=send_message)
    send_btn.pack(side="right", padx=5)

    # right side (users)
    side_frame = CTkFrame(win, width=180, fg_color="#111827")
    side_frame.pack(side="right", fill="y", padx=10, pady=10)

    CTkLabel(side_frame, text="Користувачі", font=("Century", 16, "bold"), text_color="white").pack(pady=10)

    user_list = CTkTextbox(side_frame, state="disabled", width=140, fg_color="#1f2937", text_color="white")
    user_list.pack(fill="both", expand=True, padx=5, pady=5)

    CTkButton(side_frame, text="Вийти", fg_color="red", hover_color="#b91c1c", command=disconnect).pack(pady=10)


# --- екран входу ---
def open_login_window():
    for w in win.winfo_children():
        w.destroy()

    win.title("OP Overlord")
    win.geometry("420x320")
    win.configure(fg_color="#486192")

    global nickname_entry, host_entry, port_entry

    CTkLabel(win, text="Nickname:", font=("Century", 16, "bold"), text_color="#656e67").pack(pady=5)
    nickname_entry = CTkEntry(win, placeholder_text="Anon", width=250, fg_color="#656e67", text_color="maroon")
    nickname_entry.pack(pady=5)

    CTkLabel(win, text="Host:", font=("Century", 16, "bold"), text_color="#656e67").pack(pady=5)
    host_entry = CTkEntry(win, placeholder_text="127.0.0.1", width=250, fg_color="#656e67", text_color="maroon")
    host_entry.pack(pady=5)

    CTkLabel(win, text="Port:", font=("Century", 16, "bold"), text_color="#656e67").pack(pady=5)
    port_entry = CTkEntry(win, placeholder_text="12345", width=250, fg_color="#656e67", text_color="maroon")
    port_entry.pack(pady=5)

    login_button = CTkButton(
        win, text="Login", font=("Century", 15, "bold"),
        fg_color="#3d3d3d", hover_color="#696969", command=connect_to_server
    )
    login_button.pack(pady=20)


# --- запуск ---
win = CTk()
open_login_window()
win.mainloop()
