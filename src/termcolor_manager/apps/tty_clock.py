import os

from . import palette, textconfig
from .base import AppHandler


class TtyClockHandler(AppHandler):
    name = "tty-clock"
    display_name = "tty-clock"
    binary_names = ["tty-clock"]
    config_paths = []

    def apply_color(self, hex_color):
        index = palette.closest(hex_color, palette.BASIC, 7)
        block = f"alias tty-clock='tty-clock -c -C {index}'"
        applied = False
        for rc in ("~/.bashrc", "~/.zshrc"):
            if os.path.isfile(os.path.expanduser(rc)):
                textconfig.inject_block(rc, block)
                applied = True
        if not applied:
            textconfig.inject_block("~/.bashrc", block)
        return True
