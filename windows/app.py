import os
import threading
import tkinter as tk
import requests
import sys
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')
API_URL = os.getenv("MAMASJO_API_URL", "http://127.0.0.1:8000").rstrip("/")
API_TOKEN = os.getenv("MAMASJO_API_TOKEN", "")
conversation = []

root = tk.Tk()
root.title("MamasJo Assist AI")
root.geometry("820x620")
root.minsize(520, 420)
root.configure(bg="#101827")
header = tk.Frame(root, bg="#101827")
header.pack(fill="x", padx=20, pady=(18, 8))
tk.Label(header, text="MamasJo Assist AI", font=("Segoe UI", 22, "bold"), fg="#f8fafc", bg="#101827").pack(anchor="w")
status = tk.Label(header, text=f"Core API: {API_URL}", font=("Segoe UI", 9), fg="#94a3b8", bg="#101827")
status.pack(anchor="w", pady=(3, 0))
quick = tk.Frame(root, bg="#101827")
quick.pack(fill="x", padx=20, pady=(4, 0))

def run_device_action(action, target):
    def worker():
        try:
            headers = {"Authorization": f"Bearer {API_TOKEN}"} if API_TOKEN else {}
            response = requests.post(f"{API_URL}/device/command", json={"action": action, "target": target}, headers=headers, timeout=10)
            response.raise_for_status()
            message = response.json().get("message", "Perintah selesai.")
        except Exception as exc:
            message = f"Perintah gagal: {exc}"
        root.after(0, lambda: append("MamasJo • " + message))

for label, target in [("Kalkulator", "calculator"), ("Notepad", "notepad"), ("Explorer", "explorer"), ("Paint", "paint"), ("Task Manager", "task_manager")]:
    tk.Button(quick, text=label, command=lambda t=target: run_device_action("open_app", t),
              bg="#1e3a5f", fg="white", relief="flat", padx=9, pady=6).pack(side="left", padx=(0, 6))

transcript = tk.Text(root, wrap="word", state="disabled", font=("Segoe UI", 11), bg="#172235", fg="#e2e8f0", insertbackground="white", relief="flat", padx=14, pady=12)
transcript.pack(fill="both", expand=True, padx=20, pady=12)

def append(text):
    transcript.configure(state="normal")
    transcript.insert("end", text + "\n\n")
    transcript.see("end")
    transcript.configure(state="disabled")

def set_busy(busy):
    send_button.configure(state="disabled" if busy else "normal")
    status.configure(text="Menghubungi MamasJo Core API..." if busy else f"Core API: {API_URL}")

def send_message():
    message = entry.get().strip()
    if not message:
        return
    entry.delete(0, "end")
    append("Anda: " + message)
    quick_commands = {
        "buka kalkulator": "calculator", "buka calculator": "calculator",
        "buka notepad": "notepad", "buka catatan": "notepad",
        "buka explorer": "explorer", "buka file explorer": "explorer",
        "buka paint": "paint", "buka task manager": "task_manager",
        "buka pengaturan": "settings"
    }
    if message.lower().strip() in quick_commands:
        run_device_action("open_app", quick_commands[message.lower().strip()])
        return
    set_busy(True)
    def worker():
        try:
            headers = {"Authorization": f"Bearer {API_TOKEN}"} if API_TOKEN else {}
            response = requests.post(f"{API_URL}/chat", json={"message": message, "history": conversation[-20:]}, headers=headers, timeout=90)
            response.raise_for_status()
            reply = response.json().get("reply", "Tidak ada jawaban.")
            conversation.extend([{"role": "user", "content": message}, {"role": "assistant", "content": reply}])
            root.after(0, lambda: append("MamasJo: " + reply))
        except Exception as exc:
            error_message = str(exc)
            root.after(0, lambda: append(f"Kesalahan koneksi: {error_message}\nPeriksa Core API, alamat server, dan token."))
        finally:
            root.after(0, lambda: set_busy(False))
    threading.Thread(target=worker, daemon=True).start()

bottom = tk.Frame(root, bg="#101827")
bottom.pack(fill="x", padx=20, pady=(0, 18))
entry = tk.Entry(bottom, font=("Segoe UI", 12), bg="#172235", fg="#f8fafc", insertbackground="white", relief="flat")
entry.pack(side="left", fill="x", expand=True, ipady=12, padx=(0, 10))
entry.bind("<Return>", lambda _event: send_message())
send_button = tk.Button(bottom, text="Kirim", command=send_message, font=("Segoe UI", 10, "bold"), bg="#2563eb", fg="white", relief="flat", padx=22, pady=10)
send_button.pack(side="right")
append("Selamat datang! Pastikan Core API sudah berjalan di Windows.")
root.mainloop()
