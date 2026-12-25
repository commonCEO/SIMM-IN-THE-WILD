"""Colour grading of character pictures towards the painting. Only colours change: no mesh, UV, rig or action is touched."""
import io
import numpy as np
from clay import *


def hsv(im):
    mx, mn = im.max(2), im.min(2)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, (mx - mn) / np.maximum(mx, 1e-6), mx


def skin_mask(im):
    """Light warm texels with middling saturation: skin, not hair, leather, yellow cloth or white cloth."""
    h, s, v = hsv(im)
    return step(0.50, 0.62, v) * step(4, 10, h) * step(40, 34, h) * step(0.13, 0.20, s) * step(0.70, 0.58, s)


def yellow_cloth(im):
    """Strongly coloured yellow to amber texels: the jacket, not skin, hair or leather."""
    h, s, v = hsv(im)
    return step(0.60, 0.68, s) * step(23, 28, h) * step(50, 45, h) * step(0.38, 0.50, v)


def warm(im, m, gain):
    """Multiply by gain where m is 1. im and result are sRGB 0 to 1."""
    return np.clip(im * (1 - m[..., None]) + im * np.asarray(gain) * m[..., None], 0, 1)
