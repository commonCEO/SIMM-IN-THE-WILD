"""ENV-007 GU001 review sheets (Fable). Deterministic; resize, crop, tile and paste only. Run from the repo root.

  python3 gu001_sheet.py <packet_dir>

Reads the Blender check renders in <packet_dir>/renders (render_gu001.py) and check_gu001.json. The approved
reference is read from Codex's branch with `git cat-file` at run time and is not stored here; one crop of its grass
goes into the patch sheet for comparison.
Writes into <packet_dir>:
  gu001_sheet_tufts.png      each variant alone: plain grey from the front, the side and above, then its vertex
                             colours on plain soil at 35.7 and at 10 degrees down. 2000 px per metre.
  gu001_sheet_patch.png      the comparison sheet. The density preview at gameplay scale, 1:1 pixels: the reference's
                             grass beside the patch on plain soil and on plain turf; neutral light, plain grey and
                             the shadow-casting variant; the same at twice the size; the low view.
  gu001_patch_metrics.json   the share of the patch's ground the tufts hide at 35.7 degrees (from the mask render)
                             and the colours of the tuft pixels in the E020 frames.
"""
import io
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

D = sys.argv[1]
R = os.path.join(D, "renders")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
PPM = 212.0
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
check = json.load(open(os.path.join(D, "check_gu001.json")))
layout = json.load(open(os.path.join(R, "gu001_patch_layout.json")))


def load(name):
    return Image.open(os.path.join(R, "gu001_%s.png" % name)).convert("RGB")


