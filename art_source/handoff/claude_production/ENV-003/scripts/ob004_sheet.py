"""ENV-003 OB004 measures and review sheets (Fable). Run from the repo root after render_oak_ob004.py and check_ob004.py:

  python3 ob004_sheet.py <oak_ob004 dir> <frames dir>

Reads the frames of render_oak_ob004.py and check_ob004.json. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; a crop of its background oaks (upper right, x 1180 to 1780, y 0 to
400, reduced from about 212 to 112.5 px per metre, as ob002_sheet.py) appears inside the comparison sheet. Writes into
<oak_ob004 dir>:
  ob004_measures.json   the measures below
  ob004_comparison.png  the comparison sheet: OB003 and OB004 at play scale (112.5 px per metre) in the native, 31
                        degree, reverse and low views, neutral colour and approximate warm, with OP007 alongside in the
                        native and 31 degree views and the painted background oaks
  ob004_clay.png        the same four views in clay
  ob004_yaw.png         OB003 and OB004 turned every 45 degrees at 39.8 degrees down: colour and masks (wood red,
                        leaves green, bare supporting volume blue)
  ob004_close.png       the cluster low_a at 300 px per metre, native and low, colour, warm and clay, with OP007's
                        front_left cluster at the same scale
All frames are Blender renders under stand-in lights. None is a Godot frame.

Measures (reported, not ruled on), as op007_sheet.py:
  foliage colour   in each yaw colour frame and the native colour and warm frames, the pixels the yaw mask of the same
                   tree and view marks as foliage (leaves and volume), less 2 px at every edge; luminance 0.2126 r +
                   0.7152 g + 0.0722 b; mean colour in a band of 6 points round each percentile; share over luminance
                   150 of 255
  fine contrast    mean absolute difference between a pixel's luminance and its 1.5 px Gaussian blur, inside the same
                   pixels: light changes smaller than a leaf at play size (the coins Codex saw)
  broad light      standard deviation of the luminance blurred by 8 px, inside the same pixels
  from the check   silhouette overlap, see-through gaps and volume share by yaw, bounds, clearance and counts
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D, R = sys.argv[1], sys.argv[2]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
LUM = np.array([0.2126, 0.7152, 0.0722])
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
REFK = 112.5 / 212


def frame(name):
    return Image.open(os.path.join(R, name + ".png")).convert("RGB")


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


def erode(m, n=2):
    for _ in range(n):
        e = m.copy()
        e[1:, :] &= m[:-1, :]
        e[:-1, :] &= m[1:, :]
        e[:, 1:] &= m[:, :-1]
        e[:, :-1] &= m[:, 1:]
        e[0, :] = e[-1, :] = e[:, 0] = e[:, -1] = False
        m = e
    return m


def stats(im, mask):
    a = np.asarray(im).astype(float)
    px = a[mask]
    lum = px @ LUM
    out = {"pixels": int(mask.sum())}
    for q in (25, 50, 75, 90, 97):
        lo, hi = np.percentile(lum, max(q - 3, 0)), np.percentile(lum, min(q + 3, 100))
        c = px[(lum >= lo) & (lum <= hi)].mean(0)
        out["p%d" % q] = "%02X%02X%02X" % tuple(int(round(v)) for v in c)
    out["share_luminance_over_150"] = round(float((lum > 150).mean()), 4)
    L = Image.fromarray(np.clip(a @ LUM, 0, 255).astype(np.uint8))
    fine = np.asarray(L.filter(ImageFilter.GaussianBlur(1.5))).astype(float)
    broad = np.asarray(L.filter(ImageFilter.GaussianBlur(8))).astype(float)
    lum_all = np.asarray(L).astype(float)
    out["fine_contrast"] = round(float(np.abs(lum_all - fine)[mask].mean()), 2)
    out["broad_light_sd"] = round(float(broad[mask].std()), 2)
    return out



OUT, R = sys.argv[1], sys.argv[2]
BG, FG, LBL = (24, 24, 24), (225, 225, 225), 16


def scaled(im, k):
    return im.resize((max(1, int(round(im.width * k))), max(1, int(round(im.height * k)))), Image.LANCZOS)


def mask_of(tree, yaw):
    a = np.asarray(Image.open(os.path.join(R, "yaw_%s_mask_%03d.png" % (tree, yaw))).convert("RGB")).astype(int)
    s = np.sort(a, axis=2)
    col = (s[:, :, 2] - s[:, :, 1]) > 40
    arg = a.argmax(2)
    return erode(col & (arg >= 1))


chk = json.load(open(os.path.join(OUT, "check_ob004.json")))
meas = {"note": "Blender renders under stand-in lights; reported, not ruled on", "yaw": {}, "native": {}}
for tree in ("ob003", "ob004"):
    for yaw in range(0, 360, 45):
        meas["yaw"].setdefault("%03d" % yaw, {})[tree] = stats(frame("yaw_%s_color_%03d" % (tree, yaw)), mask_of(tree, yaw))
    for kind in ("color", "warm"):
        meas["native"].setdefault(kind, {})[tree] = stats(frame("%s_%s_native" % (tree, kind)), mask_of(tree, 0))
for key in ("fine_contrast", "broad_light_sd", "share_luminance_over_150"):
    meas.setdefault("mean_over_eight_yaws", {})[key] = {
        t: round(float(np.mean([meas["yaw"][y][t][key] for y in meas["yaw"]])), 4) for t in ("ob003", "ob004")}
rr = ref.crop((1180, 0, 1780, 400))
rm = np.asarray(rr).astype(float)
leafm = erode((rm[:, :, 1] > 0.93 * rm[:, :, 0]) & (rm[:, :, 1] > 1.3 * rm[:, :, 2]))
meas["reference_background_oaks_at_own_scale"] = stats(rr, leafm)
meas["reference_note"] = ("the painting's upper right background oaks (x 1180 to 1780, y 0 to 400), leaf rule g > 0.93 r and "
                          "g > 1.3 b, at the painting's own scale (about 212 px per metre): it places OB003 and OB004, it "
                          "is not a target")
R_ = chk["rules"]
meas["from_check"] = {k: R_[k]["detail"] for k in ("silhouette", "openings", "bare_volume", "envelope")}
meas["from_check"]["clearance"] = {k: R_["clearance"]["detail"][k] for k in ("corners_below_ob003_local_floor",
                                   "corners_above_ob003_local_top", "lowest_foliage_m")}
meas["from_check"]["budget"] = R_["budget"]["detail"]["triangles"]
meas["from_check"]["leaves"] = {k: R_["leaves"]["detail"][k] for k in ("leaves", "calm", "turned", "with_underside")}
json.dump(meas, open(os.path.join(OUT, "ob004_measures.json"), "w"), indent=1)

ref_bg = scaled(rr, REFK)
VIEWS = ("native", "side31", "reverse", "low")
NAMES = {"native": "native 39.8 down", "side31": "31 degree view", "reverse": "reverse", "low": "low, 10 down"}
rows = []
for kind in ("color", "warm"):
    r = []
    for v in VIEWS:
        r += [("OB003 %s %s" % (NAMES[v], kind), frame("ob003_%s_%s" % (kind, v))),
              ("OB004 %s %s" % (NAMES[v], kind), frame("ob004_%s_%s" % (kind, v)))]
    rows.append(r[:4] + [("OP007 native %s" % kind, frame("op007_%s_native" % kind)),
                         ("OP007 31 degree %s" % kind, frame("op007_%s_side31" % kind))])
    rows.append(r[4:])
rows.append([("reference, background oaks upper right, at about 112.5 px per metre", ref_bg)])
row_sheet(rows, ("OB004 against OB003 at play scale, 112.5 px per metre, Blender Cycles under stand-in lights (not Godot). "
                 "OP007 alongside at the same scale. The reference crop is read from Codex's branch at run time.",)
          ).save(os.path.join(OUT, "ob004_comparison.png"), optimize=True)
row_sheet([[("OB003 %s clay" % NAMES[v], frame("ob003_clay_%s" % v)), ("OB004 %s clay" % NAMES[v], frame("ob004_clay_%s" % v))]
           for v in VIEWS[:2]] + [[("OB003 %s clay" % NAMES[v], frame("ob003_clay_%s" % v)),
                                   ("OB004 %s clay" % NAMES[v], frame("ob004_clay_%s" % v))] for v in VIEWS[2:]],
          ("OB003 and OB004 in clay at 112.5 px per metre.",)).save(os.path.join(OUT, "ob004_clay.png"), optimize=True)
half = lambda im: scaled(im, 0.5)
rows = []
for tree in ("ob003", "ob004"):
    for kind in ("color", "mask"):
        rows.append([("%s %s yaw %d" % (tree.upper(), kind, y), half(frame("yaw_%s_%s_%03d" % (tree, kind, y))))
                     for y in range(0, 360, 45)])
row_sheet(rows, ("OB003 and OB004 turned every 45 degrees, 39.8 degrees down, 112.5 px per metre shown at half size. "
                 "Masks: wood red, leaves green, bare supporting volume blue.",)).save(os.path.join(OUT, "ob004_yaw.png"), optimize=True)
rows = []
for v in ("native", "low"):
    for kind in ("color", "warm", "clay"):
        rows.append([("OB003 low_a %s %s" % (v, kind), frame("close_ob003_%s_%s" % (kind, v))),
                     ("OB004 low_a %s %s" % (v, kind), frame("close_ob004_%s_%s" % (kind, v)))]
                    + ([("OP007 front_left native %s" % kind, frame("close_op007_%s_native" % kind))]
                       if v == "native" and kind != "clay" else []))
row_sheet(rows, ("The cluster low_a at 300 px per metre; OP007's front_left cluster at the same scale.",)
          ).save(os.path.join(OUT, "ob004_close.png"), optimize=True)
print("SHEETS written")
