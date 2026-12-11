"""A guide number, not a parity score: how strong the soil's texture is at three scales, as the reference shows it
and as GS001's base colour alone shows it at the same scale. Run from the repo root.

  python3 soil_contrast.py <packet_dir>

Each band is the difference of two Gaussian blurs of linear luma, divided by the wider blur, and the number is its
standard deviation. Sigmas in screen pixels: 0.7 and 2 (fine), 2 and 6 (mid), 6 and 18 (broad). GS001 is reduced to
212 px per metre (424 px per tile, laid 2 by 2), so 1 px = 4.7 mm for both. The reference is read from Codex's
branch with `git cat-file`; four boxes inside single cells of its faint slab grid are measured, clear of the grid
lines and of cast shadows' edges. The reference's boxes are only 80 to 92 px, so its broad band is not reliable.
"""
import io
import subprocess
import sys

import numpy as np
from PIL import Image

W = np.array([0.2126, 0.7152, 0.0722])
BANDS = (("fine", 0.7, 2), ("mid", 2, 6), ("broad", 6, 18))
CELLS = (("reference cell A", (1070, 702, 1162, 782)), ("reference cell B", (980, 702, 1066, 782)),
         ("reference cell C", (1070, 620, 1162, 700)), ("reference cell D", (980, 790, 1066, 870)))


def luma(im):
    a = np.asarray(im.convert("RGB")).astype(float) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ W


def blur(l, s):
    r = int(3 * s + 1)
    x = np.arange(-r, r + 1)
    k = np.exp(-x * x / (2.0 * s * s))
    k /= k.sum()
    p = np.pad(l, r, mode="reflect")
    p = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 1, p)


def bands(l, name):
    out = []
    for _, lo, hi in BANDS:
        rel = (blur(l, lo) - blur(l, hi)) / blur(l, hi)
        k = int(hi * 2)
        out.append(100.0 * rel[k:-k, k:-k].std())
    print("%-28s mean linear luma %.3f   fine %.2f %%   mid %.2f %%   broad %.2f %%" % (name, l.mean(), *out))


raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
for name, box in CELLS:
    bands(luma(ref.crop(box)), name)
tile = Image.open(sys.argv[1] + "/gs001_basecolor.png").convert("RGB").resize((424, 424), Image.LANCZOS)
two = Image.new("RGB", (848, 848))
for i in range(2):
    for j in range(2):
        two.paste(tile, (424 * i, 424 * j))
bands(luma(two), "GS001 base colour, 2 by 2")
