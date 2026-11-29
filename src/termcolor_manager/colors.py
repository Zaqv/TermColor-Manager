"""Named color presets and color input normalization."""

PRESETS = {
    "red": "F44336", "coral": "FF7F50", "salmon": "FA8072", "crimson": "DC143C",
    "orange": "FF9800", "amber": "FFC107", "gold": "FFD700", "yellow": "FFEB3B",
    "lime": "CDDC39", "chartreuse": "7FFF00", "green": "4CAF50", "emerald": "50C878",
    "mint": "98FF98", "teal": "009688", "turquoise": "40E0D0", "cyan": "00BCD4",
    "sky blue": "87CEEB", "blue": "2196F3", "royal blue": "4169E1", "navy": "000080",
    "indigo": "3F51B5", "violet": "8F00FF", "purple": "9C27B0", "lavender": "E6E6FA",
    "magenta": "FF00FF", "fuchsia": "FF00AA", "pink": "E91E63", "hot pink": "FF69B4",
    "rose": "FF007F", "peach": "FFCBA4", "brown": "795548", "chocolate": "D2691E",
    "beige": "F5F5DC", "cream": "FFFDD0", "white": "FFFFFF", "silver": "C0C0C0",
    "gray": "808080", "slate": "708090", "charcoal": "36454F", "black": "000000",
}

RAINBOW = "rainbow"
RAINBOW_HEX = ("FF0000", "FF7F00", "FFFF00", "00C853", "00B0FF", "304FFE", "AA00FF")


def normalize_rgb(value):
    """Convert hex, rgb(r,g,b), or r,g,b input to six-digit lowercase hex."""
    import re

    text = value.strip()
    if text.startswith("#"):
        text = text[1:]
    if re.fullmatch(r"[0-9a-fA-F]{6}", text):
        return text.lower()
    match = re.fullmatch(r"\s*rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)\s*", value, re.I)
    if not match:
        match = re.fullmatch(r"\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*", value)
    if not match:
        raise ValueError("Use hex (RRGGBB) or RGB (r,g,b) values")
    channels = [int(channel) for channel in match.groups()]
    if any(channel > 255 for channel in channels):
        raise ValueError("RGB values must be between 0 and 255")
    return "".join(f"{channel:02x}" for channel in channels)


def resolve(value):
    """Return normalized hex or the rainbow sentinel for a user color choice."""
    if value.strip().lower() == RAINBOW:
        return RAINBOW
    preset = PRESETS.get(value.strip().lower())
    return preset.lower() if preset else normalize_rgb(value)
