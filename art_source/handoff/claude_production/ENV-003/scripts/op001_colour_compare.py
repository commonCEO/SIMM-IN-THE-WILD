"""ENV-003 OP001 colour comparison (Fable). Run from the repo root after render_oak_op001.py:

  python3 op001_colour_compare.py <oak_op001 dir>

Compares the colours of the approved reference's left middle oak with OP001's close frames, class by class, and
writes <dir>/colour_compare_op001.json. The reference is read from Codex's branch with `git cat-file` at run time.

Method. One window is cut from each image at the same place relative to the trunk's foot (reference pixel
(213, 620), frame pixel (361, 604); both at 212 px per metre): the crown window reaches from 1.27 m left to 1.08 m
right of the foot and from 0.66 to 2.31 m above it, the trunk window from 0.26 m left to 0.31 m right and from
0.05 to 0.68 m above it. Inside the crown window the leaf pixels are those where green leads (g > 0.93 r and
g > 1.3 b, sum over 60); inside the trunk window the bark pixels are those where red leads (r > 1.12 g and
g > 1.15 b, sum over 90). The pixels of a class are sorted by luminance and the mean colour is taken in a band of
6 points (leaves) or 8 points (bark) round each percentile.

Limits. The reference's crown window also holds lawn and shrubs behind the tree that pass the leaf rule, and its
left 0.27 m lies outside the image. The frames are Blender renders under stand-in lights, not Godot frames: the
comparison says how the authored colours sit against the painting under those lights, no more.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
REF_FOOT, FRAME_FOOT = (213, 620), (361, 604)
CROWN = (-210, -490, 230, -140)      # window relative to the foot, px: left, top, right, bottom
TRUNK = (-55, -145, 65, -10)
LUM = np.array([0.2126, 0.7152, 0.0722])


def classes(im, foot, win, kind):
    box = (foot[0] + win[0], foot[1] + win[1], foot[0] + win[2], foot[1] + win[3])
    px = np.asarray(im.crop(box)).astype(float).reshape(-1, 3)
    if kind == "leaf":
        m = (px[:, 1] > px[:, 0] * 0.93) & (px[:, 1] > px[:, 2] * 1.3) & (px.sum(1) > 60)
        pts, half = (5, 25, 50, 75, 90, 97), 3
    else:
        m = (px[:, 0] > px[:, 1] * 1.12) & (px[:, 1] > px[:, 2] * 1.15) & (px.sum(1) > 90)
        pts, half = (5, 25, 50, 75, 95), 4
    px = px[m]
    lum = px @ LUM
    out = {"pixels": int(len(px))}
    for q in pts:
        lo, hi = np.percentile(lum, max(q - half, 0)), np.percentile(lum, min(q + half, 100))
        c = px[(lum >= lo) & (lum <= hi)].mean(0)
        out["p%d" % q] = "%02X%02X%02X" % tuple(int(round(v)) for v in c)
    return out


rep = {"method": "see op001_colour_compare.py", "px_per_m": 212, "leaf": {}, "bark": {}}
rep["leaf"]["reference"] = classes(ref, REF_FOOT, CROWN, "leaf")
rep["bark"]["reference"] = classes(ref, REF_FOOT, TRUNK, "bark")
for name in ("op001_color_close", "op001_warm_close"):
    im = Image.open(os.path.join(D, "renders", name + ".png")).convert("RGB")
    rep["leaf"][name] = classes(im, FRAME_FOOT, CROWN, "leaf")
    rep["bark"][name] = classes(im, FRAME_FOOT, TRUNK, "bark")
json.dump(rep, open(os.path.join(D, "colour_compare_op001.json"), "w"), indent=1)
for kind in ("leaf", "bark"):
    for who, row in rep[kind].items():
        print("%-5s %-18s %s" % (kind, who, "  ".join("%s %s" % (k, v) for k, v in row.items())))
