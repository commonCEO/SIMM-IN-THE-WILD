"""ENV-003 OB003 review sheets (Fable). Run from the repo root after render_oak_ob003.py and ob003_measure.py:

  python3 ob003_sheet.py <oak_ob003 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_oak_ob003.py and ob003_frame_layout.json) and
<oak_ob003 dir>/ob003_measurements.json. The approved reference is read from Codex's branch with `git cat-file` at run
time and is not stored here; crops of three painted oaks' feet appear inside the views sheet for comparison. Writes
three sheets into <oak_ob003 dir>:
  ob003_sheet_views.png  the comparison sheet: the painted oaks' feet beside OB002 (left) and OB003 (right) under one
                         camera in the native projection (warm, neutral, clay), the composition view, the reverse view
                         and the low view
  ob003_sheet_close.png  the lower 1.4 m of OB002 and OB003, wood only, at 300 px per metre on a flat grass stand-in:
                         native direction in clay, neutral and warm light, composition, reverse and low views; the
                         wood proof (foliage hidden, low view) of both
  ob003_sheet_bases.png  three OB003 bases turned by 0, 125 and 250 degrees on flat ground, 1.9 m apart, in four
                         views, against the same for OB002; a back row of five OB003 against five OB002
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import subprocess
import sys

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


layout = json.load(open(os.path.join(R, "ob003_frame_layout.json")))
SAMPLES = layout["samples"]
ms = json.load(open(os.path.join(D, "ob003_measurements.json")))
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)


def roots_line(key):
    m = ms[key]
    r = m["roots_at_0_03_m"]
    return ("%s: %d roots 3 cm above the ground, reaches %s m, angles to the next %s degrees; footprint at the ground "
            "%d piece(s), %.2f square metres; furthest wood below 1 m %.3f m; %d wood triangles."
            % (key.upper(), len(r), ", ".join("%.2f" % q["reach_m"] for q in r),
               ", ".join("%d" % q["angle_to_next_deg"] for q in r), m["footprint_at_0_00_m"]["pieces"],
               m["footprint_at_0_00_m"]["area_m2"], m["wood_max_radius_below_1_m"], m["wood_triangles"]))


# ---- views. The reference's own scale is about 212 px per metre; the crops are shown at a common height.
crops = [("reference, oak behind the workbench (upper right)", ref.crop((1340, 170, 1660, 400))),
         ("reference, left oak", ref.crop((80, 420, 400, 690))),
         ("reference, lower left foreground oak", ref.crop((0, 900, 300, 1240)))]
crops = [(lab, scaled(im, 300.0 / im.height)) for lab, im in crops]
views = row_sheet(
    [crops,
     [("OB002 (left) and OB003 (right), native projection (39.8 degrees down), approximate warm light", frame("pair_warm_native")),
      ("native projection, neutral light", frame("pair_color_native"))],
     [("native projection, clay", frame("pair_clay_native")),
      ("composition view (35.7 down, 12 degrees of yaw), approximate warm light", frame("pair_warm_comp"))],
     [("composition view, neutral light", frame("pair_color_comp")),
      ("composition view, clay", frame("pair_clay_comp"))],
     [("reverse view (39.8 down, from behind: OB003 now on the left), neutral", frame("pair_color_reverse")),
      ("reverse view, clay", frame("pair_clay_reverse"))],
     [("low view (from Godot (4, 4, 8) towards (0, 2.4, 0)), neutral", frame("pair_color_low")),
      ("low view, clay", frame("pair_clay_low"))]],
    ["ENV-003 OB003 beside OB002, unscaled, under one orthographic camera at 112.5 px per metre (the native camera's "
     "scale). OB002 stands at x -1.75 m and OB003 at +1.75 m. The figure is 1.40 m tall. Ruler 2.0 m, bands of 10 cm.",
     "OB003's foliage, fork and upper wood are OB002's (check_ob003.py: foliage_frozen and wood_kept); only the wood "
     "below about 1.2 m is new.",
     roots_line("ob002"), roots_line("ob003"),
     LIGHTS])
views.save(os.path.join(D, "ob003_sheet_views.png"))

# ---- close
pairs = [("native direction, clay", "close_clay_native"), ("native direction, neutral light", "close_color_native"),
         ("native direction, approximate warm light", "close_warm_native"), ("composition view, clay", "close_clay_comp"),
         ("composition view, neutral", "close_color_comp"), ("reverse view, clay", "close_clay_reverse"),
         ("reverse view, neutral", "close_color_reverse"), ("low view, clay", "close_clay_low"),
         ("low view, neutral", "close_color_low")]
rows = []
for i in range(0, len(pairs), 2):
    r = []
    for lab, nm in pairs[i:i + 2]:
        r += [("OB002, " + lab, scaled(frame(nm + "_ob2"), 0.75)), ("OB003, " + lab, scaled(frame(nm + "_ob3"), 0.75))]
    rows.append(r)
rows.append([("OB002's wood, foliage hidden, low view, 300 px per metre", frame("wood_clay_ob2")),
             ("OB003's wood, the same", frame("wood_clay_ob3"))])
close = row_sheet(
    rows,
    ["ENV-003 OB003 close: the lower 1.4 m of OB002 and OB003, wood only, at 300 px per metre (2.67 times the native "
     "scale; shown at 0.75), on a flat grass stand-in (6f7f3e, staging only, not in the model).",
     "Last row: the wood proof. The seam between OB002's kept wood and OB003's new lower wood lies from 0.92 m to "
     "about 1.39 m.",
     LIGHTS])
close.save(os.path.join(D, "ob003_sheet_close.png"))

# ---- bases and rows
bases = row_sheet(
    [[("OB003, three bases turned by 0, 125 and 250 degrees, 1.9 m apart, native direction, warm", frame("bases_warm_native_ob3"))],
     [("OB003, the same, neutral (shown at 0.6)", scaled(frame("bases_color_native_ob3"), 0.6)),
      ("OB003, clay (0.6)", scaled(frame("bases_clay_native_ob3"), 0.6))],
     [("OB003, composition view, neutral (0.6)", scaled(frame("bases_color_comp_ob3"), 0.6)),
      ("OB003, composition view, clay (0.6)", scaled(frame("bases_clay_comp_ob3"), 0.6))],
     [("OB003, reverse view, neutral (0.6)", scaled(frame("bases_color_reverse_ob3"), 0.6)),
      ("OB002, the same three turns, native direction, neutral (0.6)", scaled(frame("bases_color_native_ob2"), 0.6))],
     [("OB003, back row: five trees 3 m apart at yaws 0, 72, 144, 216 and 288 degrees with slot-like scales, native projection, warm (0.75)",
       scaled(frame("row_warm_native_ob3"), 0.75))],
     [("OB002, the same row, warm (0.75)", scaled(frame("row_warm_native_ob2"), 0.75))],
     [("OB003's row, clay (0.75)", scaled(frame("row_clay_native_ob3"), 0.75))]],
    ["ENV-003 OB003 repetition and contact. Rows 1 to 4: wood only, 200 px per metre, flat grass stand-in; one OB003 "
     "turned three ways, to show whether rotated copies read as different trees and whether every root meets the "
     "ground.",
     "Rows 5 to 7: the back row at 112.5 px per metre with foliage, OB003 against OB002 at the same transforms.",
     LIGHTS])
bases.save(os.path.join(D, "ob003_sheet_bases.png"))
print("sheets", views.size, close.size, bases.size)
