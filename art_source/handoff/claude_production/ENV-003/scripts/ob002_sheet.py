"""ENV-003 OB002 review sheets (Fable). Run from the repo root after render_oak_ob002.py, ob002_overlap.py and
ob002_colour_compare.py:

  python3 ob002_sheet.py <oak_ob002 dir> <frames dir>

Reads <frames dir>/*.png (all 32 frames of render_oak_ob002.py and ob002_frame_layout.json),
<oak_ob002 dir>/overlap/ (ob002_overlap.py's report and ID renders) and <oak_ob002 dir>/colour_compare_ob002.json.
The approved reference is read from Codex's branch with `git cat-file` at run time and is not stored here; crops of
it appear inside the views sheet for comparison. Writes three sheets into <oak_ob002 dir>:
  ob002_sheet_overlap.png  OB001's overlap test with OP004 in the primary slot: OB001 as the two neighbours (left)
                           and OB002 (right), native projection (warm and clay), composition view (warm and clay),
                           and the ID renders the overlap numbers were counted on
  ob002_sheet_views.png    the comparison sheet: the reference's two background oaks beside OB001, OB002 and OP004
                           under one camera, in the native projection (warm, neutral, clay), the composition view,
                           the reverse view and the low view; the back row of five OB002 at five yaws beside
                           OB001's row
  ob002_sheet_detail.png   close: the lower front of OB001 and OB002 at 300 px per metre in clay, neutral and warm
                           light; the wood proof (foliage hidden) of both and their difference
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

D, R = sys.argv[1], sys.argv[2]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")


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


def frame(name):
    return Image.open(os.path.join(R, name + ".png")).convert("RGB")


def scaled(im, k):
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


layout = json.load(open(os.path.join(R, "ob002_frame_layout.json")))
SAMPLES = layout["samples"]
ov = json.load(open(os.path.join(D, "overlap", "overlap_ob002.json")))["views"]
cc = json.load(open(os.path.join(D, "colour_compare_ob002.json")))["leaf"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)


def ov_line(view):
    a, b = ov[view]["neighbours"]["ob001"], ov[view]["neighbours"]["ob002"]
    return ("%s camera: OP004's foliage still visible %.1f %% with OB001 and %.1f %% with OB002; its upper outline kept "
            "%.1f %% and %.1f %%; neighbours' visible area %.2f and %.2f square metres of screen."
            % (view.capitalize(), 100 * a["foliage_visible_share"], 100 * b["foliage_visible_share"],
               100 * a["outline_kept_share"], 100 * b["outline_kept_share"], a["neighbour_visible_m2"],
               b["neighbour_visible_m2"]))


# ---- the overlap test
ids = [("ID render, %s, %s as neighbours (OP004 foliage green, wood red, neighbours blue)" % (v, k.upper().replace("OB", "OB00")),
        scaled(Image.open(os.path.join(D, "overlap", "overlap_id_%s_%s.png" % (v, k))).convert("RGB"), 0.495))
       for v in ("native", "composition") for k in ("ob1", "ob2")]
ids = [(lab if i == 0 else lab.split(" (")[0], im) for i, (lab, im) in enumerate(ids)]
overlap = row_sheet(
    [[("OB001 as both neighbours, native projection (39.8 degrees down), approximate warm light", frame("overlap_warm_native_ob1")),
      ("OB002 as both neighbours, the same camera and light", frame("overlap_warm_native_ob2"))],
     [("OB001 as both neighbours, native projection, clay", frame("overlap_clay_native_ob1")),
      ("OB002 as both neighbours, native projection, clay", frame("overlap_clay_native_ob2"))],
     [("OB001 as both neighbours, composition view (35.7 degrees down, 12 degrees of yaw towards +X), warm", frame("overlap_warm_comp_ob1")),
      ("OB002 as both neighbours, composition view, warm", frame("overlap_warm_comp_ob2"))],
     [("OB001 as both neighbours, composition view, clay", frame("overlap_clay_comp_ob1")),
      ("OB002 as both neighbours, composition view, clay", frame("overlap_clay_comp_ob2"))],
     ids],
    ["ENV-003 OB002 background oak: OB001's overlap test with OP004 in the primary slot. OP004 stands at the origin "
     "(right, with the ruler); a near neighbour at Godot (-2.2, 0, -0.5) and a further one at (-2.7, 0, -2.5), at the "
     "same transforms as OB001's test (e0a3a98). Left column: both neighbours are OB001. Right column: both are OB002.",
     "Every frame is 1000 by 680 px at 112.5 px per metre, the native camera's scale. Ruler 2.0 m, bands of 10 cm.",
     ov_line("native"), ov_line("composition"),
     "Counted on ID renders at 225 px per metre (bottom row, reduced); see overlap/overlap_ob002.json. " + LIGHTS])
overlap.save(os.path.join(D, "ob002_sheet_overlap.png"))

# ---- views. The reference's own scale is 212 px per metre.
K = 112.5 / 212.0
ref_ur = scaled(ref.crop((1180, 0, 1780, 400)), K)
ref_ll = scaled(ref.crop((0, 620, 460, 1240)), K)


def leaf_line(who, key):
    r = cc[key]
    return "%s p50 %s, p90 %s, %.1f %% over luminance 150" % (who, r["p50"], r["p90"], 100 * r["share_luminance_over_150"])


views = row_sheet(
    [[("reference, upper right oak, at 112.5 px per metre", ref_ur),
      ("reference, lower left oak", ref_ll),
      ("OB001, OB002, OP004 (left to right), native projection, approximate warm light", frame("trio_warm_native"))],
     [("native projection, neutral light (shown at 0.75)", scaled(frame("trio_color_native"), 0.75)),
      ("native projection, clay (shown at 0.75)", scaled(frame("trio_clay_native"), 0.75))],
     [("composition view (35.7 down, 12 yaw), neutral light (shown at 0.75)", scaled(frame("trio_color_comp"), 0.75)),
      ("composition view, clay (shown at 0.75)", scaled(frame("trio_clay_comp"), 0.75))],
     [("reverse view (39.8 down, from behind: OP004 now on the left), neutral (0.75)", scaled(frame("trio_color_reverse"), 0.75)),
      ("reverse view, clay (shown at 0.75)", scaled(frame("trio_clay_reverse"), 0.75))],
     [("low view (10 degrees down), neutral light (shown at 0.75)", scaled(frame("trio_color_low"), 0.75)),
      ("low view, clay (shown at 0.75)", scaled(frame("trio_clay_low"), 0.75))],
     [("back row: five OB002 3 m apart at yaws 0, 72, 144, 216 and 288 degrees with slot-like scales, native projection, warm", frame("row_warm_native_ob2"))],
     [("the same row in clay", frame("row_clay_native_ob2"))],
     [("OB001's row at the same yaws and scales, warm, for comparison", frame("row_warm_native_ob1"))]],
    ["ENV-003 OB002 between OB001 (the background oak it would replace) and OP004 (the primary oak), unscaled, under "
     "one orthographic camera at 112.5 px per metre. The figure is 1.40 m tall. Ruler 2.0 m.",
     "Leaf colours in the warm native frame, by the packets' rule (colour_compare_ob002.json): "
     + "; ".join(leaf_line(w, k) for w, k in (("OB001", "ob001, trio_warm_native"), ("OB002", "ob002, trio_warm_native"),
                                             ("OP004", "op004, trio_warm_native"))) + ".",
     "The painting's oaks by the same rule: " + "; ".join(leaf_line(w, k) for w, k in (
         ("upper right", "reference, upper right oak"), ("lower left", "reference, lower left oak"))) + ".",
     "OB002's light is authored without a side, as OB001's: every tree of the row carries the same leaves, turned.",
     LIGHTS])
views.save(os.path.join(D, "ob002_sheet_views.png"))

# ---- detail
w1, w2 = frame("wood_clay_ob1"), frame("wood_clay_ob2")
diff = np.abs(np.asarray(w1).astype(int) - np.asarray(w2).astype(int)).max(2)
diff_im = Image.fromarray(np.where(diff > 0, 255, 40).astype(np.uint8)).convert("RGB")
detail = row_sheet(
    [[("OB001, the lower front at 300 px per metre, native direction, clay", frame("close_clay_ob1")),
      ("OB002, the same", frame("close_clay_ob2"))],
     [("OB001, neutral light", frame("close_color_ob1")),
      ("OB002, neutral light", frame("close_color_ob2"))],
     [("OB001, approximate warm light", frame("close_warm_ob1")),
      ("OB002, approximate warm light", frame("close_warm_ob2"))],
     [("OB001's wood, foliage hidden, low view, 300 px per metre", w1),
      ("OB002's wood, the same", w2),
      ("pixels that differ (white): %d of %d" % (int((diff > 0).sum()), diff.size), diff_im)]],
    ["ENV-003 OB002 close. Rows 1 to 3 are the stress case of a background oak at the frame's edge, enlarged 2.67 "
     "times over the native scale: OB001's five-cornered leaves (left) against OB002's rounded leaves on rounded "
     "groups (right).",
     "Row 4: the wood proof. OB002's trunk object is OB001's, appended unchanged; check_ob002.py compares the two "
     "GLBs' wood vertex by vertex and the bark image byte by byte.",
     LIGHTS])
detail.save(os.path.join(D, "ob002_sheet_detail.png"))
print("sheets", overlap.size, views.size, detail.size, "wood pixels differing", int((diff > 0).sum()))
