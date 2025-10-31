import tkinter as tk
import time
import threading
import subprocess
import os

def open_main_app():
    # Make sure we're in the same directory as this script
    script_path = os.path.join(os.path.dirname(__file__), "main.py")
    subprocess.Popen(["python", script_path])

def show_loading():
    splash = tk.Tk()
    splash.title("Loading...")
    splash.geometry("400x200")
    splash.configure(bg="#34495E")
    splash.resizable(False, False)

    tk.Label(
        splash,
        text="Loading Student Management System...",
        bg="#34495E",
        fg="white",
        font=("Arial", 12)
    ).pack(pady=40)

    progress = tk.Canvas(splash, width=300, height=20, bg="white")
    progress.pack(pady=20)

    bar = progress.create_rectangle(0, 0, 0, 20, fill="#1ABC9C")

    def fill_bar():
        for i in range(301):
            progress.coords(bar, 0, 0, i, 20)
            splash.update_idletasks()
            time.sleep(0.01)
        splash.destroy()
        open_main_app()

    threading.Thread(target=fill_bar).start()
    splash.mainloop()
