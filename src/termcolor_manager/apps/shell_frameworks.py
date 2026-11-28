import os
import re

from .. import banner
from . import textconfig
from .base import AppHandler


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
        value = f"#{banner.normalize_hex(hex_color)}"
        themes_dir = os.path.expanduser("~/.oh-my-zsh/custom/themes")
        os.makedirs(themes_dir, exist_ok=True)
        with open(os.path.join(themes_dir, "termcolor-manager.zsh-theme"), "w", encoding="utf-8") as handle:
            handle.write(f'PROMPT="%F{{{value}}}%n@%m %~ %#%f "\n')

        rc_path = os.path.expanduser("~/.zshrc")
        content = ""
        if os.path.isfile(rc_path):
            with open(rc_path, "r", encoding="utf-8") as handle:
                content = handle.read()
        content = textconfig.replace_or_append_line(
            content, re.compile(r'^\s*ZSH_THEME=".*"\s*$'), 'ZSH_THEME="termcolor-manager"'
        )
        with open(rc_path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return True


class OhMyBashHandler(AppHandler):
    name = "oh-my-bash"
    display_name = "Oh My Bash"
    binary_names = []
    config_paths = ["~/.oh-my-bash"]

    def is_installed(self):
        return os.path.isdir(os.path.expanduser("~/.oh-my-bash"))

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        block = f'export PS1="\\[\\033[38;2;{r};{g};{b}m\\]\\u@\\h \\w \\$\\[\\033[0m\\] "'
        textconfig.inject_block("~/.bashrc", block)
        return True
