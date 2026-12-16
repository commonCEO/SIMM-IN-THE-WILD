"""ENV-003 OP006 measures and review sheets (Fable). Run from the repo root after render_oak_op006.py and check_op006.py:

  python3 op006_sheet.py <oak_op006 dir> <frames dir>

Reads the frames of render_oak_op006.py and check_op006.json. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of it appear inside the sheets for comparison. Writes into
<oak_op006 dir>:
  op006_measures.json        the measures below
  op006_comparison.png       the comparison sheet: the reference reduced to about 112.5 px per metre, OP005 and OP006
                             in the native projection without stand-ins, the trunk windows magnified three times,
                             both trees under the approximate warm light and in clay, and the composition view
  op006_views.png            OP005 against OP006 with the stand-ins: composition view, from behind and the low view
  op006_foot.png             the trunk and roots at 280 px per metre (shown at 210): native, composition, from behind
                             and low, in colour, warm light and clay
  op006_wood_clearance.png   both trees' wood alone under one camera and their difference by height; the clearance
                             frames; the leg and boot proxy at contact (ASSUMED sizes) for both trees
All frames are Blender renders under stand-in lights. None is a Godot frame.

Measures (reported, not ruled on):
  wood width on screen   copied from check_op006.json (reported): the width of the wood, in metres, along a row of
                         the native projection at a given height on the trunk
  wood colour            in the native colour and warm frames without stand-ins, the pixels the mask frame of the same
                         tree marks as wood, less 2 px at every edge and within 0.55 m of the trunk's column; luminance
                         0.2126 r + 0.7152 g + 0.0722 b; mean colour in a band of 6 points round each percentile;
                         fine contrast (mean absolute difference from a 1.5 px Gaussian blur) and broad light (standard
                         deviation after an 8 px blur)
                         The reference's trunk is measured the same way in the window x 170 to 235, y 490 to 580 of the
                         2048 by 1270 image (the painted bark between the lowest leaves and the root flare), reduced
                         from about 212 to 112.5 px per metre, bark rule r > g > b. It is a painting with its own
                         light, view and softness: its numbers place OP005 and OP006, they are not a target.
  wood frames            wood_op005 against wood_op006 (low direction, 300 px per metre): pixels that differ, by band
                         of 100 rows from the top of the frame; the frame's centre row is 1.28 m up the trunk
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
NAT = 112.5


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
    for q in (10, 25, 50, 75, 90):
        lo, hi = np.percentile(lum, max(q - 3, 0)), np.percentile(lum, min(q + 3, 100))
        c = px[(lum >= lo) & (lum <= hi)].mean(0)
        out["p%d" % q] = "%02X%02X%02X" % tuple(int(round(v)) for v in c)
    L = Image.fromarray(np.clip(a @ LUM, 0, 255).astype(np.uint8))
    fine = np.asarray(L.filter(ImageFilter.GaussianBlur(1.5))).astype(float)
    broad = np.asarray(L.filter(ImageFilter.GaussianBlur(8))).astype(float)
    lum_all = np.asarray(L).astype(float)
    out["fine_contrast"] = round(float(np.abs(lum_all - fine)[mask].mean()), 2)
    out["broad_light_sd"] = round(float(broad[mask].std()), 2)
    return out


chk = json.load(open(os.path.join(D, "check_op006.json")))
meas = {"method": "see op006_sheet.py", "wood_width_on_screen_m_at_height_m": chk["reported"]["wood_width_on_screen_m_at_height_m"],
        "wood_colour": {}}
trunk_px = {}
for tree in ("op005", "op006"):
    mk = np.asarray(frame("mask_%s_native" % tree)).astype(int)
    wood = (mk[:, :, 0] > 200) & (mk[:, :, 1] < 60) & (mk[:, :, 2] < 60)
    rows = np.where(wood.any(1))[0]
    foot = int(rows.max())
    # the trunk's column: the median wood column in the 40 rows above the root flare (0.6 to 1.0 m up on screen)
    band = wood[foot - 120:foot - 80]
    cx = int(np.median(np.where(band)[1]))
    trunk_px[tree] = (cx, foot)
    near = np.zeros_like(wood)
    near[:, max(0, cx - int(0.55 * NAT)):cx + int(0.55 * NAT)] = True
    sel = erode(wood) & near
    for kind in ("color", "warm"):
        meas["wood_colour"]["%s, %s_native_bare" % (tree, kind)] = stats(frame("%s_%s_native_bare" % (tree, kind)), sel)
    meas.setdefault("trunk_in_native_frame_px", {})[tree] = {"column": cx, "lowest_wood_row": foot}
RW = (170, 490, 235, 580)
rc = ref.crop(RW)
rc = rc.resize((round(rc.width * REFK), round(rc.height * REFK)), Image.LANCZOS)
ra = np.asarray(rc).astype(float)
rm = (ra[:, :, 0] > ra[:, :, 1]) & (ra[:, :, 1] > ra[:, :, 2])
meas["wood_colour"]["reference trunk, painting at 112.5 px per metre"] = stats(rc, erode(rm, 1))
w4, w5 = np.asarray(frame("wood_op005")).astype(int), np.asarray(frame("wood_op006")).astype(int)
diff = np.abs(w4 - w5)
dm = diff.max(2) > 0
meas["wood_frames"] = {"pixels": int(dm.size), "pixels_that_differ": int(dm.sum()),
                       "pixels_that_differ_by_100_rows_from_the_top": [int(dm[i:i + 100].sum()) for i in range(0, dm.shape[0], 100)],
                       "largest_difference_of_255": int(diff.max())}
for k in ("trunk", "roots", "clearance", "legs", "lower_wood", "grain", "fork", "wood_seen", "budget", "tuck", "ground_box", "toes",
          "roots_unequal", "no_belt"):
    det = chk["rules"][k]["detail"]
    meas.setdefault("check_summary", {})[k] = {"pass": chk["rules"][k]["pass"]}
meas["check_summary"]["result"] = chk["result"]
json.dump(meas, open(os.path.join(D, "op006_measures.json"), "w"), indent=1)

HDR = ["ENV-003 OP006 (middle trunk tucked in, roots shorter and lower) against OP005. Blender renders of the exported GLBs (96 samples, Standard view), not Godot frames.",
       "Same place, camera and light for both trees. Native: orthographic, 39.8 degrees down along Godot -Z, 112.5 px per metre. "
       "Stand-ins where shown: check figures 1.40 m at contact, ridge tent 2.4 m wide (depth and height assumed), ruler 2.0 m.",
       "Neutral: white sun of strength pi from the native sun's direction, white ambient 0.5. Approximate warm: E054 sun ffe2b7 "
       "at 1.41 pi, fill ffdfb8 at 0.24 pi, sky gradient (assumed shape)."]
mag = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
# 1. comparison sheet
r_nat = ref.crop((0, 60, 1040, 840))
r_nat = r_nat.resize((round(r_nat.width * REFK), round(r_nat.height * REFK)), Image.LANCZOS)
# trunk window: 1.6 m wide and 1.6 m tall on screen round the trunk's foot at 112.5 px per metre
FX, FY = round(213 * REFK), round(620 * REFK)
h_ = int(0.80 * NAT)
r_small = ref.resize((round(ref.width * REFK), round(ref.height * REFK)), Image.LANCZOS)
r_win = r_small.crop((FX - h_, FY - 2 * h_ + 20, FX + h_, FY + 20))


def tw(tree, kind):
    cx, foot = trunk_px[tree]
    return mag(frame("%s_%s_native_bare" % (tree, kind)).crop((cx - h_, foot - 2 * h_ + 20, cx + h_, foot + 20)))


rows = [[("approved reference reduced to about 112.5 px per metre (crop 0,60 to 1040,840)", r_nat),
         ("OP005 colour, native projection, neutral light, no stand-ins", frame("op005_color_native_bare")),
         ("OP006 colour, the same", frame("op006_color_native_bare"))],
        [("reference oak's trunk and roots at 112.5 px per metre, 1.6 by 1.6 m window, x3", mag(r_win)),
         ("OP005 colour, the same window round its foot, x3", tw("op005", "color")),
         ("OP006 colour, x3", tw("op006", "color"))],
        [("OP005 approximate warm, x3", tw("op005", "warm")), ("OP006 approximate warm, x3", tw("op006", "warm")),
         ("OP006 clay, x3", tw("op006", "clay"))],
        [("OP005 approximate warm, native, no stand-ins", frame("op005_warm_native_bare")),
         ("OP006 approximate warm, native", frame("op006_warm_native_bare")),
         ("OP005 clay, native", frame("op005_clay_native_bare")), ("OP006 clay, native", frame("op006_clay_native_bare"))],
        [("OP005 colour, composition view (35.7 degrees down, 12 degrees yaw), no stand-ins", frame("op005_color_comp_bare")),
         ("OP006 colour, composition view", frame("op006_color_comp_bare")),
         ("OP005 clay, composition view", frame("op005_clay_comp_bare")), ("OP006 clay, composition view", frame("op006_clay_comp_bare"))]]
row_sheet(rows, HDR).save(os.path.join(D, "op006_comparison.png"))
# 2. views with the stand-ins
pairs = [("native", "color"), ("comp", "color"), ("comp", "clay"), ("comp", "warm"), ("reverse", "color"), ("reverse", "clay"),
         ("low", "color"), ("low", "clay")]
names = {"native": "native projection", "comp": "composition view (35.7 degrees down, 12 degrees yaw towards +X)",
         "reverse": "from behind (39.8 degrees down)", "low": "low view (10 degrees down)"}
rows, cur = [], []
for view, kind in pairs:
    cur += [("OP005 %s, %s" % (kind, names[view]), frame("op005_%s_%s" % (kind, view))), ("OP006 %s" % kind, frame("op006_%s_%s" % (kind, view)))]
    if len(cur) == 4:
        rows.append(cur)
        cur = []
if cur:
    rows.append(cur)
row_sheet(rows, HDR).save(os.path.join(D, "op006_views.png"))
# 3. foot close-ups at 280 px per metre, shown at 210
small = lambda im: im.resize((480, 480), Image.LANCZOS)
FJ = [("native", "color"), ("native", "warm"), ("native", "clay"), ("comp", "color"), ("comp", "warm"), ("comp", "clay"),
      ("reverse", "color"), ("reverse", "clay"), ("low", "color"), ("low", "clay")]
rows, cur = [], []
for view, kind in FJ:
    cur += [("OP005 %s, %s" % (kind, view), small(frame("foot_op005_%s_%s" % (kind, view)))),
            ("OP006 %s, %s" % (kind, view), small(frame("foot_op006_%s_%s" % (kind, view))))]
    if len(cur) == 4:
        rows.append(cur)
        cur = []
if cur:
    rows.append(cur)
row_sheet(rows, HDR[:1] + ["Trunk and roots, the whole tree, no stand-ins; rendered at 280 px per metre (renders/foot_*), shown here at 210 px per metre."]
          ).save(os.path.join(D, "op006_foot.png"))
# 4. wood, clearance and legs
dimg = Image.fromarray(np.clip(diff * 16, 0, 255).astype(np.uint8))
wf = meas["wood_frames"]
cc, lg, tk = chk["rules"]["clearance"]["detail"], chk["rules"]["legs"]["detail"], chk["rules"]["tuck"]["detail"]
rows = [[("OP005's wood alone, low direction, 300 px per metre", frame("wood_op005")), ("OP006's wood, the same camera", frame("wood_op006")),
         ("difference x16: %d of %d pixels differ" % (wf["pixels_that_differ"], wf["pixels"]), dimg),
         ("OP005's wood, native direction", frame("wood_op005_native")), ("OP006's wood, native direction", frame("wood_op006_native"))],
        [("OP006 clearance, level from the front: wood brown, leaves grey, check figure at contact; largest wood radius "
          "0.42 to 0.66 m: %.4f m (limit 0.264), 1.14 to 1.24 m: %.4f m (limit 0.257)"
          % (tk["max_radius_0_42_to_0_66_m"], tk["max_radius_1_14_to_1_24_m"]), frame("clear_front")),
         ("OP006 clearance, level from the side", frame("clear_side"))],
        [("OP005 legs and boots (ASSUMED proxy) at contact, front: %d wood samples in the leg zone" % lg["op005"]["wood_samples_in_the_leg_zone"],
          frame("legs_op005_front")),
         ("OP006, the same: %d samples; highest wood where a boot reaches %.3f m" % (lg["wood_samples_in_the_leg_zone"], lg["highest_wood_where_a_boot_reaches_m"]),
          frame("legs_op006_front"))],
        [("OP005 legs and boots, side", frame("legs_op005_side")), ("OP006 legs and boots, side", frame("legs_op006_side"))]]
row_sheet(rows, HDR).save(os.path.join(D, "op006_wood_clearance.png"))
for kk, v in meas["wood_colour"].items():
    print(kk, v)
print("wood", meas["wood_frames"])
