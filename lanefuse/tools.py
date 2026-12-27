"""Offline transfer planning and optional local file verification."""
import hashlib
import math
import queue
import re
import threading
import tkinter as tk
from tkinter import filedialog


def estimate(size, wifi, phone, cap):
    """Decimal GB, Mbps. Return WiFi seconds, combined seconds, and mobile GB."""
    if not all(math.isfinite(n) and 0.001 <= n < 1e6 for n in (size, wifi, phone, cap)):
        raise ValueError
    mobile = min(cap, size * phone / (wifi + phone))
    return size * 8000 / wifi, (size - mobile) * 8000 / wifi, mobile


def duration(seconds):
    m, s = divmod(math.ceil(seconds), 60)
    return f"{m // 60}h {m % 60:02}m {s:02}s" if m >= 60 else f"{m}m {s:02}s"


def digest(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Tools(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app.root)
        self.title("LaneFuse  /  Plan & verify")
        self.transient(app.root)
        self.resizable(False, False)
        self.bind("<Escape>", lambda _: self.destroy())
        ui = app.look
        self.configure(bg=ui.page)
        px = ui.px
        body = ui.frame(self)
        body.pack(padx=px(24), pady=px(20))
        self.app = app
        ui.label(body, "Transfer planner", ("Segoe UI", 17, "bold")).pack(anchor="w")
        ui.label(body, "Compare ideal download times using your own speeds.", colour=ui.soft).pack(anchor="w", pady=6)
        row = ui.frame(body)
        row.pack(anchor="w", pady=10)
        self.values = []
        for title, initial in zip(("File · GB", "WiFi · Mbps", "Phone · Mbps", "Cap · GB"),
                                  ("10", "15", "15", app.file.limit.text.get())):
            col = ui.frame(row)
            col.pack(side="left", padx=(0, px(12)))
            ui.label(col, title).pack(anchor="w")
            var = tk.StringVar(self, initial)
            self.values.append(var)
            ui.text_box(col, var, width=12).pack(pady=6)
            var.trace_add("write", self.refresh)
        self.bar = tk.Canvas(body, height=px(9), width=px(480), highlightthickness=0, bg=ui.track)
        self.bar.pack(fill="x")
        self.result = ui.label(body, font=("Segoe UI", 11, "bold"), colour=ui.good, wraplength=px(500))
        self.result.pack(anchor="w", pady=10)
        actions = ui.frame(body)
        actions.pack(anchor="w")
        self.apply = ui.button(actions, "Apply to One file", self.use, True)
        self.apply.pack(side="left")
        self.games = ui.button(actions, "Apply to Games and apps", lambda: self.use(True))
        self.games.pack(side="left", padx=px(12))
        ui.label(body, "Applies immediately to the selected mode. Other apps may still use mobile data.", colour=ui.soft, wraplength=px(480)).pack(anchor="w", pady=9)
        tk.Frame(body, bg=ui.line, height=1).pack(fill="x", pady=10)
        ui.label(body, "Verify a download", ("Segoe UI", 13, "bold")).pack(anchor="w")
        ui.label(body, "Paste a trusted SHA-256 or leave blank to calculate one.", colour=ui.soft).pack(anchor="w", pady=6)
        self.expected = tk.StringVar(self)
        box = ui.text_box(body, self.expected, width=48)
        box.pack(fill="x")
        self.hash_entry = box.entry
        self.choose = ui.button(body, "Select file...", self.check)
        self.choose.pack(anchor="w", pady=10)
        self.note = ui.label(body, "Files stay on this computer.", colour=ui.soft)
        self.note.pack(anchor="w")
        self.bar.bind("<Configure>", self.refresh)
        self.refresh()

    def refresh(self, *_):
        ui = self.app.look
        self.bar.delete("all")
        try:
            size, wifi, phone, cap = [float(v.get().strip().replace(",", ".")) for v in self.values]
            base, combined, mobile = estimate(size, wifi, phone, cap)
        except ValueError:
            self.result.configure(text="Enter values from 0.001 to below 1,000,000.")
            self.apply.configure(state="disabled")
            self.games.configure(state="disabled")
            return
        self.apply.configure(state="normal")
        self.games.configure(state="normal")
        w = self.bar.winfo_width()
        split = w * (1 - mobile / size)
        for x, end, colour in [(0, split, ui.wifi), (split, w, ui.phone)]:
            self.bar.create_rectangle(x, 0, end, ui.px(9), fill=colour, outline="")
        self.result.configure(text=f"WiFi   {duration(base)}     /     Together   {duration(combined)}\n"
                              f"Phone   {mobile:.3f} GB     /     Saved   {duration(base-combined)}")

    def use(self, games=False):
        page = self.app.computer if games else self.app.file
        page.limit.text.set(self.values[-1].get())
        mode = "Games and apps" if games else "One file"
        self.note.configure(text=f"Mobile cap applied to {mode}.")

    def check(self):
        expected = self.expected.get().strip().lower()
        if expected and not re.fullmatch("[0-9a-f]{64}", expected):
            self.note.configure(text="Expected 64 hexadecimal characters.")
            return
        path = filedialog.askopenfilename(parent=self)
        if not path:
            return
        self.choose.configure(state="disabled")
        self.hash_entry.configure(state="disabled")
        self.note.configure(text="Reading file...")
        results = queue.Queue()

        def worker():
            try:
                results.put(digest(path))
            except OSError:
                results.put(None)

        def poll():
            try:
                value = results.get_nowait()
            except queue.Empty:
                self.after(100, poll)
                return
            self.choose.configure(state="normal")
            self.hash_entry.configure(state="normal")
            if value is None:
                self.note.configure(text="Unable to read the file.")
            elif not expected:
                self.expected.set(value)
                self.note.configure(text="SHA-256 calculated. Select the text above to copy.")
            else:
                self.note.configure(text="SHA-256 matches." if value == expected else "Mismatch. Check the source before opening.")

        threading.Thread(target=worker, daemon=True).start()
        self.after(100, poll)
