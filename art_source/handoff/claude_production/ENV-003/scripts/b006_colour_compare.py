"""ENV-003 B006 colour comparison (Fable). Run from the repo root after render_birch_b006.py:

  python3 b006_colour_compare.py <birch_b006 dir> <frames dir>

The approved reference's twin birch (lower right of the clearing) against B005 and B006 in the one-tree frames at
the reference's scale (b00X_color_comp under the neutral light, b00X_warm_comp under the approximate warm light;
212 px per metre, 35.7 degrees down, 12 degrees of yaw). The reference is read from Codex's branch with
`git cat-file` at run time and is not copied. Writes <birch_b006 dir>/colour_compare_b006.json.

Reference windows, in pixels of the 2048 by 1270 image (left, top, right, bottom), each inside one part of the
birch's crown: top right crown (1640, 680, 1830, 820), top left crown (1465, 730, 1640, 860), left cascade
(1410, 855, 1560, 1030), right cascade (1720, 830, 1850, 1050), and all four together. In the renders the whole
frame is the window: the grey ground and the pale bark fail the leaf test.
Leaf pixels: g > 0.93 r, r > 0.62 g, g > 1.3 b and r + g + b over 60. The r > 0.62 g term keeps out the blue-green
spruce beside the birch; the lawn and bushes behind the crown can still pass where they are yellow enough, so the
reference numbers are of the birch with some background in them. The pixels of a class are sorted by luminance and
the mean colour is taken in a band of 6 points round each percentile; the share of leaf pixels with luminance over
150 of 255 is given as well. The reference is a painting with its own light; the frames are Blender renders under
stand-in lights, not Godot frames.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

D, R = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
if ref.size != (2048, 1270):
    raise SystemExit("the reference is %s, not 2048 by 1270" % (ref.size,))
REF = {"top right crown": (1640, 680, 1830, 820), "top left crown": (1465, 730, 1640, 860),
       "left cascade": (1410, 855, 1560, 1030), "right cascade": (1720, 830, 1850, 1050)}
LUM = np.array([0.2126, 0.7152, 0.0722])


def leaf_px(im, box):
    px = np.asarray(im.crop(box)).astype(float).reshape(-1, 3)
    m = (px[:, 1] > px[:, 0] * 0.93) & (px[:, 0] > px[:, 1] * 0.62) & (px[:, 1] > px[:, 2] * 1.3) & (px.sum(1) > 60)
    return px[m]


def stats(px):
    if len(px) < 200:
        raise SystemExit("only %d leaf pixels" % len(px))
    lum = px @ LUM
    out = {"pixels": int(len(px))}
    for q in (5, 25, 50, 75, 90, 97):
        lo, hi = np.percentile(lum, max(q - 3, 0)), np.percentile(lum, min(q + 3, 100))
        c = px[(lum >= lo) & (lum <= hi)].mean(0)
        out["p%d" % q] = "%02X%02X%02X" % tuple(int(round(v)) for v in c)
    out["share_luminance_over_150"] = round(float((lum > 150).mean()), 3)
    out["mean_r_over_g"] = round(float(px[:, 0].sum() / px[:, 1].sum()), 3)
    return out


rep = {"method": "see b006_colour_compare.py", "leaf": {}}
allref = []
for who, box in REF.items():
    px = leaf_px(ref, box)
    allref.append(px)
    rep["leaf"]["reference, " + who] = stats(px)
rep["leaf"]["reference, all four windows"] = stats(np.concatenate(allref))
for tree in ("b005", "b006"):
    for kind in ("color", "warm"):
        name = "%s_%s_comp" % (tree, kind)
        im = Image.open(os.path.join(R, name + ".png")).convert("RGB")
        if im.size != (760, 800):
            raise SystemExit("%s is %s, not 760 by 800" % (name, im.size))
        rep["leaf"]["%s, %s" % (tree, name)] = stats(leaf_px(im, (0, 0, 760, 800)))
json.dump(rep, open(os.path.join(D, "colour_compare_b006.json"), "w"), indent=1)
for who, row in rep["leaf"].items():
    print("%-36s %s" % (who, "  ".join("%s %s" % (k, v) for k, v in row.items())))
