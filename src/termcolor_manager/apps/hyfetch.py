import json
import os
import re

from .. import backup, banner, system
from .base import AppHandler


def hyfetch_version():
    result = system.run_command(["hyfetch", "--version"])
    if result is None or result.returncode != 0:
        return None
    version_text = (result.stdout or "") + (result.stderr or "")
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", version_text)
    if match is None:
        return None
    return tuple(int(part) for part in match.groups())


class HyfetchHandler(AppHandler):
    name = "hyfetch"
    display_name = "Hyfetch"
    binary_names = ["hyfetch"]
    config_paths = ["~/.config/hyfetch.json"]

    def apply_color(self, hex_color):
        version = hyfetch_version()
        if version is None:
            raise RuntimeError("Could not detect Hyfetch version; configuration was not changed")
        if version < (2, 0, 0):
            raise RuntimeError(
                "Custom color presets require Hyfetch 2.0.0 or newer; configuration was not changed"
            )

        value = f"#{banner.normalize_hex(hex_color)}"
        config_path = self.existing_config_path()
        data = {}
        if config_path is None:
            config_path = os.path.expanduser("~/.config/hyfetch.json")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        preset_name = "termcolor-manager"
        data["preset"] = preset_name
        custom_presets = data.setdefault("custom_presets", {})
        custom_presets[preset_name] = [value] * 6
        data.pop("colors", None)
        with open(config_path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        return True
