"""Approximate English color names for opaque sRGB observations."""

from colorsys import rgb_to_hls
import re


def color_family(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        return None
    red, green, blue = [int(value[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    hue, lightness, saturation = rgb_to_hls(red, green, blue)
    if lightness <= 0.10:
        return "Black"
    if lightness >= 0.94:
        return "White"
    if saturation <= 0.12 or max(red, green, blue) - min(red, green, blue) < 0.065:
        return "Gray"

    angle = hue * 360
    if 15 <= angle < 48 and lightness <= 0.42:
        return "Brown"
    if (angle < 15 or angle >= 325) and lightness >= 0.65:
        return "Pink"
    for limit, name in ((15, "Red"), (47, "Orange"), (69, "Yellow"), (164, "Green"),
                        (194, "Turquoise"), (259, "Blue"), (325, "Purple")):
        if angle < limit:
            return name
    return "Red"
