from .. import banner
from . import textconfig
from .base import AppHandler


class FishHandler(AppHandler):
    name = "fish"
    display_name = "Fish Shell"
    binary_names = ["fish"]
    config_paths = ["~/.config/fish/config.fish"]

    def apply_color(self, hex_color):
        value = banner.normalize_hex(hex_color)
        block = (
            f"set -g fish_color_command {value}\n"
            f"set -g fish_color_param {value}\n"
            f"set -g fish_color_autosuggestion {value}"
        )
        textconfig.inject_block(self.config_paths[0], block)
        return True
