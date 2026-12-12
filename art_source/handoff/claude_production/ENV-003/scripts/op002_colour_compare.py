"""ENV-003 OP002 colour comparison (Fable). Run from the repo root after render_oak_op002.py:

  python3 op002_colour_compare.py <oak_op002 dir> <frames dir>

Compares the colours of the approved reference's left middle oak with OP001 and OP002 in the native projection,
class by class, and writes <oak_op002 dir>/colour_compare_op002.json. The reference is read from Codex's branch
with `git cat-file` at run time.

Method (that of op001_colour_compare.py). One window is cut round each crown and one round each trunk.
Reference, 212 px per metre, trunk's foot at pixel (213, 620): crown window from 210 px left to 230 px right of the
foot and from 140 to 490 px above it; trunk window from 55 px left to 65 px right and from 10 to 145 px above it.
OP001 and OP002 are measured in the two pair frames (pair_color_native, pair_warm_native: both trees under one
camera and one light, 112.5 px per metre), where nothing stands in front of either trunk. The pivots' pixels come
from op002_frame_layout.json. Crown windows are the foliage's extent in that projection with 2 px of margin:
OP002 from 198 px left to 136 px right of the pivot and from 106 to 340 px above it, OP001 from 135 px left to
157 px right and from 55 to 249 px above it. Trunk windows: from 30 px left to 30 px right and from 8 to 100 px
above the pivot. Inside a crown window the leaf pixels are those where green leads (g > 0.93 r and g > 1.3 b, sum
over 60); inside a trunk window the bark pixels are those where red leads (r > 1.12 g and g > 1.15 b, sum over
90). The pixels of a class are sorted by luminance and the mean colour is taken in a band of 6 points (leaves) or
8 points (bark) round each percentile. The share of leaf pixels with luminance over 150 of 255 is given as well.

Limits. The reference's crown window also holds lawn and shrubs behind the tree that pass the leaf rule, and its
left edge lies at the image's edge. The reference is a painting at 35.7 degrees with its own light; the frames are
Blender renders at 39.8 degrees under stand-in lights, not Godot frames. The comparison says how the authored
colours sit against the painting under those lights, no more.
"""
import io
import json
import math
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
REF_FOOT = (213, 620)
REF_CROWN, REF_TRUNK = (-210, -490, 230, -140), (-55, -145, 65, -10)     # relative to the foot: left, top, right, bottom
CROWN = {"op002": (-198, -340, 136, -106), "op001": (-135, -249, 157, -55)}
TRUNK = (-30, -100, 30, -8)
NAT, ANG = 112.5, 39.8
LUM = np.array([0.2126, 0.7152, 0.0722])


def classes(im, foot, win, kind):
    box = tuple(int(round(v)) for v in (foot[0] + win[0], foot[1] + win[1], foot[0] + win[2], foot[1] + win[3]))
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
    if kind == "leaf":
        out["share_luminance_over_150"] = round(float((lum > 150).mean()), 3)
    return out


layout = json.load(open(os.path.join(R, "op002_frame_layout.json")))["frames"]
rep = {"method": "see op002_colour_compare.py", "reference_px_per_m": 212, "frames_px_per_m": NAT, "leaf": {}, "bark": {}}
rep["leaf"]["reference"] = classes(ref, REF_FOOT, REF_CROWN, "leaf")
rep["bark"]["reference"] = classes(ref, REF_FOOT, REF_TRUNK, "bark")
for name in ("pair_color_native", "pair_warm_native"):
    im = Image.open(os.path.join(R, name + ".png")).convert("RGB")
    if im.size != (900, 600):
        raise SystemExit("%s is %s, not 900 by 600" % (name, im.size))
    for tree in ("op001", "op002"):
        x_, y_ = layout[name][tree]
        if abs(y_) > 1e-6:
            raise SystemExit("%s: %s does not stand on the camera's right axis" % (name, tree))
        foot = (450 + x_ * NAT, 300 + 1.60 * math.cos(math.radians(ANG)) * NAT)     # the frame's middle shows 1.60 m above the ground
        key = "%s, %s" % (tree, name)
        rep["leaf"][key] = classes(im, foot, CROWN[tree], "leaf")
        rep["bark"][key] = classes(im, foot, TRUNK, "bark")
json.dump(rep, open(os.path.join(D, "colour_compare_op002.json"), "w"), indent=1)
for kind in ("leaf", "bark"):
    for who, row in rep[kind].items():
        print("%-5s %-26s %s" % (kind, who, "  ".join("%s %s" % (k, v) for k, v in row.items())))
