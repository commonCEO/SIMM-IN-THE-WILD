"""ENV-003 OP007 measures and review sheets (Fable). Run from the repo root after render_oak_op007.py and check_op007.py:

  python3 op007_sheet.py <oak_op007 dir> <frames dir>

Reads the frames of render_oak_op007.py and check_op007.json. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of it appear inside the sheets for comparison. Writes into
<oak_op007 dir>:
  op007_measures.json   the measures below
  op007_comparison.png  the comparison sheet: the reference reduced to about 112.5 px per metre, OP006 and OP007 in the
                        front view (Codex's playable projection, 112.5 px per metre) and in the 31 degree view, the
                        crown magnified three times beside the reference's oak, under neutral and approximate warm
                        light and in clay
  op007_views.png       OP006 against OP007 from behind and from below, colour and clay
  op007_close.png       the lowest front cluster and the left low cluster at 600 px per metre: front direction, leaf
                        profile from the left, from below; colour, approximate warm and clay
All frames are Blender renders under stand-in lights. None is a Godot frame.

Measures (reported, not ruled on):
  foliage colour   in the front and side31 colour and warm frames, the pixels the mask frame of the same tree marks
                   as foliage (leaves and volume), less 2 px at every edge; luminance 0.2126 r + 0.7152 g + 0.0722 b;
                   mean colour in a band of 6 points round each percentile; share over luminance 150 of 255
  fine contrast    mean absolute difference between a pixel's luminance and its 1.5 px Gaussian blur, inside the same
                   pixels: light changes smaller than a leaf at play size (the rows of scales Codex saw)
  broad light      standard deviation of the luminance blurred by 8 px, inside the same pixels: light that runs across
                   a spray or a cushion
                   The reference's oak is measured the same way as in op004_sheet.py (reduced from about 212 to 112.5
                   px per metre, leaf rule g > 0.93 r and g > 1.3 b). It is a painting with its own light, view and
                   softness: its numbers place OP006 and OP007, they are not a target.
  wood frames      wood_op006 against wood_op007 (the trunk alone with its bark): pixels that differ
  from the check   the mask figures (crown wood, see-through gaps, volume share), the tent gap, the clearance and the
                   triangle counts, copied from check_op007.json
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


def foliage_mask(tree, view):
    a = np.asarray(frame("mask_%s_%s" % (tree, view))).astype(int)
    s = np.sort(a, axis=2)
    coloured = (s[:, :, 2] - s[:, :, 1]) > 40
    arg = a.argmax(2)
    return erode(coloured & ((arg == 1) | (arg == 2)))


meas = {"method": "see op007_sheet.py", "foliage": {}}
for tree in ("op006", "op007"):
    for view in ("front", "side31"):
        m = foliage_mask(tree, view)
        for kind in ("color", "warm"):
            meas["foliage"]["%s, %s_%s" % (tree, kind, view)] = stats(frame("%s_%s_%s" % (tree, kind, view)), m)
FOOT, WIN = (213, 620), (-210, -490, 230, -140)
crop = ref.crop((max(0, FOOT[0] + WIN[0]), FOOT[1] + WIN[1], FOOT[0] + WIN[2], FOOT[1] + WIN[3]))
crop = crop.resize((round(crop.width * REFK), round(crop.height * REFK)), Image.LANCZOS)
ca = np.asarray(crop).astype(float)
rm = (ca[:, :, 1] > 0.93 * ca[:, :, 0]) & (ca[:, :, 1] > 1.3 * ca[:, :, 2]) & (ca.sum(2) > 60)
meas["foliage"]["reference oak, painting at 112.5 px per metre"] = stats(crop, erode(rm, 1))
w6, w7 = np.asarray(frame("wood_op006")).astype(int), np.asarray(frame("wood_op007")).astype(int)
diff = np.abs(w6 - w7)
meas["wood_frames"] = {"pixels": int(w6.shape[0] * w6.shape[1]), "pixels_that_differ": int((diff.max(2) > 0).sum()),
                       "largest_difference_of_255": int(diff.max())}
chk = json.load(open(os.path.join(D, "check_op007.json")))
det = lambda k: chk["rules"][k]["detail"]
meas["from_check_op007"] = {"masks": det("fork_seen")["masks"], "tent_gap_m": det("tent_gap")["least_screen_distance_m"],
                            "clearance": {k: det("clearance")[k] for k in ("op007", "op006", "corners_below_op006_local_floor")},
                            "bounds_growth_m": det("bounds")["growth_m"], "triangles": det("budget")["triangles"],
                            "op006_triangles": det("budget")["op006"], "leaves": det("leaves")["op007"]["leaves"],
                            "op006_leaves": det("leaves")["op006_18_triangle_leaves"]["leaves"],
                            "check_result": chk["result"]}
json.dump(meas, open(os.path.join(D, "op007_measures.json"), "w"), indent=1)

HDR = ["ENV-003 OP007 (new leaves on OP006's crown and wood) against OP006. Blender renders of the exported GLBs (96 samples, "
       "Standard view), not Godot frames.",
       "Same place, camera and light for both trees. Front: orthographic, 39.8 degrees down along Godot -Z, 112.5 px per metre "
       "(play size). 31 degree view: 35 degrees down, turned 31 degrees towards Godot +X.",
       "Stand-ins: check figures 1.40 m at contact, ridge tent 2.4 m wide (depth and height assumed), ruler 2.0 m. Neutral: white "
       "sun of strength pi from the native sun's direction, white ambient 0.5.",
       "Approximate warm: E054 sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi, sky gradient (assumed shape)."]
mag = lambda im: im.resize((im.width * 3, im.height * 3), Image.NEAREST)
# 1. comparison sheet
r_nat = ref.crop((0, 60, 1040, 840))
r_nat = r_nat.resize((round(r_nat.width * REFK), round(r_nat.height * REFK)), Image.LANCZOS)
s687 = ref.resize((round(ref.width * 0.687), round(ref.height * 0.687)), Image.LANCZOS)
BOX = (140, 160, 470, 340)
rows = [[("approved reference reduced to about 112.5 px per metre (crop 0,60 to 1040,840)", r_nat),
         ("OP006 colour, front view, play size, neutral light", frame("op006_color_front")),
         ("OP007 colour, the same", frame("op007_color_front"))],
        [("reference oak at OP003's crest height on screen (x0.687), lower left crown, magnified x3", mag(s687.crop((0, 120, 340, 310)))),
         ("OP006 colour, front frame px %d,%d to %d,%d magnified x3 (nearest)" % BOX, mag(frame("op006_color_front").crop(BOX))),
         ("OP007 colour, the same window x3", mag(frame("op007_color_front").crop(BOX)))],
        [("OP006 approximate warm, front", frame("op006_warm_front")), ("OP007 approximate warm, front", frame("op007_warm_front")),
         ("OP006 clay, front", frame("op006_clay_front")), ("OP007 clay, front", frame("op007_clay_front"))],
        [("OP006 warm, the crown window x3", mag(frame("op006_warm_front").crop(BOX))),
         ("OP007 warm, the same window x3", mag(frame("op007_warm_front").crop(BOX))),
         ("OP007 clay, the same window x3", mag(frame("op007_clay_front").crop(BOX)))],
        [("OP006 colour, 31 degree view", frame("op006_color_side31")), ("OP007 colour, 31 degree view", frame("op007_color_side31")),
         ("OP006 clay, 31 degree view", frame("op006_clay_side31")), ("OP007 clay, 31 degree view", frame("op007_clay_side31"))],
        [("OP006 approximate warm, 31 degree view", frame("op006_warm_side31")),
         ("OP007 approximate warm, 31 degree view", frame("op007_warm_side31"))]]
row_sheet(rows, HDR).save(os.path.join(D, "op007_comparison.png"))
# 2. from behind and from below
names = {"reverse": "from behind (39.8 degrees down)", "under": "from below (25 degrees up, front left, tree alone)"}
rows = []
for view in ("reverse", "under"):
    rows.append([("OP006 colour, %s" % names[view], frame("op006_color_%s" % view)), ("OP007 colour", frame("op007_color_%s" % view)),
                 ("OP006 clay", frame("op006_clay_%s" % view)), ("OP007 clay", frame("op007_clay_%s" % view))])
row_sheet(rows, HDR).save(os.path.join(D, "op007_views.png"))
# 3. close up at 600 px per metre
cn = {"front": "lowest front cluster, front direction", "profile": "the same cluster level from its left (leaf profile)",
      "left": "left low cluster, front direction", "under": "the front cluster from below (30 degrees up)"}
rows = []
for view in ("front", "profile", "left", "under"):
    rows.append([("OP006 colour, %s, 600 px per metre" % cn[view], frame("close_op006_color_%s" % view)),
                 ("OP007 colour", frame("close_op007_color_%s" % view)), ("OP007 approximate warm", frame("close_op007_warm_%s" % view)),
                 ("OP006 clay", frame("close_op006_clay_%s" % view)), ("OP007 clay", frame("close_op007_clay_%s" % view))])
row_sheet(rows, HDR).save(os.path.join(D, "op007_close.png"))
print("SHEETS written")
