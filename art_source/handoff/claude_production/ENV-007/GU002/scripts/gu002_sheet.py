"""ENV-007 GU002 review sheets (Fable). Deterministic; resize, crop, tile and paste only. Run from the repo root.

  python3 gu002_sheet.py <GU002 dir> <GU001 dir>

Reads the Blender check renders in <GU002 dir>/renders (render_gu002.py), GU001's own frames of the uniform patch
and of its single tufts in <GU001 dir>/renders, check_gu002.json and gu002_blade_table.json. The approved reference
is read from Codex's branch with `git cat-file` at run time and is not stored here; two crops of its grass go into
the comparison sheet.
Writes into <GU002 dir>:
  gu002_sheet_patch.png      the comparison sheet, 35.7 degrees down at gameplay scale, 1:1 pixels: GU001 on the left
                             and GU002 on the right on the same places, light and ground. First the uniform scale
                             of GU001's study, then the height-only scale test. Vertex colours on plain soil, plain
                             grey, vertex colours on plain turf.
  gu002_sheet_support.png    the low view of the same pairs at 1:1, and the height-only patch at twice the size.
  gu002_sheet_tufts.png      each variant alone, GU001 above GU002, 2000 px per metre, and the first blade of
                             variant A alone with two 10 cm rulers.
  gu002_patch_metrics.json   the share of the patch's ground the tufts hide at 35.7 degrees (from the mask renders)
                             and the colours of the tuft pixels, for both packets and both layouts. Reported, not
                             a goal: Codex asked not to optimise the hidden-ground share.
"""
import io
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

D, D1 = sys.argv[1], sys.argv[2]
R, R1 = os.path.join(D, "renders"), os.path.join(D1, "renders")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
PPM = 212.0
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
check = json.load(open(os.path.join(D, "check_gu002.json")))
table = json.load(open(os.path.join(D, "gu002_blade_table.json")))
layouts = json.load(open(os.path.join(R, "gu002_patch_layouts.json")))


def load(fam, name):
    """GU001's frames of the uniform patch and of its single tufts live in GU001's own packet."""
    folder = R1 if fam == "gu001" and not name.startswith(("patchh_", "blade_")) else R
    return Image.open(os.path.join(folder, "%s_%s.png" % (fam, name))).convert("RGB")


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
patch_px = layouts["patch_m"] ** 2 * PPM ** 2 * math.sin(math.radians(35.7))
metrics = {"view": "35.7 degrees down, 212 px per metre, tufts cast no shadows",
           "note": "reported for the record; the hidden-ground share is not a goal of GU002",
           "patch": {k: layouts[k] for k in ("patch_m", "tufts_per_m2", "least_distance_m", "seed", "counts")},
           "layouts": {"uniform": {k: layouts["uniform"][k] for k in ("what", "scale_range", "mean_scale")},
                       "height_only": {k: layouts["height_only"][k] for k in
                                       ("what", "height_factors", "horizontal_range", "seed", "places_per_height_factor",
                                        "height_factor_by_variant", "mean_height_scale", "mean_horizontal_scale")}},
           "patch_px": round(patch_px, 1), "frames": {}}
