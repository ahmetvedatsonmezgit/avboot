import tkinter as tk
from tkinter import ttk


RENK = {
    "bg": "#0f172a",
    "bg2": "#111827",
    "bg3": "#1e293b",
    "fg": "#f8fafc",
    "fg2": "#94a3b8",
    "fg3": "#cbd5e1",
    "accent": "#2563eb",
    "danger": "#dc2626",
    "success": "#16a34a",
    "warning": "#d97706",
    "border": "#334155",
}


class Stil:
    def __init__(self):
        self.stil = ttk.Style()
        self.stil.theme_use("clam")

        self.stil.configure("AvLabel.TLabel",
            background=RENK["bg2"],
            foreground=RENK["fg"],
            font=("Ubuntu", 11))

        self.stil.configure("AvHeader.TLabel",
            background=RENK["bg"],
            foreground=RENK["fg"],
            font=("Ubuntu", 20, "bold"))

        self.stil.configure("AvSub.TLabel",
            background=RENK["bg"],
            foreground=RENK["fg2"],
            font=("Ubuntu", 10))

        self.stil.configure("AvFrame.TLabel",
            background=RENK["bg3"],
            foreground=RENK["fg3"],
            font=("Ubuntu", 9))

        self.stil.configure("Av.TFrame",
            background=RENK["bg2"])

        self.stil.configure("AvDark.TFrame",
            background=RENK["bg"])

        self.stil.configure("AvCard.TFrame",
            background=RENK["bg3"])

        self.stil.configure("Av.TButton",
            background=RENK["accent"],
            foreground=RENK["fg"],
            font=("Ubuntu", 10, "bold"),
            borderwidth=0,
            focuscolor="none",
            padding=(16, 8))

        self.stil.map("Av.TButton",
            background=[("active", "#1d4ed8"), ("disabled", "#475569")],
            foreground=[("disabled", "#94a3b8")])

        self.stil.configure("AvDanger.TButton",
            background=RENK["danger"],
            foreground=RENK["fg"],
            font=("Ubuntu", 10, "bold"),
            borderwidth=0,
            focuscolor="none",
            padding=(16, 8))

        self.stil.map("AvDanger.TButton",
            background=[("active", "#b91c1c"), ("disabled", "#475569")])

        self.stil.configure("Av.TEntry",
            fieldbackground=RENK["bg3"],
            foreground=RENK["fg"],
            font=("Ubuntu", 10),
            borderwidth=1,
            padding=6)


def kart_olustur(parent, baslik, icerik_frame=None):
    kart = tk.Frame(parent, bg=RENK["bg3"], padx=16, pady=12)
    kart.pack(fill="x", pady=(0, 12))

    if baslik:
        lbl = tk.Label(kart, text=baslik,
            bg=RENK["bg3"], fg=RENK["fg"],
            font=("Ubuntu", 13, "bold"),
            anchor="w")
        lbl.pack(fill="x", pady=(0, 8))

    if icerik_frame:
        icerik_frame.pack(fill="x")

    return kart


def log_ekle(log_text, mesaj, tip="info"):
    sembol = {
        "info": "[i]",
        "ok": "[+]",
        "error": "[!]",
        "warning": "[*]",
    }.get(tip, "[i]")

    renk = {
        "info": RENK["fg3"],
        "ok": RENK["success"],
        "error": RENK["danger"],
        "warning": RENK["warning"],
    }.get(tip, RENK["fg3"])

    log_text.insert("end", f"{sembol} {mesaj}\n")
    log_text.see("end")
    log_text.tag_add(tip, f"end - 2 lines", "end - 1 line")
    log_text.tag_config(tip, foreground=renk)
    log_text.update_idletasks()


def durum_goster(label, text, tip="info"):
    renk = {
        "info": RENK["fg3"],
        "ok": RENK["success"],
        "error": RENK["danger"],
        "warning": RENK["warning"],
    }.get(tip, RENK["fg3"])
    label.config(text=text, fg=renk)
