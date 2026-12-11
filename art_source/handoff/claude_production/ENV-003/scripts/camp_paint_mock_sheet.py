"""Camp paint mock sheet (Fable). Evidence only: render previews, no asset, no Godot setting.

  python3 camp_paint_mock_sheet.py <warm.png> <warm_retoned.png> <out.png>

Both inputs come from camp_size_mock.py with MOCK_LIGHT=warm and the same arguments (the sizes the reference
implies). In the second one the oak and the pine are scratch copies whose foliage paint went through
reband_foliage_study.py. The sheet stacks the two frames and prints the crown bands of each beside the same boxes
of the approved reference. The reference is read from Codex's branch with git at run time, and no pixel of it is
stored: the swatches are means over a tenth of a box's pixels. Boxes are in reference pixels (2048 by 1270),
picked by eye inside one oak crown and one pine crown.
"""
import sys, io, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

before, after, out = sys.argv[1:4]
REF_W, REF_H = 2048, 1270
PW = 1280
PH = round(PW * REF_H / REF_W)
BG, FG, DIM = (34, 34, 34), (232, 232, 232), (170, 170, 170)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")

BOXES = [("oak crown", (70, 200, 400, 400)), ("pine crown", (1690, 200, 1890, 440))]
POINTS = (0.10, 0.25, 0.50, 0.75, 0.90)
W = np.array([0.2126, 0.7152, 0.0722])


def bands(im, box):
    """Mean colour of the pixels within 4 % of each point, the box's pixels sorted by luma."""
    k = im.width / REF_W
    a = np.asarray(im.crop(tuple(round(v * k) for v in box))).reshape(-1, 3).astype(float)
    a = a[np.argsort(a @ W)]
    n = len(a)
    return [a[max(0, int((q - 0.04) * n)):int((q + 0.04) * n) + 1].mean(0) for q in POINTS]


def hexs(c):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in c)


ims = [("warm rig, paint as in the studies", Image.open(before).convert("RGB")),
       ("warm rig, paint re-toned", Image.open(after).convert("RGB"))]
table = []
for what, box in BOXES:
    rows = [("reference", bands(ref, box))] + [(n, bands(im, box)) for n, im in ims]
    table.append((what, rows))
    for n, b in rows:
        print("BANDS %-11s %-34s %s  luma %s" % (what, n, " ".join(hexs(c) for c in b),
                                               " ".join("%3d" % round(float(c @ W)) for c in b)))

M, CAP = 12, 30
SW, SH, LAB = 62, 20, 236
TXT = [
    "Camp paint mock. The camp light mock's warm frame twice: with the oak and pine paint as in the studies, and with "
    "their foliage texels re-toned by a curve.",
    "Same scene, camera, light and geometry in both panels. Only the foliage part of two albedo images differs. "
    "The outlined boxes are where the bands are read.",
    "Swatches: the colour at the 10, 25, 50, 75 and 90 % points of each box, its pixels sorted by luma. "
    "The number under a swatch is its luma, 0 to 255.",
    "A Blender study on scratch copies. No asset, no Godot setting, not tested in Godot. The three people are "
    "stand-in figures.",
]
HEAD = 8 + 17 * len(TXT) + 10 + 3 * (SH + 18) + 14
sheet = Image.new("RGB", (PW + 2 * M, HEAD + 2 * (PH + CAP) + M), BG)
d = ImageDraw.Draw(sheet)
for i, ln in enumerate(TXT):
    d.text((M, 8 + 17 * i), ln, fill=FG, font=FONT)
y0 = 8 + 17 * len(TXT) + 10
for g, (what, rows) in enumerate(table):
    x0 = M + g * (PW // 2)
    for r, (n, b) in enumerate(rows):
        y = y0 + r * (SH + 18)
        d.text((x0, y + 3), "%s, %s" % (what, n) if r == 0 else "   " + n, fill=FG, font=FONT)
        for j, c in enumerate(b):
            x = x0 + LAB + j * (SW + 4)
            d.rectangle((x, y, x + SW, y + SH), fill=tuple(int(round(v)) for v in c))
            d.text((x + 2, y + SH + 1), "%d" % round(float(c @ W)), fill=DIM, font=FONT)
y = HEAD
for cap, (n, im) in zip(("A. Warm rig, paint as in the studies (the light mock's panel B).",
                         "B. Warm rig, oak and pine foliage paint re-toned. Everything else as in A."), ims):
    d.text((M, y), cap, fill=FG, font=FONT)
    panel = im.resize((PW, PH), Image.LANCZOS)
    pd = ImageDraw.Draw(panel)
    for _, box in BOXES:
        pd.rectangle(tuple(round(v * PW / REF_W) for v in box), outline=(255, 255, 255), width=1)
    sheet.paste(panel, (M, y + 20))
    y += PH + CAP
sheet.save(out)
print("wrote", out, sheet.size)
