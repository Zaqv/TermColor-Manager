import re

RESET = "\033[0m"

BANNER_LINES = [
    "████████╗███████╗██████╗ ███╗   ███╗ ██████╗ ██████╗ ██╗      ██████╗ ██████╗ ",
    "╚══██╔══╝██╔════╝██╔══██╗████╗ ████║██╔════╝██╔═══██╗██║     ██╔═══██╗██╔══██╗",
    "   ██║   █████╗  ██████╔╝██╔████╔██║██║     ██║   ██║██║     ██║   ██║██████╔╝",
    "   ██║   ██╔══╝  ██╔══██╗██║╚██╔╝██║██║     ██║   ██║██║     ██║   ██║██╔══██╗",
    "   ██║   ███████╗██║  ██║██║ ╚═╝ ██║╚██████╗╚██████╔╝███████╗╚██████╔╝██║  ██║",
    "   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝",
    "                              ╲",
    "                               ╲━━━━━━━ By Zaqv43",
]

DEFAULT_HEX = "5aaaff"
RAINBOW_COLORS = ("ff0000", "ff7f00", "ffff00", "00ff00", "0000ff", "8b00ff")

HEX_PATTERN = re.compile(r"^#?[0-9a-fA-F]{6}$")


def is_valid_hex(value):
    if value is None:
        return False
    return bool(HEX_PATTERN.match(value.strip()))


def normalize_hex(value):
    value = value.strip()
    if value.startswith("#"):
        value = value[1:]
    return value.lower()


def hex_to_rgb(hex_value):
    hex_value = normalize_hex(hex_value)
    return int(hex_value[0:2], 16), int(hex_value[2:4], 16), int(hex_value[4:6], 16)


def ansi_color(hex_value):
    r, g, b = hex_to_rgb(hex_value)
    return f"\033[38;2;{r};{g};{b}m"


def render_banner(hex_value=None, enabled=True, rainbow=False):
    if not enabled:
        return ""
    if rainbow:
        lines = []
        offset = 0
        for line in BANNER_LINES:
            colored_line = []
            for character in line:
                color = RAINBOW_COLORS[offset % len(RAINBOW_COLORS)]
                colored_line.append(f"{ansi_color(color)}{character}")
                offset += 1
            lines.append("".join(colored_line) + RESET)
        return "\n".join(lines) + "\n"
    color = ansi_color(hex_value or DEFAULT_HEX)
    lines = [f"{color}{line}{RESET}" for line in BANNER_LINES]
    return "\n".join(lines) + "\n"
