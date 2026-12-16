"""ENV-005 PB004 review sheets (Fable). Run from the repo root after render_pine_pb004.py, check_pb004.py and
pb004_colour_compare.py:

  python3 pb004_sheet.py <pine_pb004 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_pine_pb004.py and pb004_frame_layout.json),
<pine_pb004 dir>/check_pb004.json, colour_compare_pb004.json and pine_pb004_build_info.json, and PB003's
check_pb003.json in ../pine_pb003 for PB003's counts. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of its mid-right pine appear inside the sheets for
comparison.
Also reads <pine_pb004 dir>/core_pb004.json and core_pb004.py's 48 ID frames in <frames dir>/core/ (they are inside
pb004_sheet_core.png and are not stored in the packet; core_pb004.py writes them again).
Writes six sheets into <pine_pb004 dir>:
  pb004_sheet_compare.png  the comparison sheet: PB003 and PB004 at the four test transforms in the native
                           projection at 112.5 px per metre, warm, clay and as black shapes; the unscaled pair
                           (PB003 left, PB004 right) in the native projection and at 35.7 degrees down with yaw 12,
                           warm and clay; the painted pine
  pb004_sheet_low.png      the unscaled pair at 9 and 19 degrees down, yaw +45 and -45, warm and clay
  pb004_sheet_detail.png   close up at 225 px per metre: each tree alone from the native direction and from the
                           other side, and from 9 degrees down at yaw 45 and 225 for the undersides, warm and clay;
                           PB004's top at 600 px per metre beside the painted top
  pb004_sheet_t_warm.png   Codex at 7c3f0d5: PB003 (left) and PB004 (right) at each test transform (rows t1 to
                           t4), from the native view, the comp view, Codex's t1 inspection view (9 degrees down at
                           yaw +45), the mirrored yaw (9 down at -45) and 19 degrees down at yaw +45 and -45
                           (columns), approximate warm light, at half size (56.25 px per metre)
  pb004_sheet_t_clay.png   the same in clay
  pb004_sheet_core.png     the same 24 cases as core_pb004.py's ID frames, PB003 and PB004 side by side in each
                           case: the core under the leader red, the rest of the crown green, the trunk blue, with
                           each case's largest core patch (square centimetres) and enclosed gaps (share of the crown)
All frames are Blender renders under stand-in lights. None is a Godot frame. No frame has a figure or ruler.
pb003_sheet.py's layout and text with PB004 for PB003 and PB003 for PB002, and the three sheets Codex asked for
at 7c3f0d5.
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
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PB003 and PB004.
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


layout = json.load(open(os.path.join(R, "pb004_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pb004.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pb004.json")))
info = json.load(open(os.path.join(D, "pine_pb004_build_info.json")))
chk2 = json.load(open(os.path.join(D, "..", "pine_pb003", "check_pb003.json")))
if not (chk["sha256"] == layout["glb_sha256"]["pb004"] == cc["glb_sha256"]["pb004"]):
    raise SystemExit("the check, the frames and the colour comparison are not of one GLB")
if not (chk2["sha256"] == chk["revised_tree_sha256"] == layout["glb_sha256"]["pb003"] == cc["glb_sha256"]["pb003"]):
    raise SystemExit("the check, the frames and the colour comparison did not use the PB003 beside this packet")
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
f_b, f_p = cc["frames"]["four_warm_pb004"], cc["frames"]["four_warm_pb003"]
sz, rg, sp, sp2, sh = Q["size"], Q["no_rings"], Q["sprays"]["pb004"], Q["sprays"]["pb003"], Q["no_shelves"]
ys, ys2 = Q["all_sides"]["yaws"], Q2["all_sides"]["yaws"]
holes = [y["hole_px_total"] for y in ys]
holes2 = [sum(y["hole_sizes_px"]) for y in ys2]
core = sh["round_the_axis"][0]
seen = [q["seen_share"] for q in sh["core_seen"]]
seen2 = [q["seen_share"] for q in sh["pb003_round_the_axis_seen"]]

# ---- the comparison sheet
compare = row_sheet(
    [[("PB003 at the four test transforms t1 to t4, native projection (39.8 degrees down), approximate warm light", frame("four_warm_pb003")),
      ("PB004 at the same four transforms, the same camera and light", frame("four_warm_pb004"))],
     [("PB003, clay", frame("four_clay_pb003")),
      ("PB004, clay", frame("four_clay_pb004"))],
     [("PB003, black shapes at gameplay size", frame("mask_four_pb003")),
      ("PB004, black shapes at gameplay size", frame("mask_four_pb004"))],
     [("PB003 (left) and PB004 (right), unscaled and unturned, native projection, approximate warm light", frame("pair_warm_native")),
      ("the same, clay", frame("pair_clay_native")),
      ("the same, black shapes", frame("mask_native"))],
     [("the pair at 35.7 degrees down, yaw 12, approximate warm light", frame("pair_warm_comp")),
      ("the same, clay", frame("pair_clay_comp")),
      ("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE))]],
    ["ENV-005 PB004 framing pine beside PB003 under one orthographic camera at 112.5 px per metre, the native "
     "camera's scale, and one sun. Rows 1 to 3: the four test transforms, 2.9 m apart: " + tests_line() + ".",
     "Rows 4 and 5: both trees unscaled and unturned, 3.3 m apart along the camera's right, so both are seen from the "
     "same side. No figure or ruler.",
     "PB004: %s triangles, crown %.2f by %.2f m across, top %.2f m, lowest foliage %.3f m. PB003: %s triangles, lowest "
     "foliage %.3f m."
     % (format(Q["budget"]["total"], ","), sz["crown_across_m"][0], sz["crown_across_m"][1], sz["top_m"],
        rep["lowest_foliage_m"]["pb004"], format(Q2["budget"]["total"], ","), rep["lowest_foliage_m"]["pb003"]),
     "Sprays (rule sprays): PB004 %d pieces below 2.60 m, PB003 %d. Reach in plan, median: PB004 %.3f m, PB003 %.3f m. "
     "Droop, median: PB004 %.3f m, PB003 %.3f m. Across, greatest: PB004 %.2f m, PB003 %.2f m."
     % (sp["pieces"], sp2["pieces"], sp["plan_reach_median_m"], sp2["plan_reach_median_m"], sp["droop_median_m"],
        sp2["droop_median_m"], sp["across_greatest_m"], sp2["across_greatest_m"]),
     "Core (rule core_cover, core_pb004.json): the largest visible patch of the core under the leader, worst of six "
     "views, PB003 to PB004: " + "; ".join("%s %.0f to %.0f cm2" % (t, v["pb003_worst_largest_core_cm2"], v["pb004_worst_largest_core_cm2"])
                                            for t, v in Q["core_cover"]["by_transform"].items()) + ". Interior sprays: %d." % info["interior_sprays"],
     "Holes from eight yaws in the native projection (rule all_sides), px at 225 px per metre: PB004 %d to %d, PB003 "
     "%d to %d. No rings: mean correlation PB004 %.3f, PP001 %.3f."
     % (min(holes), max(holes), min(holes2), max(holes2), rg["pb004"]["mean_correlation"], rg["pp001"]["mean_correlation"]),
     "Needle colours of the whole crown in the warm frames (colour_compare_pb004.json). Painted pine's window: "
     + whole(cc["reference"]["needles"]) + ". Unscaled pair: PB003 " + whole(warm["pb003"]["needles_whole_crown"])
     + "; PB004 " + whole(warm["pb004"]["needles_whole_crown"]) + ".",
     "Over luminance 120 across the four test transforms: PB004 %.1f to %.1f %%, PB003 %.1f to %.1f %%."
     % (f_b["spread_over_the_four"][OV][0], f_b["spread_over_the_four"][OV][1],
        f_p["spread_over_the_four"][OV][0], f_p["spread_over_the_four"][OV][1]),
     LIGHTS])
compare.save(os.path.join(D, "pb004_sheet_compare.png"))

# ---- low views
low = row_sheet(
    [[("PB003 (left) and PB004 (right), 9 degrees down, yaw +45, approximate warm light", frame("pair_warm_d9_y45")),
      ("the same, clay", frame("pair_clay_d9_y45"))],
     [("9 degrees down, yaw -45, warm", frame("pair_warm_d9_y-45")),
      ("the same, clay", frame("pair_clay_d9_y-45"))],
     [("19 degrees down, yaw +45, warm", frame("pair_warm_d19_y45")),
      ("the same, clay", frame("pair_clay_d19_y45"))],
     [("19 degrees down, yaw -45, warm", frame("pair_warm_d19_y-45")),
      ("the same, clay", frame("pair_clay_d19_y-45"))]],
    ["ENV-005 PB004 low views: PB003 left and PB004 right, unscaled and unturned, 3.3 m apart along the camera's "
     "right, 112.5 px per metre. Yaw turns the camera from Godot +Z towards +X.",
     "PB004's core with its leader is the nearest surface on %.1f to %.1f %% of the crown's pixels from 9 and 19 "
     "degrees down; PB003's on %.1f to %.1f %% (rule no_shelves, reported). See pb004_sheet_core.png for the core "
     "under the leader at the four test transforms."
     % (100 * min(seen[8:]), 100 * max(seen[8:]), 100 * min(seen2[8:]), 100 * max(seen2[8:])),
     LIGHTS])
low.save(os.path.join(D, "pb004_sheet_low.png"))

# ---- detail
ref225 = scaled(ref.crop(REF_TREE), 225 / REF_PPM)
ref600 = scaled(ref.crop(REF_TOP), 600 / REF_PPM)
detail = row_sheet(
    [[("PB003, native direction, 225 px per metre, warm", frame("close_warm_pb003_front")),
      ("PB004, native direction", frame("close_warm_pb004_front")),
      ("PB003 from the other side (yaw 180)", frame("close_warm_pb003_back")),
      ("PB004 from the other side", frame("close_warm_pb004_back"))],
     [("PB003, native direction, clay", frame("close_clay_pb003_front")),
      ("PB004", frame("close_clay_pb004_front")),
      ("PB003, other side", frame("close_clay_pb003_back")),
      ("PB004, other side", frame("close_clay_pb004_back"))],
     [("PB003, 9 degrees down, yaw 45, warm: the undersides", frame("under_warm_pb003_y45")),
      ("PB004", frame("under_warm_pb004_y45")),
      ("PB003, 9 degrees down, yaw 225", frame("under_warm_pb003_y225")),
      ("PB004", frame("under_warm_pb004_y225"))],
     [("PB003, 9 degrees down, yaw 45, clay", frame("under_clay_pb003_y45")),
      ("PB004", frame("under_clay_pb004_y45")),
      ("PB003, yaw 225", frame("under_clay_pb003_y225")),
      ("PB004", frame("under_clay_pb004_y225"))],
     [("PB004's top at 600 px per metre, warm", frame("top_warm_pb004")),
      ("the same, clay", frame("top_clay_pb004")),
      ("reference: the painted top at 600 px per metre", ref600),
      ("reference: the painted pine at 225 px per metre", ref225)]],
    ["ENV-005 PB004 close up: each tree alone at the origin, unscaled, at 225 px per metre, twice the native camera's "
     "scale. Rows 1 and 2: from the native direction and from the other side. Rows 3 and 4: from 9 degrees down at "
     "yaw 45 and 225, for the undersides. Row 5: the top, and the painted pine.",
     "Sprays: PB004 %d sprays: %d in %d boughs (inner %d, middle %d, outer %d) and %d interior; 3 to 5 soft tips at "
     "each round end, one leading; %d turn their ends up 18 to 30 degrees. Ends read along their own direction: "
     "roundness median PB004 %.2f, PB003 %.2f."
     % (info["sprays"], info["sprays"] - info["interior_sprays"], info["boughs"], info["sprays_per_row"]["inner"],
        info["sprays_per_row"]["mid"], info["sprays_per_row"]["outer"], info["interior_sprays"], info["sprays_turned_up"],
        sp["roundness_median"], sp2["roundness_median"]),
     "The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its boughs, top and "
     "colours, not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pb004_sheet_detail.png"))

# ---- Codex at 7c3f0d5: every case at the four test transforms, kept separate
cj = json.load(open(os.path.join(D, "core_pb004.json")))
if not (cj["trees"]["pb004"]["sha256"] == chk["sha256"] and cj["trees"]["pb003"]["sha256"] == chk["revised_tree_sha256"]):
    raise SystemExit("core_pb004.json is not of this packet's PB003 and PB004")
VIEWS = [("native", "native, 39.8 down"), ("comp", "comp, 35.7 down, yaw 12"), ("d9_y45", "9 down, yaw +45 (Codex's t1 view)"),
         ("d9_y-45", "9 down, yaw -45 (mirrored)"), ("d19_y45", "19 down, yaw +45"), ("d19_y-45", "19 down, yaw -45")]
for kind in ("warm", "clay"):
    sheet = row_sheet(
        [[("%s %s" % (t, lab), scaled(frame("tpair_%s_%s_%s" % (kind, t, v)), 0.5)) for v, lab in VIEWS] for t in ("t1", "t2", "t3", "t4")],
        ["ENV-005 PB004 at Codex's four test transforms (rows): PB003 left and PB004 right in every frame, each turned "
         "and scaled by the transform. " + tests_line() + ".",
         "Columns: the six views of core_pb004.py. Half size: 56.25 px per metre. %s." % ("approximate warm light" if kind == "warm" else "clay"),
         LIGHTS])
    sheet.save(os.path.join(D, "pb004_sheet_t_%s.png" % kind))
cases = {(tr, c["test"], c["view"]): c for tr in ("pb003", "pb004") for c in cj["trees"][tr]["cases"]}


def id_cell(t, v):
    a = Image.open(os.path.join(R, "core", "id_pb003_%s_%s.png" % (t, v))).convert("RGB")
    b = Image.open(os.path.join(R, "core", "id_pb004_%s_%s.png" % (t, v))).convert("RGB")
    k = 240 / a.width
    a, b = scaled(a, k, Image.NEAREST), scaled(b, k, Image.NEAREST)
    g = Image.new("RGB", (a.width + b.width + 6, a.height + 30), BG)
    g.paste(a, (0, 30))
    g.paste(b, (a.width + 6, 30))
    dr = ImageDraw.Draw(g)
    for i, tr in enumerate(("pb003", "pb004")):
        c = cases[(tr, t, v)]
        dr.text((i * (a.width + 6) + 2, 2), "%s core %.0f cm2" % (tr.upper(), c["core_largest_cm2"]), fill=FG)
        dr.text((i * (a.width + 6) + 2, 15), "gaps %.2f %%" % (100 * c["gaps"]["share"]), fill=FG)
    return g


core_sheet = row_sheet(
    [[("%s %s" % (t, lab), id_cell(t, v)) for v, lab in VIEWS] for t in ("t1", "t2", "t3", "t4")],
    ["ENV-005 PB004 core and gaps, case by case (core_pb004.py, Cycles ID frames at 225 px per metre of the scaled "
     "tree, shown at %.0f %%). In each case PB003 left, PB004 right." % (100 * 240 / cj["trees"]["pb004"]["cases"][0]["px"]),
     "Red: the core under the leader (the dark upright piece round the trunk). Green: the rest of the crown, the "
     "leader included. Blue: the trunk. Black: the sky. 'core': the largest 4-connected red patch; 'gaps': enclosed "
     "black patches of 8 px or more as a share of the crown's pixels.",
     "Worst case of all 24: PB003 %.0f cm2 (%s %s), PB004 %.0f cm2 (%s %s)."
     % (cj["trees"]["pb003"]["worst_core_case"]["core_largest_cm2"], cj["trees"]["pb003"]["worst_core_case"]["test"],
        cj["trees"]["pb003"]["worst_core_case"]["view"], cj["trees"]["pb004"]["worst_core_case"]["core_largest_cm2"],
        cj["trees"]["pb004"]["worst_core_case"]["test"], cj["trees"]["pb004"]["worst_core_case"]["view"]),
     "Not Godot frames: Codex's own measures at 7c3f0d5 were taken in Godot and are not repeated here."])
core_sheet.save(os.path.join(D, "pb004_sheet_core.png"))
print("sheets", compare.size, low.size, detail.size, sheet.size, core_sheet.size)
