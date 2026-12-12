"""ENV-008 TU001 review sheets (Fable). Deterministic; resize, crop, tile and paste only. Run from the repo root.

  python3 tu001_sheet.py <packet_dir>

Reads the four maps in <packet_dir> and the Blender check renders in <packet_dir>/renders (render_tu001.py). The
approved reference is read from Codex's branch with `git cat-file` at run time and is not stored here; three crops of
its lawn go into the views sheet for comparison.
Writes into <packet_dir>:
  tu001_sheet_views.png   the comparison sheet. 1:1 crops at 212 px per metre: the reference's lawn, TU001 alone,
                          GU002 on TU001 and the same GU002 patch on a plain floor, under the neutral and the
                          approximate warm light; then the whole patch frames, the low view and the frames at the
                          native camera's scale.
  tu001_sheet_flat.png    TU001 with no grass geometry: 35.7 degrees neutral and warm, the low view, the grazing
                          light on 2 by 2 tiles, and the patch at twice the reference's scale.
  tu001_sheet_maps.png    the four maps reduced to 512 px, a 512 px crop of each at 1:1, and the base colour at 3:1.
  tu001_sheet_repeat.png  the base colour alone, unlit: 2 by 2 tiles at 512 px per tile, 4 by 4 tiles at the native
                          camera's scale, 2 by 2 tiles at the reference's scale; and 1:1 crops of base colour, normal
                          and roughness round the point where four tiles meet, with ticks at the seams.
Roughness is shown stretched (0.90 black to 0.99 white) because the stored greys are all near white.
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

D = sys.argv[1]
R = os.path.join(D, "renders")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")


def scaled(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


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


base = Image.open(os.path.join(D, "tu001_basecolor.png")).convert("RGB")
normal = Image.open(os.path.join(D, "tu001_normal.png")).convert("RGB")
rough_a = np.asarray(Image.open(os.path.join(D, "tu001_roughness.png"))).astype(float) / 255.0
rough = Image.fromarray(np.round(np.clip((rough_a - 0.90) / 0.09, 0, 1) * 255).astype(np.uint8)).convert("RGB")
height_a = np.asarray(Image.open(os.path.join(D, "tu001_height.png"))).astype(float)
height = Image.fromarray(np.round(height_a / 65535.0 * 255).astype(np.uint8)).convert("RGB")
N = base.width

# ---- views: the comparison sheet
LIGHT_N = "neutral light"
LIGHT_W = "APPROXIMATE warm light"
PATCH_CROP = (330, 230, 870, 570)                 # the patch's middle in the 1100 by 700 frames, 540 by 340
FLAT_CROP = (1100, 150, 1640, 490)                # open turf in the 2048 by 1270 frames
NATIVE_CROP = (170, 150, 1270, 750)               # the middle of the 1440 by 900 frames
views = row_sheet([
    [("reference, its lawn at its own 1:1 (a crop; painted, lit, out of focus in places)", ref.crop((620, 930, 1100, 1090))),
     ("reference, lawn right of the path, 1:1 (a crop)", ref.crop((1530, 600, 1730, 760))),
     ("reference, lawn below the rock, 1:1 (a crop)", ref.crop((1340, 700, 1500, 860)))],
    [("TU001 alone, %s, 1:1 crop" % LIGHT_N, frame("tu001_flat_ref35_neutral").crop(FLAT_CROP)),
     ("GU002 on TU001, %s, 1:1 crop" % LIGHT_N, frame("tu001_patch_ref35_neutral").crop(PATCH_CROP)),
     ("the same GU002 patch on a plain floor, %s, 1:1 crop" % LIGHT_N, frame("plain_patch_ref35_neutral").crop(PATCH_CROP))],
    [("TU001 alone, %s, 1:1 crop" % LIGHT_W, frame("tu001_flat_ref35_warm").crop(FLAT_CROP)),
     ("GU002 on TU001, %s, 1:1 crop" % LIGHT_W, frame("tu001_patch_ref35_warm").crop(PATCH_CROP)),
     ("the same GU002 patch on a plain floor, %s, 1:1 crop" % LIGHT_W, frame("plain_patch_ref35_warm").crop(PATCH_CROP))],
    [("GU002 on TU001, 35.7 degrees down, 212 px per metre, %s" % LIGHT_N, frame("tu001_patch_ref35_neutral")),
     ("the same patch on a plain floor (TU001's mean colour and roughness), %s" % LIGHT_N, frame("plain_patch_ref35_neutral"))],
    [("GU002 on TU001, 35.7 degrees down, 212 px per metre, %s" % LIGHT_W, frame("tu001_patch_ref35_warm")),
     ("the same patch on a plain floor, %s" % LIGHT_W, frame("plain_patch_ref35_warm"))],
    [("GU002 on TU001, low view, 10 degrees down, 138.5 px per metre, %s" % LIGHT_N, frame("tu001_patch_low_neutral")),
     ("the same patch on a plain floor, low view, %s" % LIGHT_N, frame("plain_patch_low_neutral"))],
    [("GU002 on TU001 at the native camera's scale, 112.5 px per metre, %s (a 1100 by 600 crop of the 1440 by 900 frame)" % LIGHT_N,
      frame("tu001_native_neutral").crop(NATIVE_CROP)),
     ("the same on a plain floor, 112.5 px per metre, %s" % LIGHT_N, frame("plain_native_neutral").crop(NATIVE_CROP))],
], header=(
    "ENV-008 TU001 short-turf underlay, one seamless tile: 2048 px = 2.0 m. Blender (Cycles) check renders, NOT Godot. The ground is one flat plane; the material repeats every 2.0 m.",
    "Grass geometry: 200 unchanged GU002 tufts on 2 m by 2 m (GU002's height-only layout, 50 per square metre), the same places on every ground and under every light. The tufts cast no shadows.",
    "Plain floor: one flat colour and roughness, the means of TU001's own maps, so that a pair differs in the texture only. Blue-grey figure: a plain 1.35 m stand-in. Ruler: 2.0 m, bands of 10 cm.",
    "Neutral light: white sun of strength pi from the native sun's direction, uniform white ambient 0.5. APPROXIMATE warm light: the native sun and sky numbers of 11 December through ASSUMED formulas,",
    "Blender Standard view. The native Filmic tone map, the adjustments, SSAO and SSIL are NOT reproduced. The warm frames are not an engine match; the native frame decides.",
))
views.save(os.path.join(D, "tu001_sheet_views.png"), optimize=True)

# ---- flat
x2 = frame("tu001_patch_ref35_neutral_x2")
flat = row_sheet([
    [("TU001 alone, 35.7 degrees down, 212 px per metre, %s (2048 px frame reduced to 1024)" % LIGHT_N, scaled(frame("tu001_flat_ref35_neutral"), 1024)),
     ("TU001 alone, the same frame, %s (reduced to 1024)" % LIGHT_W, scaled(frame("tu001_flat_ref35_warm"), 1024))],
    [("TU001 alone, low view, 10 degrees down, 6.5 m frame height, %s (1600 px frame reduced to 1024)" % LIGHT_N, scaled(frame("tu001_flat_low_neutral"), 1024)),
     ("TU001 alone, straight down on 2 by 2 tiles (4 m), white sun 12 degrees above the ground", scaled(frame("tu001_flat_grazing"), 576))],
    [("GU002 on TU001 at twice the reference's scale, 424 px per metre, %s, 1:1 crop" % LIGHT_N, x2.crop((560, 380, 1660, 1040))),
     ("GU002 on TU001 at the native camera's scale, %s, 1:1 crop" % LIGHT_W, frame("tu001_native_warm").crop((400, 200, 1040, 700)))],
], header=(
    "ENV-008 TU001 with no grass geometry, and two more views of the GU002 patch. Blender (Cycles) check renders, NOT Godot.",
    "Neutral light: white sun of strength pi, uniform white ambient 0.5. APPROXIMATE warm light: native sun and sky numbers through ASSUMED formulas, Standard view, no Filmic tone map, no SSAO, no SSIL.",
    "The grazing view exaggerates the relief on purpose: the sun stands 12 degrees above the ground. Blue-grey figure: 1.35 m stand-in. Ruler: 2.0 m, bands of 10 cm.",
))
flat.save(os.path.join(D, "tu001_sheet_flat.png"), optimize=True)

# ---- maps
BOX = (768, 768, 1280, 1280)
ZOOM = (939, 939, 1109, 1109)
maps = row_sheet([
    [("base colour (sRGB), whole tile at 512 px", scaled(base, 512)),
     ("normal (tangent space, OpenGL +Y), whole tile", scaled(normal, 512)),
     ("roughness (linear), stretched: 0.90 black, 0.99 white", scaled(rough, 512)),
     ("height (optional source input), black lowest, white highest", scaled(height, 512))],
    [("base colour, 1:1 crop (0.5 m)", base.crop(BOX)), ("normal, 1:1 crop", normal.crop(BOX)),
     ("roughness, stretched, 1:1 crop", rough.crop(BOX)), ("height, 1:1 crop", height.crop(BOX))],
    [("base colour at 3:1 (170 texels = 16.6 cm)", base.crop(ZOOM).resize((510, 510), Image.NEAREST)),
     ("normal at 3:1", normal.crop(ZOOM).resize((510, 510), Image.NEAREST)),
     ("roughness, stretched, at 3:1", rough.crop(ZOOM).resize((510, 510), Image.NEAREST)),
     ("height at 3:1", height.crop(ZOOM).resize((510, 510), Image.NEAREST))],
], header=("ENV-008 TU001 maps. 2048 px = 2.0 m, so 1 texel = 0.977 mm. Top row: the whole tile reduced to a quarter. "
           "Middle row: texels 768 to 1280 at 1:1. Bottom row: texels 939 to 1109 at 3:1.",))
maps.save(os.path.join(D, "tu001_sheet_maps.png"), optimize=True)

# ---- repeat
a = np.asarray(base).astype(float) / 255.0
lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def reduced(w, reps):
    """The base colour box-filtered in linear light to w px per tile and laid reps by reps."""
    ch = [np.asarray(Image.fromarray(lin[..., c].astype(np.float32), "F").resize((w, w), Image.BOX)) for c in range(3)]
    small = np.clip(np.stack(ch, -1), 0.0, 1.0)
    enc = np.where(small <= 0.0031308, small * 12.92, 1.055 * np.maximum(small, 1e-12) ** (1 / 2.4) - 0.055)
    return Image.fromarray(np.round(np.tile(enc, (reps, reps, 1)) * 255).astype(np.uint8))


def ticked(im, seams):
    """im inside a frame with white ticks at the given seam positions (the same on both axes)."""
    g = Image.new("RGB", (im.width + 24, im.height + 24), BG)
    g.paste(im, (12, 12))
    dr = ImageDraw.Draw(g)
    for s in seams:
        m = 12 + s
        for box in ((m - 1, 0, m, 9), (m - 1, im.height + 14, m, im.height + 23),
                    (0, m - 1, 9, m), (im.width + 14, m - 1, im.width + 23, m)):
            dr.rectangle(box, fill=(255, 255, 255))
    return g


def corner(im, size=512):
    """The place where four tiles meet, at 1:1, with ticks at the two seams."""
    arr = np.roll(np.asarray(im), (N // 2, N // 2), axis=(0, 1))
    c = Image.fromarray(arr).crop((N // 2 - size // 2, N // 2 - size // 2, N // 2 + size // 2, N // 2 + size // 2))
    return ticked(c, [size // 2])


repeat = row_sheet([
    [("2 by 2 tiles (4 m), base colour only, unlit, 512 px per tile. Ticks: the seams.", ticked(reduced(512, 2), [512])),
     ("4 by 4 tiles (8 m) at the native camera's scale, 112.5 px per metre, unlit", ticked(reduced(225, 4), [225, 450, 675]))],
    [("2 by 2 tiles (4 m) at the reference's scale, 212 px per metre, unlit", ticked(reduced(424, 2), [424])),
     ("base colour where four tiles meet, 1:1", corner(base)),
     ("normal where four tiles meet, 1:1", corner(normal))],
    [("roughness (stretched) where four tiles meet, 1:1", corner(rough)), ("height where four tiles meet, 1:1", corner(height))],
], header=("ENV-008 TU001 repeat check, base colour with no light. Reductions are box filters in linear light, as a mip chain would do. "
           "The 1:1 crops are 512 px centred on the point where four tiles meet; the white ticks in the frames mark the seams.",))
repeat.save(os.path.join(D, "tu001_sheet_repeat.png"), optimize=True)
print("wrote", [(n, Image.open(os.path.join(D, n)).size) for n in
                ("tu001_sheet_views.png", "tu001_sheet_flat.png", "tu001_sheet_maps.png", "tu001_sheet_repeat.png")])
