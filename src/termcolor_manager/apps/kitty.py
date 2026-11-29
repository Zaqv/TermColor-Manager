import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler


class KittyHandler(AppHandler):
    name = "kitty"
    display_name = "Kitty"
    binary_names = ["kitty"]
    config_paths = ["~/.config/kitty/kitty.conf"]
    reload_command = ["kitten", "@", "load-config"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        keys = ("cursor", "active_border_color", "tab_bar_background", "active_tab_foreground", "url_color")
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/kitty/kitty.conf")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            content = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()

        for key in keys:
            pattern = re.compile(rf"^\s*{key}\s+.*$")
            content = textconfig.replace_or_append_line(content, pattern, f"{key} {value}")

        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        self.try_reload()
        return True
