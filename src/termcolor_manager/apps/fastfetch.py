import json
import os

from .. import backup, banner
from .base import AppHandler


def _strip_json_comments(raw):
    return "\n".join(line for line in raw.splitlines() if not line.strip().startswith("//"))


class FastfetchHandler(AppHandler):
    name = "fastfetch"
    display_name = "Fastfetch"
    binary_names = ["fastfetch"]
    config_paths = ["~/.config/fastfetch/config.jsonc", "~/.config/fastfetch/config.json"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        config_path = self.existing_config_path()
        data = {}
        if config_path is None:
            config_path = os.path.expanduser("~/.config/fastfetch/config.jsonc")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
        else:
            backup.backup_file(config_path, self.name)
            try:
                with open(config_path, "r", encoding="utf-8") as handle:
                    raw = handle.read()
                data = json.loads(_strip_json_comments(raw)) if raw.strip() else {}
            except (json.JSONDecodeError, OSError):
                data = {}

        data.setdefault("display", {}).setdefault("color", {})["keys"] = value
        with open(config_path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        return True
