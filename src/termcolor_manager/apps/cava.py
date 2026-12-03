import configparser
import os
import re
import subprocess
import sys
import tempfile

from .. import backup, banner, logger, system
from .base import AppHandler

LATEST_CAVA_VERSION = "1.0.0"
LATEST_CAVA_RELEASE_URL = "https://github.com/karlstav/cava/releases/tag/1.0.0"
UPSTREAM_CAVA_REPOSITORY = "https://github.com/karlstav/cava.git"
UPSTREAM_CAVA_COMMIT = "15f89867908fa66baaaec8d4b9a2d684a329a0fb"
MINIMUM_HEX_VERSION = (0, 8, 3)
CAVA_BUILD_DEPENDENCIES = (
    "build-essential",
    "git",
    "libfftw3-dev",
    "libasound2-dev",
    "libpulse-dev",
    "libtool",
    "automake",
    "libiniparser-dev",
    "libsdl2-2.0-0",
    "libsdl2-dev",
    "libpipewire-0.3-dev",
    "libjack-jackd2-dev",
    "pkgconf",
)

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


def _confirm_upstream_install():
    if not sys.stdin.isatty():
        logger.info(
            "Skipping upstream Cava installation because this session is non-interactive"
        )
        return False

    dependencies = " ".join(CAVA_BUILD_DEPENDENCIES)
    logger.info(
        "The official Cava source build will install these APT dependencies: "
        f"{dependencies}"
    )
    logger.info(
        "It will compile Cava 1.0.0 from the verified upstream commit and install it "
        "under /usr/local; it will not replace the APT-managed /usr/bin/cava."
    )
    try:
        answer = input("Continue with the official Cava installation? (y/N): ")
    except EOFError:
        logger.info("Skipping upstream Cava installation because no confirmation was received")
        return False
    return answer.strip().lower() in ("y", "yes")


def install_upstream_cava():
    if not _confirm_upstream_install():
        logger.info("Keeping the currently installed Cava version")
        return None

    logger.info("Installing Cava build dependencies from APT...")
    try:
        dependencies = system.run_command(
            ["sudo", "apt-get", "install", "-y", *CAVA_BUILD_DEPENDENCIES],
            timeout=600,
        )
    except subprocess.TimeoutExpired:
        logger.error("Timed out installing Cava build dependencies")
        return None
    if dependencies is None or dependencies.returncode != 0:
        detail = (
            dependencies.stderr.strip()
            if dependencies is not None
            else "apt-get is unavailable"
        )
        logger.error(f"Could not install Cava build dependencies ({detail})")
        return None

    try:
        with tempfile.TemporaryDirectory(prefix="termcolor-cava-") as temporary_directory:
            source_directory = os.path.join(temporary_directory, "cava")
            commands = (
                (
                    [
                        "git",
                        "clone",
                        "--depth",
                        "1",
                        "--branch",
                        LATEST_CAVA_VERSION,
                        UPSTREAM_CAVA_REPOSITORY,
                        source_directory,
                    ],
                    temporary_directory,
                    120,
                ),
                (
                    ["git", "-C", source_directory, "rev-parse", "HEAD"],
                    temporary_directory,
                    10,
                ),
            )
            for command, cwd, timeout in commands:
                result = system.run_command(command, timeout=timeout, cwd=cwd)
                if result is None or result.returncode != 0:
                    detail = (
                        result.stderr.strip()
                        if result is not None
                        else f"required command not found: {command[0]}"
                    )
                    logger.error(f"Could not retrieve official Cava source ({detail})")
                    return None
                if command[-2:] == ["rev-parse", "HEAD"]:
                    actual_commit = (result.stdout or "").strip()
                    if actual_commit != UPSTREAM_CAVA_COMMIT:
                        logger.error(
                            "Downloaded Cava source does not match the pinned official "
                            f"commit {UPSTREAM_CAVA_COMMIT}; refusing to build it"
                        )
                        return None

            build_commands = (
                (["./autogen.sh"], 120),
                (["./configure", "--prefix=/usr/local"], 180),
                (["make", "-j2"], 600),
                (["sudo", "make", "install"], 300),
            )
            for command, timeout in build_commands:
                result = system.run_command(
                    command, timeout=timeout, cwd=source_directory
                )
                if result is None or result.returncode != 0:
                    detail = (
                        result.stderr.strip() or result.stdout.strip()
                        if result is not None
                        else f"required command not found: {command[0]}"
                    )
                    logger.error(
                        f"Cava source build failed at `{command[0]}` ({detail})"
                    )
                    return None
    except subprocess.TimeoutExpired as exc:
        logger.error(f"Cava source build timed out while running `{exc.cmd[0]}`")
        return None

    local_binary = "/usr/local/bin/cava"
    try:
        result = system.run_command([local_binary, "--version"], timeout=5)
    except subprocess.TimeoutExpired:
        logger.error("Timed out checking the newly installed Cava executable")
        return None
    installed_version = (
        _parse_executable_version((result.stdout or "") + (result.stderr or ""))
        if result is not None and result.returncode == 0
        else None
    )
    if not noncurses_supports_hex(installed_version):
        logger.error(
            "Cava was built, but /usr/local/bin/cava did not report a HEX-capable version"
        )
        return None

    resolved_binary = system.which("cava")
    if resolved_binary != local_binary:
        logger.warn(
            f"Cava {LATEST_CAVA_VERSION} is installed in {local_binary}, but PATH still "
            f"selects {resolved_binary or 'no Cava executable'}; adjust PATH before applying colors"
        )
        return None

    logger.success(
        f"Cava {'.'.join(map(str, installed_version))} installed from the official source"
    )
    return installed_version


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
        upstream_version = install_upstream_cava()
        return upstream_version or version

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
                "The APT candidate must support HEX, or approve the official source "
                "installation when prompted. "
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
