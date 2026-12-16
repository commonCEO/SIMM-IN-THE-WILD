"""ENV-003 B008 review sheets (Fable). Run from the repo root after render_birch_b008.py and check_b008.py:

  python3 b008_sheet.py <birch_b008 dir> <frames dir>

Reads <frames dir>/*.png (the frames of render_birch_b008.py and b008_frame_layout.json), <birch_b008 dir>/check_b008.json
and the bark image inside <birch_b008 dir>/birch_b008.glb. The approved reference is read from Codex's branch with
`git cat-file` at run time and is not stored here; crops of its lower-right birch appear inside the sheets. Writes three
sheets into <birch_b008 dir>:
  b008_sheet_views.png  the comparison sheet: the painted birch beside B004 (left) and B008 (right) under one camera in
                        the native projection (warm, neutral, clay), the composition view, the reverse view and the low
                        view, at 112.5 px per metre
  b008_sheet_close.png  the lower 1.6 m of B004 and B008, foliage hidden, at 300 px per metre from six sides, beside the
                        painted birch's trunk at the same scale
  b008_sheet_uv.png     the check grid through each tree's texture coordinates (close and whole), the limbs close, the
                        whole wood from the low view, and the bark tile itself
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


def glb_image(path, name):
    b = open(path, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + jl])
    bin0 = 28 + jl
    im = next(i for i in j["images"] if i.get("name") == name)
    bv = j["bufferViews"][im["bufferView"]]
    o = bin0 + bv.get("byteOffset", 0)
    return Image.open(io.BytesIO(b[o:o + bv["byteLength"]])).convert("RGB")


layout = json.load(open(os.path.join(R, "b008_frame_layout.json")))
SAMPLES = layout["samples"]
ck = json.load(open(os.path.join(D, "check_b008.json")))
rl = ck["rules"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot. Flat grass stand-in ground (6f7f3e), staging "
          "only, not in the model." % SAMPLES)
FACTS = ("check_b008.py %s: foliage, both images, every wood corner's position and normal, bounds, materials and nodes "
         "are B004's; only the wood's texture coordinates differ. Triangles stretching the bark over 10 times: B004 %d, "
         "B008 %d. Over 3 times: B004 %d, B008 %d (of %d). Density outliers: B004 %d, B008 %d."
         % (ck["result"], rl["no_wrap_jumps"]["detail"]["b004_triangles_stretch_over_10"],
            rl["no_wrap_jumps"]["detail"]["b008_triangles_stretch_over_10"],
            rl["few_stretched"]["detail"]["b004_triangles_stretch_over_3"],
            rl["few_stretched"]["detail"]["b008_triangles_stretch_over_3"], rl["wood_corners_same"]["detail"]["triangles"][0],
            rl["density_even"]["detail"]["b004_outliers"], rl["density_even"]["detail"]["b008_outliers"]))
HOLE = ("Both trees: the dark patch at the fork (1.32 to 1.46 m) is a hole in B004's skin, %d open edges, kept because "
        "the geometry is frozen." % ck["wood_open_edges"]["b008"]["open_edges_above_ground_cut"])

# ---- views. The reference's own scale is about 212 px per metre; its birch is shown at 112.5 px per metre.
k = 112.5 / 212.0
ref_birch = scaled(ref.crop((1400, 620, 2048, 1270)), k)
views = row_sheet(
    [[("reference, lower-right birches, reduced to 112.5 px per metre", ref_birch),
      ("B004 (left) and B008 (right), native projection (39.8 degrees down), approximate warm light", frame("pair_warm_native"))],
     [("native projection, neutral light", frame("pair_color_native")),
      ("native projection, clay", frame("pair_clay_native"))],
     [("composition view (35.7 down, 12 degrees of yaw), approximate warm light", frame("pair_warm_comp")),
      ("composition view, neutral light", frame("pair_color_comp"))],
     [("composition view, clay", frame("pair_clay_comp")),
      ("reverse view (39.8 down, from behind: B008 now on the left), neutral", frame("pair_color_reverse"))],
     [("reverse view, clay", frame("pair_clay_reverse")),
      ("low view (from Godot (4, 4, 8) towards (0, 2.4, 0)), neutral", frame("pair_color_low"))],
     [("low view, clay", frame("pair_clay_low"))]],
    ["ENV-003 B008 beside B004, unscaled, under one orthographic camera at 112.5 px per metre (the native camera's "
     "scale). B004 stands at x -1.5 m and B008 at +1.5 m. No figure, ruler or other staging.",
     FACTS, HOLE, LIGHTS])
views.save(os.path.join(D, "b008_sheet_views.png"))

# ---- close
kc = 300.0 / 212.0
ref_trunk = scaled(ref.crop((1560, 900, 1730, 1240)), kc * 0.75)
pairs = [("native direction, clay", "close_clay_native"), ("native direction, neutral light", "close_color_native"),
         ("native direction, approximate warm light", "close_warm_native"),
         ("composition view, neutral", "close_color_comp"), ("reverse view, neutral", "close_color_reverse"),
         ("east (yaw 90), neutral", "close_color_east"), ("west (yaw 270), neutral", "close_color_west"),
         ("low view, neutral", "close_color_low")]
rows = [[("reference, the lower-right birch's trunks at 300 px per metre (shown at 0.75)", ref_trunk)]]
for i in range(0, len(pairs), 2):
    r = []
    for lab, nm in pairs[i:i + 2]:
        r += [("B004, " + lab, scaled(frame(nm + "_b4"), 0.75)), ("B008, " + lab, scaled(frame(nm + "_b8"), 0.75))]
    rows.append(r)
close = row_sheet(
    rows,
    ["ENV-003 B008 close: the lower 1.6 m of B004 and B008, foliage hidden, at 300 px per metre (2.67 times the native "
     "scale; shown at 0.75).", FACTS, HOLE, LIGHTS])
close.save(os.path.join(D, "b008_sheet_close.png"))

# ---- the texture coordinates
tile = glb_image(os.path.join(D, "birch_b008.glb"), "birch_bark_marks")
rows = []
for a, b in (("native", "reverse"), ("east", "west")):
    rows.append([("B004, check grid, lower 1.6 m, %s" % a, scaled(frame("grid_close_%s_b4" % a), 0.75)),
                 ("B008, the same", scaled(frame("grid_close_%s_b8" % a), 0.75)),
                 ("B004, check grid, lower 1.6 m, %s" % b, scaled(frame("grid_close_%s_b4" % b), 0.75)),
                 ("B008, the same", scaled(frame("grid_close_%s_b8" % b), 0.75))])
rows.append([("B004, check grid, all wood, native (0.6)", scaled(frame("grid_native_b4"), 0.6)),
             ("B008, the same (0.6)", scaled(frame("grid_native_b8"), 0.6)),
             ("B004, check grid, reverse (0.6)", scaled(frame("grid_reverse_b4"), 0.6)),
             ("B008, the same (0.6)", scaled(frame("grid_reverse_b8"), 0.6)),
             ("B004, bark, all wood, low view (0.6)", scaled(frame("wood_color_b4"), 0.6)),
             ("B008, the same (0.6)", scaled(frame("wood_color_b8"), 0.6))])
rows.append([("B004, limbs above 1.1 m, native (0.6)", scaled(frame("limbs_color_native_b4"), 0.6)),
             ("B008 (0.6)", scaled(frame("limbs_color_native_b8"), 0.6)),
             ("B004, limbs, reverse (0.6)", scaled(frame("limbs_color_reverse_b4"), 0.6)),
             ("B008 (0.6)", scaled(frame("limbs_color_reverse_b8"), 0.6)),
             ("B004, limbs, low (0.6)", scaled(frame("limbs_color_low_b4"), 0.6)),
             ("B008 (0.6)", scaled(frame("limbs_color_low_b8"), 0.6))])
rows.append([("the bark image both trees carry (birch_bark_marks, 256 px, unchanged), shown twice its size", tile.resize((512, 512), Image.NEAREST)),
             ("B004, all wood, clay, low view (0.6)", scaled(frame("wood_clay_b4"), 0.6)),
             ("B008, the same (0.6)", scaled(frame("wood_clay_b8"), 0.6))])
uv = row_sheet(
    rows,
    ["ENV-003 B008 texture coordinates. The check grid replaces the bark image through the same coordinates: one bark "
     "tile is 4 by 4 cells, hue steps round the wood (red, yellow, green, blue), lightness steps along it, a black "
     "line marks each tile's border.",
     "B008's rows of marks are staggered: u drifts half a tile per tile of height, so the hue bands lean while the "
     "lightness rows stay level; a broken cell is a seam. Lower grids 300 px per metre, whole-wood grids 200 px per metre.",
     FACTS, HOLE, LIGHTS])
uv.save(os.path.join(D, "b008_sheet_uv.png"))
print("sheets", views.size, close.size, uv.size)
