"""ENV-005 PB002 review sheets (Fable). Run from the repo root after render_pine_pb002.py, check_pb002.py and
pb002_colour_compare.py:

  python3 pb002_sheet.py <pine_pb002 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_pine_pb002.py and pb002_frame_layout.json),
<pine_pb002 dir>/check_pb002.json, colour_compare_pb002.json and pine_pb002_build_info.json, and PB001's
check_pb001.json in ../pine_pb001 for PB001's counts. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of its mid-right pine appear inside the sheets for
comparison.
Writes two sheets into <pine_pb002 dir>:
  pb002_sheet_compare.png  the comparison sheet: PB001 and PB002 at the four test transforms under one camera
                           and one sun in the native projection at 112.5 px per metre, in approximate warm light,
                           neutral light, clay and as black shapes; the unscaled pair with the 1.35 m figure in the
                           native projection and the low view; the painted pine
  pb002_sheet_detail.png   close up at 225 px per metre (twice the native scale): PB002 and PB001 at each of the
                           four test transforms in warm light and clay, PB002 at the first two in neutral light;
                           PB002's top at 600 px per metre beside the painted top
All frames are Blender renders under stand-in lights. None is a Godot frame. pb001_sheet.py with PB001 as the
comparison in place of PP001.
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
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PB001 and PB002.
REF_PPM = 512 / 2.95
REF_TREE = (1560, 60, 2000, 640)
REF_TOP = (1706, 70, 1868, 221)      # the painted top: 0.93 by 0.87 m at that scale, as the top frames show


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


layout = json.load(open(os.path.join(R, "pb002_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pb002.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pb002.json")))
info = json.load(open(os.path.join(D, "pine_pb002_build_info.json")))
chk1 = json.load(open(os.path.join(D, "..", "pine_pb001", "check_pb001.json")))
if not (chk["sha256"] == layout["glb_sha256"]["pb002"] == cc["glb_sha256"]["pb002"]):
    raise SystemExit("the check, the frames and the colour comparison are not of one GLB")
if not (chk1["sha256"] == chk["fingers_compared_with_sha256"] == layout["glb_sha256"]["pb001"] == cc["glb_sha256"]["pb001"]):
    raise SystemExit("the check, the frames and the colour comparison did not use the PB001 beside this packet")
Q, rep = {k: v["detail"] for k, v in chk["rules"].items()}, chk["reported"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)
TESTS = [dict(t, scale=round(t["godot_scale"][0] / 1.13, 2)) for t in layout["test_transforms"]]
OV = "over_luminance_120_percent"


def whole(d):
    return "p50 %s, p90 %s, %.1f %% over luminance 120" % (d["p50"], d["p90"], d[OV])


def tests_line():
    return "; ".join("t%d yaw %.2f rad, scale (1.13, 0.97, 1.13) times %.2f" % (i + 1, t["yaw_rad"], t["scale"])
                     for i, t in enumerate(TESTS))


# ---- the comparison sheet
warm = cc["frames"]["pair_warm_native"]
f_b, f_p = cc["frames"]["four_warm_pb002"], cc["frames"]["four_warm_pb001"]
sz, ns, rg, sl, tf = Q["size"], Q["no_side"], Q["no_rings"], Q["slim_ends"], Q["tuft"]
fg, fg1 = Q["fingers"]["pb002"], Q["fingers"]["pb001"]
ys = Q["all_sides"]["yaws"]
compare = row_sheet(
    [[("PB001 at the four test transforms t1 to t4, native projection (39.8 degrees down), approximate warm light", frame("four_warm_pb001")),
      ("PB002 at the same four transforms, the same camera and light", frame("four_warm_pb002"))],
     [("PB001, neutral light", frame("four_color_pb001")),
      ("PB002, neutral light", frame("four_color_pb002"))],
     [("PB001, clay", frame("four_clay_pb001")),
      ("PB002, clay", frame("four_clay_pb002"))],
     [("PB001, black shapes at gameplay size", frame("mask_four_pb001")),
      ("PB002, black shapes at gameplay size", frame("mask_four_pb002"))],
     [("PB001 (left) and PB002 (right), unscaled and unturned, native projection, approximate warm light", frame("pair_warm_native")),
      ("the same, neutral light", frame("pair_color_native")),
      ("the same, clay", frame("pair_clay_native"))],
     [("low view (10 degrees down), neutral light", frame("pair_color_low")),
      ("low view, clay", frame("pair_clay_low")),
      ("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE))]],
    ["ENV-005 PB002 framing pine beside PB001 under one orthographic camera at 112.5 px per metre, the native "
     "camera's scale, and one sun. Rows 1 to 4: the four test transforms of Codex's dispatches at b27a33d and aba0d66, "
     "2.9 m apart: " + tests_line() + ".",
     "Rows 5 and 6: both trees unscaled and unturned, 3.3 m apart, with a figure 1.35 m tall between them and a ruler "
     "of 2.0 m in bands of 10 cm.",
     "PB002: %s triangles, crown %.2f by %.2f m across, top %.2f m, lowest foliage %.2f m. PB001: %s triangles, lowest "
     "foliage %.2f m."
     % (format(Q["budget"]["total"], ","), sz["crown_across_m"][0], sz["crown_across_m"][1], sz["top_m"],
        rep["lowest_foliage_m"]["pb002"], format(chk1["rules"]["budget"]["detail"]["total"], ","),
        chk1["reported"]["lowest_foliage_m"]["pb001"]),
     "Fingers (rule fingers, each broad fan's end measured in its own frame): PB002 %d tips on %d broad fans, PB001 %d. "
     "Notch between neighbours, median: PB002 %.3f m, PB001 %.3f m. Neighbours 2 cm or more apart in reach: PB002 %.0f %%, "
     "PB001 %.0f %%. Spacing variation, median over fans with three tips or more: PB002 %.3f (%d fans), PB001 %.3f (%d fan)."
     % (fg["tips"], fg["broad_fans"], fg1["tips"], fg["notch_median_m"], fg1["notch_median_m"],
        100 * fg["share_of_neighbours_2_cm_apart_or_more"], 100 * fg1["share_of_neighbours_2_cm_apart_or_more"],
        fg["spacing_variation_median"], fg["fans_with_three_tips_or_more"], fg1["spacing_variation_median"],
        fg1["fans_with_three_tips_or_more"]),
     "No rings (rule no_rings): mean correlation of the outline between height bands, PB002 %.3f, PP001 %.3f, PP003 %.3f. "
     "No painted side (rule no_side): first harmonic of the paint round the trunk %.3f; PP003 with its painted key %.3f."
     % (rg["pb002"]["mean_correlation"], rg["pp001"]["mean_correlation"], rg["pp003"]["mean_correlation"],
        ns["pb002"]["by_place_round_the_trunk"]["amplitude"], ns["pp003_with_its_painted_key"]["by_place_round_the_trunk"]["amplitude"]),
     "From eight yaws in the native projection (rule all_sides) the crown is %.2f to %.2f m wide and its crest stands "
     "%.0f to %.0f px above the pivot."
     % (min(y["crown_width_m"] for y in ys), max(y["crown_width_m"] for y in ys),
        min(y["crown_crest_px"] for y in ys), max(y["crown_crest_px"] for y in ys)),
     "Needle colours of the whole crown in the warm frames (colour_compare_pb002.json). Painted pine's window: "
     + whole(cc["reference"]["needles"]) + ". Unscaled pair: PB001 " + whole(warm["pb001"]["needles_whole_crown"])
     + "; PB002 " + whole(warm["pb002"]["needles_whole_crown"]) + ".",
     "Over luminance 120 across the four test transforms: PB002 %.1f to %.1f %%, PB001 %.1f to %.1f %%. The paint has "
     "no key light: the lit side in every frame is the sun's."
     % (f_b["spread_over_the_four"][OV][0], f_b["spread_over_the_four"][OV][1],
        f_p["spread_over_the_four"][OV][0], f_p["spread_over_the_four"][OV][1]),
     LIGHTS])
compare.save(os.path.join(D, "pb002_sheet_compare.png"))

# ---- detail
ref225 = scaled(ref.crop(REF_TREE), 225 / REF_PPM)
ref600 = scaled(ref.crop(REF_TOP), 600 / REF_PPM)
T = lambda i: "t%d (yaw %.2f rad, times %.2f)" % (i + 1, TESTS[i]["yaw_rad"], TESTS[i]["scale"])
detail = row_sheet(
    [[("PB002 at %s, 225 px per metre, approximate warm light" % T(0), frame("close_warm_t1")),
      ("PB002 at %s" % T(1), frame("close_warm_t2")),
      ("PB002 at %s" % T(2), frame("close_warm_t3")),
      ("PB002 at %s" % T(3), frame("close_warm_t4"))],
     [("PB001 at t1, approximate warm light", frame("close_warm_pb001_t1")), ("PB001 at t2", frame("close_warm_pb001_t2")),
      ("PB001 at t3", frame("close_warm_pb001_t3")), ("PB001 at t4", frame("close_warm_pb001_t4"))],
     [("PB002 at t1, clay", frame("close_clay_t1")), ("t2", frame("close_clay_t2")),
      ("t3", frame("close_clay_t3")), ("t4", frame("close_clay_t4"))],
     [("PB001 at t1, clay", frame("close_clay_pb001_t1")), ("t2", frame("close_clay_pb001_t2")),
      ("t3", frame("close_clay_pb001_t3")), ("t4", frame("close_clay_pb001_t4"))],
     [("PB002 at t1, neutral light", frame("close_color_t1")), ("PB002 at t2, neutral light", frame("close_color_t2")),
      ("reference: the painted pine enlarged to 225 px per metre", ref225)],
     [("PB002's top at 600 px per metre, unscaled, warm", frame("top_warm_pb002")),
      ("the same, clay", frame("top_clay_pb002")),
      ("reference: the painted top at 600 px per metre", ref600)]],
    ["ENV-005 PB002 close up: each tree alone at the origin under the native direction at 225 px per metre, twice the "
     "native camera's scale. Rows 1 and 3: PB002 at the four test transforms, warm and clay. Rows 2 and 4: PB001 the "
     "same. Row 5: PB002 in neutral light and the painted pine. Row 6: the top, enlarged 5.33 times.",
     "Fingers (rule fingers): tip width 0.75 cm below the tip, median, PB002 %.3f m, PB001 %.3f m; 2 cm below %.3f m and "
     "%.3f m. Roundness (the first over the second) median PB002 %.2f, PB001 %.2f. Tips per broad fan, least, median "
     "and most: PB002 %s, PB001 %s; fans under two tips: PB002 %d of %d, PB001 %d."
     % (fg["tip_width_0_75_cm_below_median_m"], fg1["tip_width_0_75_cm_below_median_m"],
        fg["tip_width_2_cm_below_median_m"], fg1["tip_width_2_cm_below_median_m"], fg["roundness_median"],
        fg1["roundness_median"], fg["tips_per_fan_least_median_most"], fg1["tips_per_fan_least_median_most"],
        fg["fans_with_fewer_than_two_tips"], fg["broad_fans"], fg1["fans_with_fewer_than_two_tips"]),
     "Slim ends (rule slim_ends): %d fans that start %.2f to %.2f m from the trunk's axis, %.2f to %.2f m across (the "
     "other fans' median is %.2f m), their upward faces %.3f lighter than the other fans'."
     % (sl["slim_pieces"], sl["slim_nearest_point_from_axis_m"][0], sl["slim_nearest_point_from_axis_m"][-1],
        sl["slim_across_m"][0], sl["slim_across_m"][-1], sl["other_fans_median_across_m"], sl["slim_less_others"]),
     "Tuft (rule tuft): five fans leave a pointed leader; radius %.3f m above 2.90 m, %.3f m at its rim (2.66 to 2.76 m); "
     "its upward faces are %.3f lighter than the rest of the crown's."
     % (tf["radius_from_2_90_m_up_m"], tf["rim_radius_2_66_to_2_76_m"], tf["tuft_less_rest"]),
     "The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its boughs, top and "
     "colours, not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pb002_sheet_detail.png"))
print("sheets", compare.size, detail.size)
