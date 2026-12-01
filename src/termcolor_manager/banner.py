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
BANNER_GRADIENT = ("00cfd5", "28d4f4", "66d9ff", "b6e5ff")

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


def _gradient_color(position, total):
    if total <= 1:
        return BANNER_GRADIENT[0]
    key_positions = tuple(
        round(index * (total - 1) / (len(BANNER_GRADIENT) - 1))
        for index in range(len(BANNER_GRADIENT))
    )
    if position in key_positions:
        return BANNER_GRADIENT[key_positions.index(position)]
    scaled = position * (len(BANNER_GRADIENT) - 1) / (total - 1)
    segment = min(int(scaled), len(BANNER_GRADIENT) - 2)
    fraction = scaled - segment
    start = hex_to_rgb(BANNER_GRADIENT[segment])
    end = hex_to_rgb(BANNER_GRADIENT[segment + 1])
    channels = tuple(
        round(left + (right - left) * fraction)
        for left, right in zip(start, end)
    )
    return "".join(f"{channel:02x}" for channel in channels)


def render_banner(hex_value=None, enabled=True):
    if not enabled:
        return ""
    if hex_value:
        color = ansi_color(hex_value)
        return "\n".join(f"{color}{line}{RESET}" for line in BANNER_LINES) + "\n"

    glyph_count = sum(not character.isspace() for line in BANNER_LINES for character in line)
    position = 0
    rendered_lines = []
    for line in BANNER_LINES:
        rendered = []
        for character in line:
            if character.isspace():
                rendered.append(character)
                continue
            rendered.append(f"{ansi_color(_gradient_color(position, glyph_count))}{character}")
            position += 1
        rendered_lines.append("".join(rendered) + RESET)
    return "\n".join(rendered_lines) + "\n"
