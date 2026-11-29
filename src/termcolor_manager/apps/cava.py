import configparser
import os
import re

from .. import backup, banner, logger, system
from .base import AppHandler

NAMED_COLORS = {
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "yellow": (255, 255, 0),
    "blue": (0, 0, 255),
    "magenta": (255, 0, 255),
    "cyan": (0, 255, 255),
    "white": (255, 255, 255),
}


def closest_named_color(hex_color):
    r, g, b = banner.hex_to_rgb(hex_color)
    best_name = "white"
    best_distance = None
    for name, (nr, ng, nb) in NAMED_COLORS.items():
        distance = (r - nr) ** 2 + (g - ng) ** 2 + (b - nb) ** 2
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best_name = name
    return best_name


def _parse_version(text):
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def get_cava_version():
    queries = (
        ["dpkg-query", "-W", "-f=${Version}", "cava"],
        ["pacman", "-Q", "cava"],
        ["rpm", "-q", "cava"],
    )
    for query in queries:
        result = system.run_command(query)
        if result is not None and result.returncode == 0:
            version = _parse_version(result.stdout)
            if version:
                return version
    result = system.run_command(["cava", "-v"])
    if result is not None:
        return _parse_version((result.stdout or "") + (result.stderr or ""))
    return None


def noncurses_supports_hex(version):
    return version is not None and version >= (0, 8, 3)


class CavaHandler(AppHandler):
    name = "cava"
    display_name = "Cava"
    binary_names = ["cava"]
    config_paths = ["~/.config/cava/config"]

    def apply_color(self, hex_color):
        version = get_cava_version()
        hex_quoted = f"'#{banner.normalize_hex(hex_color)}'"
        if noncurses_supports_hex(version):
            foreground_value = hex_quoted
            output_method = "noncurses"
        else:
            foreground_value = closest_named_color(hex_color)
            output_method = "ncurses"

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
        parser["color"]["gradient"] = "0"
        parser["color"]["foreground"] = foreground_value
        for stale_key in list(parser["color"].keys()):
            if stale_key.startswith("gradient_color_") or stale_key == "gradient_count":
                del parser["color"][stale_key]

        if "output" not in parser:
            parser["output"] = {}
        parser["output"]["method"] = output_method

        with open(config_path, "w", encoding="utf-8") as handle:
            parser.write(handle)

        result = system.run_command(["pkill", "-USR2", "-x", "cava"])
        if result is None:
            logger.warn("Cava color was saved; restart Cava to apply it")
        elif result.returncode == 0:
            logger.success("Cava colors reloaded")
        elif result.returncode == 1:
            logger.info("Cava is not running; the color will apply when it starts")
        else:
            logger.warn("Cava color was saved, but its running process could not reload it")
        return True
