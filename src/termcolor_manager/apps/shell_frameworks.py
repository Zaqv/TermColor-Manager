import os

from .. import banner
from . import textconfig
from .bash_zsh import BashHandler, ZshHandler
from .base import AppHandler

SHELL_FRAMEWORK_START = "# >>> termcolor-manager shell framework start >>>"
SHELL_FRAMEWORK_END = "# <<< termcolor-manager shell framework end <<<"


class Powerlevel10kHandler(AppHandler):
    name = "powerlevel10k"
    display_name = "Powerlevel10k"
    binary_names = []
    config_paths = ["~/.p10k.zsh"]

    def apply_color(self, hex_color):
        value = banner.normalize_hex(hex_color)
        block = "\n".join(
            f"typeset -g POWERLEVEL9K_{name}_FOREGROUND={value}"
            for name in ("DIR", "OS_ICON", "VCS", "CONTEXT")
        )
        textconfig.inject_block(self.config_paths[0], block)
        return True


class OhMyZshHandler(AppHandler):
    name = "oh-my-zsh"
    display_name = "Oh My Zsh"
    binary_names = []
    config_paths = ["~/.oh-my-zsh"]

    def is_installed(self):
        return os.path.isdir(os.path.expanduser("~/.oh-my-zsh"))

    def apply_color(self, hex_color):
        return ZshHandler().apply_color(hex_color)

    def restore_default(self):
        return ZshHandler().restore_default()


class OhMyBashHandler(AppHandler):
    name = "oh-my-bash"
    display_name = "Oh My Bash"
    binary_names = []
    config_paths = ["~/.oh-my-bash"]

    def is_installed(self):
        return os.path.isdir(os.path.expanduser("~/.oh-my-bash"))

    def apply_color(self, hex_color):
        textconfig.remove_block(
            "~/.bashrc", SHELL_FRAMEWORK_START, SHELL_FRAMEWORK_END
        )
        return BashHandler().apply_color(hex_color)

    def restore_default(self):
        legacy_restored = textconfig.remove_block(
            "~/.bashrc", SHELL_FRAMEWORK_START, SHELL_FRAMEWORK_END
        )
        return BashHandler().restore_default() or legacy_restored
