import os

from termcolor_manager import banner
from termcolor_manager.apps.base import AppHandler


class ExamplePluginHandler(AppHandler):
    name = "example-tool"
    display_name = "Example Tool"
    binary_names = ["example-tool"]
    config_paths = ["~/.config/example-tool/config"]

    def apply_color(self, hex_color):
        config_path = os.path.expanduser(self.config_paths[0])
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(f"accent_color=#{banner.normalize_hex(hex_color)}\n")
        return True
