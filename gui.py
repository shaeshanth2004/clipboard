import threading
import customtkinter as ctk

import database as db


class HistoryPopup:
    """Popup window showing clipboard history with search and pin support."""

    def __init__(self, on_copy=None):
        self.on_copy = on_copy
        self.window: ctk.CTkToplevel | None = None
        self.search_var: ctk.StringVar | None = None
        self.list_frame: ctk.CTkScrollableFrame | None = None

    def show(self):
        """Create / focus the popup and load entries."""
        if self.window is not None and self.window.winfo_exists():
            self.window.focus()
            self._refresh_list()
            return

        self.window = ctk.CTkToplevel()
        self.window.title("Clipboard History")
        self.window.geometry("500x600")
        self.window.attributes("-topmost", True)
        self.window.resizable(True, True)

        # Center on screen
        self.window.update_idletasks()
        w = self.window.winfo_width()
        h = self.window.winfo_height()
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.window.geometry(f"+{x}+{y}")

        # Search bar
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_list())
        search_entry = ctk.CTkEntry(
            self.window, placeholder_text="Search clipboard history...",
            textvariable=self.search_var, height=36,
        )
        search_entry.pack(fill="x", padx=10, pady=(10, 5))

        # Scrollable list
        self.list_frame = ctk.CTkScrollableFrame(self.window)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self._refresh_list()

        # Bind Escape to close
        self.window.bind("<Escape>", lambda e: self.window.destroy())
        self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

    def _refresh_list(self):
        if self.list_frame is None:
            return

        for widget in self.list_frame.winfo_children():
            widget.destroy()

        search = self.search_var.get() if self.search_var else ""
        entries = db.get_all_entries(search)

        if not entries:
            no_items = ctk.CTkLabel(
                self.list_frame, text="No clipboard history yet.",
                text_color="gray",
            )
            no_items.pack(pady=40)
            return

        for entry in entries:
            self._create_entry_row(entry)

    def _create_entry_row(self, entry: dict):
        container = ctk.CTkFrame(self.list_frame)
        container.pack(fill="x", pady=2)
        container.pack_propagate(False)
        container.configure(height=50)

        # Pin button
        pin_icon = "▲" if entry["pinned"] else "◣"
        pin_btn = ctk.CTkButton(
            container, text=pin_icon, width=32, height=32,
            fg_color="transparent", hover_color=("gray75", "gray25"),
            command=lambda eid=entry["id"]: self._on_pin(eid),
        )
        pin_btn.pack(side="left", padx=(4, 0))

        # Content label
        text = entry["content"].replace("\n", " ")[:80]
        if len(entry["content"]) > 80:
            text += "..."

        label = ctk.CTkLabel(
            container, text=text, anchor="w", justify="left",
            cursor="hand2",
        )
        label.pack(side="left", fill="x", expand=True, padx=8)
        label.bind(
            "<Button-1>",
            lambda e, cid=entry["content"]: self._on_item_click(cid),
        )
        # Make the whole container clickable too
        container.bind(
            "<Button-1>",
            lambda e, cid=entry["content"]: self._on_item_click(cid),
        )

    def _on_pin(self, entry_id: int):
        db.toggle_pin(entry_id)
        self._refresh_list()

    def _on_item_click(self, content: str):
        self._copy_to_clipboard(content)
        if self.window:
            self.window.destroy()

    @staticmethod
    def _copy_to_clipboard(text: str):
        import tkinter as tk

        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        root.destroy()
        if self.on_copy:
            self.on_copy(text)