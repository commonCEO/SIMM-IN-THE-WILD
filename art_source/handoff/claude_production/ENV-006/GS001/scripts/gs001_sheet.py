"""ENV-006 GS001 review sheets (Fable). Deterministic; resize, crop, tile and paste only. Run from the repo root.

  python3 gs001_sheet.py <packet_dir>

Reads the four maps in <packet_dir> and the Blender check renders in <packet_dir>/renders (render_gs001.py). The
approved reference is read from Codex's branch with `git cat-file` at run time and is not stored here; one crop of
its soil goes into the views sheet for comparison.
Writes into <packet_dir>:
  gs001_sheet_views.png   the reference's soil at its own 1:1 beside GS001 at about the same scale (212 px per metre:
                          the 1.35 m stand-in is 261 px tall, the reference's player 269 px); then the 35.7 degree
                          view, the evening view, the low view and the grazing-light view of 2 by 2 tiles.
  gs001_sheet_maps.png    the four maps reduced to 512 px, and a 512 px crop of each at 1:1.
  gs001_sheet_repeat.png  2 by 2 tiles of the base colour alone, unlit; and 1:1 crops of base colour, normal and
                          roughness round the point where four tiles meet, with ticks at the seams.
Roughness is shown stretched (0.85 black to 0.98 white) because the stored greys are all near white.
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


def stretch_rough(a):
    return np.clip((a.astype(float) / 255.0 - 0.85) / (0.98 - 0.85), 0, 1)


base = Image.open(os.path.join(D, "gs001_basecolor.png")).convert("RGB")
normal = Image.open(os.path.join(D, "gs001_normal.png")).convert("RGB")
rough_a = np.asarray(Image.open(os.path.join(D, "gs001_roughness.png")))
rough = Image.fromarray(np.round(stretch_rough(rough_a) * 255).astype(np.uint8)).convert("RGB")
height_a = np.asarray(Image.open(os.path.join(D, "gs001_height.png"))).astype(float)
height = Image.fromarray(np.round(height_a / 65535.0 * 255).astype(np.uint8)).convert("RGB")
N = base.width

# views
ref35 = Image.open(os.path.join(R, "gs001_ref35.png")).convert("RGB")
evening = Image.open(os.path.join(R, "gs001_evening.png")).convert("RGB")
low = Image.open(os.path.join(R, "gs001_low.png")).convert("RGB")
grazing = Image.open(os.path.join(R, "gs001_grazing.png")).convert("RGB")
CROP = (1000, 200, 1480, 520)
views = row_sheet([
    [("reference, its soil at its own 1:1 (a crop)", ref.crop((860, 590, 1340, 910))),
     ("GS001, 35.7 degrees down, 212 px per metre, 1:1 crop", ref35.crop(CROP)),
     ("GS001, the same place under the evening sun, 1:1 crop", evening.crop(CROP))],
    [("GS001, 35.7 degrees down, 212 px per metre, light from the E020 numbers (reduced to 1024 px wide)", scaled(ref35, 1024)),
     ("GS001, the same frame, sun 14 degrees above the ground (reduced to 1024 px wide)", scaled(evening, 1024))],
    [("GS001, low view, 10 degrees down, 6.5 m frame height, E020 numbers, exposed 0.8 stops down (reduced to 1024 px wide)", scaled(low, 1024)),
     ("GS001, straight down on 2 by 2 tiles (4 m), sun 12 degrees above the ground", scaled(grazing, 576))],
], header=(
    "ENV-006 GS001 clearing soil, one seamless tile: 2048 px = 2.0 m. Blender (Cycles) check renders, NOT Godot.",
    "Light of the 35.7 degree and the low view: the numbers Codex recorded for E020 (sun ffe7bd at 1.45, rotation (-43, -40, 0), 5.5 degrees; ambient 0.75). ASSUMED: ambient colour c7d6cf, no tone curve.",
    "Blue-grey figure: a plain 1.35 m stand-in. Ruler: 2.0 m long (one tile span), bands of 10 cm. The ground is one plane; the material repeats every 2.0 m.",
))
views.save(os.path.join(D, "gs001_sheet_views.png"), optimize=True)

# maps
BOX = (768, 768, 1280, 1280)
maps = row_sheet([
    [("base colour (sRGB), whole tile at 512 px", scaled(base, 512)),
     ("normal (tangent space, OpenGL +Y), whole tile", scaled(normal, 512)),
     ("roughness (linear), stretched: 0.85 black, 0.98 white", scaled(rough, 512)),
     ("height (optional source input), black lowest, white highest", scaled(height, 512))],
    [("base colour, 1:1 crop (0.5 m)", base.crop(BOX)), ("normal, 1:1 crop", normal.crop(BOX)),
     ("roughness, stretched, 1:1 crop", rough.crop(BOX)), ("height, 1:1 crop", height.crop(BOX))],
], header=("ENV-006 GS001 maps. 2048 px = 2.0 m, so 1 texel = 0.977 mm. Top row: the whole tile reduced to a quarter. Bottom row: texels 768 to 1280 at 1:1.",))
maps.save(os.path.join(D, "gs001_sheet_maps.png"), optimize=True)

# repeat
half = scaled(base, 512)
two = Image.new("RGB", (1024, 1024))
for i in range(2):
    for j in range(2):
        two.paste(half, (512 * i, 512 * j))


def corner(im, size=512):
    """The place where four tiles meet, at 1:1, inside a frame with ticks at the two seams."""
    a = np.roll(np.asarray(im), (N // 2, N // 2), axis=(0, 1))
    c = Image.fromarray(a).crop((N // 2 - size // 2, N // 2 - size // 2, N // 2 + size // 2, N // 2 + size // 2))
    g = Image.new("RGB", (size + 24, size + 24), BG)
    g.paste(c, (12, 12))
    dr = ImageDraw.Draw(g)
    m = 12 + size // 2
    for box in ((m - 1, 0, m, 9), (m - 1, size + 14, m, size + 23), (0, m - 1, 9, m), (size + 14, m - 1, size + 23, m)):
        dr.rectangle(box, fill=(255, 255, 255))
    return g


framed = Image.new("RGB", (1024 + 24, 1024 + 24), BG)
framed.paste(two, (12, 12))
dr = ImageDraw.Draw(framed)
for box in ((12 + 511, 0, 12 + 512, 9), (12 + 511, 1038, 12 + 512, 1047), (0, 12 + 511, 9, 12 + 512), (1038, 12 + 511, 1047, 12 + 512)):
    dr.rectangle(box, fill=(255, 255, 255))
repeat = row_sheet([
    [("2 by 2 tiles (4 m), base colour only, unlit, 512 px per tile. Ticks: the seams.", framed)],
    [("base colour where four tiles meet, 1:1", corner(base)), ("normal where four tiles meet, 1:1", corner(normal)),
     ("roughness (stretched) where four tiles meet, 1:1", corner(rough))],
], header=("ENV-006 GS001 repeat check. Top: the tile laid 2 by 2 with no light. Bottom: 512 px crops at 1:1 centred on the point where four tiles meet; the white ticks in the frame mark the two seams.",))
repeat.save(os.path.join(D, "gs001_sheet_repeat.png"), optimize=True)
print("wrote", [(n, Image.open(os.path.join(D, n)).size) for n in ("gs001_sheet_views.png", "gs001_sheet_maps.png", "gs001_sheet_repeat.png")])
