"""ENV-005 PB005 colour measures (Fable). Run from the repo root after render_pine_pb005.py:

  python3 pb005_colour_compare.py <pine_pb005 dir> <frames dir>

Codex at 3974e03 asks for the masked crown luma of PB004 and PB005, p10, median, p90 and the share above 120,
with the method, against the right pine of the approved reference, at the four placements in native, comparison
and low views under one light. Writes <pine_pb005 dir>/colour_compare_pb005.json. The reference is read from
Codex's branch with `git cat-file` at run time.

Method.
  luma        0.2126 R + 0.7152 G + 0.0722 B of the 8-bit sRGB values as stored in the PNG (Rec. 709 weights on
              gamma-encoded values), 0 to 255. "Over 120" is luma above 120.
  crown mask  every frame has a twin, crownmask_<frame>, rendered by the same camera with each crown black, the
              trunk and the ground white or hidden, the background white (emission only). A pixel is crown where the
              twin's grey is under 128, after a 3 by 3 maximum filter on the twin, which drops the one-pixel rim
              where crown and background mix. The trees of a frame are told apart by the midpoint between their
              pivots' pixels (the crowns do not overlap in any frame).
  whole crown every crown pixel of one tree.
  window      the crown pixels inside the same share of the tree's crown box as the reference window is of the
              painted crown, as in pb004_colour_compare.py: 26 % to 82 % of the box's width and 17 % to 85 % of its
              height. The reference has no mask: its window (1690, 170, 1900, 520 of the 2048 by 1270 image) is
              where nothing but the right pine shows, and its needle pixels there are those whose hue lies from 85
              to 200 degrees with a chroma of at least 6 and at least 12 % of the largest channel
              (pb004_colour_compare.py's rule). The window is the like-for-like comparison with the painting; the
              whole crown adds the tuft, the lowest tier and the rim.
  bands       the window's columns over the crown box's full height, cut into 13 equal rows from top to bottom
              (the reference: 40 px rows of the window's columns from y 80 to 600, the painted crown's height),
              each row's median luma and share over 120: how the light alternates down the crown, tier by tier.
              pb004_colour_compare.py cut the frames' rows over the window's height only, against the reference's
              rows over the crown's height; here both span the crown.
  colours     the window's mean sRGB colour in a band of 6 points round the 10th, 50th, 75th, 90th and 97th
              luma percentiles.

Limits. Blender Cycles frames under render_pine_pb004.py's stand-in lights, not Godot frames. The reference is a
painting with its own light and a lower camera. The figures compare PB004 and PB005 under one light and say where
each sits against the painting, no more.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

D, R = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
if ref.size != (2048, 1270):
    raise SystemExit("the reference is %s, not 2048 by 1270" % (ref.size,))
REF_NEEDLES, REF_CROWN = (1690, 170, 1900, 520), (1590, 80, 1970, 600)
SHARE = ((REF_NEEDLES[0] - REF_CROWN[0]) / (REF_CROWN[2] - REF_CROWN[0]), (REF_NEEDLES[1] - REF_CROWN[1]) / (REF_CROWN[3] - REF_CROWN[1]),
         (REF_NEEDLES[2] - REF_CROWN[0]) / (REF_CROWN[2] - REF_CROWN[0]), (REF_NEEDLES[3] - REF_CROWN[1]) / (REF_CROWN[3] - REF_CROWN[1]))
LUM = np.array([0.2126, 0.7152, 0.0722])
OVER = 120
NB = 13
hexc = lambda c: "%02X%02X%02X" % tuple(int(round(float(v))) for v in c)


def needle_mask(px):
    mx, mn = px.max(-1), px.min(-1)
    ch = mx - mn
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    safe = np.maximum(ch, 1e-9)
    hue = np.where(mx == r, ((g - b) / safe) % 6, np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4)) * 60.0
    return (hue >= 85) & (hue <= 200) & (ch >= 6) & (ch >= 0.12 * mx)


def stats(px):
    """luma figures of an (n, 3) array of sRGB pixels"""
    if len(px) < 200:
        raise SystemExit("only %d pixels" % len(px))
    l = px @ LUM
    return {"pixels": int(len(l)), "p10": round(float(np.percentile(l, 10)), 1), "median": round(float(np.percentile(l, 50)), 1),
            "p90": round(float(np.percentile(l, 90)), 1), "over_120_percent": round(100.0 * float((l > OVER).mean()), 1),
            "mean": round(float(l.mean()), 1)}


def colours(px):
    l = px @ LUM
    order = np.argsort(l, kind="stable")
    n = len(order)
    out = {}
    for p in (10, 50, 75, 90, 97):
        a, b = int(max(0, (p - 3) / 100 * n)), int(min(n, (p + 3) / 100 * n))
        out["p%d" % p] = hexc(px[order[a:max(b, a + 1)]].mean(0))
    return out


def bands(img, mask, box):
    """13 rows of a box: each row's median luma and share over 120"""
    x0, y0, x1, y1 = box
    out = []
    for k in range(NB):
        ya, yb = int(round(y0 + k * (y1 - y0) / NB)), int(round(y0 + (k + 1) * (y1 - y0) / NB))
        px = img[ya:yb, x0:x1][mask[ya:yb, x0:x1]]
        if len(px) < 50:
            out.append(None)
            continue
        l = px @ LUM
        out.append([round(float(np.percentile(l, 50)), 1), round(100.0 * float((l > OVER).mean()), 1)])
    return out


