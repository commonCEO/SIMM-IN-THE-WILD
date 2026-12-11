"""Camp light mock sheet (Fable). Evidence only: render previews, no asset, no Godot setting.

  python3 camp_light_mock_sheet.py <neutral.png> <warm.png> <out.png>

Both inputs come from camp_size_mock.py with the same arguments (the sizes the reference implies); the second one
with MOCK_LIGHT=warm. The sheet stacks them and prints the colour of the lit and the shaded ground in each, beside
the same patches of the approved reference. The reference is read from Codex's branch with git at run time, and no
pixel of it is stored. Patches are boxes in reference pixels (2048 by 1270), picked by eye.
"""
import sys, io, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

neutral, warm, out = sys.argv[1:4]
REF_W, REF_H = 2048, 1270
PW = 1280
PH = round(PW * REF_H / REF_W)
BG, FG = (34, 34, 34), (232, 232, 232)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")

# what, reference boxes, our boxes (the shadows fall in other places in our frame)
PATCHES = [
    ("sand in the sun", [(800, 507, 853, 533), (1093, 747, 1147, 773)], [(1093, 747, 1147, 773)]),
    ("sand in shadow", [(1233, 553, 1280, 580), (953, 789, 1013, 808)], [(992, 699, 1045, 725)]),
    ("grass, light patch", [(853, 1013, 933, 1053)], None),          # ours: the lightest fifth of the open grass
    ("grass in tree shadow", [(1120, 160, 1173, 187)], [(293, 547, 373, 592)]),
]
OPEN_GRASS = (800, 960, 1240, 1080)


def mean(im, boxes):
    k = im.width / REF_W
    px = np.concatenate([np.asarray(im.crop(tuple(round(v * k) for v in b))).reshape(-1, 3) for b in boxes])
    return px.mean(0)


def light_fifth(im):
    k = im.width / REF_W
    px = np.asarray(im.crop(tuple(round(v * k) for v in OPEN_GRASS))).reshape(-1, 3).astype(float)
    luma = px @ np.array([0.2126, 0.7152, 0.0722])
    return px[luma >= np.quantile(luma, 0.8)].mean(0)


def luma(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def hexs(c):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in c)


ims = {"neutral": Image.open(neutral).convert("RGB"), "warm": Image.open(warm).convert("RGB")}
rows = []
for what, rb, ob in PATCHES:
    r = mean(ref, rb)
    o = {n: (mean(im, ob) if ob else light_fifth(im)) for n, im in ims.items()}
    rows.append((what, r, o["neutral"], o["warm"]))
    print("PATCH %-22s reference %s  neutral %s  warm %s" % (what, hexs(r), hexs(o["neutral"]), hexs(o["warm"])))
ratio = [luma(rows[1][i]) / luma(rows[0][i]) for i in (1, 2, 3)]
print("RATIO sand shadow over sun (luma): reference %.2f  neutral %.2f  warm %.2f" % tuple(ratio))

M, HEAD, CAP = 12, 126, 30
sheet = Image.new("RGB", (PW + 2 * M, HEAD + 2 * (PH + CAP) + M), BG)
d = ImageDraw.Draw(sheet)
lines = [
    "Camp light mock. The camp size mock's second panel (the sizes the reference implies) under two Blender light rigs. "
    "Same scene, same camera, same assets.",
    "Ground colour, reference / neutral rig / warm rig:   " +
    ";   ".join("%s %s / %s / %s" % (w, hexs(r), hexs(a), hexs(b)) for w, r, a, b in rows[:2]),
    "   " + ";   ".join("%s %s / %s / %s" % (w, hexs(r), hexs(a), hexs(b)) for w, r, a, b in rows[2:]) +
    ".   Sand, shadow over sun (luma): %.2f / %.2f / %.2f." % tuple(ratio),
    "Warm rig: sun colour (1.0, 0.86, 0.62) at 3.4 with a 10 degree disc, fill (0.50, 0.55, 0.40) at 0.60, patchy grass, "
    "lighter sand.",
    "Neutral rig: sun (1.0, 0.98, 0.95) at 2.4 with a 4 degree disc, grey fill (0.42, 0.44, 0.47) at 0.55, flat grass.",
    "A Blender study of how far light and ground colour move the frame. It is not a Godot setting and not a game scene; "
    "the three people are stand-in figures. Not tested in Godot.",
]
for i, ln in enumerate(lines):
    d.text((M, 8 + 17 * i), ln, fill=FG, font=FONT)
y = HEAD
for cap, im in (("A. Neutral rig (the rig of every other review render in this folder).", ims["neutral"]),
                ("B. Warm rig.", ims["warm"])):
    d.text((M, y), cap, fill=FG, font=FONT)
    sheet.paste(im.resize((PW, PH), Image.LANCZOS), (M, y + 20))
    y += PH + CAP
sheet.save(out)
print("wrote", out, sheet.size)
