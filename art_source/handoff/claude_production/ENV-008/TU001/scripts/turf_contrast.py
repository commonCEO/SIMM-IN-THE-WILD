"""Guide numbers, not a parity score: mean colour and texture strength of lawn, in the reference and in TU001's frames.

  python3 turf_contrast.py <packet_dir>

Run from the repo root after render_tu001.py. Writes <packet_dir>/tu001_frame_numbers.json and prints a table.
Every box is at 212 px per metre and 35.7 degrees down, so 1 px = 4.7 mm across the view for all of them.
Each band is the difference of two Gaussian blurs of linear luma, divided by the wider blur; the number is its
standard deviation in per cent. Sigmas in screen pixels: 0.7 and 2 (fine, about 3 to 9 mm), 2 and 6 (mid, about 1 to
3 cm), 6 and 18 (broad, about 3 to 8 cm). The same measure as ENV-006 GS001's soil_contrast.py.
The reference is read from Codex's branch with `git cat-file`. Its boxes are lawn between the flowers, the rock and
the sticks. They hold the painting's own light and its soft focus, and they are only 60 to 100 px, so the broad
band is weak evidence there. The frames' boxes are Blender renders under stand-in lights, not Godot.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
W = np.array([0.2126, 0.7152, 0.0722])
BANDS = (("fine", 0.7, 2), ("mid", 2, 6), ("broad", 6, 18))
REF_BOXES = (("reference lawn A", (850, 940, 950, 1005)), ("reference lawn B", (945, 1000, 1025, 1070)),
             ("reference lawn C", (1380, 770, 1470, 850)), ("reference lawn D", (1540, 630, 1630, 690)))
FLAT_BOX = (1100, 150, 1640, 490)                 # open turf in the 2048 by 1270 frames
PATCH_BOX = (400, 290, 660, 440)                  # inside the 2 m patch in the 1100 by 700 frames
FRAMES = (("TU001 alone, neutral", "tu001_flat_ref35_neutral", FLAT_BOX),
          ("TU001 alone, approximate warm", "tu001_flat_ref35_warm", FLAT_BOX),
          ("GU002 on TU001, neutral", "tu001_patch_ref35_neutral", PATCH_BOX),
          ("GU002 on plain floor, neutral", "plain_patch_ref35_neutral", PATCH_BOX),
          ("GU002 on TU001, approximate warm", "tu001_patch_ref35_warm", PATCH_BOX),
          ("GU002 on plain floor, approximate warm", "plain_patch_ref35_warm", PATCH_BOX))


def linear(im):
    a = np.asarray(im.convert("RGB")).astype(float) / 255
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def blur(l, s):
    r = int(3 * s + 1)
    x = np.arange(-r, r + 1)
    k = np.exp(-x * x / (2.0 * s * s))
    k /= k.sum()
    p = np.pad(l, r, mode="reflect")
    p = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 1, p)


def measure(im, box):
    crop = im.crop(box)
    lin = linear(crop)
    l = lin @ W
    med = np.median(np.asarray(crop.convert("RGB")).reshape(-1, 3), axis=0)
    out = {"box": list(box), "size_px": [box[2] - box[0], box[3] - box[1]],
           "median_srgb_hex": "%02X%02X%02X" % tuple(int(round(v)) for v in med),
           "mean_linear_luma": round(float(l.mean()), 4)}
    for name, lo, hi in BANDS:
        rel = (blur(l, lo) - blur(l, hi)) / blur(l, hi)
        k = int(hi * 2)
        inner = rel[k:-k, k:-k] if min(rel.shape) > 2 * k + 8 else rel
        out[name + "_percent"] = round(100.0 * float(inner.std()), 2)
    return out


raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
rows = [(name, measure(ref, box)) for name, box in REF_BOXES]
rows += [(name, dict(measure(Image.open(os.path.join(D, "renders", f + ".png")), box), frame="renders/" + f + ".png"))
         for name, f, box in FRAMES]
for name, m in rows:
    print("%-40s median %s  luma %.3f  fine %5.2f %%  mid %5.2f %%  broad %5.2f %%" %
          (name, m["median_srgb_hex"], m["mean_linear_luma"], m["fine_percent"], m["mid_percent"], m["broad_percent"]))
json.dump({"scale": "212 px per metre, 35.7 degrees down; 1 px = 4.7 mm across the view",
           "bands_sigma_px": {n: [lo, hi] for n, lo, hi in BANDS},
           "note": "guide numbers, not a parity score; the reference's boxes hold its painted light and soft focus",
           "boxes": dict(rows)}, open(os.path.join(D, "tu001_frame_numbers.json"), "w"), indent=1)