# ---------------------------------------------------------------- the painted pine
ra = np.asarray(ref).astype(float)
x0, y0, x1, y1 = REF_NEEDLES
win = ra[y0:y1, x0:x1]
wm = needle_mask(win)
ref_bands = []
for k in range(NB):
    sub = ra[80 + 40 * k:80 + 40 * (k + 1), x0:x1]
    m = needle_mask(sub)
    l = sub[m] @ LUM
    ref_bands.append([round(float(np.percentile(l, 50)), 1), round(100.0 * float((l > OVER).mean()), 1)])
res = {"method": __doc__.split("Method.")[1].split("Limits.")[0].strip(),
       "reference": {"window_px": list(REF_NEEDLES), "crown_px": list(REF_CROWN), "window": stats(win[wm]),
                     "window_colours": colours(win[wm]), "bands_median_and_over_120": ref_bands},
       "window_share_of_crown_box": [round(v, 3) for v in SHARE]}

layout = json.load(open(os.path.join(R, "pb005_frame_layout.json")))
res["glb_sha256"], res["samples"] = layout["glb_sha256"], layout["samples"]
res["frames"] = {}


def measure(name):
    lay = layout["frames"][name]
    im = Image.open(os.path.join(R, name + ".png")).convert("RGB")
    mk = Image.open(os.path.join(R, "crownmask_" + name + ".png")).convert("L")
    if list(im.size) != lay["size_px"] or list(mk.size) != lay["size_px"]:
        raise SystemExit("%s or its mask is not %s" % (name, lay["size_px"]))
    a = np.asarray(im).astype(float)
    crown = np.asarray(mk.filter(ImageFilter.MaxFilter(3))) < 128
    xs = sorted(t["pivot_px"][0] for t in lay["trees"])
    cuts = [-1e9] + [(xs[i] + xs[i + 1]) / 2 for i in range(len(xs) - 1)] + [1e9]
    X = np.arange(a.shape[1])[None, :]
    out = {}
    for t in lay["trees"]:
        i = xs.index(t["pivot_px"][0])
        side = (X >= cuts[i]) & (X < cuts[i + 1])
        mine = crown & side
        l, tp, r, b = t["crown_box_px"]
        box = (int(round(l + SHARE[0] * (r - l))), int(round(tp + SHARE[1] * (b - tp))),
               int(round(l + SHARE[2] * (r - l))), int(round(tp + SHARE[3] * (b - tp))))
        wmask = np.zeros_like(mine)
        wmask[box[1]:box[3], box[0]:box[2]] = True
        d = {"source": t["source"], "whole_crown": stats(a[mine]), "window": stats(a[mine & wmask]), "window_px": list(box)}
        if name in ("pair_warm_native", "pair_color_native"):
            d["window_colours"] = colours(a[mine & wmask])
            d["bands_median_and_over_120"] = bands(a, mine, (box[0], int(round(tp)), box[2], int(round(b))))
        out[t["tree"]] = d
    return out


