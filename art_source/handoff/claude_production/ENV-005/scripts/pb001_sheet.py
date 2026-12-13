"""ENV-005 PB001 review sheets (Fable). Run from the repo root after render_pine_pb001.py, check_pb001.py and
pb001_colour_compare.py:

  python3 pb001_sheet.py <pine_pb001 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_pine_pb001.py and pb001_frame_layout.json) and
<pine_pb001 dir>/check_pb001.json, colour_compare_pb001.json and pine_pb001_build_info.json. The approved
reference is read from Codex's branch with `git cat-file` at run time and is not stored here; crops of its
mid-right pine appear inside the sheets for comparison.
Writes two sheets into <pine_pb001 dir>:
  pb001_sheet_compare.png  the comparison sheet: PP001 and PB001 at the four test transforms under one camera
                           and one sun in the native projection, in approximate warm light, neutral light, clay
                           and as black shapes; the unscaled pair with the 1.35 m figure in the native
                           projection and the low view; the painted pine
  pb001_sheet_detail.png   close up at 225 px per metre (twice the native scale): PB001 at each of the four test
                           transforms in warm light, neutral light and clay, PP001 at the first; PB001's top at
                           600 px per metre beside the painted top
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
# The painted pine stands about 512 px tall (crest near y 88, foot near y 600 of the 2048 by 1270 image).
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PB001.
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


layout = json.load(open(os.path.join(R, "pb001_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pb001.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pb001.json")))
info = json.load(open(os.path.join(D, "pine_pb001_build_info.json")))
if not (chk["sha256"] == layout["glb_sha256"]["pb001"] == cc["glb_sha256"]["pb001"]):
    raise SystemExit("the check, the frames and the colour comparison are not of one GLB")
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
f_pb, f_pp = cc["frames"]["four_warm_pb001"], cc["frames"]["four_warm_pp001"]
sz, ns, rg, sl, tf = Q["size"], Q["no_side"], Q["no_rings"], Q["slim_ends"], Q["tuft"]
ys = Q["all_sides"]["yaws"]
compare = row_sheet(
    [[("PP001 at the four test transforms t1 to t4, native projection (39.8 degrees down), approximate warm light", frame("four_warm_pp001")),
      ("PB001 at the same four transforms, the same camera and light", frame("four_warm_pb001"))],
     [("PP001, neutral light", frame("four_color_pp001")),
      ("PB001, neutral light", frame("four_color_pb001"))],
     [("PP001, clay", frame("four_clay_pp001")),
      ("PB001, clay", frame("four_clay_pb001"))],
     [("PP001, black shapes at gameplay size", frame("mask_four_pp001")),
      ("PB001, black shapes at gameplay size", frame("mask_four_pb001"))],
     [("PP001 (left) and PB001 (right), unscaled and unturned, native projection, approximate warm light", frame("pair_warm_native")),
      ("the same, neutral light", frame("pair_color_native")),
      ("the same, clay", frame("pair_clay_native"))],
     [("low view (10 degrees down), neutral light", frame("pair_color_low")),
      ("low view, clay", frame("pair_clay_low")),
      ("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE))]],
    ["ENV-005 PB001 framing pine beside PP001 under one orthographic camera at 112.5 px per metre, the native "
     "camera's scale, and one sun. Rows 1 to 4: the four test transforms of Codex's dispatch at b27a33d, 2.9 m "
     "apart: " + tests_line() + ".",
     "Rows 5 and 6: both trees unscaled and unturned, 3.3 m apart, with a figure 1.35 m tall between them and a ruler "
     "of 2.0 m in bands of 10 cm.",
     "PB001: %s triangles, crown %.2f by %.2f m across, top %.2f m, lowest foliage %.2f m. PP001: %s triangles, lowest "
     "foliage %.2f m. PP003: %s triangles, lowest foliage %.2f m."
     % (format(Q["budget"]["total"], ","), sz["crown_across_m"][0], sz["crown_across_m"][1], sz["top_m"],
        rep["lowest_foliage_m"]["pb001"], format(Q["budget"]["pp001_total"], ","), rep["lowest_foliage_m"]["pp001"],
        format(Q["budget"]["pp003_total"], ","), rep["lowest_foliage_m"]["pp003"]),
     "PB001 is built of %d fans on %d boughs in five tiers and a tuft: %d single palms, %d boughs of two fans, %d boughs "
     "that end in a slim fan, %d tuft fans. Trunk, palette, bark and material factors are PP003's (check_pb001.py, rule same)."
     % (info["fan_count"], info["boughs"], info["palms"], len(info["boughs_as_sprays"]["of_two"]), info["slim_ends"],
        info["tuft_fans"]),
     "No rings (rule no_rings): mean correlation of the outline between height bands, PB001 %.3f, PP001 %.3f, PP003 %.3f. "
     "No painted side (rule no_side): first harmonic of the paint round the trunk %.3f; PP003 with its painted key %.3f."
     % (rg["pb001"]["mean_correlation"], rg["pp001"]["mean_correlation"], rg["pp003"]["mean_correlation"],
        ns["pb001"]["by_place_round_the_trunk"]["amplitude"], ns["pp003_with_its_painted_key"]["by_place_round_the_trunk"]["amplitude"]),
     "From eight yaws in the native projection (rule all_sides) the crown is %.2f to %.2f m wide and its crest stands "
     "%.0f to %.0f px above the pivot."
     % (min(y["crown_width_m"] for y in ys), max(y["crown_width_m"] for y in ys),
        min(y["crown_crest_px"] for y in ys), max(y["crown_crest_px"] for y in ys)),
     "Needle colours of the whole crown in the warm frames (colour_compare_pb001.json). Painted pine's window: "
     + whole(cc["reference"]["needles"]) + ". Unscaled pair: PP001 " + whole(warm["pp001"]["needles_whole_crown"])
     + "; PB001 " + whole(warm["pb001"]["needles_whole_crown"]) + ".",
     "Over luminance 120 across the four test transforms: PB001 %.1f to %.1f %%, PP001 %.1f to %.1f %%. The paint has "
     "no key light: the lit side in every frame is the sun's."
     % (f_pb["spread_over_the_four"][OV][0], f_pb["spread_over_the_four"][OV][1],
        f_pp["spread_over_the_four"][OV][0], f_pp["spread_over_the_four"][OV][1]),
     LIGHTS])
compare.save(os.path.join(D, "pb001_sheet_compare.png"))

# ---- detail
ref225 = scaled(ref.crop(REF_TREE), 225 / REF_PPM)
ref600 = scaled(ref.crop(REF_TOP), 600 / REF_PPM)
T = lambda i: "t%d (yaw %.2f rad, times %.2f)" % (i + 1, TESTS[i]["yaw_rad"], TESTS[i]["scale"])
detail = row_sheet(
    [[("PB001 at %s, 225 px per metre, approximate warm light" % T(0), frame("close_warm_t1")),
      ("PB001 at %s" % T(1), frame("close_warm_t2")),
      ("PB001 at %s" % T(2), frame("close_warm_t3")),
      ("PB001 at %s" % T(3), frame("close_warm_t4"))],
     [("PB001 at t1, neutral light", frame("close_color_t1")), ("t2", frame("close_color_t2")),
      ("t3", frame("close_color_t3")), ("t4", frame("close_color_t4"))],
     [("PB001 at t1, clay", frame("close_clay_t1")), ("t2", frame("close_clay_t2")),
      ("t3", frame("close_clay_t3")), ("t4", frame("close_clay_t4"))],
     [("PP001 at t1, approximate warm light", frame("close_warm_pp001_t1")),
      ("PP001 at t1, clay", frame("close_clay_pp001_t1")),
      ("reference: the painted pine enlarged to 225 px per metre", ref225)],
     [("PB001's top at 600 px per metre, unscaled, warm", frame("top_warm_pb001")),
      ("the same, clay", frame("top_clay_pb001")),
      ("reference: the painted top at 600 px per metre", ref600)]],
    ["ENV-005 PB001 close up: each tree alone at the origin under the native direction at 225 px per metre, twice the "
     "native camera's scale. Rows 1 to 3: PB001 at the four test transforms. Row 4: PP001 at the first and the painted "
     "pine. Row 5: the top, enlarged 5.33 times.",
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
detail.save(os.path.join(D, "pb001_sheet_detail.png"))
print("sheets", compare.size, detail.size)
