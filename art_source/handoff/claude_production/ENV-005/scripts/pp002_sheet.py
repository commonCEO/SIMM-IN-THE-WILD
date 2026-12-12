"""ENV-005 PP002 review sheets (Fable). Run from the repo root after render_pine_pp002.py, check_pp002.py (on PP002
and, with CHECK_STEM=PP001, on PP001) and pp002_colour_compare.py:

  python3 pp002_sheet.py <pine_pp002 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_pine_pp002.py and pp002_frame_layout.json),
<pine_pp002 dir>/check_pp002.json, measures_pp001.json, colour_compare_pp002.json and pine_pp002.glb (for the
embedded palette and bark images). The approved reference is read from Codex's branch with `git cat-file` at run
time and is not stored here; crops of its mid-right pine appear inside the sheets for comparison.
Writes three sheets into <pine_pp002 dir>:
  pp002_sheet_compare.png    the comparison sheet: the painted pine, PP001 and PP002 as black shapes at gameplay
                             size, and the pair in the native projection and the composition view in approximate
                             warm light, neutral light and clay, and in the low view
  pp002_sheet_clearance.png  PP002's trunk and lowest fans with the 1.35 m figure 0.579 m from the pivot, level
                             and from the native direction; the foot
  pp002_sheet_detail.png     the whole crown at 300 px per metre beside the painted pine at the same scale; PP002
                             turned by 0, 90, 180 and 270 degrees; the palette and bark images
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import struct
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
# Taken as 2.95 m, that is about 174 px per metre. ASSUMED: that the painted pine is as tall as PP002.
REF_PPM = 512 / 2.95
REF_TREE = (1560, 60, 2000, 640)
REF_FOOT = (1690, 470, 1880, 640)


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


def glb_image(name):
    data = open(os.path.join(D, "pine_pp002.glb"), "rb").read()
    jl = struct.unpack_from("<I", data, 12)[0]
    gj = json.loads(data[20:20 + jl])
    bin0 = 20 + jl + 8
    for im in gj["images"]:
        if im["name"] == name:
            bv = gj["bufferViews"][im["bufferView"]]
            off = bin0 + bv.get("byteOffset", 0)
            return Image.open(io.BytesIO(data[off:off + bv["byteLength"]])).convert("RGB")
    raise SystemExit("no image %s in the GLB" % name)


def scaled(im, k, how=Image.LANCZOS):
    return im.resize((round(im.width * k), round(im.height * k)), how)


layout = json.load(open(os.path.join(R, "pp002_frame_layout.json")))
SAMPLES = layout["samples"]
chk = json.load(open(os.path.join(D, "check_pp002.json")))
old = json.load(open(os.path.join(D, "measures_pp001.json")))
cc = json.load(open(os.path.join(D, "colour_compare_pp002.json")))
r2, r1 = chk["rules"], old["rules"]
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
fr2, fr1 = r2["fringe"]["detail"], r1["fringe"]["detail"]
s2, s1 = r2["size"]["detail"], r1["size"]["detail"]
compare = row_sheet(
    [[("reference: the mid-right pine at 112.5 px per metre", scaled(ref.crop(REF_TREE), 112.5 / REF_PPM)),
      ("reference at its own scale (about %d px per metre)" % round(REF_PPM), ref.crop(REF_TREE)),
      ("black shapes at gameplay size, native projection: PP001 left, PP002 right", trees_crop("mask_native")),
      ("black shapes, composition view", trees_crop("mask_comp"))],
     [("PP001 (left) and PP002 (right), native projection (39.8 degrees down), approximate warm light", frame("pair_warm_native")),
      ("native projection, neutral light", frame("pair_color_native"))],
     [("native projection, clay", frame("pair_clay_native")),
      ("composition view (35.7 degrees down, 12 degrees of yaw towards +X), approximate warm light", frame("pair_warm_comp"))],
     [("composition view, neutral light", frame("pair_color_comp")),
      ("composition view, clay", frame("pair_clay_comp"))],
     [("low view (10 degrees down), neutral light", frame("pair_color_low")),
      ("low view, clay", frame("pair_clay_low"))]],
    ["ENV-005 PP002 primary camp pine beside PP001 (the pine now in the camp), unscaled, 3.3 m apart, under one "
     "orthographic camera at 112.5 px per metre, the native camera's scale. The figure is 1.35 m tall and stands "
     "0.579 m from PP002's pivot. Ruler 2.0 m, bands of 10 cm.",
     "PP002: %s triangles, crown %.2f by %.2f m across, top %.2f m, lowest foliage %.2f m. PP001: %s triangles, "
     "%.2f by %.2f m, %.2f m, %.2f m."
     % (format(r2["budget"]["detail"]["total"], ","), s2["crown_across_m"][0], s2["crown_across_m"][1], s2["top_m"],
        r2["clearance"]["detail"]["lowest_foliage_m"], format(r1["budget"]["detail"]["total"], ","),
        s1["crown_across_m"][0], s1["crown_across_m"][1], s1["top_m"], r1["clearance"]["detail"]["lowest_foliage_m"]),
     "Share of the crown's shape narrower than 10 cm in the native projection (check_pp002.py, rule fringe): PP002 "
     "%.1f %%, PP001 %.1f %%; narrower than 8 cm: %.1f %% and %.1f %%."
     % (100 * fr2["share_of_silhouette_narrower_than_10_cm"], 100 * fr1["share_of_silhouette_narrower_than_10_cm"],
        100 * fr2["share_narrower_than_8_cm"], 100 * fr1["share_narrower_than_8_cm"]),
     "Needle colours in the warm native frame, in the same share of each crown (colour_compare_pp002.json): "
     + "; ".join((needle_line("painting", cc["reference"]["needles"]), needle_line("PP001", warm["pp001"]["needles"]),
                  needle_line("PP002", warm["pp002"]["needles"]))) + ".",
     "PP002's light is authored on the tree for this orientation: light at the upper left, dark under each tier.",
     LIGHTS])
compare.save(os.path.join(D, "pp002_sheet_compare.png"))

# ---- clearance
c2, c1 = r2["clearance"]["detail"], r1["clearance"]["detail"]
k2, k1 = r2["collider"]["detail"], r1["collider"]["detail"]
f2, f1 = r2["foot"]["detail"], r1["foot"]["detail"]
ring2 = chk["reported"]["lowest_foliage_over_the_figures_ring_m"]
ring1 = old["reported"]["lowest_foliage_over_the_figures_ring_m"]
clearance = row_sheet(
    [[("level view along Godot -Z at 300 px per metre, clay: figure 0.579 m right of the pivot, 1.35 m post 0.579 m left, 0.32 m collider ring",
       frame("clear_clay_side")),
      ("the same, neutral light", frame("clear_color_side"))],
     [("the same things from the native direction (39.8 degrees down), clay", frame("clear_clay_native")),
      ("the same, neutral light", frame("clear_color_native"))],
     [("the foot at 300 px per metre, native direction, clay", frame("foot_clay")),
      ("the same, neutral light", frame("foot_color")),
      ("reference: the painted pine's foot, enlarged to 300 px per metre", scaled(ref.crop(REF_FOOT), 300 / REF_PPM))]],
    ["ENV-005 PP002 clearance near a figure 1.35 m tall, 0.579 m from the pivot (Codex, 528a80e). The stand-in is a "
     "head 0.27 m in radius on a body 0.259 m in radius; the body's radius is assumed (0.579 m less the 0.32 m collider).",
     "check_pp002.py stands that figure at 72 places round the tree. PP002: foliage reaches at most %.3f m into it, "
     "at %d of 72 places at all, %d places clear. PP001 by the same measure: %.3f m, at %d places, %d clear."
     % (c2["foliage_deepest_into_figure_m"], c2["places_with_any"], c2["places_clear"],
        c1["foliage_deepest_into_figure_m"], c1["places_with_any"], c1["places_clear"]),
     "Lowest foliage: PP002 %.2f m, PP001 %.2f m. Over the ring a figure stands on (0.32 to 0.84 m from the axis) the "
     "lowest foliage lies at %.2f to %.2f m (median %.2f); PP001's at %.2f to %.2f m (median %.2f)."
     % (c2["lowest_foliage_m"], c1["lowest_foliage_m"], ring2["least"], ring2["greatest"], ring2["median"],
        ring1["least"], ring1["greatest"], ring1["median"]),
     "Wood: greatest radius %.3f m (collider 0.32 m); from 0.80 to 1.45 m up no wood beyond %.3f m. Trunk's mean radius "
     "at 0.45 m: PP002 %.3f m, PP001 %.3f m."
     % (k2["greatest_wood_radius_m"], c2["greatest_wood_radius_0_80_to_1_45_m"], k2["mean_radius_at_knee_m"]["0.45"],
        k1["mean_radius_at_knee_m"]["0.45"]),
     "Foot at the ground: PP002 reaches %.3f to %.3f m round the axis (greatest over least %.2f); PP001's five roots "
     "%.3f to %.3f m (%.2f)."
     % (f2["least_reach_at_ground_m"], f2["greatest_reach_at_ground_m"], f2["greatest_over_least_at_ground"],
        f1["least_reach_at_ground_m"], f1["greatest_reach_at_ground_m"], f1["greatest_over_least_at_ground"]),
     LIGHTS])
clearance.save(os.path.join(D, "pp002_sheet_clearance.png"))

# ---- detail
pal = scaled(glb_image("pine_pp002_palette"), 12, Image.NEAREST)
bark = scaled(glb_image("pine_pp002_bark"), 0.75)
detail = row_sheet(
    [[("PP002's crown at 300 px per metre, native direction, approximate warm light", frame("detail_warm")),
      ("reference: the painted pine enlarged to 300 px per metre", scaled(ref.crop(REF_TREE), 300 / REF_PPM))],
     [("the same crown, neutral light", frame("detail_color")),
      ("the same crown, clay", frame("detail_clay"))],
     [("PP002 turned by 0, 90, 180 and 270 degrees, native projection, approximate warm light", frame("turn_warm_native")),
      ("palette image (32 by 8 px, shown 12 times enlarged): value left to right, cool row at the top, warm row at the bottom", pal)],
     [("the same four in clay", frame("turn_clay_native")),
      ("bark image (256 by 512 px, shown at 0.75)", bark)]],
    ["ENV-005 PP002 close. Row 1 and 2 show the crown enlarged 2.67 times over the native scale: %d fans in six tiers, "
     "each fan a palm with %s round lobes along its end, %d closed pieces in all."
     % (len(json.load(open(os.path.join(D, "pine_pp002_build_info.json")))["fans"]), "five to ten",
        r2["shells"]["detail"]["pieces"]),
     "Row 3 and 4: the authored light turns with the tree. At 90, 180 and 270 degrees the light side faces away from "
     "the sun of the scene; the tree is made for the delivered orientation.",
     "The painted pine is seen from a lower camera than the game's 39.8 degrees; it is shown for its fans and colours, "
     "not as a projection match.",
     LIGHTS])
detail.save(os.path.join(D, "pp002_sheet_detail.png"))
print("sheets", compare.size, clearance.size, detail.size)
