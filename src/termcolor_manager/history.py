import json
import os
import time

from . import paths


def _load_raw():
    if not os.path.isfile(paths.HISTORY_FILE):
        return []
    try:
        with open(paths.HISTORY_FILE, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []


def add_entry(app_name, hex_color, status):
    paths.ensure_directories()
    entries = _load_raw()
    entries.append(
        {
            "app": app_name,
            "color": hex_color,
            "status": status,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    )
    with open(paths.HISTORY_FILE, "w", encoding="utf-8") as handle:
        json.dump(entries, handle, indent=2)


def list_entries(limit=20):
    return _load_raw()[-limit:]


def clear():
    with open(paths.HISTORY_FILE, "w", encoding="utf-8") as handle:
        json.dump([], handle, indent=2)
