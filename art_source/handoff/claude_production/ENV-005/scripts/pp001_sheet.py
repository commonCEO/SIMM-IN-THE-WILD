"""ENV-005 pine PP001 review sheets (Fable). Deterministic; resize, crop and paste only. Run from the repo root.

  python3 pp001_sheet.py <pp001_dir> <pa001_dir> <out_dir>

Reads <pp001_dir>/renders/pp001_{clay,color}_{close,low}.png and <pa001_dir>/renders/pa001_{clay,color}_{close,low}.png
(render_codex_cams.py: Codex's orthographic close camera, about 35.7 degrees down, and the low one, about 10 degrees
down; 6.5 m, 1000 px, 96 samples, the same neutral rig; PA001's are the committed frames, used in place), and
<pp001_dir>/renders/{pa001,pp001}_figure_color_p{35.7,10}.png (render_pitch_sweep.py with SWEEP_PROXY=1.35,<offset>:
the same rig from the close camera's direction with a plain 1.35 m stand-in figure beside the tree). The approved
reference is read from Codex's branch with `git cat-file` at run time and is not stored here.
Writes:
  pp001_pa001_matched.png       rows close and low: PA001 colour, PP001 colour, PA001 clay, PP001 clay, all at the
                                same scale (the frames' own 153.8 px/m), so the size change is what it is.
  pp001_reference_scale.png     the reference round its right-hand pine and player, beside PA001 and PP001 with the
                                1.35 m stand-in, every tile drawn so that the player and the stand-in are equally
                                tall; then PP001 alone at the reference pine's 1:1 size: colour and clay, close and low.
  pp001_gameplay_scale.png      reference crop round that pine at its own 1:1 beside PA001 and PP001 at about
                                174 px/m (the bench scale of every earlier pine sheet) and PP001 at about 212 px/m
                                (the scale at which the stand-in is as tall as the reference's player); then the
                                reference and both PP001 tiles at 2x nearest.
  pp001_lower_bough_detail.png  the lower two tiers, the under-boughs and the trunk: clay and colour at the close and
                                the low camera, 3x nearest, no added sharpening.
The stand-in is a cylinder and a ball, 1.35 m tall (the player's height in Codex's game manifest). It is a
provisional scale for the artist only; Codex uses the actual G001 figure natively.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

d, da, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22


def load(path, crop=None):
    im = Image.open(path).convert("RGB")
    return im.crop(crop) if crop else im


def scaled(im, k, how=Image.LANCZOS):
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), how)


def row_sheet(rows, header=()):
    """rows: lists of (label, image); images keep their size."""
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


# ---------------------------------------------------------------- matched pair, same scale
C = (150, 60, 850, 980)          # the tree's column in the 1000 px orthographic frames (PA001's sheet used the same)
rows = []
for view, deg in (("close", "35.7"), ("low", "10")):
    rows.append([(f"PA001 colour, {deg} degrees down", scaled(load(f"{da}/renders/pa001_color_{view}.png", C), 0.5)),
                 (f"PP001 colour, {deg} degrees down", scaled(load(f"{d}/renders/pp001_color_{view}.png", C), 0.5)),
                 (f"PA001 clay, {deg} degrees down", scaled(load(f"{da}/renders/pa001_clay_{view}.png", C), 0.5)),
                 (f"PP001 clay, {deg} degrees down", scaled(load(f"{d}/renders/pp001_clay_{view}.png", C), 0.5))])
row_sheet(rows, ["PA001 (held P005 geometry, 5.49 m) and PP001 (rebuilt, 2.95 m): the same camera, light, frame and scale. "
                 "Blender Cycles, neutral rig; not Godot."]).save(f"{out}/pp001_pa001_matched.png")

# ---------------------------------------------------------------- beside the reference, by player height
FIG = 200                                         # the player's height on the sheet, px
KR, KA = FIG / 269.0, FIG / 195.0                 # reference player 269 px; the stand-in is 195 px in a 1000 px frame
T = (140, 250, 900, 900)
row1 = [("Reference: right-hand pine and player (a lit painting)", scaled(ref.crop((1180, 40, 2048, 770)), KR)),
        ("PA001, 5.49 m, with the 1.35 m stand-in", scaled(load(f"{d}/renders/pa001_figure_color_p35.7.png", (140, 60, 900, 900)), KA)),
        ("PP001, 2.95 m, with the 1.35 m stand-in", scaled(load(f"{d}/renders/pp001_figure_color_p35.7.png", T), KA))]
K2 = 269.0 / 195.0                                # row 2: the stand-in would be as tall as the reference's player at 1:1
B2 = {"close": (330, 380, 690, 860), "low": (330, 390, 690, 900)}
row2 = [("Reference pine at 1:1", ref.crop((1540, 40, 2010, 660))),
        ("PP001 colour, close, same player height", scaled(load(f"{d}/renders/pp001_color_close.png", B2["close"]), K2)),
        ("PP001 clay, close", scaled(load(f"{d}/renders/pp001_clay_close.png", B2["close"]), K2)),
        ("PP001 colour, low", scaled(load(f"{d}/renders/pp001_color_low.png", B2["low"]), K2)),
        ("PP001 clay, low", scaled(load(f"{d}/renders/pp001_clay_low.png", B2["low"]), K2))]
row_sheet([row1, row2],
          ["Row 1: every tile drawn so that the reference's player and the plain 1.35 m stand-in figure are equally tall "
           "(close camera's direction, 35.7 degrees). The stand-in is a provisional artist scale; Codex uses the actual G001 natively.",
           "Row 2: the reference pine at 1:1 and PP001 at the same player height. Blender Cycles, neutral rig; the reference "
           "is a lit painting with warm light from the upper left."]).save(f"{out}/pp001_reference_scale.png")

# ---------------------------------------------------------------- gameplay scale
GP = 243 / 1.40                                   # the bench scale of every earlier pine sheet, about 174 px/m
PX = 1000 / 6.5                                   # the frames' own scale, 153.8 px/m
GR = PX * 269.0 / 195.0                           # the scale at which the stand-in is as tall as the reference's player
gcrop = ref.crop((1520, 0, 2040, 700))
w, h = gcrop.size
tiles = [("reference at its own 1:1", gcrop)]
for label, path, scale, up in (("PA001", f"{da}/renders/pa001_color_close.png", GP, 0),
                               ("PP001", f"{d}/renders/pp001_color_close.png", GP, 125),
                               ("PP001", f"{d}/renders/pp001_color_close.png", GR, 150)):
    k = scale / PX
    im = load(path).resize((round(1000 * k), round(1000 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    pc = Image.new("RGB", (w, h), (110, 110, 110))
    pc.paste(im, (w // 2 - cx, h // 2 - cy - up))                 # PP001's frame is moved up so its base is in the tile
    tiles.append((f"{label} {scale:.0f} px/m, close camera, neutral rig", pc))
big = [tiles[0], tiles[3], tiles[2]]
HDR = ["Gameplay-sized insets. 174 px/m is the bench scale of every earlier pine sheet. 212 px/m is the scale at which the "
       "plain 1.35 m stand-in is as tall as the reference's player (269 px),",
       "so the last tile is PP001 at the reference pine's own scale. Second row: 2x nearest, no added sharpening. "
       "Blender Cycles, neutral rig; not Godot."]
Y0 = 8 + 15 * len(HDR)
g = Image.new("RGB", (max(len(tiles) * w, len(big) * 2 * w), Y0 + h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, ln in enumerate(HDR):
    dr.text((10, 6 + 15 * i), ln, fill=FG)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, Y0 + 22))
    dr.text((i * w + 6, Y0 + 5), label, fill=FG)
for i, (label, t) in enumerate(big):
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, Y0 + h + 44))
    dr.text((i * 2 * w + 6, Y0 + h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/pp001_gameplay_scale.png")

# ---------------------------------------------------------------- lower boughs
LB = {"close": (360, 585, 670, 835), "low": (360, 610, 670, 885)}
rows = []
for view, deg in (("close", "35.7"), ("low", "10")):
    rows.append([(f"PP001 {mode}, {deg} degrees down, 3x nearest",
                  scaled(load(f"{d}/renders/pp001_{mode}_{view}.png", LB[view]), 3, Image.NEAREST))
                 for mode in ("clay", "color")])
row_sheet(rows, ["PP001: the lower two tiers, the three under-boughs, the trunk column and its root flare."]
          ).save(f"{out}/pp001_lower_bough_detail.png")
print("SHEETS gameplay scales px/m", round(GP, 1), round(GR, 1))
