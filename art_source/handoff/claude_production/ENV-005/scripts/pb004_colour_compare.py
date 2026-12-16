"""ENV-005 PB004 colour comparison (Fable). Run from the repo root after render_pine_pb004.py:

  python3 pb004_colour_compare.py <pine_pb004 dir> <frames dir>

Compares the colours of the approved reference's mid-right pine (the pine above the blue flowers, which Codex
named at 528a80e) with PB003 and PB004 in the native projection and writes
<pine_pb004 dir>/colour_compare_pb004.json. The reference is read from Codex's branch with `git cat-file` at run
time. It is pb003_colour_compare.py with PB004 in PB003's place and PB003 in PB002's; the method is
pp003_colour_compare.py's, so that the figures of the packets compare.

Method. Reference windows, in pixels of the 2048 by 1270 image (left, top, right, bottom): needles
(1690, 170, 1900, 520), the middle of the painted crown, where nothing but that pine shows; bark
(1752, 500, 1812, 585). PB003 and PB004 are measured in pair_color_native and pair_warm_native (both trees under
one camera and one light, 112.5 px per metre, unscaled and unturned). A tree's needle window is the same share
of its crown as the reference window is of the painted crown: from 26 % to 82 % of the crown box's width and
from 17 % to 85 % of its height (the painted crown spans about 1590 to 1970 by 80 to 600 px), the box being the
crown's from <frames dir>/pb004_frame_layout.json. The whole crown box is measured as well. Its bark window
runs from 22 px left to 22 px right of the pivot's pixel and from 4 to 70 px above it; PB004's lowest boughs
cover most of that window, so its bark figures rest on few pixels and the script says how many.
Needle pixels are those whose hue lies from 85 to 200 degrees with a chroma of at least 6 of 255 and at least
12 % of the largest channel; bark pixels are those where red leads (r > 1.12 g and g > 1.15 b, sum over 60).
The pixels of a class are sorted by luminance and the mean colour is taken in a band of 6 points (needles) or
8 points (bark) round each percentile. For needles the script also gives the share of pixels with luminance
over 120 of 255, and the mean colour and that share in the left, middle and right third of the window.

The four test transforms. PB004 and PB003 are also measured in four_warm_pb004 and four_warm_pb003: the whole
crown box of each of the four trees, which stand at yaw 0.52, 2.77, 1.10 and -0.67 radians under the one sun.
PB004's paint has no side, so the four should agree with each other, and the lit side should lie where the sun
puts it at every yaw. The script prints the spread of the four.

Limits. The reference is a painting with its own light and a lower camera; the frames are Blender renders at
39.8 degrees under stand-in lights, not Godot frames, and no pine has been calibrated against Godot. On PP002
these lights read darker than Codex's Godot capture (18.5 % of the whole crown box over luminance 120 here,
34.25 % of the whole visible crown there). The comparison says how the authored colours sit against the painting
and against PB003 under those lights, no more.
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
REF_NEEDLES, REF_BARK = (1690, 170, 1900, 520), (1752, 500, 1812, 585)
REF_CROWN = (1590, 80, 1970, 600)
SHARE = ((REF_NEEDLES[0] - REF_CROWN[0]) / (REF_CROWN[2] - REF_CROWN[0]), (REF_NEEDLES[1] - REF_CROWN[1]) / (REF_CROWN[3] - REF_CROWN[1]),
         (REF_NEEDLES[2] - REF_CROWN[0]) / (REF_CROWN[2] - REF_CROWN[0]), (REF_NEEDLES[3] - REF_CROWN[1]) / (REF_CROWN[3] - REF_CROWN[1]))
TRUNK = (-22, -70, 22, -4)       # relative to the pivot's pixel: left, top, right, bottom
LUM = np.array([0.2126, 0.7152, 0.0722])
OVER = 120
hexc = lambda c: "%02X%02X%02X" % tuple(int(round(float(v))) for v in c)


def needle_mask(px):
    mx, mn = px.max(-1), px.min(-1)
    ch = mx - mn
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    safe = np.maximum(ch, 1e-9)
    hue = np.where(mx == r, ((g - b) / safe) % 6, np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4)) * 60.0
    return (hue >= 85) & (hue <= 200) & (ch >= 6) & (ch >= 0.12 * mx)


def bands(px, pts, half):
    lum = px @ LUM
    order = np.argsort(lum, kind="stable")
    n = len(order)
    out = {}
    for p in pts:
        a, b = int(max(0, (p - half) / 100 * n)), int(min(n, (p + half) / 100 * n))
        out["p%d" % p] = hexc(px[order[a:max(b, a + 1)]].mean(0))
    return out


def needles(im, box):
    box = tuple(int(round(v)) for v in box)
    a = np.asarray(im.crop(box)).astype(float)
    m = needle_mask(a)
    px = a[m]
    if len(px) < 200:
        raise SystemExit("only %d needle pixels in %s" % (len(px), box))
    out = {"window_px": list(box), "pixels": int(len(px)), "share_of_window": round(float(m.mean()), 3)}
    out.update(bands(px, (3, 10, 25, 50, 75, 90, 97), 3))
    out["mean"] = hexc(px.mean(0))
    out["over_luminance_%d_percent" % OVER] = round(100.0 * float(((px @ LUM) > OVER).mean()), 1)
    w = a.shape[1]
    for name, (x0, x1) in (("left", (0, w // 3)), ("middle", (w // 3, 2 * w // 3)), ("right", (2 * w // 3, w))):
        sub = a[:, x0:x1][m[:, x0:x1]]
        out["third_" + name] = {"mean": hexc(sub.mean(0)), "over_luminance_%d_percent" % OVER:
                                round(100.0 * float(((sub @ LUM) > OVER).mean()), 1), "pixels": int(len(sub))}
    return out


def bark(im, box):
    box = tuple(int(round(v)) for v in box)
    px = np.asarray(im.crop(box)).astype(float).reshape(-1, 3)
    m = (px[:, 0] > px[:, 1] * 1.12) & (px[:, 1] > px[:, 2] * 1.15) & (px.sum(1) > 60)
    px = px[m]
    if len(px) < 60:
        raise SystemExit("only %d bark pixels in %s" % (len(px), box))
    out = {"window_px": list(box), "pixels": int(len(px))}
    out.update(bands(px, (5, 25, 50, 75, 95), 4))
    return out


layout = json.load(open(os.path.join(R, "pb004_frame_layout.json")))
res = {"reference": {"needles": needles(ref, REF_NEEDLES), "bark": bark(ref, REF_BARK), "crown_px": list(REF_CROWN)},
       "window_share_of_crown": [round(v, 3) for v in SHARE], "glb_sha256": layout["glb_sha256"],
       "samples": layout["samples"], "frames": {}}


def frame(name):
    im = Image.open(os.path.join(R, name + ".png")).convert("RGB")
    lay = layout["frames"][name]
    if list(im.size) != lay["size_px"]:
        raise SystemExit("%s is %s, the layout says %s" % (name, im.size, lay["size_px"]))
    return im, lay


for name in ("pair_color_native", "pair_warm_native"):
    im, lay = frame(name)
    res["frames"][name] = {}
    for t in lay["trees"]:
        l, tp, r, b = t["crown_box_px"]
        win = (l + SHARE[0] * (r - l), tp + SHARE[1] * (b - tp), l + SHARE[2] * (r - l), tp + SHARE[3] * (b - tp))
        px, py = t["pivot_px"]
        d = {"needles": needles(im, win), "needles_whole_crown": needles(im, (l, tp, r, b))}
        try:
            d["bark"] = bark(im, (px + TRUNK[0], py + TRUNK[1], px + TRUNK[2], py + TRUNK[3]))
        except SystemExit as e:
            d["bark"] = {"not_measured": str(e)}
        res["frames"][name][t["tree"]] = d
for name in ("four_warm_pb004", "four_warm_pb003"):
    im, lay = frame(name)
    res["frames"][name] = {t["tree"]: {"needles_whole_crown": needles(im, t["crown_box_px"])} for t in lay["trees"]}
    rows = list(res["frames"][name].values())
    lum = lambda h: sum(int(h[i:i + 2], 16) * w for i, w in zip((0, 2, 4), LUM))
    res["frames"][name]["spread_over_the_four"] = {
        "over_luminance_%d_percent" % OVER: [min(q["needles_whole_crown"]["over_luminance_%d_percent" % OVER] for q in rows),
                                              max(q["needles_whole_crown"]["over_luminance_%d_percent" % OVER] for q in rows)],
        "mean_luminance": [round(float(min(lum(q["needles_whole_crown"]["mean"]) for q in rows)), 1),
                           round(float(max(lum(q["needles_whole_crown"]["mean"]) for q in rows)), 1)],
        "left_third_less_right_third_over_%d_points" % OVER: [
            round(q["needles_whole_crown"]["third_left"]["over_luminance_%d_percent" % OVER]
                  - q["needles_whole_crown"]["third_right"]["over_luminance_%d_percent" % OVER], 1) for q in rows]}
json.dump(res, open(os.path.join(D, "colour_compare_pb004.json"), "w"), indent=1)
row = lambda n, d: print("%-30s p10 %s p25 %s p50 %s p75 %s p90 %s p97 %s mean %s over %d: %4.1f %%  L %s %4.1f  M %s %4.1f  R %s %4.1f" % (
    n, d["p10"], d["p25"], d["p50"], d["p75"], d["p90"], d["p97"], d["mean"], OVER, d["over_luminance_%d_percent" % OVER],
    d["third_left"]["mean"], d["third_left"]["over_luminance_%d_percent" % OVER],
    d["third_middle"]["mean"], d["third_middle"]["over_luminance_%d_percent" % OVER],
    d["third_right"]["mean"], d["third_right"]["over_luminance_%d_percent" % OVER]))
row("reference", res["reference"]["needles"])
for name in ("pair_color_native", "pair_warm_native"):
    for tree, d in res["frames"][name].items():
        row(name[5:] + " " + tree, d["needles"])
        row(name[5:] + " " + tree + " whole", d["needles_whole_crown"])
for name in ("four_warm_pb004", "four_warm_pb003"):
    for tree, d in res["frames"][name].items():
        if tree != "spread_over_the_four":
            row(name[5:] + " " + tree, d["needles_whole_crown"])
    print(name, "spread", res["frames"][name]["spread_over_the_four"])
print("bark reference", {k: v for k, v in res["reference"]["bark"].items() if k.startswith("p") and k != "pixels"})
for name in ("pair_color_native", "pair_warm_native"):
    for tree, d in res["frames"][name].items():
        print("bark", name[5:], tree, {k: v for k, v in d["bark"].items() if k != "window_px"})
print("COLOUR_COMPARE_PB004 written")
