import configparser
import os
import re
import subprocess

from .. import backup, banner, logger, system
from .base import AppHandler

LATEST_CAVA_VERSION = "1.0.0"
LATEST_CAVA_RELEASE_URL = "https://github.com/karlstav/cava/releases/tag/1.0.0"
MINIMUM_HEX_VERSION = (0, 8, 3)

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


def _parse_executable_version(text):
    match = re.search(
        r"^\s*cava(?:\s+version)?\s+v?(\d+)\.(\d+)\.(\d+)\b",
        text or "",
        re.IGNORECASE | re.MULTILINE,
    )
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def get_cava_version():
    binary_path = system.which("cava")
    if binary_path:
        package_owners = (
            (["dpkg-query", "-S", binary_path], ["dpkg-query", "-W", "-f=${Version}", "cava"]),
            (["pacman", "-Qo", binary_path], ["pacman", "-Q", "cava"]),
            (["rpm", "-qf", binary_path], ["rpm", "-q", "cava"]),
        )
        for owner_query, version_query in package_owners:
            owner = system.run_command(owner_query)
            if owner is None or owner.returncode != 0:
                continue
            result = system.run_command(version_query)
            if result is not None and result.returncode == 0:
                version = _parse_version(result.stdout)
                if version:
                    return version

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
        version = _parse_executable_version(
            (result.stdout or "") + (result.stderr or "")
        )
        if version:
            return version

    if binary_path:
        return None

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
    return None


def noncurses_supports_hex(version):
    return version is not None and version >= MINIMUM_HEX_VERSION


def try_auto_update_cava(version):
    if noncurses_supports_hex(version) or not system.which("apt-get"):
        return version

    logger.info("Checking whether APT offers a Cava version with custom HEX support...")
    try:
        refreshed = system.run_command(["sudo", "apt-get", "update"], timeout=120)
    except subprocess.TimeoutExpired:
        logger.warn("Timed out refreshing APT package lists; leaving Cava unchanged")
        return version
    if refreshed is None or refreshed.returncode != 0:
        detail = refreshed.stderr.strip() if refreshed is not None else "apt-get is unavailable"
        logger.warn(f"Could not refresh APT package lists; leaving Cava unchanged ({detail})")
        return version

    try:
        policy = system.run_command(["apt-cache", "policy", "cava"], timeout=10)
    except subprocess.TimeoutExpired:
        logger.warn("Timed out checking the APT Cava candidate; leaving Cava unchanged")
        return version
    if policy is None or policy.returncode != 0:
        logger.warn("Could not check the APT Cava candidate; leaving Cava unchanged")
        return version

    candidate_match = re.search(
        r"^\s*(?:Candidate|Candidato):\s*(\S+)",
        policy.stdout or "",
        re.MULTILINE | re.IGNORECASE,
    )
    candidate_text = candidate_match.group(1) if candidate_match else None
    candidate_version = _parse_version(candidate_text or "")
    if not noncurses_supports_hex(candidate_version):
        candidate_label = candidate_text or "none"
        logger.info(
            f"Skipping automatic Cava upgrade: APT candidate {candidate_label} "
            "does not support custom HEX colors (requires 0.8.3 or newer)"
        )
        return version

    logger.info(f"Installing HEX-capable Cava {candidate_text} from APT...")
    try:
        installed = system.run_command(
            ["sudo", "apt-get", "install", "--only-upgrade", "-y", "cava"],
            timeout=180,
        )
    except subprocess.TimeoutExpired:
        logger.warn("Timed out installing Cava; checking the installed version")
        installed = None
    if installed is None or installed.returncode != 0:
        detail = installed.stderr.strip() if installed is not None else "apt-get is unavailable"
        logger.warn(f"Could not update Cava from APT ({detail})")
        return version

    updated_version = get_cava_version()
    if noncurses_supports_hex(updated_version):
        logger.success(
            f"Cava {'.'.join(map(str, updated_version))} now supports custom HEX colors"
        )
        return updated_version

    logger.warn(
        "APT installed or reported an update, but the Cava executable in PATH still "
        "does not support custom HEX colors"
    )
    return updated_version


class CavaHandler(AppHandler):
    name = "cava"
    display_name = "Cava"
    binary_names = ["cava"]
    config_paths = ["~/.config/cava/config"]
    reload_command = ["pkill", "-USR2", "-x", "cava"]

    def apply_color(self, hex_color):
        version = get_cava_version()
        if not noncurses_supports_hex(version):
            version = try_auto_update_cava(version)
        hex_quoted = f"'#{banner.normalize_hex(hex_color)}'"
        if noncurses_supports_hex(version):
            foreground_value = hex_quoted
            output_method = "noncurses"
        else:
            foreground_value = closest_named_color(hex_color)
            output_method = "ncurses"
            version_label = ".".join(map(str, version)) if version else "unknown"
            logger.warn(
                f"Cava {version_label} does not support custom HEX colors; "
                f"using the closest named color '{foreground_value}'. "
                "TermColor tried a safe APT update when available; the repository must "
                "offer Cava 0.8.3 or newer. "
                f"Cava {LATEST_CAVA_VERSION} is the latest upstream "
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
