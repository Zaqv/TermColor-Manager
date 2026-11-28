import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler


class StarshipHandler(AppHandler):
    name = "starship"
    display_name = "Starship"
    binary_names = ["starship"]
    config_paths = ["~/.config/starship.toml"]

    def apply_color(self, hex_color):
        hex_value = f"#{banner.normalize_hex(hex_color)}"
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/starship.toml")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            content = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()

        accent_pattern = re.compile(r'^\s*accent\s*=\s*".*"\s*$')
        content = textconfig.replace_or_append_line(
            content, accent_pattern, f'accent = "{hex_value}"', section_header="[palettes.termcolor]"
        )
        symbol_pattern = re.compile(r'^\s*success_symbol\s*=\s*".*"\s*$')
        content = textconfig.replace_or_append_line(
            content, symbol_pattern, f'success_symbol = "[➜](bold {hex_value})"', section_header="[character]"
        )
        if not re.search(r'^\s*palette\s*=\s*".*"\s*$', content, re.MULTILINE):
            content = 'palette = "termcolor"\n' + content

        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
