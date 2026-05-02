import threading
import keyboard


class HotkeyListener:
    """Listens for a global hotkey in a daemon thread."""

    def __init__(self, hotkey: str = "ctrl+shift+v", on_activate=None):
        self.hotkey = hotkey
        self.on_activate = on_activate
        self._thread: threading.Thread | None = None

    def start(self):
        keyboard.add_hotkey(self.hotkey, self._handle)
        self._thread = threading.Thread(target=keyboard.wait, daemon=True)
        self._thread.start()

    def stop(self):
        keyboard.remove_hotkey(self.hotkey)

    def _handle(self):
        if self.on_activate:
            self.on_activate()