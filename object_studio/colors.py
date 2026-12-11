"""Approximate Turkish color names for opaque sRGB observations."""

from colorsys import rgb_to_hls
import re


def color_family(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        return None
    red, green, blue = [int(value[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    hue, lightness, saturation = rgb_to_hls(red, green, blue)
    if lightness <= 0.10:
        return "Siyah"
    if lightness >= 0.94:
        return "Beyaz"
    if saturation <= 0.12 or max(red, green, blue) - min(red, green, blue) < 0.065:
        return "Gri"

    angle = hue * 360
    if 15 <= angle < 48 and lightness <= 0.42:
        return "Kahverengi"
    if (angle < 15 or angle >= 325) and lightness >= 0.65:
        return "Pembe"
    for limit, name in ((15, "Kırmızı"), (47, "Turuncu"), (69, "Sarı"), (164, "Yeşil"),
                        (194, "Turkuaz"), (259, "Mavi"), (325, "Mor")):
        if angle < limit:
            return name
    return "Kırmızı"
