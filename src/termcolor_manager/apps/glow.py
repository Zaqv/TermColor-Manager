import json
import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler

STYLE_NAME = "termcolor-manager.json"


class GlowHandler(AppHandler):
    name = "glow"
    display_name = "Glow"
    binary_names = ["glow"]
    config_paths = ["~/.config/glow/glow.yml"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        directory = os.path.expanduser("~/.config/glow")
        os.makedirs(directory, exist_ok=True)
        style_path = os.path.join(directory, STYLE_NAME)
        style = {
            "document": {"block_prefix": "", "block_suffix": "", "margin": 2},
            "heading": {"block_suffix": "\n", "color": value, "bold": True},
            "h1": {"color": value, "bold": True},
            "h2": {"color": value},
            "link": {"color": value, "underline": True},
            "emph": {"color": value, "italic": True},
        }
        with open(style_path, "w", encoding="utf-8") as handle:
            json.dump(style, handle, indent=2)

        line = f"style: {style_path}"
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/glow/glow.yml")
            content = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()
        content = textconfig.replace_or_append_line(content, re.compile(r"^\s*style:.*$"), line)
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
