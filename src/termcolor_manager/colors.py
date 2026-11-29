import re

from . import banner

PRESETS = (
    ("Ruby", (224, 17, 95)),
    ("Crimson", (220, 20, 60)),
    ("Coral", (255, 127, 80)),
    ("Orange", (255, 140, 0)),
    ("Amber", (255, 191, 0)),
    ("Gold", (255, 215, 0)),
    ("Yellow", (255, 255, 0)),
    ("Lime", (191, 255, 0)),
    ("Chartreuse", (127, 255, 0)),
    ("Green", (0, 168, 107)),
    ("Emerald", (80, 200, 120)),
    ("Mint", (152, 255, 152)),
    ("Seafoam", (147, 233, 190)),
    ("Teal", (0, 128, 128)),
    ("Turquoise", (64, 224, 208)),
    ("Cyan", (0, 255, 255)),
    ("Sky Blue", (135, 206, 235)),
    ("Azure", (0, 127, 255)),
    ("Blue", (0, 0, 255)),
    ("Royal Blue", (65, 105, 225)),
    ("Navy", (0, 0, 128)),
    ("Indigo", (75, 0, 130)),
    ("Violet", (143, 0, 255)),
    ("Purple", (128, 0, 128)),
    ("Lavender", (230, 230, 250)),
    ("Magenta", (255, 0, 255)),
    ("Orchid", (218, 112, 214)),
    ("Pink", (255, 192, 203)),
    ("Hot Pink", (255, 105, 180)),
    ("Rose", (255, 0, 127)),
    ("Salmon", (250, 128, 114)),
    ("Peach", (255, 229, 180)),
    ("Brown", (139, 69, 19)),
    ("Chocolate", (210, 105, 30)),
    ("Tan", (210, 180, 140)),
    ("Beige", (245, 245, 220)),
    ("Cream", (255, 253, 208)),
    ("White", (255, 255, 255)),
    ("Silver", (192, 192, 192)),
    ("Black", (0, 0, 0)),
)

RGB_PATTERN = re.compile(r"^\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*$")
RGB_FUNCTION_PATTERN = re.compile(
    r"^\s*rgb\s*\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)\s*$",
    re.IGNORECASE,
)


def rgb_to_hex(red, green, blue):
    return f"{red:02x}{green:02x}{blue:02x}"


def parse_rgb(value):
    match = RGB_PATTERN.fullmatch(value) or RGB_FUNCTION_PATTERN.fullmatch(value)
    if not match:
        return None
    rgb = tuple(int(component) for component in match.groups())
    if any(component > 255 for component in rgb):
        return None
    return rgb


def normalize_color(value, color_format):
    if color_format == "hex":
        if not banner.is_valid_hex(value):
            return None
        return banner.normalize_hex(value)
    if color_format == "rgb":
        rgb = parse_rgb(value)
        if rgb is None:
            return None
        return rgb_to_hex(*rgb)
    return None


def parse_color(value):
    if banner.is_valid_hex(value):
        return banner.normalize_hex(value), "hex"
    rgb = parse_rgb(value)
    if rgb is not None:
        return rgb_to_hex(*rgb), "rgb"
    return None


def preset_hex(index):
    if not 0 <= index < len(PRESETS):
        return None
    return rgb_to_hex(*PRESETS[index][1])


def render_preview(hex_color):
    normalized = banner.normalize_hex(hex_color)
    red, green, blue = banner.hex_to_rgb(normalized)
    swatch = f"{banner.ansi_color(normalized)}████\n████{banner.RESET}"
    return f"Color preview:\n{swatch}  #{normalized} (RGB {red}, {green}, {blue})\n"


def render_color_cube(hex_color, width=28, height=10):
    normalized = banner.normalize_hex(hex_color)
    red, green, blue = banner.hex_to_rgb(normalized)
    cube = f"\033[48;2;{red};{green};{blue}m{' ' * width}{banner.RESET}"
    return [cube] * height
