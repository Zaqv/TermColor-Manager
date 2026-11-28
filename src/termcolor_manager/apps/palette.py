from .. import banner

BASIC = {
    1: (255, 0, 0),
    2: (0, 255, 0),
    3: (255, 255, 0),
    4: (0, 0, 255),
    5: (255, 0, 255),
    6: (0, 255, 255),
    7: (255, 255, 255),
}

BRIGHT_16 = {
    1: (128, 0, 0), 2: (0, 128, 0), 3: (128, 128, 0), 4: (0, 0, 128),
    5: (128, 0, 128), 6: (0, 128, 128), 7: (192, 192, 192),
    9: (255, 0, 0), 10: (0, 255, 0), 11: (255, 255, 0), 12: (0, 0, 255),
    13: (255, 0, 255), 14: (0, 255, 255), 15: (255, 255, 255),
}

PIPES = {
    1: (255, 0, 0), 2: (0, 255, 0), 3: (255, 255, 0), 4: (0, 0, 255),
    5: (255, 0, 255), 6: (0, 255, 255), 7: (255, 255, 255), 8: (128, 128, 128),
}


def closest(hex_color, palette, default):
    r, g, b = banner.hex_to_rgb(hex_color)
    best_index = default
    best_distance = None
    for index, (pr, pg, pb) in palette.items():
        distance = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best_index = index
    return best_index
