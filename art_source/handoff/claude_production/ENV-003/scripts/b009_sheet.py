"""ENV-003 B009 review sheets (Fable). Run from the repo root after render_birch_b009.py and check_b009.py:

  python3 b009_sheet.py <birch_b009 dir> <frames dir> <birch_b005.glb>

Reads <frames dir>/*.png (the frames of render_birch_b009.py and b009_frame_layout.json), <birch_b009 dir>/check_b009.json,
the bark images inside B009's and B008's GLBs (B008's from ../birch_b008/) and inside the foreground B005's GLB. The
approved reference is read from Codex's branch with `git cat-file` at run time and is not stored here; crops of its
lower-right birches appear inside the sheets. Writes three sheets into <birch_b009 dir>:
  b009_sheet_views.png  the comparison sheet: the painted birches beside B008 (left) and B009 (right) under one camera
                        in the native projection (warm, neutral, clay), the composition view (warm, neutral, clay), the
                        reverse view and the low view, at 112.5 px per metre
  b009_sheet_fork.png   the fork (0.5 to 2.5 m) of B008 and B009, foliage hidden, at 300 px per metre: from the native,
                        reverse, east, west and low directions and the four oblique corners against the grass, clay from
                        three of them, and the check grid through the new faces' texture coordinates
  b009_sheet_bark.png   the three bark images (B008's, B009's and the foreground B005's) alone and tiled, the lower 1.6 m
                        from six sides, the root collar from the four oblique corners, the limbs and all the wood
All frames are Blender renders under stand-in lights. None is a Godot frame.
"""
import io
import json
import os
import struct
import subprocess
import sys

from PIL import Image, ImageDraw

D, R, G5 = sys.argv[1], sys.argv[2], sys.argv[3]
G8 = os.path.join(D, "..", "birch_b008", "birch_b008.glb")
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


