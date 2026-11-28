import os

from .. import backup, banner
from .base import AppHandler

CURSOR_HEADER = "[colors.cursor]"
PRIMARY_HEADER = "[colors.primary]"


def _strip_section(content, header):
    result = []
    skipping = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == header:
            skipping = True
            continue
        if skipping and stripped.startswith("["):
            skipping = False
        if not skipping:
            result.append(line)
    return "\n".join(result)


class AlacrittyHandler(AppHandler):
    name = "alacritty"
    display_name = "Alacritty"
    binary_names = ["alacritty"]
    config_paths = ["~/.config/alacritty/alacritty.toml"]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.config/alacritty/alacritty.toml")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            content = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()

        content = _strip_section(content, CURSOR_HEADER)
        content = _strip_section(content, PRIMARY_HEADER)
        content = content.rstrip("\n") + "\n\n"
        content += f'{CURSOR_HEADER}\ncursor = "{value}"\n\n'
        content += f'{PRIMARY_HEADER}\nforeground = "{value}"\n'

        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True
