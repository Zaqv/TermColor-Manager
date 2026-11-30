import os

from .. import banner
from . import palette, textconfig
from .base import AppHandler

RC_FILES = ("~/.bashrc", "~/.zshrc")
WRAPPER_IDS = ("lolcat", "figlet", "cpufetch", "pipes.sh")
LEGACY_RAINBOW_SIGNATURES = (
    "command lolcat --animate",
    'command lolcat "$@"',
    "colors[0]=31; colors[1]=33; colors[2]=32; colors[3]=36; colors[4]=34; colors[5]=35;",
)


def _wrapper_markers(wrapper_id):
    return (
        f"# >>> termcolor-manager wrapper {wrapper_id} start >>>",
        f"# <<< termcolor-manager wrapper {wrapper_id} end <<<",
    )


def _inject_all(block, wrapper_id):
    start_marker, end_marker = _wrapper_markers(wrapper_id)
    for rc in RC_FILES:
        textconfig.inject_block(rc, block, start_marker, end_marker)


def remove_wrapper_blocks(file_path):
    removed = 0
    for wrapper_id in WRAPPER_IDS:
        start_marker, end_marker = _wrapper_markers(wrapper_id)
        removed += textconfig.remove_block(file_path, start_marker, end_marker)
    return removed


def _solid_wrapper(command, hex_color):
    r, g, b = banner.hex_to_rgb(hex_color)
    return (
        f"{command}() {{\n"
        f'    command {command} "$@" | while IFS= read -r line; do '
        f'printf "\\033[38;2;{r};{g};{b}m%s\\033[0m\\n" "$line"; done\n'
        "}"
    )


def remove_legacy_rainbow_wrappers():
    removed = 0
    for rc_file in RC_FILES:
        for signature in LEGACY_RAINBOW_SIGNATURES:
            if textconfig.remove_block_if_contains(rc_file, signature):
                removed += 1
                break
    return removed


class ShellWrapperHandler(AppHandler):
    def inject_wrapper(self, block):
        _inject_all(block, self.name)

    def restore_default(self):
        restored = False
        start_marker, end_marker = _wrapper_markers(self.name)
        for rc in RC_FILES:
            restored = textconfig.remove_block(rc, start_marker, end_marker) or restored
        return restored


class LolcatHandler(ShellWrapperHandler):
    name = "lolcat"
    display_name = "Lolcat"
    binary_names = ["lolcat"]
    config_paths = []

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        self.inject_wrapper(
            "lolcat() {\n"
            f'    while IFS= read -r line; do printf "\\033[38;2;{r};{g};{b}m%s\\033[0m\\n" "$line"; done\n'
            "}"
        )
        return True


class FigletHandler(ShellWrapperHandler):
    name = "figlet"
    display_name = "Figlet"
    binary_names = ["figlet"]
    config_paths = []

    def apply_color(self, hex_color):
        self.inject_wrapper(_solid_wrapper("figlet", hex_color))
        return True


class CpufetchHandler(ShellWrapperHandler):
    name = "cpufetch"
    display_name = "cpufetch"
    binary_names = ["cpufetch"]
    config_paths = []

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        rgb = f"{r},{g},{b}"
        self.inject_wrapper(f"alias cpufetch='cpufetch --color {rgb}:{rgb}:{rgb}:{rgb}:{rgb}'")
        return True


class PipesHandler(ShellWrapperHandler):
    name = "pipes.sh"
    display_name = "Pipes.sh"
    binary_names = ["pipes.sh", "pipes"]
    config_paths = []

    def apply_color(self, hex_color):
        color_index = palette.closest(hex_color, palette.PIPES, 7)
        color_path = os.path.expanduser("~/.config/termcolor-manager/pipes.sh.color")
        os.makedirs(os.path.dirname(color_path), exist_ok=True)
        with open(color_path, "w", encoding="utf-8") as handle:
            handle.write(f"{color_index}\n")

        wrapper = (
            '    local color_file="${HOME}/.config/termcolor-manager/pipes.sh.color"\n'
            "    local color_index\n"
            '    if ! IFS= read -r color_index < "$color_file" || [[ ! "$color_index" == [0-7] ]]; then\n'
            '        printf "TermColor Manager: invalid Pipes.sh color setting: %s\\n" "$color_file" >&2\n'
            "        return 1\n"
            "    fi\n"
        )
        self.inject_wrapper(
            "pipes.sh() {\n"
            f'{wrapper}'
            '    command pipes.sh "$@" -c "$color_index" -K\n'
            "}\n"
            "pipes() {\n"
            f'{wrapper}'
            '    command pipes "$@" -c "$color_index" -K\n'
            "}"
        )
        return True

    def restore_default(self):
        restored = super().restore_default()
        color_path = os.path.expanduser("~/.config/termcolor-manager/pipes.sh.color")
        if os.path.isfile(color_path):
            os.remove(color_path)
            restored = True
        return restored
