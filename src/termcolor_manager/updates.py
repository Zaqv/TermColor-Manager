import json
import re
import subprocess
import sys
from urllib.request import Request, urlopen

from . import __version__, logger

TAGS_URL = "https://api.github.com/repos/Zaqv/TermColor-Manager/tags?per_page=100"
REPOSITORY_URL = "https://github.com/Zaqv/TermColor-Manager.git"
VERSION_PATTERN = re.compile(r"^v?(\d+\.\d+\.\d+)$")


def parse_version(tag):
    match = VERSION_PATTERN.fullmatch(tag.strip())
    if not match:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def _version_key(version):
    return version + (0,) * (3 - len(version))


def is_newer(tag, current_version):
    latest = parse_version(tag)
    current = parse_version(current_version)
    return (
        latest is not None
        and current is not None
        and _version_key(latest) > _version_key(current)
    )


def latest_tag(timeout=3):
    request = Request(
        TAGS_URL,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "TermColor-Manager"},
    )
    with urlopen(request, timeout=timeout) as response:
        tags = json.loads(response.read().decode("utf-8"))
    if not isinstance(tags, list):
        raise ValueError("GitHub returned an invalid tags response")

    candidates = []
    for entry in tags:
        if not isinstance(entry, dict):
            raise ValueError("GitHub returned an invalid tag entry")
        tag = entry.get("name", "")
        if not isinstance(tag, str):
            continue
        version = parse_version(tag)
        if version is not None:
            candidates.append((_version_key(version), tag))
    return max(candidates)[1] if candidates else None


def _pip_install(tag, extra_args=()):
    install_args = ["install"]
    if sys.prefix == sys.base_prefix:
        install_args.append("--user")
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            *install_args,
            *extra_args,
            "--upgrade",
            f"git+{REPOSITORY_URL}@{tag}",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def update_to_tag(tag):
    try:
        install = _pip_install(tag)
    except OSError as exc:
        logger.error(f"Could not run pip to install the update: {exc}")
        return False
    if install.returncode != 0 and "externally-managed-environment" in install.stderr:
        try:
            install = _pip_install(tag, ["--break-system-packages"])
        except OSError as exc:
            logger.error(f"Could not run pip to install the update: {exc}")
            return False
    if install.returncode != 0:
        logger.error(install.stderr.strip() or "Could not reinstall the updated package")
        return False

    logger.success(f"TermColor Manager updated to {tag}")
    return True


def check_for_updates():
    logger.info("Checking for updates...")
    try:
        tag = latest_tag()
    except (OSError, ValueError) as exc:
        logger.warn(f"Could not check for updates; continuing with the current version ({exc})")
        return False

    if tag is None:
        logger.warn("No version tags were found; continuing with the current version")
        return False

    latest = parse_version(tag)
    current = parse_version(__version__)
    if latest is None or current is None or _version_key(latest) <= _version_key(current):
        logger.info("TermColor Manager is up to date")
        return False

    logger.info(f"New version found: {tag}")
    try:
        updated = update_to_tag(tag)
    except OSError as exc:
        logger.error(f"Could not install the new version: {exc}")
        updated = False
    if not updated:
        logger.warn("Continuing with the currently running version")
        return False
    return True
