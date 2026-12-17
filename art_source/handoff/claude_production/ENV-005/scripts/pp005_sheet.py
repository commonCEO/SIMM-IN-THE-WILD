"""ENV-005 PP005 review sheets (Fable). Run from the repo root after render_pine_pp005.py, check_pp005.py and
pp005_colour_compare.py:

  python3 pp005_sheet.py <pine_pp005 dir> <frames dir> <pine_pp004 dir>

Reads <frames dir>/*.png (the frames of render_pine_pp005.py and pp005_frame_layout.json),
<pine_pp005 dir>/check_pp005.json, colour_compare_pp005.json and pine_pp005_build_info.json, and
<pine_pp004 dir>/check_pp004.json (PP004's own check, for the measures taken in its ID render). The approved
reference is read from Codex's branch with `git cat-file` at run time and is not stored here; crops of its
mid-right pine appear inside the sheets for comparison.
Writes four sheets into <pine_pp005 dir>:
  pp005_sheet_compare.png    the comparison sheet: the painted pine, PP004 and PP005 as black shapes at gameplay
                             size from four views, and the pair under one camera and one light in the native
                             projection, the composition view, the side and reverse views and the low view
  pp005_sheet_detail.png     close up, native direction: each crown alone at 300 px per metre in warm light, neutral
                             light and clay, PP004 beside PP005 beside the painted pine at that scale; the two tops
                             at 600 px per metre beside the painted top
  pp005_sheet_angles.png     close up from the composition, side, reverse and low views, warm light and clay
  pp005_sheet_clearance.png  PP005's trunk and lowest boughs with the 1.35 m figure 0.579 m from the pivot, level
                             and from the native direction
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

D, R, D3 = sys.argv[1], sys.argv[2], sys.argv[3]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
# The painted pine stands about 512 px tall (crest near y 88, foot near y 600 of the 2048 by 1270 image).
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PP005.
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


layout = json.load(open(os.path.join(R, "pp005_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pp005.json")))
old = json.load(open(os.path.join(D3, "check_pp004.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pp005.json")))
info = json.load(open(os.path.join(D, "pine_pp005_build_info.json")))
r4, r3 = chk["rules"], old["rules"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot." % SAMPLES)
TURNED = ("In the side and reverse views the sun stays where it is and each tree keeps its pose, so the trees are lit "
          "from another side than in the game and the authored light, fixed to the tree, no longer agrees with the sun.")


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
fr4, fr3 = r4["fringe"]["detail"], r3["fringe"]["detail"]
s4, c4 = r4["size"]["detail"], r4["clearance"]["detail"]
bands = chk["reported"]["crown_extent_along_x_by_height_m"]
expo = r4["exposure"]["detail"]["by_view"]
compare = row_sheet(
    [[("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE)),
      ("black shapes at gameplay size, native projection: PP004 left, PP005 right", trees_crop("mask_native")),
      ("black shapes, composition view", trees_crop("mask_comp")),
      ("black shapes, side view (from Godot +X)", trees_crop("mask_side90")),
      ("black shapes, reverse view (from Godot -Z)", trees_crop("mask_reverse"))],
     [("PP004 (left) and PP005 (right), native projection (39.8 degrees down), approximate warm light", frame("pair_warm_native")),
      ("native projection, neutral light", frame("pair_color_native"))],
     [("native projection, clay", frame("pair_clay_native")),
      ("composition view (35.7 degrees down, 12 degrees of yaw towards +X), approximate warm light", frame("pair_warm_comp"))],
     [("composition view, neutral light", frame("pair_color_comp")),
      ("composition view, clay", frame("pair_clay_comp"))],
     [("side view: 39.8 degrees down from Godot +X, approximate warm light", frame("pair_warm_side90")),
      ("side view, clay", frame("pair_clay_side90"))],
     [("reverse view: 39.8 degrees down from Godot -Z, approximate warm light", frame("pair_warm_reverse")),
      ("reverse view, clay", frame("pair_clay_reverse"))],
     [("low view (10 degrees down), neutral light", frame("pair_color_low")),
      ("low view, clay", frame("pair_clay_low"))]],
    ["ENV-005 PP005 camp pine beside PP004, unscaled, 3.3 m apart, under one orthographic camera at 112.5 px "
     "per metre, the native camera's scale. The figure is 1.35 m tall and stands 0.579 m from PP005's pivot. Ruler "
     "2.0 m, bands of 10 cm.",
     "PP005: %s triangles, crown %.2f by %.2f m across, top %.3f m, lowest foliage %.3f m. PP004: %s triangles, "
     "%.2f by %.2f m, %.2f m, %.3f m. Trunk, palette, bark and materials are PP003's, as in PP004 (check_pp005.py, rule same)."
     % (format(r4["budget"]["detail"]["total"], ","), s4["crown_across_m"][0], s4["crown_across_m"][1], s4["top_m"],
        c4["lowest_foliage_m"], format(r4["budget"]["detail"]["pp004_total"], ","), r3["size"]["detail"]["crown_across_m"][0],
        r3["size"]["detail"]["crown_across_m"][1], r3["size"]["detail"]["top_m"], c4["pp004_lowest_foliage_m"]),
     "PP005 is built of %d fans (%d palms, %d spray fans, %d half tier fans); %d of them end in %d tips in all, and %d "
     "inward backings lie under the tier 1 and 2 fans of the side view's front. PP004: 66 fans, 53 with fingers, 25 "
     "backings." % (info["fan_count"], info["palms"], info["spray_fans"], info["half_tier_fans"], info["tips"]["fans"],
                    info["tips"]["total"], info["backing"]["pieces"]),
     "Crown's extent along x at 1.20, 1.50, 2.10, 2.40 and 2.70 m: PP005 %.2f, %.2f, %.2f, %.2f, %.2f m; PP004 %.2f, "
     "%.2f, %.2f, %.2f, %.2f m." % tuple([bands["pp005"][k] for k in ("1.20", "1.50", "2.10", "2.40", "2.70")]
                                         + [bands["pp004"][k] for k in ("1.20", "1.50", "2.10", "2.40", "2.70")]),
     "Visible trunk pixels against PP003's at 225 px per metre (declared limit: none over): PP005 " + ", ".join(
         "%s %+.1f %%" % (v, 100 * expo[v]["wood_px_over_pp003"]) for v in ("native", "comp", "side", "reverse", "low"))
     + "; PP004 " + ", ".join("%s %+.1f %%" % (v, 100 * expo[v]["pp004_wood_px_over_pp003"])
                              for v in ("native", "comp", "side", "reverse", "low")) + ". PP005 misses the declared "
     "limit in: " + (", ".join(v for v in ("native", "comp", "side", "reverse", "low") if expo[v]["wood_px_over_pp003"] > 0)
                     or "no view") + ".",
     "Share of the crown's shape narrower than 10 cm in the native projection: PP005 %.1f %%, PP004 %.1f %%. Outline "
     "over convex hull: PP005 %.2f, PP004 %.2f."
     % (100 * fr4["share_of_silhouette_narrower_than_10_cm"], 100 * fr3["share_of_silhouette_narrower_than_10_cm"],
        fr4["outline_over_hull"], fr3["outline_over_hull"]),
     "Needle colours in the warm native frame, in the same share of each crown (colour_compare_pp005.json): "
     + "; ".join((needle_line("painting", cc["reference"]["needles"]), needle_line("PP004", warm["pp004"]["needles"]),
                  needle_line("PP005", warm["pp005"]["needles"]))) + ". Declared for PP005: at least %.1f %% over "
     "luminance 120 (%s)." % (cc["declared"]["warm_native_needles_over_luminance_120"]["limit_percent"],
                              "met" if cc["declared"]["warm_native_needles_over_luminance_120"]["pass"] else "missed"),
     "The light is authored on each tree for the native orientation. PP005's weights: sky %.2f, key %.2f, tip key %.2f, "
     "warm tip %.2f (PP004: 0.50, 0.50, none, none). " % (info["light"]["sky"], info["light"]["key"], info["light"]["tip_key"],
                                                          info["light"]["warm_tip"]) + TURNED,
     LIGHTS])
compare.save(os.path.join(D, "pp005_sheet_compare.png"))

# ---- detail, native direction
ref300 = scaled(ref.crop(REF_TREE), 300 / REF_PPM)
ref600 = scaled(ref.crop(REF_TOP), 600 / REF_PPM)
detail = row_sheet(
    [[("PP004's crown at 300 px per metre, native direction, approximate warm light", frame("detail_warm_pp004")),
      ("PP005, the same camera and light", frame("detail_warm_pp005")),
      ("reference: the painted pine enlarged to 300 px per metre", ref300)],
     [("PP004, neutral light", frame("detail_color_pp004")),
      ("PP005, neutral light", frame("detail_color_pp005"))],
     [("PP004, clay", frame("detail_clay_pp004")),
      ("PP005, clay", frame("detail_clay_pp005"))],
     [("the top at 600 px per metre: PP004, warm", frame("top_warm_pp004")),
      ("PP005, warm", frame("top_warm_pp005")),
      ("PP004, clay", frame("top_clay_pp004")),
      ("PP005, clay", frame("top_clay_pp005")),
      ("reference: the painted top at 600 px per metre", ref600)]],
    ["ENV-005 PP005 close up beside PP004, each tree alone at the origin under the same camera and lights. Rows 1 to 3 "
     "show the crowns enlarged 2.67 times over the native scale, row 4 the tops enlarged 5.33 times.",
     "What changed: PP004's fingered fans end in 3 to 5 short rounded tips on the rim of a broad palm, with notches "
     "between; tips facing the key light are lighter and warmer; the fans facing a camera bend down further, so their "
     "tips form the lower edge over the trunk; 6 inward backings instead of 25; shorter liners; the lower left "
     "paddle lowered. Bell and half tiers are PP004's.",
     "The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its boughs, top and "
     "colours, not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pp005_sheet_detail.png"))

# ---- detail, the other views
NAMES = {"comp": "composition view", "side90": "side view (from Godot +X)", "reverse": "reverse view (from Godot -Z)",
         "low": "low view"}
angles = row_sheet(
    [[("%s at 300 px per metre: PP004, warm" % NAMES[v], frame("detail_%s_warm_pp004" % v)),
      ("PP005, warm", frame("detail_%s_warm_pp005" % v)),
      ("PP004, clay", frame("detail_%s_clay_pp004" % v)),
      ("PP005, clay", frame("detail_%s_clay_pp005" % v))] for v in ("comp", "side90", "reverse", "low")],
    ["ENV-005 PP005 close up beside PP004 from the composition, side, reverse and low views, each tree alone at the "
     "origin under the same camera and lights, 300 px per metre.",
     "Side and reverse: 39.8 degrees down, from Godot +X and from Godot -Z. " + TURNED,
     LIGHTS])
angles.save(os.path.join(D, "pp005_sheet_angles.png"))

# ---- clearance
p4, p3 = c4["pp005"], c4["pp004"]
f140 = c4["figure_1_40_m"]
ring = chk["reported"]["lowest_foliage_over_the_figures_ring_m"]
clearance = row_sheet(
    [[("level view along Godot -Z at 300 px per metre, clay: figure 0.579 m right of the pivot, 1.35 m post 0.579 m left, 0.32 m collider ring",
       frame("clear_clay_side")),
      ("the same, neutral light", frame("clear_color_side"))],
     [("the same things from the native direction (39.8 degrees down), clay", frame("clear_clay_native")),
      ("the same, neutral light", frame("clear_color_native"))]],
    ["ENV-005 PP005 clearance near a figure 1.35 m tall, 0.579 m from the pivot. The stand-in is a head 0.27 m in "
     "radius on a body 0.259 m in radius; the body's radius is assumed (0.579 m less the 0.32 m collider).",
     "check_pp005.py stands that figure at 72 places round the tree. PP005: foliage reaches at most %.3f m into it, "
     "at %d of 72 places at all, %d places clear. PP004 by the same measure: %.3f m, at %d places, %d clear."
     % (p4["deepest_m"], p4["places_with_any"], p4["places_clear"], p3["deepest_m"], p3["places_with_any"], p3["places_clear"]),
     "With a figure of 1.40 m: PP005 at most %.3f m, more than 0.04 m at %d of 72 places; PP004 %.3f m, at %d places. "
     "No place is reached deeper than in PP004, for either figure."
     % (f140["pp005"]["deepest_m"], f140["pp005"]["places_with_more_than_0_04_m"], f140["pp004"]["deepest_m"],
        f140["pp004"]["places_with_more_than_0_04_m"]),
     "Lowest foliage: PP005 %.3f m, PP004 %.3f m. Over the ring a figure stands on (0.32 to 0.84 m from the axis) the "
     "lowest foliage lies at %.3f to %.3f m (median %.3f); PP004's at %.3f to %.3f m (median %.3f). Greatest drop "
     "below PP004 in one sector of 15 degrees: %.4f m."
     % (c4["lowest_foliage_m"], c4["pp004_lowest_foliage_m"], ring["pp005"]["least"], ring["pp005"]["greatest"],
        ring["pp005"]["median"], ring["pp004"]["least"], ring["pp004"]["greatest"], ring["pp004"]["median"],
        c4["greatest_drop_below_pp004_in_a_sector_m"]),
     "Wood: the trunk is PP004's. From 0.80 to 1.45 m up no wood beyond %.3f m by vertices and %.3f m in plane cuts."
     % (c4["greatest_wood_radius_0_80_to_1_45_m"], c4["greatest_wood_radius_in_plane_cuts_m"]),
     LIGHTS])
clearance.save(os.path.join(D, "pp005_sheet_clearance.png"))
print("sheets", compare.size, detail.size, angles.size, clearance.size)
