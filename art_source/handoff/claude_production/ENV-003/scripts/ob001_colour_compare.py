"""ENV-003 OB001 colour comparison (Fable). Run from the repo root after render_oak_ob001.py:

  python3 ob001_colour_compare.py <oak_ob001 dir> <frames dir>

Compares the colours of two background oaks of the approved reference (the upper right oak and the oak at the
lower left margin, the two Codex named at e0a3a98) with BK001, OB001 and OP002 in the native projection, class by
class, and writes <oak_ob001 dir>/colour_compare_ob001.json. The reference is read from Codex's branch with
`git cat-file` at run time.

Method (that of op002_colour_compare.py). One window is cut round each crown and one round each trunk.
Reference windows, in pixels of the 2048 by 1270 image (left, top, right, bottom): upper right oak, crown
(1236, 8, 1712, 190) and trunk (1441, 190, 1558, 366); lower left oak, crown (0, 644, 402, 1024) and trunk
(29, 1030, 190, 1214). BK001, OB001 and OP002 are measured in the two trio frames (trio_color_native,
trio_warm_native: the three trees under one camera and one light, 112.5 px per metre), where no tree stands in
front of another. A tree's crown window is the box of its foliage on screen from ob001_frame_layout.json with
2 px of margin; its trunk window runs from 30 px left to 30 px right of the pivot's pixel and from 8 to 100 px
above it. Inside a crown window the leaf pixels are those where green leads (g > 0.93 r and g > 1.3 b, sum over
60); inside a trunk window the bark pixels are those where red leads (r > 1.12 g and g > 1.15 b, sum over 90).
The pixels of a class are sorted by luminance and the mean colour is taken in a band of 6 points (leaves) or
8 points (bark) round each percentile. The share of leaf pixels with luminance over 150 of 255 is given as well.

Limits. The reference's crown windows also hold lawn, shrubs and parts of neighbouring trees that pass the leaf
rule; the lower left oak is painted out of focus. The reference is a painting at 35.7 degrees with its own
light; the frames are Blender renders at 39.8 degrees under stand-in lights, not Godot frames. One calibration
point exists for the warm frames: Codex measured OP002 in Godot at median leaf 597621, 90th percentile CACC3E,
26.5 % over luma 150 and bark median 69401B (e0a3a98). The comparison says how the authored colours sit against
the painting and against each other under those lights, no more.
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
REF = {"reference, upper right oak": ((1236, 8, 1712, 190), (1441, 190, 1558, 366)),
       "reference, lower left oak": ((0, 644, 402, 1024), (29, 1030, 190, 1214))}
TRUNK = (-30, -100, 30, -8)      # relative to the pivot's pixel: left, top, right, bottom
LUM = np.array([0.2126, 0.7152, 0.0722])


def classes(im, box, kind):
    box = tuple(int(round(v)) for v in box)
    px = np.asarray(im.crop(box)).astype(float).reshape(-1, 3)
    if kind == "leaf":
        m = (px[:, 1] > px[:, 0] * 0.93) & (px[:, 1] > px[:, 2] * 1.3) & (px.sum(1) > 60)
        pts, half = (5, 25, 50, 75, 90, 97), 3
    else:
        m = (px[:, 0] > px[:, 1] * 1.12) & (px[:, 1] > px[:, 2] * 1.15) & (px.sum(1) > 90)
        pts, half = (5, 25, 50, 75, 95), 4
    px = px[m]
    if len(px) < 200:
        raise SystemExit("only %d %s pixels in window %s" % (len(px), kind, box))
    lum = px @ LUM
    out = {"pixels": int(len(px))}
    for q in pts:
        lo, hi = np.percentile(lum, max(q - half, 0)), np.percentile(lum, min(q + half, 100))
        c = px[(lum >= lo) & (lum <= hi)].mean(0)
        out["p%d" % q] = "%02X%02X%02X" % tuple(int(round(v)) for v in c)
    if kind == "leaf":
        out["share_luminance_over_150"] = round(float((lum > 150).mean()), 3)
    return out


layout = json.load(open(os.path.join(R, "ob001_frame_layout.json")))["frames"]
rep = {"method": "see ob001_colour_compare.py", "frames_px_per_m": 112.5, "leaf": {}, "bark": {}}
for who, (crown, trunk) in REF.items():
    rep["leaf"][who] = classes(ref, crown, "leaf")
    rep["bark"][who] = classes(ref, trunk, "bark")
for name in ("trio_color_native", "trio_warm_native"):
    im = Image.open(os.path.join(R, name + ".png")).convert("RGB")
    fr = layout[name]
    if list(im.size) != fr["size_px"] or fr["px_per_m"] != 112.5:
        raise SystemExit("%s is %s at %s px per metre, the layout says %s" % (name, im.size, fr["px_per_m"], fr["size_px"]))
    for t in fr["trees"]:
        l, tp, r, b = t["foliage_box_px"]
        x, y = t["pivot_px"]
        key = "%s, %s" % (t["tree"], name)
        rep["leaf"][key] = classes(im, (l - 2, tp - 2, r + 2, b + 2), "leaf")
        rep["bark"][key] = classes(im, (x + TRUNK[0], y + TRUNK[1], x + TRUNK[2], y + TRUNK[3]), "bark")
json.dump(rep, open(os.path.join(D, "colour_compare_ob001.json"), "w"), indent=1)
for kind in ("leaf", "bark"):
    for who, row in rep[kind].items():
        print("%-5s %-28s %s" % (kind, who, "  ".join("%s %s" % (k, v) for k, v in row.items())))