NAMES = ["pair_color_native", "pair_warm_native"] + ["pair_warm_%s" % v for v in ("comp", "d9_y45", "d9_y-45", "d19_y45", "d19_y-45")]
VIEWS = ("native", "comp", "d9_y45", "d9_y-45", "d19_y45", "d19_y-45")
TS = ("t1", "t2", "t3", "t4")
NAMES += ["tpair_warm_%s_%s" % (t, v) for t in TS for v in VIEWS]
NAMES += ["four_%s_%s" % (k, s) for k in ("color", "warm") for s in ("pb005", "pb004")]
for n in NAMES:
    res["frames"][n] = measure(n)

# the four placements: per view, each tree's figures at t1 to t4 and their mean; and the change PB005 less PB004
summary = {}
for v in VIEWS:
    row = {}
    for src in ("pb004", "pb005"):
        for part in ("whole_crown", "window"):
            vals = [res["frames"]["tpair_warm_%s_%s" % (t, v)]["%s_%s" % (src, t)][part] for t in TS]
            row["%s_%s" % (src, part)] = {k: round(float(np.mean([q[k] for q in vals])), 1) for k in ("p10", "median", "p90", "over_120_percent")}
            row["%s_%s_by_placement" % (src, part)] = {t: {k: q[k] for k in ("p10", "median", "p90", "over_120_percent")} for t, q in zip(TS, vals)}
    for part in ("whole_crown", "window"):
        row["pb005_less_pb004_%s" % part] = {k: round(row["pb005_%s" % part][k] - row["pb004_%s" % part][k], 1)
                                             for k in ("p10", "median", "p90", "over_120_percent")}
    summary[v] = row
res["four_placements_by_view"] = summary
allv = {}
for src in ("pb004", "pb005"):
    for part in ("whole_crown", "window"):
        vals = [res["frames"]["tpair_warm_%s_%s" % (t, v)]["%s_%s" % (src, t)][part] for t in TS for v in VIEWS]
        allv["%s_%s" % (src, part)] = {k: round(float(np.mean([q[k] for q in vals])), 1) for k in ("p10", "median", "p90", "over_120_percent")}
res["four_placements_all_six_views_mean"] = allv
nat = res["frames"]["pair_warm_native"]
res["native_window_against_the_painting"] = {
    "reference": {k: res["reference"]["window"][k] for k in ("p10", "median", "p90", "over_120_percent")},
    "pb004": {k: nat["pb004"]["window"][k] for k in ("p10", "median", "p90", "over_120_percent")},
    "pb005": {k: nat["pb005"]["window"][k] for k in ("p10", "median", "p90", "over_120_percent")}}
json.dump(res, open(os.path.join(D, "colour_compare_pb005.json"), "w"), indent=1)

fmt = lambda d: "p10 %5.1f  median %5.1f  p90 %5.1f  over 120 %4.1f %%" % (d["p10"], d["median"], d["p90"], d["over_120_percent"])
print("reference window          ", fmt(res["reference"]["window"]), res["reference"]["window_colours"])
for tree in ("pb004", "pb005"):
    print("native warm %s window    " % tree, fmt(nat[tree]["window"]), nat[tree]["window_colours"])
    print("native warm %s whole     " % tree, fmt(nat[tree]["whole_crown"]))
for v in VIEWS:
    for part in ("window", "whole_crown"):
        print("%-9s %-12s pb004 %s | pb005 %s" % (v, part, fmt(summary[v]["pb004_%s" % part]), fmt(summary[v]["pb005_%s" % part])))
print("bands ref  ", res["reference"]["bands_median_and_over_120"])
print("bands pb004", nat["pb004"]["bands_median_and_over_120"])
print("bands pb005", nat["pb005"]["bands_median_and_over_120"])
print("COLOUR_COMPARE_PB005 written")
