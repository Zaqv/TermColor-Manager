import configparser
import os
import re
import subprocess

from .. import backup, banner, logger, system
from .base import AppHandler

LATEST_CAVA_VERSION = "1.0.0"
LATEST_CAVA_RELEASE_URL = "https://github.com/karlstav/cava/releases/tag/1.0.0"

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
    try:
        result = subprocess.run(
            ["cava", "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        result = None
    if result is not None:
        version = _parse_version((result.stdout or "") + (result.stderr or ""))
        if version:
            return version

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


def upgrade_command():
    package_managers = (
        ("apt-get", "sudo apt update && sudo apt install --only-upgrade cava"),
        ("apt", "sudo apt update && sudo apt install --only-upgrade cava"),
        ("dnf", "sudo dnf upgrade cava"),
        ("yum", "sudo yum update cava"),
        ("pacman", "sudo pacman -Syu cava"),
        ("zypper", "sudo zypper update cava"),
        ("apk", "doas apk upgrade cava"),
        ("emerge", "sudo emerge --ask --update media-sound/cava"),
    )
    for package_manager, command in package_managers:
        if system.which(package_manager):
            return command
    return None


class CavaHandler(AppHandler):
    name = "cava"
    display_name = "Cava"
    binary_names = ["cava"]
    config_paths = ["~/.config/cava/config"]
    reload_command = ["pkill", "-USR2", "-x", "cava"]

    def apply_color(self, hex_color):
        version = get_cava_version()
        hex_quoted = f"'#{banner.normalize_hex(hex_color)}'"
        if noncurses_supports_hex(version):
            foreground_value = hex_quoted
            output_method = "noncurses"
        else:
            foreground_value = closest_named_color(hex_color)
            output_method = "ncurses"
            version_label = ".".join(map(str, version)) if version else "unknown"
            command = upgrade_command()
            upgrade_guidance = (
                f"Try `{command}` and check `cava --version`; if your distribution "
                "does not offer Cava 0.8.3 or newer, follow the upstream installation instructions."
                if command
                else "Update Cava with your distribution's package manager and check "
                "`cava --version`; if it does not offer Cava 0.8.3 or newer, follow "
                "the upstream installation instructions."
            )
            logger.warn(
                f"Cava {version_label} does not support custom HEX colors; "
                f"using the closest named color '{foreground_value}'. "
                f"{upgrade_guidance} Cava {LATEST_CAVA_VERSION} is the latest upstream "
                f"release; see {LATEST_CAVA_RELEASE_URL}. A distro package may lag behind."
            )

        config_path = self.existing_config_path()
        parser = configparser.ConfigParser(interpolation=None)
        parser.optionxform = str

        if config_path is not None:
            backup.backup_file(config_path, self.name)
            parser.read(config_path)
        else:
            config_path = os.path.expanduser("~/.config/cava/config")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            backup.backup_file(config_path, self.name)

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

        self.try_reload()
        return True
