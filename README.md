# Clipboard History Manager

A Windows clipboard history manager that runs in the system tray, stores recent clipboard text in a PostgreSQL database, and lets you browse/search/pin history via a hotkey-driven popup.

## Features

- **System tray** — lightweight icon in the notification area with right-click menu
- **Auto-capture** — polls clipboard every 0.5 seconds, stores text entries
- **History popup** — press `Ctrl+Shift+V` to open a searchable list of recent entries
- **Pin favorites** — click the pin icon on any entry to keep it at the top
- **Click to copy** — click any entry to copy it back to your clipboard
- **Clear all** — wipe history from the tray menu
- **PostgreSQL storage** — last 50 entries stored with deduplication

## Requirements

- Python 3.10+
- PostgreSQL (running locally or accessible via env vars)
- Windows (uses `pywin32` for registry auto-start, `keyboard` for global hotkeys)

## Setup

```bash
# 1. Create the database
createdb clipboard_history

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Set custom DB credentials via environment variables
set PGHOST=localhost
set PGPORT=5432
set PGDATABASE=clipboard_history
set PGUSER=postgres
set PGPASSWORD=postgres

# 4. Run
python main.py
```

## Usage

| Action | How |
|---|---|
| Open history | Press `Ctrl+Shift+V` |
| Copy an entry | Click it in the list |
| Search | Type in the search bar at the top |
| Pin/unpin | Click the pin icon (▲/◣) on an entry |
| Tray menu | Right-click the clipboard icon in the notification area |
| Clear history | Tray menu → **Clear All** |
| Exit | Tray menu → **Exit** |

### Auto-start on boot

The function `add_to_startup_registry()` in `main.py` writes to `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. It is **not called by default**. Uncomment or call it once when you want the app to start with Windows:

```python
add_to_startup_registry()  # run this once
```

To remove from startup, call `remove_from_startup_registry()`.

## Project Structure

```
clipboard-manager/
├── main.py          # Entry point, system tray, orchestration
├── database.py      # PostgreSQL storage layer
├── monitor.py       # Clipboard polling loop
├── gui.py           # CustomTkinter history popup
├── hotkey.py        # Global hotkey listener (Ctrl+Shift+V)
├── requirements.txt # Python dependencies
└── README.md
```