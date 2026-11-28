import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler


class FootHandler(AppHandler):
    name = "foot"
    display_name = "Foot"
    binary_names = ["foot"]
    config_paths = ["~/.config/foot/foot.ini"]

    def apply_color(self, hex_color):
        value = banner.normalize_hex(hex_color)
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/foot/foot.ini")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            content = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()

        pattern = re.compile(r"^\s*color\s*=.*$")
        content = textconfig.replace_or_append_line(
            content, pattern, f"color={value} {value}", section_header="[cursor]"
        )
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
