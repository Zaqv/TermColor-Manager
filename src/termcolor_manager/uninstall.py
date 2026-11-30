import os
import re
import shutil
import subprocess
import sys

from . import logger, paths
from .apps import registry, textconfig
from .apps.wrappers import remove_wrapper_blocks

BLOCK_FILES = (
    "~/.bashrc",
    "~/.zshrc",
    "~/.config/fish/config.fish",
    "~/.p10k.zsh",
)

GENERATED_FILES = (
    "~/.config/btop/themes/termcolor-manager.theme",
    "~/.config/bat/themes/TermColorManager.tmTheme",
    "~/.config/macchina/themes/termcolor-manager.toml",
    "~/.local/share/konsole/TermColorManager.colorscheme",
    "~/.oh-my-zsh/custom/themes/termcolor-manager.zsh-theme",
)


def restore_tools():
    restored = 0
    for handler in registry.detect_installed():
        if handler.restore_default():
            logger.success(f"{handler.display_name} restored")
            restored += 1
    if restored == 0:
        logger.info("No backups found to restore")


def clean_shell_blocks():
    for file_path in BLOCK_FILES:
        removed = textconfig.remove_block(file_path)
        removed += remove_wrapper_blocks(file_path) > 0
        if removed:
            logger.success(f"Cleaned {file_path}")


def reset_zsh_theme():
    rc_path = os.path.expanduser("~/.zshrc")
    if not os.path.isfile(rc_path):
        return
    with open(rc_path, "r", encoding="utf-8") as handle:
        content = handle.read()
    updated = re.sub(
        r'^ZSH_THEME="termcolor-manager"$', 'ZSH_THEME="robbyrussell"', content, flags=re.MULTILINE
    )
    if updated != content:
        with open(rc_path, "w", encoding="utf-8") as handle:
            handle.write(updated)
        logger.success("Oh My Zsh theme reset to robbyrussell")


def remove_generated_files():
    for file_path in GENERATED_FILES:
        expanded = os.path.expanduser(file_path)
        if os.path.isfile(expanded):
            os.remove(expanded)
            logger.success(f"Removed {file_path}")


def remove_directory(directory, label):
    if os.path.isdir(directory):
        shutil.rmtree(directory, ignore_errors=True)
        logger.success(f"Removed {label}")


def _pip_uninstall(extra_args):
    return subprocess.run(
        [sys.executable, "-m", "pip", "uninstall", "-y", *extra_args, "termcolor-manager"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def uninstall_package():
    result = _pip_uninstall([])
    if result.returncode != 0 and "externally-managed-environment" in result.stderr:
        result = _pip_uninstall(["--break-system-packages"])
    if result.returncode != 0:
        logger.error(result.stderr.strip() or "Could not uninstall the package")
        logger.failed("Run: pip3 uninstall --break-system-packages termcolor-manager")
        return False
    logger.success("Package uninstalled")
    return True


def run_uninstall(assume_yes=False, keep_data=False, restore=None):
    if not assume_yes:
        answer = input("Uninstall TermColor Manager? (y/n): ").strip().lower()
        if answer not in ("y", "yes", "s", "sim"):
            logger.info("Uninstall cancelled")
            return 0
        if restore is None:
            answer = input("Restore the original settings of your tools first? (y/n): ").strip().lower()
            restore = answer in ("y", "yes", "s", "sim")

    if restore:
        logger.info("Restoring original settings...")
        restore_tools()

    logger.info("Cleaning shell configuration...")
    clean_shell_blocks()
    reset_zsh_theme()
    remove_generated_files()

    if not keep_data:
        remove_directory(paths.CONFIG_DIR, "configuration, backups, profiles and history")

    remove_directory(paths.INSTALL_DIR, "installation directory")

    if not uninstall_package():
        return 1

    logger.success("TermColor Manager was uninstalled. Restart your terminal to finish.")
    return 0