cover = {}
for fam in ("gu001", "gu002"):
    for tag, lay in (("patch", "uniform"), ("patchh", "height_only")):
        mask = np.asarray(load(fam, tag + "_ref35_mask").convert("L")).astype(float) / 255
        sel = mask > 0.95
        sel[:, :470] = False            # keep clear of the stand-in's shadow
        entry = {"mask_px": round(float(mask.sum()), 1), "ground_hidden_share": round(float(mask.sum() / patch_px), 4),
                 "tuft_pixels_srgb": {}}
        for kind in ("e020", "e020_turf"):
            p = to_linear(np.asarray(load(fam, "%s_ref35_%s" % (tag, kind))).astype(float))[sel]
            y = p @ np.array([0.2126, 0.7152, 0.0722])
            o = np.argsort(y)
            k = len(o)
            entry["tuft_pixels_srgb"][kind] = {"pixels": int(k), "mean": to_hex(p.mean(0)),
                                               "darkest_tenth": to_hex(p[o[:k // 10]].mean(0)),
                                               "lightest_tenth": to_hex(p[o[-(k // 10):]].mean(0))}
        metrics["frames"]["%s_%s" % (fam, lay)] = entry
        cover[fam, tag] = "%.0f %%" % (100 * entry["ground_hidden_share"])
json.dump(metrics, open(os.path.join(D, "gu002_patch_metrics.json"), "w"), indent=1)

s1, s2 = table["summary"]["gu001"]["all_blades"], table["summary"]["gu002"]["all_blades"]
blade_line = ("Blades measured on the GLBs: GU001 %.1f to %.1f cm long, %.2f to %.2f cm wide, length over width %.1f to %.1f. "
              "GU002 %.1f to %.1f cm long, %.2f to %.2f cm wide, length over width %.1f to %.1f." % (
                  *s1["length_cm"], *s1["greatest_full_width_cm"], *s1["length_over_width"],
                  *s2["length_cm"], *s2["greatest_full_width_cm"], *s2["length_over_width"]))
light_line = ("E020 numbers: sun ffe7bd at 1.45, rotation (-43, -40, 0), 5.5 degrees; ambient 0.75. ASSUMED: ambient colour c7d6cf, "
              "no tone curve. Tufts cast no shadows in any tile (off natively); the stand-in does cast its shadow.")
c = layouts["counts"]
h = layouts["height_only"]

# ---- the comparison sheet: 35.7 degrees, 1:1
BOX = (100, 150, 880, 620)                      # stand-in, patch and ruler at 1:1
rows = [[("reference, its grass at its own 1:1 (a crop)", ref.crop((760, 880, 1160, 1080))),
         ("reference crop enlarged 2 times", ref.crop((860, 930, 1100, 1060)).resize((480, 260), Image.LANCZOS))]]
for tag, what in (("patch", "UNIFORM scale 0.75 to 1.25"), ("patchh", "HEIGHT-ONLY scale 0.45 / 0.8 / 1.2, horizontal 0.7 to 1.2")):
    for kind, ground in (("e020", "vertex colours on plain soil CFB68C, E020 numbers"), ("clay", "plain grey, neutral light"),
                         ("e020_turf", "vertex colours on plain turf 7A8440 (colour ASSUMED), E020 numbers")):
        rows.append([("GU001 | %s | %s | hides %s of the ground" % (what, ground, cover["gu001", tag]), load("gu001", "%s_ref35_%s" % (tag, kind)).crop(BOX)),
                     ("GU002 | same places, yaws, scales, light and ground | hides %s" % cover["gu002", tag], load("gu002", "%s_ref35_%s" % (tag, kind)).crop(BOX))])
patch = row_sheet(rows, header=(
    "ENV-007 GU002 beside GU001 at gameplay scale, 35.7 degrees down, 1:1 pixels at 212 px per metre (the 1.35 m stand-in is 261 px tall, the reference's player 269 px). Blender (Cycles), NOT Godot.",
    "200 tufts on 2 m by 2 m = 50 per square metre: A %d, B %d, C %d, any yaw. Same places, variants and yaws in every tile. Ruler: 2.0 m, bands of 10 cm." % (c["a"], c["b"], c["c"]),
    "Rows 2 to 4: the uniform scale of GU001's study. Rows 5 to 7: the height-only test Codex asked for (height factor 0.45, 0.8 or 1.2 on %s places each). A plausible test, NOT the camp's native layout." % "/".join(str(v) for v in h["places_per_height_factor"].values()),
    blade_line,
    light_line,
    "Palette, pigment rule and material are GU001's. The hidden-ground share is printed for the record; it is not a goal of GU002.",
))
patch.save(os.path.join(D, "gu002_sheet_patch.png"), optimize=True)

# ---- support: low view at 1:1, and the height-only patch at twice the size
LOW = (100, 60, 1000, 400)
BOX2 = tuple(2 * v for v in (300, 200, 860, 560))
rows = []
for tag, what in (("patch", "UNIFORM scale"), ("patchh", "HEIGHT-ONLY scale")):
    for kind, ground in (("e020", "plain soil, E020 numbers"), ("clay", "plain grey, neutral light"), ("e020_turf", "plain turf (colour ASSUMED), E020 numbers")):
        rows.append([("GU001 | low view | %s | %s" % (what, ground), load("gu001", "%s_low_%s" % (tag, kind)).crop(LOW)),
                     ("GU002 | same places, light and ground", load("gu002", "%s_low_%s" % (tag, kind)).crop(LOW))])
rows.append([("GU001 | 35.7 degrees | HEIGHT-ONLY scale | plain soil, E020 numbers | rendered at 424 px per metre (2:1)", load("gu001", "patchh_ref35_e020_x2").crop(BOX2)),
             ("GU002 | same, 2:1", load("gu002", "patchh_ref35_e020_x2").crop(BOX2))])
support = row_sheet(rows, header=(
    "ENV-007 GU002 beside GU001, support views. Blender (Cycles), NOT Godot. The 1:1 gameplay read at 35.7 degrees is on gu002_sheet_patch.png; these tiles support it and do not replace it.",
    "Rows 1 to 6: the low view, 10 degrees down, 138.5 px per metre, 1:1. Last row: the height-only patch at 35.7 degrees rendered at twice the gameplay scale.",
    light_line,
))
support.save(os.path.join(D, "gu002_sheet_support.png"), optimize=True)

# ---- single tufts, GU001 above GU002, and the single blade
names = {"a": "A upright bundle", "b": "B open spread", "c": "C leaning sweep"}
old_check = json.load(open(os.path.join(D1, "check_gu001.json")))
rows = []
for v in "abc":
    for fam, chk in (("gu001", old_check), ("gu002", check)):
        f = chk["files"]["grass_tuft_%s_%s.glb" % (fam, v)]
        head = "%s %s: %d blades, %d triangles, %.1f cm high, %.1f by %.1f cm" % (
            fam.upper(), names[v], f["blades"]["count"], f["counts"]["triangles"], f["height_cm"],
            f["footprint_cm"]["x"], f["footprint_cm"]["z"])
        rows.append([(head + " | grey, front", scaled(load(fam, "tuft_%s_clay_front" % v), 480)),
                     ("grey, side (from +X)", scaled(load(fam, "tuft_%s_clay_side" % v), 480)),
                     ("grey, from above (front is down)", scaled(load(fam, "tuft_%s_clay_top" % v), 480)),
                     ("vertex colours, plain soil, 35.7 degrees down, E020 numbers", scaled(load(fam, "tuft_%s_ref35" % v), 480)),
                     ("vertex colours, plain soil, 10 degrees down, E020 numbers", scaled(load(fam, "tuft_%s_low" % v), 480))])
b1, b2 = table["variants"]["A"]["gu001"][0], table["variants"]["A"]["gu002"][0]
rows.append([("GU001 blade 0 of A, full width to the camera: %.1f cm long, %.2f cm wide" % (b1["length_cm"], b1["greatest_full_width_cm"]), load("gu001", "blade_a0_front")),
             ("GU002 blade 0 of A: %.1f cm long, %.2f cm wide" % (b2["length_cm"], b2["greatest_full_width_cm"]), load("gu002", "blade_a0_front")),
             ("GU001 blade 0 of A from the side: the bend", load("gu001", "blade_a0_side")),
             ("GU002 blade 0 of A from the side", load("gu002", "blade_a0_side"))])
tufts = row_sheet(rows, header=(
    "ENV-007 GU002 grass tufts beside GU001, one variant per pair of rows (GU001 above, GU002 below). Blender (Cycles) check renders of the delivered GLBs, NOT Godot. Each tile is 24 cm wide (2000 px per metre here). Ruler: 10 cm, bands of 1 cm.",
    "Grey tiles: plain grey material, white sun and white ambient. Colour tiles: the GLB's own linear vertex colours under the numbers Codex recorded for E020. ASSUMED: ambient colour c7d6cf, no tone curve.",
    "Last row: the first blade of variant A alone, 16 cm frame width (3750 px per metre), with a lying and a standing 10 cm ruler. The blade leans away from the camera in the first two tiles, so its length shows shortened there.",
    blade_line,
    "The tufts cast no shadows; they are shaded by their own normals only. This is a close-up; the gameplay-scale read is on gu002_sheet_patch.png.",
))
tufts.save(os.path.join(D, "gu002_sheet_tufts.png"), optimize=True)
print("wrote", [(n, Image.open(os.path.join(D, n)).size) for n in ("gu002_sheet_patch.png", "gu002_sheet_support.png", "gu002_sheet_tufts.png")])
print(json.dumps({k: (v["ground_hidden_share"], v["tuft_pixels_srgb"]["e020"]["mean"]) for k, v in metrics["frames"].items()}, indent=1))
