import configparser
import os
import re

from .. import backup, banner, colors, system
from .base import AppHandler

NAMED_COLORS = {
    "black": (0, 0, 0), "red": (255, 0, 0), "green": (0, 255, 0), "yellow": (255, 255, 0),
    "blue": (0, 0, 255), "magenta": (255, 0, 255), "cyan": (0, 255, 255), "white": (255, 255, 255),
}


def closest_named_color(hex_color):
    r, g, b = banner.hex_to_rgb(hex_color)
    return min(NAMED_COLORS, key=lambda name: sum((channel - named) ** 2 for channel, named in zip((r, g, b), NAMED_COLORS[name])))


def _parse_version(text):
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(part) for part in match.groups()) if match else None


def get_cava_version():
    for query in (["dpkg-query", "-W", "-f=${Version}", "cava"], ["pacman", "-Q", "cava"], ["rpm", "-q", "cava"]):
        result = system.run_command(query)
        if result is not None and result.returncode == 0:
            version = _parse_version(result.stdout)
            if version:
                return version
    result = system.run_command(["cava", "-v"])
    return _parse_version((result.stdout or "") + (result.stderr or "")) if result else None


def noncurses_supports_hex(version):
    return version is not None and version >= (0, 8, 3)


class CavaHandler(AppHandler):
    name = "cava"
    display_name = "Cava"
    binary_names = ["cava"]
    config_paths = ["~/.config/cava/config"]
    supports_rainbow = True

    def apply_color(self, hex_color):
        config_path = self.existing_config_path()
        parser = configparser.ConfigParser(interpolation=None)
        parser.optionxform = str
        if config_path is not None:
            backup.backup_file(config_path, self.name)
            parser.read(config_path)
        else:
            config_path = os.path.expanduser("~/.config/cava/config")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
        if "color" not in parser:
            parser["color"] = {}
        section = parser["color"]
        for stale_key in list(section.keys()):
            if stale_key.startswith("gradient_color_") or stale_key == "gradient_count":
                del section[stale_key]
        if hex_color == colors.RAINBOW:
            section["gradient"] = "1"
            section["gradient_count"] = str(len(colors.RAINBOW_HEX))
            for index, value in enumerate(colors.RAINBOW_HEX, start=1):
                section[f"gradient_color_{index}"] = f"'#{value.lower()}'"
            section["foreground"] = "'white'"
            output_method = "noncurses" if noncurses_supports_hex(get_cava_version()) else "ncurses"
        else:
            hex_quoted = f"'#{banner.normalize_hex(hex_color)}'"
            if noncurses_supports_hex(get_cava_version()) or system.can_change_terminal_colors():
                foreground_value = hex_quoted
                output_method = "noncurses" if noncurses_supports_hex(get_cava_version()) else "ncurses"
            else:
                foreground_value = closest_named_color(hex_color)
                output_method = "ncurses"
            section["gradient"] = "0"
            section["foreground"] = foreground_value
        if "output" not in parser:
            parser["output"] = {}
        parser["output"]["method"] = output_method
        with open(config_path, "w", encoding="utf-8") as handle:
            parser.write(handle)
        return True

    def restore_default(self):
        path = os.path.expanduser(self.config_paths[0])
        if backup.restore_file(path, self.name):
            return True
        if os.path.isfile(path):
            os.remove(path)
            return True
        return False
