import sys
import os
from PIL import Image, ImageDraw

import database as db
from monitor import ClipboardMonitor
from hotkey import HotkeyListener
from gui import HistoryPopup


# ── Auto-start (registry) ─────────────────────────────────────────
def add_to_startup_registry():
    """Add the app to Windows startup via HKCU Run registry key.

    Call once during first-run setup (not automatically)."""
    import winreg

    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    exe_path = sys.executable  # or sys.argv[0] for a frozen exe
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE
        )
        winreg.SetValueEx(key, "ClipboardManager", 0, winreg.REG_SZ, exe_path)
        winreg.CloseKey(key)
        return True
    except Exception:
        return False


def remove_from_startup_registry():
    """Remove the auto-start registry key."""
    import winreg

    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE
        )
        winreg.DeleteValue(key, "ClipboardManager")
        winreg.CloseKey(key)
    except Exception:
        pass


# ── Tray icon ──────────────────────────────────────────────────────
def _create_tray_image():
    """Generate a simple clipboard icon for the system tray."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Clipboard body
    draw.rectangle([16, 20, 48, 56], fill=(200, 200, 200), outline=(80, 80, 80), width=2)
    # Clip at top
    draw.rectangle([22, 14, 42, 22], fill=(160, 160, 160), outline=(80, 80, 80), width=2)
    # Paper lines
    draw.line([22, 30, 42, 30], fill=(100, 100, 100), width=2)
    draw.line([22, 38, 42, 38], fill=(100, 100, 100), width=2)
    draw.line([22, 46, 28, 46], fill=(100, 100, 100), width=2)
    return img


def run():
    db.init_db()

    # ── Popup ─────────────────────────────────────────────────────
    popup = HistoryPopup()

    def show_history():
        popup.show()

    # ── Monitor ───────────────────────────────────────────────────
    monitor = ClipboardMonitor(interval=0.5)

    def on_new_entry(text):
        pass  # could flash tray icon here

    monitor.start(on_new_entry=on_new_entry)

    # ── Hotkey ────────────────────────────────────────────────────
    hotkey = HotkeyListener(hotkey="ctrl+shift+v", on_activate=show_history)
    hotkey.start()

    # ── Tray menu ─────────────────────────────────────────────────
    import pystray

    def on_open(icon, item):
        show_history()

    def on_clear(icon, item):
        db.clear_all()

    def on_exit(icon, item):
        icon.stop()
        monitor.stop()
        hotkey.stop()
        os._exit(0)

    menu = pystray.Menu(
        pystray.MenuItem("Open History", on_open, default=True),
        pystray.MenuItem("Clear All", on_clear),
        pystray.MenuItem("Exit", on_exit),
    )

    icon = pystray.Icon("clipboard_manager", _create_tray_image(), "Clipboard Manager", menu)
    icon.run()


if __name__ == "__main__":
    run()