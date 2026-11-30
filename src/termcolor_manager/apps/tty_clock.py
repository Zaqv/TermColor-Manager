import os

from .. import system
from . import palette, textconfig
from .base import AppHandler

SHELL_CONFIGS = {
    "bash": "~/.bashrc",
    "zsh": "~/.zshrc",
    "fish": "~/.config/fish/config.fish",
}
START_MARKER = "# >>> termcolor-manager tty-clock start >>>"
END_MARKER = "# <<< termcolor-manager tty-clock end <<<"
LEGACY_MARKER = "# >>> termcolor-manager start >>>"
LEGACY_END_MARKER = "# <<< termcolor-manager end <<<"
COLOR_PATH = "~/.config/termcolor-manager/tty-clock.color"


class TtyClockHandler(AppHandler):
    name = "tty-clock"
    display_name = "tty-clock"
    binary_names = ["tty-clock"]
    config_paths = []

    def apply_color(self, hex_color):
        index = palette.closest(hex_color, palette.BASIC, 7)
        bash_zsh_block = (
            "tty-clock() {\n"
            '    local color_file="${HOME}/.config/termcolor-manager/tty-clock.color"\n'
            "    local color_index\n"
            '    if IFS= read -r color_index < "$color_file" && [[ "$color_index" == [0-7] ]]; then\n'
            '        command tty-clock -c -C "$color_index" "$@"\n'
            "    else\n"
            '        command tty-clock "$@"\n'
            "    fi\n"
            "}"
        )
        fish_block = (
            "function tty-clock\n"
            '    set -l color_file "$HOME/.config/termcolor-manager/tty-clock.color"\n'
            "    set -l color_index\n"
            '    if read -l color_index < "$color_file"; and string match -rq "^[0-7]$" -- "$color_index"\n'
            '        command tty-clock -c -C "$color_index" $argv\n'
            "    else\n"
            "        command tty-clock $argv\n"
            "    end\n"
            "end"
        )
        color_path = os.path.expanduser(COLOR_PATH)
        os.makedirs(os.path.dirname(color_path), exist_ok=True)
        with open(color_path, "w", encoding="utf-8") as handle:
            handle.write(f"{index}\n")

        configured_paths = []
        for shell, rc in SHELL_CONFIGS.items():
            if os.path.isfile(os.path.expanduser(rc)) or system.is_installed(shell):
                self._remove_legacy_alias(rc)
                block = fish_block if shell == "fish" else bash_zsh_block
                textconfig.inject_block(rc, block, START_MARKER, END_MARKER)
                configured_paths.append(rc)
        if not configured_paths:
            self._remove_legacy_alias(SHELL_CONFIGS["bash"])
            textconfig.inject_block(
                SHELL_CONFIGS["bash"],
                bash_zsh_block,
                START_MARKER,
                END_MARKER,
            )
        return True

    @staticmethod
    def _remove_legacy_alias(rc):
        path = os.path.expanduser(rc)
        if not os.path.isfile(path):
            return
        with open(path, "r", encoding="utf-8") as handle:
            content = handle.read()
        if LEGACY_MARKER not in content or LEGACY_END_MARKER not in content:
            return

        before, _, remainder = content.partition(LEGACY_MARKER)
        block, separator, after = remainder.partition(LEGACY_END_MARKER)
        if not separator or "tty-clock" not in block:
            return
        lines = [
            line for line in block.splitlines()
            if "tty-clock" not in line
        ]
        if any(line.strip() for line in lines):
            replacement = (
                f"{LEGACY_MARKER}\n"
                + "\n".join(lines)
                + f"\n{LEGACY_END_MARKER}"
            )
        else:
            replacement = ""
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(before + replacement + after)

    def restore_default(self):
        restored = False
        for rc in SHELL_CONFIGS.values():
            restored = (
                textconfig.remove_block(rc, START_MARKER, END_MARKER) or restored
            )
        color_path = os.path.expanduser(COLOR_PATH)
        if os.path.isfile(color_path):
            os.remove(color_path)
            restored = True
        return restored
