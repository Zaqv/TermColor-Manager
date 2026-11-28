import os
import re

from .. import backup, banner
from .base import AppHandler


class YaziHandler(AppHandler):
    name = "yazi"
    display_name = "Yazi"
    binary_names = ["yazi"]
    config_paths = ["~/.config/yazi/theme.toml"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        block = f'[manager]\ncwd = {{ fg = "{value}" }}\nhovered = {{ fg = "{value}" }}\n'
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/yazi/theme.toml")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            content = block
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()
            pattern = re.compile(r"\[manager\][^\[]*")
            content = pattern.sub(block, content) if pattern.search(content) else content + f"\n{block}"
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
