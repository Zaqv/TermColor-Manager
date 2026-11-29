from .. import banner
from . import palette, textconfig
from .base import AppHandler

RC_FILES = ("~/.bashrc", "~/.zshrc")


def _inject_all(block):
    for rc in RC_FILES:
        textconfig.inject_block(rc, block)


def _solid_wrapper(command, hex_color):
    r, g, b = banner.hex_to_rgb(hex_color)
    return (
        f"{command}() {{\n"
        f'    command {command} "$@" | while IFS= read -r line; do '
        f'printf "\\033[38;2;{r};{g};{b}m%s\\033[0m\\n" "$line"; done\n'
        "}"
    )


def _rainbow_wrapper(command):
    return (
        f"{command}() {{\n"
        f'    command {command} "$@" | awk \'colors[0]=31; colors[1]=33; colors[2]=32; '
        f'colors[3]=36; colors[4]=34; colors[5]=35; '
        f'{{ printf "\\033[%dm%s\\033[0m\\n", colors[(NR-1)%6], $0 }}\'\n'
        "}"
    )


class LolcatHandler(AppHandler):
    name = "lolcat"
    display_name = "Lolcat"
    binary_names = ["lolcat"]
    config_paths = []
    supports_rainbow = True

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        _inject_all(
            "lolcat() {\n"
            f'    while IFS= read -r line; do printf "\\033[38;2;{r};{g};{b}m%s\\033[0m\\n" "$line"; done\n'
            "}"
        )
        return True

    def apply_rainbow(self):
        _inject_all('lolcat() {\n    command lolcat "$@"\n}')
        return True


class FigletHandler(AppHandler):
    name = "figlet"
    display_name = "Figlet"
    binary_names = ["figlet"]
    config_paths = []
    supports_rainbow = True

    def apply_color(self, hex_color):
        _inject_all(_solid_wrapper("figlet", hex_color))
        return True

    def apply_rainbow(self):
        _inject_all(_rainbow_wrapper("figlet"))
        return True


class PokemonColorscriptsHandler(AppHandler):
    name = "pokemon-colorscripts"
    display_name = "Pokemon Colorscripts"
    binary_names = ["pokemon-colorscripts"]
    config_paths = []
    supports_rainbow = True

    def apply_color(self, hex_color):
        _inject_all(_solid_wrapper("pokemon-colorscripts", hex_color))
        return True

    def apply_rainbow(self):
        _inject_all(_rainbow_wrapper("pokemon-colorscripts"))
        return True


class PokegoHandler(AppHandler):
    name = "pokego"
    display_name = "Pokego"
    binary_names = ["pokego"]
    config_paths = []
    supports_rainbow = True

    def apply_color(self, hex_color):
        _inject_all(_solid_wrapper("pokego", hex_color))
        return True

    def apply_rainbow(self):
        _inject_all(_rainbow_wrapper("pokego"))
        return True


class CpufetchHandler(AppHandler):
    name = "cpufetch"
    display_name = "cpufetch"
    binary_names = ["cpufetch"]
    config_paths = []

    def apply_color(self, hex_color):
        r, g, b = banner.hex_to_rgb(hex_color)
        rgb = f"{r},{g},{b}"
        _inject_all(f"alias cpufetch='cpufetch --color {rgb}:{rgb}:{rgb}:{rgb}'")
        return True


class OnefetchHandler(AppHandler):
    name = "onefetch"
    display_name = "onefetch"
    binary_names = ["onefetch"]
    config_paths = []

    def apply_color(self, hex_color):
        index = palette.closest(hex_color, palette.BRIGHT_16, 15)
        _inject_all(f"alias onefetch='onefetch --ascii-colors {index} {index} {index} {index} {index} {index}'")
        return True


class PipesHandler(AppHandler):
    name = "pipes.sh"
    display_name = "Pipes.sh"
    binary_names = ["pipes.sh", "pipes"]
    config_paths = []

    def apply_color(self, hex_color):
        _inject_all(f"export PIPES_COLOR={palette.closest(hex_color, palette.PIPES, 8)}")
        return True
