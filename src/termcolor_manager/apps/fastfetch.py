import json
import os

from .. import backup, banner
from .base import AppHandler


def _strip_json_comments(raw):
    cleaned = []
    index = 0
    in_string = False
    escaped = False

    while index < len(raw):
        char = raw[index]
        next_char = raw[index + 1] if index + 1 < len(raw) else ""
        if in_string:
            cleaned.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
            cleaned.append(char)
        elif char == "/" and next_char == "/":
            while index < len(raw) and raw[index] != "\n":
                index += 1
            if index < len(raw):
                cleaned.append("\n")
        elif char == "/" and next_char == "*":
            index += 2
            while index < len(raw) and raw[index:index + 2] != "*/":
                if raw[index] == "\n":
                    cleaned.append("\n")
                index += 1
            index += 1
        else:
            cleaned.append(char)
        index += 1

    without_comments = "".join(cleaned)
    cleaned = []
    in_string = False
    escaped = False
    index = 0
    while index < len(without_comments):
        char = without_comments[index]
        if in_string:
            cleaned.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
            cleaned.append(char)
        elif char == ",":
            lookahead = index + 1
            while lookahead < len(without_comments) and without_comments[lookahead].isspace():
                lookahead += 1
            if lookahead < len(without_comments) and without_comments[lookahead] in "}]":
                index += 1
                continue
            cleaned.append(char)
        else:
            cleaned.append(char)
        index += 1

    return "".join(cleaned)


DEFAULT_MODULES = [
    "title",
    "separator",
    "os",
    "host",
    "kernel",
    "uptime",
    "packages",
    "shell",
    "display",
    "wm",
    "de",
    "terminal",
    "cpu",
    "gpu",
    "memory",
    "swap",
    "disk",
    "localip",
    "battery",
    "poweradapter",
    "break",
    "colors",
]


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
            try:
                with open(config_path, "r", encoding="utf-8") as handle:
                    raw = handle.read()
                data = json.loads(_strip_json_comments(raw)) if raw.strip() else {}
            except json.JSONDecodeError as error:
                raise ValueError(f"Fastfetch config is not valid JSON/JSONC: {config_path}") from error
            if not isinstance(data, dict):
                raise ValueError(f"Fastfetch config must contain a JSON object: {config_path}")

        backup.backup_file(config_path, self.name)
        data.setdefault("display", {}).setdefault("color", {})["keys"] = value
        if not data.get("modules"):
            data["modules"] = DEFAULT_MODULES.copy()
        logo = data.get("logo")
        if isinstance(logo, str):
            logo = {"source": logo}
        elif logo is None:
            logo = {}
        elif not isinstance(logo, dict):
            raise ValueError(f"Fastfetch logo config must be an object or string: {config_path}")
        logo_colors = logo.setdefault("color", {})
        if not isinstance(logo_colors, dict):
            raise ValueError(f"Fastfetch logo colors must be an object: {config_path}")
        logo_colors.update({str(index): value for index in range(1, 10)})
        data["logo"] = logo
        with open(config_path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        return True
