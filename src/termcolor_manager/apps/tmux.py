import os
import re

from .. import backup, banner
from . import textconfig
from .base import AppHandler


class TmuxHandler(AppHandler):
    name = "tmux"
    display_name = "Tmux"
    binary_names = ["tmux"]
    config_paths = ["~/.tmux.conf"]
    requires_restart = True
    restart_command = ["tmux", "source-file", os.path.expanduser("~/.tmux.conf")]

    def apply_color(self, hex_color):
        value = f"#{banner.normalize_hex(hex_color)}"
        config_path = self.existing_config_path()
        if config_path is None:
            config_path = os.path.expanduser("~/.tmux.conf")
            content = ""
        else:
            backup.backup_file(config_path, self.name)
            with open(config_path, "r", encoding="utf-8") as handle:
                content = handle.read()

        content = textconfig.replace_or_append_line(
            content, re.compile(r"^\s*set -g status-style.*$"), f'set -g status-style "fg={value},bg=colour0"'
        )
        content = textconfig.replace_or_append_line(
            content, re.compile(r"^\s*set -g pane-active-border-style.*$"), f'set -g pane-active-border-style "fg={value}"'
        )
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write(content)

        self.try_restart()
        return True