def scaled(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def row_sheet(rows, header=()):
    W = max(sum(im.width for _, im in r) + 10 * (len(r) + 1) for r in rows)
    H = 8 + 15 * len(header) + sum(max(im.height for _, im in r) + LBL + 10 for r in rows)
    g = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(g)
    for i, ln in enumerate(header):
        dr.text((10, 6 + 15 * i), ln, fill=FG)
    y = 8 + 15 * len(header)
    for r in rows:
        x = 10
        for label, im in r:
            dr.text((x, y + 4), label, fill=FG)
            g.paste(im, (x, y + LBL))
            x += im.width + 10
        y += max(im.height for _, im in r) + LBL + 10
    return g


def to_linear(a):
    a = a / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_hex(lin):
    lin = np.clip(lin, 0, 1)
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return "%02X%02X%02X" % tuple(int(round(v * 255)) for v in s)


# ---- metrics
mask = np.asarray(Image.open(os.path.join(R, "gu001_patch_ref35_mask.png")).convert("L")).astype(float) / 255
patch_px = layout["patch_m"] ** 2 * PPM ** 2 * math.sin(math.radians(35.7))
coverage = mask.sum() / patch_px
metrics = {"view": "35.7 degrees down, 212 px per metre, tufts cast no shadows",
           "patch": {k: layout[k] for k in ("patch_m", "tufts_per_m2", "least_distance_m", "seed", "scale_range", "counts", "mean_scale")},
           "ground_hidden_by_tufts": {"mask_px": round(float(mask.sum()), 1), "patch_px": round(patch_px, 1), "share": round(float(coverage), 4)},
           "tuft_pixels_srgb": {}}
sel = mask > 0.95
sel[:, :470] = False            # keep clear of the stand-in's shadow
for name in ("e020", "e020_turf", "neutral"):
    p = to_linear(np.asarray(load("patch_ref35_" + name)).astype(float))[sel]
    y = p @ np.array([0.2126, 0.7152, 0.0722])
    o = np.argsort(y)
    k = len(o)
    metrics["tuft_pixels_srgb"][name] = {"pixels": int(k), "mean": to_hex(p.mean(0)), "darkest_tenth": to_hex(p[o[:k // 10]].mean(0)),
                                         "lightest_tenth": to_hex(p[o[-(k // 10):]].mean(0))}
json.dump(metrics, open(os.path.join(D, "gu001_patch_metrics.json"), "w"), indent=1)

# ---- single tufts
names = {"a": "A upright bundle", "b": "B open spread", "c": "C leaning sweep"}
rows = []
for v in "abc":
    f = check["files"]["grass_tuft_gu001_%s.glb" % v]
    head = "%s: %d blades, %d triangles, %d vertices, %.1f cm high, %.1f by %.1f cm" % (
        names[v], f["blades"]["count"], f["counts"]["triangles"], f["counts"]["vertices"], f["height_cm"],
        f["footprint_cm"]["x"], f["footprint_cm"]["z"])
    rows.append([(head + " | grey, front", scaled(load("tuft_%s_clay_front" % v), 480)),
                 ("grey, side (from +X)", scaled(load("tuft_%s_clay_side" % v), 480)),
                 ("grey, from above (front is down)", scaled(load("tuft_%s_clay_top" % v), 480)),
                 ("vertex colours, plain soil, 35.7 degrees down, E020 numbers", scaled(load("tuft_%s_ref35" % v), 480)),
                 ("vertex colours, plain soil, 10 degrees down, E020 numbers", scaled(load("tuft_%s_low" % v), 480))])
tufts = row_sheet(rows, header=(
    "ENV-007 GU001 grass tufts, one per row. Blender (Cycles) check renders of the delivered GLBs, NOT Godot. Each tile is 24 cm wide (2000 px per metre here). Ruler: 10 cm, bands of 1 cm.",
    "Grey tiles: plain grey material, white sun and white ambient. Colour tiles: the GLB's own linear vertex colours under the numbers Codex recorded for E020. ASSUMED: ambient colour c7d6cf, no tone curve.",
    "The tufts cast no shadows (Codex keeps grass shadows off natively); they are shaded by their own normals only. This is a close-up; the gameplay-scale read is on gu001_sheet_patch.png.",
))
tufts.save(os.path.join(D, "gu001_sheet_tufts.png"), optimize=True)

# ---- patch, the comparison sheet
BOX = (100, 150, 880, 620)                      # stand-in, patch and ruler at 1:1
BOX2 = tuple(2 * v for v in (300, 200, 860, 560))
REF_BOX = (760, 880, 1160, 1080)
c = layout["counts"]
cover = "%.0f %%" % (100 * coverage)
patch = row_sheet([
    [("reference, its grass at its own 1:1 (a crop)", ref.crop(REF_BOX)),
     ("GU001 on plain soil CFB68C, E020 numbers, 1:1", load("patch_ref35_e020").crop(BOX)),
     ("GU001 on plain turf 7A8440 (colour ASSUMED), E020 numbers, 1:1", load("patch_ref35_e020_turf").crop(BOX))],
    [("tufts white on black: they hide %s of the patch's ground here" % cover, load("patch_ref35_mask").crop(BOX).resize((400, 241), Image.LANCZOS)),
     ("GU001 on plain soil, neutral light (white sun, white ambient), 1:1", load("patch_ref35_neutral").crop(BOX)),
     ("GU001 plain grey on grey, neutral light, 1:1", load("patch_ref35_clay").crop(BOX))],
    [("reference crop enlarged 2 times", ref.crop((860, 930, 1100, 1060)).resize((480, 260), Image.LANCZOS)),
     ("GU001 on plain soil, E020 numbers, rendered at 424 px per metre (2:1)", load("patch_ref35_e020_x2").crop(BOX2)),
     ("as the top middle tile but the tufts CAST shadows (off natively), 1:1", load("patch_ref35_e020_shadows").crop(BOX))],
    [("low view, 10 degrees down, 138.5 px per metre, plain soil, E020 numbers, 1:1", load("patch_low_e020").crop((100, 60, 1000, 400))),
     ("low view on plain turf (colour ASSUMED), 1:1", load("patch_low_e020_turf").crop((100, 60, 1000, 400)))],
    [("low view, plain soil, neutral light, 1:1", load("patch_low_neutral").crop((100, 60, 1000, 400))),
     ("low view, plain grey, 1:1", load("patch_low_clay").crop((100, 60, 1000, 400)))],
], header=(
    "ENV-007 GU001 density preview at gameplay scale. Blender (Cycles), NOT Godot. 200 tufts on 2 m by 2 m = 50 per square metre: A %d, B %d, C %d, any yaw, uniform scale 0.75 to 1.25." % (c["a"], c["b"], c["c"]),
    "The places come from a fixed-seed dart throw (at least 8.5 cm apart). This is a plausible density, NOT the camp's seeded transforms and NOT its height factors.",
    "35.7 degree tiles: 212 px per metre, the reference's scale (the 1.35 m stand-in is 261 px tall, the reference's player 269 px). Ruler: 2.0 m, bands of 10 cm. Tufts cast no shadows unless a tile says so.",
    "E020 numbers: sun ffe7bd at 1.45, rotation (-43, -40, 0), 5.5 degrees; ambient 0.75. ASSUMED: ambient colour c7d6cf, no tone curve. The stand-in does cast its shadow.",
))
patch.save(os.path.join(D, "gu001_sheet_patch.png"), optimize=True)
print("wrote", [(n, Image.open(os.path.join(D, n)).size) for n in ("gu001_sheet_tufts.png", "gu001_sheet_patch.png")])
print(json.dumps(metrics, indent=1))
