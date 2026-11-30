import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler

THEME_NAME = "termcolor-manager"

THEME_TEMPLATE = """theme[main_bg]="#00000000"
theme[main_fg]="#cccccc"
theme[title]="HEX_VALUE"
theme[hi_fg]="HEX_VALUE"
theme[selected_bg]="HEX_VALUE"
theme[selected_fg]="#000000"
theme[cpu_box]="HEX_VALUE"
theme[mem_box]="HEX_VALUE"
theme[net_box]="HEX_VALUE"
theme[proc_box]="HEX_VALUE"
theme[div_line]="HEX_VALUE"
theme[graph_text]="HEX_VALUE"
theme[meter_bg]="#404040"
theme[proc_misc]="HEX_VALUE"
"""


class BtopHandler(AppHandler):
    name = "btop"
    display_name = "Btop"
    binary_names = ["btop"]
    config_paths = ["~/.config/btop/btop.conf"]
    reload_command = ["pkill", "-USR2", "-x", "btop"]

    def apply_color(self, hex_color):
        hex_value = f"#{banner.normalize_hex(hex_color)}"
        themes_dir = os.path.expanduser("~/.config/btop/themes")
        os.makedirs(themes_dir, exist_ok=True)
        theme_path = os.path.join(themes_dir, f"{THEME_NAME}.theme")
        backup.backup_file(theme_path, self.name)
        with open(theme_path, "w", encoding="utf-8") as handle:
            handle.write(THEME_TEMPLATE.replace("HEX_VALUE", hex_value))

        line = f'color_theme = "{THEME_NAME}"'
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/btop/btop.conf")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            backup.backup_file(config_path, self.name)
            conf = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                conf = handle.read()

        pattern = re.compile(r'^\s*color_theme\s*=\s*".*"\s*$')
        conf = textconfig.replace_or_append_line(conf, pattern, line)
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(conf)

        self.try_reload()
        return True

    def restore_default(self):
        restored = super().restore_default()
        if not restored:
            return False

        theme_path = os.path.expanduser(
            f"~/.config/btop/themes/{THEME_NAME}.theme"
        )
        if not backup.restore_file(theme_path, self.name) and os.path.exists(theme_path):
            os.remove(theme_path)
        return True
