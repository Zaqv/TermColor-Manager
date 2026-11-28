import os
import re

from .. import backup
from . import palette, textconfig
from .base import AppHandler

TEMPLATE = """print_info() {
    info title
    info underline
    info "OS" distro
    info "Kernel" kernel
    info "Uptime" uptime
    info "Packages" packages
    info "Shell" shell
}

"""


class NeofetchHandler(AppHandler):
    name = "neofetch"
    display_name = "Neofetch"
    binary_names = ["neofetch"]
    config_paths = ["~/.config/neofetch/config.conf"]

    def apply_color(self, hex_color):
        index = palette.closest(hex_color, palette.BASIC, 7)
        line = f"colors=({index} {index} {index} {index} {index} {index})"
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/neofetch/config.conf")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            content = TEMPLATE
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()

        pattern = re.compile(r"^\s*colors=\(.*\)\s*$")
        content = textconfig.replace_or_append_line(content, pattern, line)
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
