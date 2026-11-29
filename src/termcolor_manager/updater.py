"""Best-effort automatic updater using the newest semantic Git tag."""

import json
import re
import subprocess
import sys
import urllib.error
import urllib.request

from . import __version__
from . import logger, paths

TAGS_URL = "https://api.github.com/repos/Zaqv/TermColor-Manager/tags?per_page=100"


def _version_tuple(value):
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", value.strip())
    return tuple(int(part) for part in match.groups()) if match else None


def latest_tag(timeout=2):
    request = urllib.request.Request(TAGS_URL, headers={"Accept": "application/vnd.github+json", "User-Agent": "TermColor-Manager"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        tags = json.loads(response.read().decode("utf-8"))
    versions = [(_version_tuple(item.get("name", "")), item.get("name")) for item in tags]
    versions = [(version, name) for version, name in versions if version is not None]
    return max(versions)[1] if versions else None


def check_and_update(quiet=True):
    """Update from a newer published tag; network failures never block normal use."""
    try:
        tag = latest_tag()
        latest = _version_tuple(tag or "")
        current = _version_tuple(__version__)
        if latest is None or current is None or latest <= current:
            if not quiet:
                logger.info(f"TermColor Manager v{__version__} is up to date")
            return False
        logger.info(f"New version {tag} found; updating...")
        fetch = subprocess.run(["git", "-C", paths.INSTALL_DIR, "fetch", "origin", "tag", tag], capture_output=True, text=True, timeout=30)
        if fetch.returncode:
            raise RuntimeError(fetch.stderr.strip() or "Could not fetch release tag")
        checkout = subprocess.run(["git", "-C", paths.INSTALL_DIR, "checkout", "--detach", tag], capture_output=True, text=True, timeout=30)
        if checkout.returncode:
            raise RuntimeError(checkout.stderr.strip() or "Could not select release tag")
        command = [sys.executable, "-m", "pip", "install", "--user", "--upgrade", paths.INSTALL_DIR]
        installed = subprocess.run(command, capture_output=True, text=True, timeout=120)
        if installed.returncode and "externally-managed-environment" in installed.stderr:
            installed = subprocess.run(command[:4] + ["--break-system-packages"] + command[4:], capture_output=True, text=True, timeout=120)
        if installed.returncode:
            raise RuntimeError(installed.stderr.strip() or "Package reinstall failed")
        logger.success(f"Updated to {tag}. Restart TermColor Manager to use it.")
        return True
    except (OSError, ValueError, RuntimeError, urllib.error.URLError, subprocess.TimeoutExpired) as exc:
        if not quiet:
            logger.warn(f"Automatic update unavailable: {exc}")
        return False
