import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler

LUA_TEMPLATE = """local wezterm = require 'wezterm'

return {
  colors = {
    cursor_bg = 'HEX_VALUE',
    cursor_border = 'HEX_VALUE',
    foreground = 'HEX_VALUE',
  },
}
"""


class WeztermHandler(AppHandler):
    name = "wezterm"
    display_name = "WezTerm"
    binary_names = ["wezterm"]
    config_paths = ["~/.wezterm.lua", "~/.config/wezterm/wezterm.lua"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/wezterm/wezterm.lua")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            with open(config_path, "w", encoding="utf-8") as handle:
                handle.write(LUA_TEMPLATE.replace("HEX_VALUE", value))
            return True

        backup.backup_file(config_path, self.name)
        with open(config_path, "r", encoding="utf-8") as handle:
            content = handle.read()
        for key in ("cursor_bg", "cursor_border", "foreground"):
            pattern = re.compile(rf"^\s*{key}\s*=\s*'.*'\s*,?\s*$")
            content = textconfig.replace_or_append_line(
                content, pattern, f"    {key} = '{value}',", section_header="colors = {"
            )
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
