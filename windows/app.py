import tkinter as tk


def send_message():
    message = entry.get().strip()
    if not message:
        return
    transcript.configure(state="normal")
    transcript.insert(
        "end",
        f"Anda: {message}\nMamasJo Assist AI: Mode starter aktif. Hubungkan ke MCP/Core API untuk jawaban AI.\n\n",
    )
    transcript.configure(state="disabled")
    entry.delete(0, "end")


root = tk.Tk()
root.title("MamasJo Assist AI")
root.geometry("680x480")
root.minsize(480, 360)

tk.Label(root, text="MamasJo Assist AI", font=("Segoe UI", 22, "bold")).pack(pady=(18, 4))
tk.Label(root, text="Personal AI Assistant • Windows Starter", font=("Segoe UI", 10)).pack()

transcript = tk.Text(root, wrap="word", state="disabled", font=("Segoe UI", 10))
transcript.pack(fill="both", expand=True, padx=16, pady=16)

bottom = tk.Frame(root)
bottom.pack(fill="x", padx=16, pady=(0, 16))
entry = tk.Entry(bottom, font=("Segoe UI", 11))
entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
entry.bind("<Return>", lambda _event: send_message())
tk.Button(bottom, text="Kirim", command=send_message).pack(side="right")

root.mainloop()