def bark_image(path):
    """the base colour image of the material birch_bark, read from the GLB"""
    b = open(path, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    j = json.loads(b[20:20 + jl])
    bin0 = 28 + jl
    m = next(x for x in j["materials"] if x["name"] == "birch_bark")
    im = j["images"][j["textures"][m["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]
    bv = j["bufferViews"][im["bufferView"]]
    o = bin0 + bv.get("byteOffset", 0)
    return im.get("name"), Image.open(io.BytesIO(b[o:o + bv["byteLength"]])).convert("RGB")


def tiled(im, nx, ny, size):
    t = Image.new("RGB", (im.width * nx, im.height * ny))
    for i in range(nx):
        for k in range(ny):
            t.paste(im, (i * im.width, k * im.height))
    return t.resize(size, Image.LANCZOS)


layout = json.load(open(os.path.join(R, "b009_frame_layout.json")))
SAMPLES = layout["samples"]
ck = json.load(open(os.path.join(D, "check_b009.json")))
rl = ck["rules"]
kw = rl["wood_kept_outside_junction"]["detail"]
jb = rl["junction_bark_even"]["detail"]
bi = ck["bark_image"]
LIGHTS = ("Blender renders of the exported GLBs, %d samples, Standard view. Neutral: white sun of strength pi from the "
          "native sun's direction, white ambient 0.5. Approximate warm: sun ffe2b7 at 1.41 pi, fill ffdfb8 at 0.24 pi "
          "and a sky gradient of the native colours; assumed, not Godot. Flat grass stand-in ground (6f7f3e), staging "
          "only, not in the model." % SAMPLES)
FACTS = ("check_b009.py %s. Foliage and palette byte for byte B008's; %d of B008's %d wood triangles kept bit for bit; "
         "%d replaced by %d between %.2f and %.2f m. Open edges above the ground cut: B008 %d, B009 %d. New faces: "
         "bark stretch at most %.2f, none wound against their normals."
         % (ck["result"], kw["kept_bit_for_bit"], kw["b008_triangles"], kw["b008_triangles_not_in_b009"],
            kw["b009_triangles_not_in_b008"], kw["heights_of_new_m"][0], kw["heights_of_new_m"][1],
            ck["wood_topology"]["b008"]["open_above_ground_cut"], ck["wood_topology"]["b009"]["open_above_ground_cut"],
            jb["stretch_max"], ))
BARK = ("Bark image texels darker than luma 100: B008 %.1f %%, B009 %.2f %%, foreground B005 %.2f %%; median sRGB B008 "
        "%s, B009 %s, B005 %s."
        % (100 * bi["b008"]["share_luma_under_100"], 100 * bi["b009"]["share_luma_under_100"],
           100 * bi["b005_foreground"]["share_luma_under_100"], tuple(bi["b008"]["median_srgb"]),
           tuple(bi["b009"]["median_srgb"]), tuple(bi["b005_foreground"]["median_srgb"])))

# ---- views. The reference's own scale is about 212 px per metre; its birches are shown at 112.5 px per metre.
k = 112.5 / 212.0
ref_birch = scaled(ref.crop((1400, 620, 2048, 1270)), k)
views = row_sheet(
    [[("reference, lower-right birches, reduced to 112.5 px per metre", ref_birch),
      ("B008 (left) and B009 (right), native projection (39.8 degrees down), approximate warm light", frame("pair_warm_native"))],
     [("native projection, neutral light", frame("pair_color_native")),
      ("native projection, clay", frame("pair_clay_native"))],
     [("composition view (35.7 down, 12 degrees of yaw), approximate warm light", frame("pair_warm_comp")),
      ("composition view, neutral light", frame("pair_color_comp"))],
     [("composition view, clay", frame("pair_clay_comp")),
      ("reverse view (39.8 down, from behind: B009 now on the left), neutral", frame("pair_color_reverse"))],
     [("reverse view, clay", frame("pair_clay_reverse")),
      ("low view (from Godot (4, 4, 8) towards (0, 2.4, 0)), neutral", frame("pair_color_low"))],
     [("low view, clay", frame("pair_clay_low"))]],
    ["ENV-003 B009 beside B008, unscaled, under one orthographic camera at 112.5 px per metre (the native camera's "
     "scale). B008 stands at x -1.5 m and B009 at +1.5 m. No figure, ruler or other staging.",
     FACTS, BARK, LIGHTS])
views.save(os.path.join(D, "b009_sheet_views.png"))

# ---- the fork
kc = 300.0 / 212.0
ref_trunk = scaled(ref.crop((1560, 900, 1730, 1240)), kc * 0.6)
sides = [("native direction (39.8 down), neutral", "fork_color_native"), ("reverse (yaw 180)", "fork_color_reverse"),
         ("east (yaw 90)", "fork_color_east"), ("west (yaw 270)", "fork_color_west"),
         ("low view (10 down)", "fork_color_low"), ("oblique, 20 down, yaw 45", "fork_color_ob045"),
         ("oblique, yaw 135", "fork_color_ob135"), ("oblique, yaw 225", "fork_color_ob225"),
         ("oblique, yaw 315", "fork_color_ob315"), ("clay, native direction", "fork_clay_native"),
         ("clay, oblique yaw 45", "fork_clay_ob045"), ("clay, oblique yaw 315", "fork_clay_ob315")]
rows = [[("reference, the lower-right birch's trunks at 300 px per metre (shown at 0.6)", ref_trunk)]]
for i in range(0, len(sides), 2):
    r = []
    for lab, nm in sides[i:i + 2]:
        r += [("B008, " + lab, scaled(frame(nm + "_b8"), 0.6)), ("B009, " + lab, scaled(frame(nm + "_b9"), 0.6))]
    rows.append(r)
rows.append([("B008, check grid, native (0.6)", scaled(frame("grid_close_native_b8"), 0.6)),
             ("B009, the same (0.6)", scaled(frame("grid_close_native_b9"), 0.6)),
             ("B008, check grid, reverse (0.6)", scaled(frame("grid_close_reverse_b8"), 0.6)),
             ("B009, the same (0.6)", scaled(frame("grid_close_reverse_b9"), 0.6))])
fork = row_sheet(
    rows,
    ["ENV-003 B009 fork: 0.5 to 2.5 m of B008 and B009, foliage hidden, at 300 px per metre (2.67 times the native "
     "scale; shown at 0.6). From 20 degrees down the line of sight through the fork meets the grass about 3.8 m "
     "behind it, so a hole shows grass.",
     "Check grid: one bark tile is 4 by 4 cells, hue steps round the wood, lightness along it, a black line on each "
     "tile's border; the rebuilt faces carry the same mapping rule as the rest of the wood.",
     FACTS, LIGHTS])
fork.save(os.path.join(D, "b009_sheet_fork.png"))

# ---- the bark
n8, t8 = bark_image(G8)
n9, t9 = bark_image(os.path.join(D, "birch_b009.glb"))
n5, t5 = bark_image(G5)
ref_trunk75 = scaled(ref.crop((1560, 900, 1730, 1240)), kc * 0.6)
assert t8.size == t9.size == (256, 256)
rows = [[("B008's bark image (%s, 256 px), 1.5 times its size" % n8, t8.resize((384, 384), Image.NEAREST)),
         ("B009's (%s, 256 px), the same" % n9, t9.resize((384, 384), Image.NEAREST)),
         ("B005's, %d by %d, at 0.75" % (t5.width, t5.height), t5.resize((round(t5.width * 0.75), round(t5.height * 0.75)), Image.LANCZOS))],
        [("B008's image tiled 4 by 4, straight (no stagger)", tiled(t8, 4, 4, (384, 384))),
         ("B009's image, the same", tiled(t9, 4, 4, (384, 384))),
         ("B005's, %d by %d tiles, same scale" % (1024 // t5.width, 1024 // t5.height),
          tiled(t5, 1024 // t5.width, 1024 // t5.height, (384, 384))),
         ("reference trunks, 300 px per metre (0.6)", ref_trunk75)]]
pairs = [("native, approximate warm light", "close_warm_native"), ("native, neutral", "close_color_native"),
         ("composition view, neutral", "close_color_comp"), ("reverse, neutral", "close_color_reverse"),
         ("east, neutral", "close_color_east"), ("west, neutral", "close_color_west")]
for i in range(0, len(pairs), 2):
    r = []
    for lab, nm in pairs[i:i + 2]:
        r += [("B008, lower 1.6 m, " + lab, scaled(frame(nm + "_b8"), 0.6)),
              ("B009, " + lab, scaled(frame(nm + "_b9"), 0.6))]
    rows.append(r)
for a, b in (("ob045", "ob135"), ("ob225", "ob315")):
    rows.append([("B008, root collar, oblique 20 down, yaw %s" % a[2:], scaled(frame("root_color_%s_b8" % a), 0.6)),
                 ("B009, the same", scaled(frame("root_color_%s_b9" % a), 0.6)),
                 ("B008, root collar, yaw %s" % b[2:], scaled(frame("root_color_%s_b8" % b), 0.6)),
                 ("B009, the same", scaled(frame("root_color_%s_b9" % b), 0.6))])
rows.append([("B008, limbs above 1.1 m, native (0.5)", scaled(frame("limbs_color_native_b8"), 0.5)),
             ("B009 (0.5)", scaled(frame("limbs_color_native_b9"), 0.5)),
             ("B008, limbs, low (0.5)", scaled(frame("limbs_color_low_b8"), 0.5)),
             ("B009 (0.5)", scaled(frame("limbs_color_low_b9"), 0.5)),
             ("B008, all wood, low view (0.5)", scaled(frame("wood_color_b8"), 0.5)),
             ("B009 (0.5)", scaled(frame("wood_color_b9"), 0.5))])
bark = row_sheet(
    rows,
    ["ENV-003 B009 bark: the new image in the same birch_bark material (settings unchanged) against B008's and the "
     "foreground B005's, then the wood of B008 and B009 at 300 px per metre (shown at 0.6) and 200 px per metre "
     "(shown at 0.5), foliage hidden.", BARK, FACTS, LIGHTS])
bark.save(os.path.join(D, "b009_sheet_bark.png"))
print("sheets", views.size, fork.size, bark.size)
