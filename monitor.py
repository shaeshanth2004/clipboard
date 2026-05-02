import time
import threading
import tkinter as tk

import database as db


class ClipboardMonitor:
    """Polls the system clipboard every `interval` seconds for new text."""

    def __init__(self, interval: float = 0.5):
        self.interval = interval
        self._running = False
        self._last_text: str | None = None
        self._thread: threading.Thread | None = None
        self._on_new_entry = None  # callback(new_text)

    def start(self, on_new_entry=None):
        self._on_new_entry = on_new_entry
        self._running = True
        self._last_text = self._read_clipboard()
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _poll(self):
        while self._running:
            text = self._read_clipboard()
            if text is not None and text != self._last_text:
                self._last_text = text
                if db.add_entry(text):
                    if self._on_new_entry:
                        self._on_new_entry(text)
            time.sleep(self.interval)

    @staticmethod
    def _read_clipboard() -> str | None:
        try:
            root = tk.Tk()
            root.withdraw()
            text = root.clipboard_get()
            root.destroy()
            return text if text.strip() else None
        except (tk.TclError, Exception):
            return None