"""ENV-003 OP004 measures and review sheets (Fable). Run from the repo root after render_oak_op004.py:

  python3 op004_sheet.py <oak_op004 dir> <frames dir>

Reads the frames of render_oak_op004.py, check_op004.json and ../oak_op003/check_op003.json. The approved reference
is read from Codex's branch with `git cat-file` at run time and is not stored here; crops of it appear inside the
sheets for comparison. Writes into <oak_op004 dir>:
  op004_measures.json        the measures below
  op004_comparison.png       the comparison sheet: the reference's oak, OP003 and OP004 in the native projection at
                             native size (112.5 px per metre), the lowest front groups magnified three times, and
                             both trees under the approximate warm light and in clay
  op004_views.png            OP003 against OP004 in the composition view, from behind and in the low view
  op004_close.png            the lowest front cluster at 600 px per metre: native direction and leaf profile
  op004_wood_clearance.png   OP003's and OP004's wood alone under one camera and their difference; the clearance frames
All frames are Blender renders under stand-in lights. None is a Godot frame.

Measures (reported, not ruled on):
  foliage colour   in the native colour and warm frames, the pixels the mask frame of the same tree marks as foliage,
                   less 2 px at every edge; luminance 0.2126 r + 0.7152 g + 0.0722 b; mean colour in a band of 6
                   points round each percentile; share over luminance 150 of 255
  fine contrast    mean absolute difference between a pixel's luminance and its 1.5 px Gaussian blur, inside the
                   same foliage pixels: the light changes smaller than a leaf at native size (what Codex read as OP002's scales)
  broad light      standard deviation of the luminance blurred by 8 px, inside the same pixels: light that runs
                   across a cushion or more
                   The reference's oak is measured the same way at 112.5 px per metre (reduced from about 212 px per
                   metre, OP002's colour comparison window, leaf rule g > 0.93 r and g > 1.3 b). It is a painting
                   with its own light, view and softness: its numbers place OP003 and OP004, they are not a target.
  wood frames      wood_op003 against wood_op004: pixels that differ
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


meas = {"method": "see op004_sheet.py", "foliage": {}}
for tree in ("op003", "op004"):
    mk = np.asarray(frame("mask_%s_native" % tree)).astype(int)
    leaf = erode((mk[:, :, 1] > 200) & (mk[:, :, 0] < 60) & (mk[:, :, 2] < 60))
    for kind in ("color", "warm"):
        meas["foliage"]["%s, %s_native" % (tree, kind)] = stats(frame("%s_%s_native" % (tree, kind)), leaf)
# the reference's oak at 112.5 px per metre (from about 212 px per metre), OP003's crown window, leaf rule
k = 112.5 / 212
FOOT, WIN = (213, 620), (-210, -490, 230, -140)
crop = ref.crop((FOOT[0] + WIN[0] if FOOT[0] + WIN[0] > 0 else 0, FOOT[1] + WIN[1], FOOT[0] + WIN[2], FOOT[1] + WIN[3]))
crop = crop.resize((round(crop.width * k), round(crop.height * k)), Image.LANCZOS)
ca = np.asarray(crop).astype(float)
rm = (ca[:, :, 1] > 0.93 * ca[:, :, 0]) & (ca[:, :, 1] > 1.3 * ca[:, :, 2]) & (ca.sum(2) > 60)
meas["foliage"]["reference oak, painting at 112.5 px per metre"] = stats(crop, erode(rm, 1))
w2, w3 = np.asarray(frame("wood_op003")).astype(int), np.asarray(frame("wood_op004")).astype(int)
diff = np.abs(w2 - w3)
meas["wood_frames"] = {"pixels": int(w2.shape[0] * w2.shape[1]), "pixels_that_differ": int((diff.max(2) > 0).sum()),
                       "largest_difference_of_255": int(diff.max())}
c3 = json.load(open(os.path.join(D, "check_op004.json")))
c2 = json.load(open(os.path.join(D, "..", "oak_op003", "check_op003.json")))
meas["envelope"] = {"op003": c2["rules"]["envelope"]["detail"], "op004": c3["rules"]["envelope"]["detail"]}
meas["tent_gap_m"] = {"op003": c2["rules"]["tent_gap"]["detail"]["least_screen_distance_foliage_to_tent_stand_in_m"],
                      "op004": c3["rules"]["tent_gap"]["detail"]["least_screen_distance_foliage_to_tent_stand_in_m"]}
meas["wood_seen"] = {"op003": c2["rules"]["wood_seen"]["detail"], "op004": c3["rules"]["wood_seen"]["detail"]}
meas["lowest_foliage_m"] = {"op003": c2["rules"]["clearance"]["detail"]["lowest_foliage_m"],
                            "op004": c3["rules"]["clearance"]["detail"]["lowest_foliage_m"]}
meas["triangles"] = {"op003": c2["rules"]["budget"]["detail"]["total"], "op004": c3["rules"]["budget"]["detail"]["total"]}
json.dump(meas, open(os.path.join(D, "op004_measures.json"), "w"), indent=1)

HDR = ["ENV-003 OP004 crown against OP003. Blender renders of the exported GLBs (96 samples, Standard view), not Godot frames.",
       "Same place, camera and light for both trees. Native: orthographic, 39.8 degrees down along Godot -Z, 112.5 px per metre. "
       "Stand-ins: check figures 1.40 m at contact, ridge tent 2.4 m wide (depth and height assumed), ruler 2.0 m.",
       "Neutral: white sun of strength pi from the native sun's direction, white ambient 0.5. Approximate warm: E054 sun ffe2b7 "
       "at 1.41 pi, fill ffdfb8 at 0.24 pi, sky gradient (assumed shape)."]
# 1. comparison sheet
REFK = 112.5 / 212
r_nat = ref.crop((0, 60, 1040, 840))
r_nat = r_nat.resize((round(r_nat.width * REFK), round(r_nat.height * REFK)), Image.LANCZOS)
s687 = ref.resize((round(ref.width * 0.687), round(ref.height * 0.687)), Image.LANCZOS)
BOX = (140, 150, 480, 340)
mag = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
rows = [[("approved reference reduced to about 112.5 px per metre (crop 0,60 to 1040,840)", r_nat),
         ("OP003 colour, native projection, neutral light", frame("op003_color_native")),
         ("OP004 colour, native projection, neutral light", frame("op004_color_native"))],
        [("reference oak at OP003's crest height on screen (x0.687), lower left crown, magnified x3", mag(s687.crop((0, 120, 340, 310)))),
         ("OP003, native frame px %d,%d to %d,%d magnified x3 (nearest)" % BOX, mag(frame("op003_color_native").crop(BOX))),
         ("OP004, the same window", mag(frame("op004_color_native").crop(BOX)))],
        [("OP003 approximate warm, native", frame("op003_warm_native")), ("OP004 approximate warm, native", frame("op004_warm_native")),
         ("OP003 clay, native", frame("op003_clay_native")), ("OP004 clay, native", frame("op004_clay_native"))],
        [("OP003 warm, lowest front groups x3", mag(frame("op003_warm_native").crop(BOX))),
         ("OP004 warm, the same window x3", mag(frame("op004_warm_native").crop(BOX))),
         ("OP004 clay, the same window x3", mag(frame("op004_clay_native").crop(BOX)))]]
row_sheet(rows, HDR).save(os.path.join(D, "op004_comparison.png"))
# 2. views
pairs = [("comp", "color"), ("comp", "clay"), ("comp", "warm"), ("reverse", "color"), ("reverse", "clay"), ("low", "color"), ("low", "clay")]
names = {"comp": "composition view (35.7 degrees down, 12 degrees yaw towards +X)", "reverse": "from behind (39.8 degrees down)",
         "low": "low view (10 degrees down)"}
rows, cur = [], []
for view, kind in pairs:
    cur += [("OP003 %s, %s" % (kind, names[view]), frame("op003_%s_%s" % (kind, view))), ("OP004 %s" % kind, frame("op004_%s_%s" % (kind, view)))]
    if len(cur) == 4:
        rows.append(cur)
        cur = []
if cur:
    rows.append(cur)
row_sheet(rows, HDR).save(os.path.join(D, "op004_views.png"))
# 3. close
rows = [[("OP003 colour, lowest front cluster, native direction, 600 px per metre", frame("close_op003_color_native")),
         ("OP004 colour", frame("close_op004_color_native")),
         ("OP003 warm", frame("close_op003_warm_native")), ("OP004 warm", frame("close_op004_warm_native"))],
        [("OP003 clay", frame("close_op003_clay_native")), ("OP004 clay", frame("close_op004_clay_native")),
         ("OP003 clay, leaf profile: level, from the cluster's left", frame("close_op003_clay_profile")),
         ("OP004 clay, leaf profile", frame("close_op004_clay_profile"))],
        [("OP003 colour, leaf profile", frame("close_op003_color_profile")), ("OP004 colour, leaf profile", frame("close_op004_color_profile")),
         ("OP003 warm, leaf profile", frame("close_op003_warm_profile")), ("OP004 warm, leaf profile", frame("close_op004_warm_profile"))]]
row_sheet(rows, HDR).save(os.path.join(D, "op004_close.png"))
# 4. wood and clearance
dimg = Image.fromarray(np.clip(diff * 16, 0, 255).astype(np.uint8))
wf = meas["wood_frames"]
rows = [[("OP003's wood alone, low direction, 300 px per metre", frame("wood_op003")), ("OP004's wood, the same camera", frame("wood_op004")),
         ("difference x16: %d of %d pixels differ" % (wf["pixels_that_differ"], wf["pixels"]), dimg)],
        [("OP004 clearance, level from the front: wood brown, leaves grey, check figure at contact", frame("clear_front")),
         ("OP004 clearance, level from the side", frame("clear_side"))]]
row_sheet(rows, HDR).save(os.path.join(D, "op004_wood_clearance.png"))
for kk, v in meas["foliage"].items():
    print(kk, v)
print("wood", meas["wood_frames"])
