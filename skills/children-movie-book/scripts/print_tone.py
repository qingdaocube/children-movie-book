"""Adapt an RGB movie still for print. Call after removing letterbox bars."""
from PIL import Image


def prepare_for_print(frame):
    rgb = frame.convert("RGB")
    luminance, cb, cr = rgb.convert("YCbCr").split()
    histogram = luminance.histogram()
    pixels = sum(histogram)
    dark_share = sum(histogram[:65]) / pixels
    strength = min(1.0, max(0.0, (dark_share - 0.35) / 0.45))
    if strength == 0:
        return rgb
    # Smooth shadow lift; keep black and luminance >= 180 anchored.
    curve = []
    for value in range(256):
        weight = max(0.0, 1 - value / 180) ** 2
        lift = 80 * strength * weight * min(1.0, value / 35)
        curve.append(round(value + lift))
    return Image.merge("YCbCr", (luminance.point(curve), cb, cr)).convert("RGB")
