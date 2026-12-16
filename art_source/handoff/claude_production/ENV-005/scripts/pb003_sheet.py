"""ENV-005 PB003 review sheets (Fable). Run from the repo root after render_pine_pb003.py, check_pb003.py and
pb003_colour_compare.py:

  python3 pb003_sheet.py <pine_pb003 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_pine_pb003.py and pb003_frame_layout.json),
<pine_pb003 dir>/check_pb003.json, colour_compare_pb003.json and pine_pb003_build_info.json, and PB002's
check_pb002.json in ../pine_pb002 for PB002's counts. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of its mid-right pine appear inside the sheets for
comparison.
Writes three sheets into <pine_pb003 dir>:
  pb003_sheet_compare.png  the comparison sheet: PB002 and PB003 at the four test transforms in the native
                           projection at 112.5 px per metre, warm, clay and as black shapes; the unscaled pair
                           (PB002 left, PB003 right) in the native projection and at 35.7 degrees down with yaw 12,
                           warm and clay; the painted pine
  pb003_sheet_low.png      the unscaled pair at 9 and 19 degrees down, yaw +45 and -45, warm and clay
  pb003_sheet_detail.png   close up at 225 px per metre: each tree alone from the native direction and from the
                           other side, and from 9 degrees down at yaw 45 and 225 for the undersides, warm and clay;
                           PB003's top at 600 px per metre beside the painted top
All frames are Blender renders under stand-in lights. None is a Godot frame. No frame has a figure or ruler.
pb002_sheet.py's layout and text, with the frames Codex asked for at 86aea9c.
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
# The painted pine stands about 512 px tall (crest near y 88, foot near y 600 of the 2048 by 1270 image).
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PB002 and PB003.
REF_PPM = 512 / 2.95
REF_TREE = (1560, 60, 2000, 640)
REF_TOP = (1706, 70, 1868, 221)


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


def scaled(im, k, how=Image.LANCZOS):
    return im.resize((round(im.width * k), round(im.height * k)), how)


layout = json.load(open(os.path.join(R, "pb003_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pb003.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pb003.json")))
info = json.load(open(os.path.join(D, "pine_pb003_build_info.json")))
chk2 = json.load(open(os.path.join(D, "..", "pine_pb002", "check_pb002.json")))
if not (chk["sha256"] == layout["glb_sha256"]["pb003"] == cc["glb_sha256"]["pb003"]):
    raise SystemExit("the check, the frames and the colour comparison are not of one GLB")
if not (chk2["sha256"] == chk["revised_tree_sha256"] == layout["glb_sha256"]["pb002"] == cc["glb_sha256"]["pb002"]):
    raise SystemExit("the check, the frames and the colour comparison did not use the PB002 beside this packet")
Q, rep = {k: v["detail"] for k, v in chk["rules"].items()}, chk["reported"]
Q2 = {k: v["detail"] for k, v in chk2["rules"].items()}
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Approximate warm: sun ffe2b7 at 1.41 pi "
          "from the native sun's direction, fill ffdfb8 at 0.24 pi and a sky gradient of the native colours; assumed, "
          "not Godot. Clay: white sun of strength pi from the same direction, white ambient 0.5. The sun does not "
          "turn with the camera." % SAMPLES)
TESTS = [dict(t, scale=round(t["godot_scale"][0] / 1.13, 2)) for t in layout["test_transforms"]]
OV = "over_luminance_120_percent"


def whole(d):
    return "p50 %s, p90 %s, %.1f %% over luminance 120" % (d["p50"], d["p90"], d[OV])


def tests_line():
    return "; ".join("t%d yaw %.2f rad, scale (1.13, 0.97, 1.13) times %.2f" % (i + 1, t["yaw_rad"], t["scale"])
                     for i, t in enumerate(TESTS))


warm = cc["frames"]["pair_warm_native"]
f_b, f_p = cc["frames"]["four_warm_pb003"], cc["frames"]["four_warm_pb002"]
sz, rg, sp, sp2, sh = Q["size"], Q["no_rings"], Q["sprays"]["pb003"], Q["sprays"]["pb002"], Q["no_shelves"]
ys, ys2 = Q["all_sides"]["yaws"], Q2["all_sides"]["yaws"]
holes = [y["hole_px_total"] for y in ys]
holes2 = [sum(y["hole_sizes_px"]) for y in ys2]
core = sh["round_the_axis"][0]
seen = [q["seen_share"] for q in sh["core_seen"]]
seen2 = [q["seen_share"] for q in sh["pb002_round_the_axis_seen"]]

# ---- the comparison sheet
compare = row_sheet(
    [[("PB002 at the four test transforms t1 to t4, native projection (39.8 degrees down), approximate warm light", frame("four_warm_pb002")),
      ("PB003 at the same four transforms, the same camera and light", frame("four_warm_pb003"))],
     [("PB002, clay", frame("four_clay_pb002")),
      ("PB003, clay", frame("four_clay_pb003"))],
     [("PB002, black shapes at gameplay size", frame("mask_four_pb002")),
      ("PB003, black shapes at gameplay size", frame("mask_four_pb003"))],
     [("PB002 (left) and PB003 (right), unscaled and unturned, native projection, approximate warm light", frame("pair_warm_native")),
      ("the same, clay", frame("pair_clay_native")),
      ("the same, black shapes", frame("mask_native"))],
     [("the pair at 35.7 degrees down, yaw 12, approximate warm light", frame("pair_warm_comp")),
      ("the same, clay", frame("pair_clay_comp")),
      ("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE))]],
    ["ENV-005 PB003 framing pine beside PB002 under one orthographic camera at 112.5 px per metre, the native "
     "camera's scale, and one sun. Rows 1 to 3: the four test transforms, 2.9 m apart: " + tests_line() + ".",
     "Rows 4 and 5: both trees unscaled and unturned, 3.3 m apart along the camera's right, so both are seen from the "
     "same side. No figure or ruler.",
     "PB003: %s triangles, crown %.2f by %.2f m across, top %.2f m, lowest foliage %.3f m. PB002: %s triangles, lowest "
     "foliage %.3f m."
     % (format(Q["budget"]["total"], ","), sz["crown_across_m"][0], sz["crown_across_m"][1], sz["top_m"],
        rep["lowest_foliage_m"]["pb003"], format(Q2["budget"]["total"], ","), rep["lowest_foliage_m"]["pb002"]),
     "Sprays (rule sprays): PB003 %d pieces below 2.60 m, PB002 %d. Reach in plan, median: PB003 %.3f m, PB002 %.3f m. "
     "Droop, median: PB003 %.3f m, PB002 %.3f m. Across, greatest: PB003 %.2f m, PB002 %.2f m."
     % (sp["pieces"], sp2["pieces"], sp["plan_reach_median_m"], sp2["plan_reach_median_m"], sp["droop_median_m"],
        sp2["droop_median_m"], sp["across_greatest_m"], sp2["across_greatest_m"]),
     "No shelves (rule no_shelves): one piece round the axis, the core, %.2f to %.2f m high, at most %.3f m out of the "
     "trunk (%.3f m under 1.00 m). PB002 had its sleeve and five liners, the liners %.2f to %.2f m out."
     % (core["from_m"], core["to_m"], core["furthest_out_of_the_trunk_under_2_62_m"],
        sh["core_furthest_out_under_1.00_m"],
        min(q["furthest_out_of_the_trunk_under_2_62_m"] for q in sh["pb002_pieces_round_the_axis"][:5]),
        max(q["furthest_out_of_the_trunk_under_2_62_m"] for q in sh["pb002_pieces_round_the_axis"][:5])),
     "Holes from eight yaws in the native projection (rule all_sides), px at 225 px per metre: PB003 %d to %d, PB002 "
     "%d to %d. No rings: mean correlation PB003 %.3f, PP001 %.3f."
     % (min(holes), max(holes), min(holes2), max(holes2), rg["pb003"]["mean_correlation"], rg["pp001"]["mean_correlation"]),
     "Needle colours of the whole crown in the warm frames (colour_compare_pb003.json). Painted pine's window: "
     + whole(cc["reference"]["needles"]) + ". Unscaled pair: PB002 " + whole(warm["pb002"]["needles_whole_crown"])
     + "; PB003 " + whole(warm["pb003"]["needles_whole_crown"]) + ".",
     "Over luminance 120 across the four test transforms: PB003 %.1f to %.1f %%, PB002 %.1f to %.1f %%."
     % (f_b["spread_over_the_four"][OV][0], f_b["spread_over_the_four"][OV][1],
        f_p["spread_over_the_four"][OV][0], f_p["spread_over_the_four"][OV][1]),
     LIGHTS])
compare.save(os.path.join(D, "pb003_sheet_compare.png"))

# ---- low views
low = row_sheet(
    [[("PB002 (left) and PB003 (right), 9 degrees down, yaw +45, approximate warm light", frame("pair_warm_d9_y45")),
      ("the same, clay", frame("pair_clay_d9_y45"))],
     [("9 degrees down, yaw -45, warm", frame("pair_warm_d9_y-45")),
      ("the same, clay", frame("pair_clay_d9_y-45"))],
     [("19 degrees down, yaw +45, warm", frame("pair_warm_d19_y45")),
      ("the same, clay", frame("pair_clay_d19_y45"))],
     [("19 degrees down, yaw -45, warm", frame("pair_warm_d19_y-45")),
      ("the same, clay", frame("pair_clay_d19_y-45"))]],
    ["ENV-005 PB003 low views: PB002 left and PB003 right, unscaled and unturned, 3.3 m apart along the camera's "
     "right, 112.5 px per metre. Yaw turns the camera from Godot +Z towards +X.",
     "PB003's core (the dark upright piece round the trunk) is the nearest surface on %.1f to %.1f %% of the crown's "
     "pixels from 9 and 19 degrees down; PB002's sleeve and liners on %.1f to %.1f %% (rule no_shelves, reported)."
     % (100 * min(seen[8:]), 100 * max(seen[8:]), 100 * min(seen2[8:]), 100 * max(seen2[8:])),
     LIGHTS])
low.save(os.path.join(D, "pb003_sheet_low.png"))

# ---- detail
ref225 = scaled(ref.crop(REF_TREE), 225 / REF_PPM)
ref600 = scaled(ref.crop(REF_TOP), 600 / REF_PPM)
detail = row_sheet(
    [[("PB002, native direction, 225 px per metre, warm", frame("close_warm_pb002_front")),
      ("PB003, native direction", frame("close_warm_pb003_front")),
      ("PB002 from the other side (yaw 180)", frame("close_warm_pb002_back")),
      ("PB003 from the other side", frame("close_warm_pb003_back"))],
     [("PB002, native direction, clay", frame("close_clay_pb002_front")),
      ("PB003", frame("close_clay_pb003_front")),
      ("PB002, other side", frame("close_clay_pb002_back")),
      ("PB003, other side", frame("close_clay_pb003_back"))],
     [("PB002, 9 degrees down, yaw 45, warm: the undersides", frame("under_warm_pb002_y45")),
      ("PB003", frame("under_warm_pb003_y45")),
      ("PB002, 9 degrees down, yaw 225", frame("under_warm_pb002_y225")),
      ("PB003", frame("under_warm_pb003_y225"))],
     [("PB002, 9 degrees down, yaw 45, clay", frame("under_clay_pb002_y45")),
      ("PB003", frame("under_clay_pb003_y45")),
      ("PB002, yaw 225", frame("under_clay_pb002_y225")),
      ("PB003", frame("under_clay_pb003_y225"))],
     [("PB003's top at 600 px per metre, warm", frame("top_warm_pb003")),
      ("the same, clay", frame("top_clay_pb003")),
      ("reference: the painted top at 600 px per metre", ref600),
      ("reference: the painted pine at 225 px per metre", ref225)]],
    ["ENV-005 PB003 close up: each tree alone at the origin, unscaled, at 225 px per metre, twice the native camera's "
     "scale. Rows 1 and 2: from the native direction and from the other side. Rows 3 and 4: from 9 degrees down at "
     "yaw 45 and 225, for the undersides. Row 5: the top, and the painted pine.",
     "Sprays: PB003 %d sprays in %d boughs (inner %d, middle %d, outer %d), 3 to 6 knobs at each round end; %d turn "
     "their ends up 18 to 30 degrees. Ends read along their own direction: roundness median PB003 %.2f, PB002 %.2f."
     % (info["sprays"], info["boughs"], info["sprays_per_row"]["inner"], info["sprays_per_row"]["mid"],
        info["sprays_per_row"]["outer"], info["sprays_turned_up"], sp["roundness_median"], sp2["roundness_median"]),
     "The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its boughs, top and "
     "colours, not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pb003_sheet_detail.png"))
print("sheets", compare.size, low.size, detail.size)
