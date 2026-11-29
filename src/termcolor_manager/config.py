import json
import os

from . import paths

DEFAULT_CONFIG = {
    "banner_enabled": True,
    "last_color": None,
    "verbose": False,
    "confirm_before_apply": True,
}


def load():
    paths.ensure_directories()
    if not os.path.isfile(paths.CONFIG_FILE):
        save(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    try:
        with open(paths.CONFIG_FILE, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        merged = dict(DEFAULT_CONFIG)
        merged.update(data)
        if "banner_rainbow" in merged:
            merged.pop("banner_rainbow")
            save(merged)
        return merged
    except (json.JSONDecodeError, OSError):
        save(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)


def save(data):
    paths.ensure_directories()
    with open(paths.CONFIG_FILE, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2)


def reset():
    save(DEFAULT_CONFIG)
    return dict(DEFAULT_CONFIG)
