"""ENV-005 PP003 review sheets (Fable). Run from the repo root after render_pine_pp003.py, check_pp003.py and
pp003_colour_compare.py:

  python3 pp003_sheet.py <pine_pp003 dir> <frames dir> <pine_pp002 dir>

Reads <frames dir>/*.png (the frames of render_pine_pp003.py and pp003_frame_layout.json),
<pine_pp003 dir>/check_pp003.json, colour_compare_pp003.json and pine_pp003_build_info.json, and
<pine_pp002 dir>/check_pp002.json (PP002's own check, for the measures taken in its ID render). The approved
reference is read from Codex's branch with `git cat-file` at run time and is not stored here; crops of its
mid-right pine appear inside the sheets for comparison.
Writes three sheets into <pine_pp003 dir>:
  pp003_sheet_compare.png    the comparison sheet: the painted pine, PP002 and PP003 as black shapes at gameplay
                             size, and the pair under one camera and one light in the native projection and the
                             composition view in approximate warm light, neutral light and clay, and in the low
                             view
  pp003_sheet_detail.png     close up: each crown alone at 300 px per metre in warm light, neutral light and
                             clay, PP002 beside PP003 beside the painted pine at that scale; the two tops at
                             600 px per metre beside the painted top
  pp003_sheet_clearance.png  PP003's trunk and lowest boughs with the 1.35 m figure 0.579 m from the pivot, level
                             and from the native direction
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

D, R, D2 = sys.argv[1], sys.argv[2], sys.argv[3]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
# The painted pine stands about 512 px tall (crest near y 88, foot near y 600 of the 2048 by 1270 image).
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PP003.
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


layout = json.load(open(os.path.join(R, "pp003_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pp003.json")))
old = json.load(open(os.path.join(D2, "check_pp002.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pp003.json")))
info = json.load(open(os.path.join(D, "pine_pp003_build_info.json")))
r3, r2 = chk["rules"], old["rules"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)


def trees_crop(name, pad=24):
    """the part of a pair frame that holds the two trees"""
    f = layout["frames"][name]
    bx = [t["crown_box_px"] for t in f["trees"]]
    py = max(t["pivot_px"][1] for t in f["trees"])
    box = (int(min(b[0] for b in bx)) - pad, int(min(b[1] for b in bx)) - pad,
           int(max(b[2] for b in bx)) + pad, int(py) + pad)
    return frame(name).crop(box)


def needle_line(who, d):
    return "%s p50 %s, p90 %s, %.1f %% over luminance 120" % (who, d["p50"], d["p90"], d["over_luminance_120_percent"])


# ---- the comparison sheet
warm = cc["frames"]["pair_warm_native"]
fr3, fr2 = r3["fringe"]["detail"], r2["fringe"]["detail"]
s3, c3 = r3["size"]["detail"], r3["clearance"]["detail"]
bands = chk["reported"]["crown_extent_along_x_by_height_m"]
compare = row_sheet(
    [[("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE)),
      ("black shapes at gameplay size, native projection: PP002 left, PP003 right", trees_crop("mask_native")),
      ("black shapes, composition view", trees_crop("mask_comp"))],
     [("PP002 (left) and PP003 (right), native projection (39.8 degrees down), approximate warm light", frame("pair_warm_native")),
      ("native projection, neutral light", frame("pair_color_native"))],
     [("native projection, clay", frame("pair_clay_native")),
      ("composition view (35.7 degrees down, 12 degrees of yaw towards +X), approximate warm light", frame("pair_warm_comp"))],
     [("composition view, neutral light", frame("pair_color_comp")),
      ("composition view, clay", frame("pair_clay_comp"))],
     [("low view (10 degrees down), neutral light", frame("pair_color_low")),
      ("low view, clay", frame("pair_clay_low"))]],
    ["ENV-005 PP003 primary camp pine beside PP002, unscaled, 3.3 m apart, under one orthographic camera at 112.5 px "
     "per metre, the native camera's scale. The figure is 1.35 m tall and stands 0.579 m from PP003's pivot. Ruler "
     "2.0 m, bands of 10 cm.",
     "PP003: %s triangles, crown %.2f by %.2f m across, top %.2f m, lowest foliage %.2f m. PP002: %s triangles, "
     "%.2f by %.2f m, %.2f m, %.2f m. Trunk, palette, bark and materials are PP002's (check_pp003.py, rule same)."
     % (format(r3["budget"]["detail"]["total"], ","), s3["crown_across_m"][0], s3["crown_across_m"][1], s3["top_m"],
        c3["lowest_foliage_m"], format(r3["budget"]["detail"]["pp002_total"], ","), s3["pp002_crown_across_m"][0],
        s3["pp002_crown_across_m"][1], r2["size"]["detail"]["top_m"], c3["pp002_lowest_foliage_m"]),
     "PP003 is built of %d fans (%d palms, %d spray fans on %d boughs, %d top sprays); PP002 of 35 palms. Six boughs "
     "end in a hook." % (info["fan_count"], info["palms"], info["spray_fans"],
                         len(info["boughs_as_sprays"]["of_three"]) + len(info["boughs_as_sprays"]["of_two"]), info["top_sprays"]),
     "Crown's extent along x at 2.10, 2.40 and 2.70 m: PP003 %.2f, %.2f, %.2f m; PP002 %.2f, %.2f, %.2f m."
     % (bands["pp003"]["2.10"], bands["pp003"]["2.40"], bands["pp003"]["2.70"],
        bands["pp002"]["2.10"], bands["pp002"]["2.40"], bands["pp002"]["2.70"]),
     "Share of the crown's shape narrower than 10 cm in the native projection: PP003 %.1f %%, PP002 %.1f %% (PP001 "
     "5.0 %%). Outline over convex hull: PP003 %.2f, PP002 %.2f."
     % (100 * fr3["share_of_silhouette_narrower_than_10_cm"], 100 * fr2["share_of_silhouette_narrower_than_10_cm"],
        fr3["outline_over_hull"], fr2["outline_over_hull"]),
     "Needle colours in the warm native frame, in the same share of each crown (colour_compare_pp003.json): "
     + "; ".join((needle_line("painting", cc["reference"]["needles"]), needle_line("PP002", warm["pp002"]["needles"]),
                  needle_line("PP003", warm["pp003"]["needles"]))) + ".",
     "The light is authored on each tree for this orientation, with PP002's weights: light at the upper left, dark under each tier.",
     LIGHTS])
compare.save(os.path.join(D, "pp003_sheet_compare.png"))

# ---- detail
ref300 = scaled(ref.crop(REF_TREE), 300 / REF_PPM)
ref600 = scaled(ref.crop(REF_TOP), 600 / REF_PPM)
detail = row_sheet(
    [[("PP002's crown at 300 px per metre, native direction, approximate warm light", frame("detail_warm_pp002")),
      ("PP003, the same camera and light", frame("detail_warm_pp003")),
      ("reference: the painted pine enlarged to 300 px per metre", ref300)],
     [("PP002, neutral light", frame("detail_color_pp002")),
      ("PP003, neutral light", frame("detail_color_pp003"))],
     [("PP002, clay", frame("detail_clay_pp002")),
      ("PP003, clay", frame("detail_clay_pp003"))],
     [("the top at 600 px per metre: PP002, warm", frame("top_warm_pp002")),
      ("PP003, warm", frame("top_warm_pp003")),
      ("PP002, clay", frame("top_clay_pp002")),
      ("PP003, clay", frame("top_clay_pp003")),
      ("reference: the painted top at 600 px per metre", ref600)]],
    ["ENV-005 PP003 close up beside PP002, each tree alone at the origin under the same camera and lights. Rows 1 to 3 "
     "show the crowns enlarged 2.67 times over the native scale, row 4 the tops enlarged 5.33 times.",
     "What changed: ten forward boughs of tiers 1 to 3 are three narrower fans each and two of tier 4 are two; six "
     "boughs end in a hook; the leader is slimmer and blunt with three small sprays; tiers 3 to 6 reach less far.",
     "The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its boughs, top and "
     "colours, not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pp003_sheet_detail.png"))

# ---- clearance
p3, p2 = c3["pp003"], c3["pp002"]
ring = chk["reported"]["lowest_foliage_over_the_figures_ring_m"]
f140 = chk["reported"]["figure_of_1_40_m"]
clearance = row_sheet(
    [[("level view along Godot -Z at 300 px per metre, clay: figure 0.579 m right of the pivot, 1.35 m post 0.579 m left, 0.32 m collider ring",
       frame("clear_clay_side")),
      ("the same, neutral light", frame("clear_color_side"))],
     [("the same things from the native direction (39.8 degrees down), clay", frame("clear_clay_native")),
      ("the same, neutral light", frame("clear_color_native"))]],
    ["ENV-005 PP003 clearance near a figure 1.35 m tall, 0.579 m from the pivot. The stand-in is a head 0.27 m in "
     "radius on a body 0.259 m in radius; the body's radius is assumed (0.579 m less the 0.32 m collider).",
     "check_pp003.py stands that figure at 72 places round the tree. PP003: foliage reaches at most %.3f m into it, "
     "at %d of 72 places at all, %d places clear. PP002 by the same measure: %.3f m, at %d places, %d clear."
     % (p3["deepest_m"], p3["places_with_any"], p3["places_clear"], p2["deepest_m"], p2["places_with_any"], p2["places_clear"]),
     "With a figure of 1.40 m (the height Codex gives for the actual rest mesh): PP003 at most %.3f m, more than 0.04 m "
     "at %d of 72 places; PP002 %.3f m, at %d places. Both touch it at all 72 places."
     % (f140["pp003"]["deepest_m"], f140["pp003"]["places_with_more_than_0_04_m"], f140["pp002"]["deepest_m"],
        f140["pp002"]["places_with_more_than_0_04_m"]),
     "Lowest foliage: PP003 %.2f m, PP002 %.2f m. Over the ring a figure stands on (0.32 to 0.84 m from the axis) the "
     "lowest foliage lies at %.2f to %.2f m (median %.2f); PP002's at %.2f to %.2f m (median %.2f)."
     % (c3["lowest_foliage_m"], c3["pp002_lowest_foliage_m"], ring["pp003"]["least"], ring["pp003"]["greatest"],
        ring["pp003"]["median"], ring["pp002"]["least"], ring["pp002"]["greatest"], ring["pp002"]["median"]),
     "Wood: the trunk is PP002's. From 0.80 to 1.45 m up no wood beyond %.3f m by vertices and %.3f m in plane cuts "
     "(the cut at 0.80 m; Codex measured 0.172 m there)."
     % (c3["greatest_wood_radius_0_80_to_1_45_m"], c3["greatest_wood_radius_in_plane_cuts_m"]),
     LIGHTS])
clearance.save(os.path.join(D, "pp003_sheet_clearance.png"))
print("sheets", compare.size, detail.size, clearance.size)
