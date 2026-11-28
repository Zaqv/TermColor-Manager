import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler

THEME_TEMPLATE = """[ascii]
color = "HEX_VALUE"

[block]
title_color = "HEX_VALUE"
separator_color = "HEX_VALUE"
key_color = "HEX_VALUE"
"""


class MacchinaHandler(AppHandler):
    name = "macchina"
    display_name = "macchina"
    binary_names = ["macchina"]
    config_paths = ["~/.config/macchina/macchina.toml"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        themes_dir = os.path.expanduser("~/.config/macchina/themes")
        os.makedirs(themes_dir, exist_ok=True)
        with open(os.path.join(themes_dir, "termcolor-manager.toml"), "w", encoding="utf-8") as handle:
            handle.write(THEME_TEMPLATE.replace("HEX_VALUE", value))

        line = 'theme = "termcolor-manager"'
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/macchina/macchina.toml")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            conf = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                conf = handle.read()
        conf = textconfig.replace_or_append_line(conf, re.compile(r'^\s*theme\s*=\s*".*"\s*$'), line)
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(conf)
        return True
