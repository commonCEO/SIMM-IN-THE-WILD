"""Sheet for the birch clump study, study 2 (Fable). Proposal evidence only.

  python3 b004_clump_study_sheet.py <study1_with_figure.png> <study2_with_figure.png> <study2_low.png> <out.png>

The three renders come from ../../ENV-005/scripts/render_pitch_sweep.py at 1000 px: study 1 and study 2 at 35.7
degrees with SWEEP_PROXY=1.35,1.75 (the plain 1.35 m stand-in figure), and study 2 at 10 degrees without the figure.
The reference is read from Codex's branch with git at run time; only crops are stored.
Row 1: the reference and study 2 drawn so that the player (269 px in the reference) and the figure are the same height.
Row 2: the reference birch at 1:1 beside study 1, study 2 and study 2 from the low camera, at the same player height.
It prints the size on screen, the white wood in view and the foliage colour by luma percentile.
"""
import sys, io, subprocess, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

s1f, s2f, lowf, out = sys.argv[1:5]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG = (34, 34, 34), (232, 232, 232)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except OSError:
    FONT = ImageFont.load_default()
FIG = 160                                        # the player's height in row 1, px
KR, KA = FIG / 269.0, FIG / 195.0
PXM = 1000 / 6.5                                 # the renders: pixels per metre


def scaled(im, k):
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def ours(path, box, k):
    return scaled(Image.open(path).convert("RGB").crop(box), k)


def measure(path, x_max):
    """Size and white wood of the tree in a close-camera render; columns right of x_max hold the figure."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)[:, :x_max] / 255
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    leaf = (hue > 45) & (hue < 130) & (sat > 0.35) & (mx > 0.12)
    bark = (sat > 0.08) & (sat < 0.30) & (mx > 0.30) & (hue < 50)   # warm white bark; the grey ground has no saturation
    tree = leaf | bark
    rows = np.where(tree.sum(1) > 3)[0]
    cols = np.where(tree.sum(0) > 3)[0]
    return {"width": (cols[-1] - cols[0] + 1) / 195.0, "height": (rows[-1] - rows[0] + 1) / 195.0,
            "wood": bark.sum() / 195.0 ** 2}


def bands(im, hue_max):
    """Foliage colour at the 10, 25, 50, 75 and 95 % luma percentiles (each the mean of a 6 % band)."""
    px = []
    for r, g, b in np.asarray(im.convert("RGB")).reshape(-1, 3).tolist():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if 0.11 < h < hue_max and s > 0.35 and v > 0.20:
            px.append((0.2126 * r + 0.7152 * g + 0.0722 * b, r, g, b))
    px.sort()
    n, res = len(px), []
    for q in (0.10, 0.25, 0.50, 0.75, 0.95):
        seg = px[max(0, int((q - 0.03) * n)):int((q + 0.03) * n) + 1]
        res.append("#%02X%02X%02X" % tuple(round(sum(p[i] for p in seg) / len(seg)) for i in (1, 2, 3)))
    return res


m1, m2 = measure(s1f, 720), measure(s2f, 720)
for name, m in (("study 1", m1), ("study 2", m2)):
    print("MEASURE %s: %.2f by %.2f player heights, white wood in view %.2f square player heights"
          % (name, m["width"], m["height"], m["wood"]))
print("BANDS reference crowns:", bands(ref.crop((1440, 690, 1830, 1000)), 0.24))
for name, f in (("study 1", s1f), ("study 2", s2f)):
    print("BANDS %s:" % name, bands(Image.open(f).crop((170, 100, 740, 700)), 0.30))

row1 = [("Reference: the birch; the smith is 290 px tall, the player 269 px", scaled(ref.crop((1230, 380, 1960, 1270)), KR)),
        ("Study 2, the clump look, with the 1.35 m stand-in figure (scratch, not an asset)", ours(s2f, (150, 120, 1000, 900), KA))]
K2 = 269.0 / 195.0                               # row 2: the figure would be as tall as the reference's player at 1:1
row2 = [("Reference birch at 1:1", ref.crop((1380, 650, 1920, 1260))),
        ("Study 1 (proportions only), close camera", ours(s1f, (290, 390, 700, 850), K2)),
        ("Study 2 (clump look), close camera", ours(s2f, (270, 390, 720, 850), K2)),
        ("Study 2, low camera (10 degrees)", ours(lowf, (270, 400, 730, 890), K2))]
W = max(sum(t[1].width for t in row) + 12 * (len(row) + 1) for row in (row1, row2))
h1, h2 = max(t[1].height for t in row1), max(t[1].height for t in row2)
sheet = Image.new("RGB", (W, 104 + h1 + 34 + h2 + 28), BG)
d = ImageDraw.Draw(sheet)
for i, ln in enumerate([
        "Birch clump study (study 2). Study 1's two-trunk birch with the crown rebuilt as separate hanging clumps: more clumps of "
        "more equal size, further apart, each taller than wide,",
        "clump tops closed, leaves flatter, lighter inner leaves, wood without a clump removed. Same size and trunks as study 1. "
        "Row 2: the reference birch at 1:1 and ours at the same player height.",
        "On screen in player heights, width by height: reference 1.81 by 2.11 (by eye); study 1 %.2f by %.2f; study 2 %.2f by %.2f. "
        "White wood in view, in square player heights: reference about 0.5 (by eye); study 1 %.2f; study 2 %.2f."
        % (m1["width"], m1["height"], m2["width"], m2["height"], m1["wood"], m2["wood"]),
        "Close camera, 35.7 degrees. Blender only, neutral light. Not tested in Godot."]):
    d.text((12, 8 + 17 * i), ln, fill=FG, font=FONT)
y = 104
for row, h in ((row1, h1), (row2, h2)):
    x = 12
    for cap, im in row:
        d.text((x, y - 18), cap, fill=FG, font=FONT)
        sheet.paste(im, (x, y))
        x += im.width + 12
    y += h + 34
sheet.save(out)
print("wrote", out, sheet.size)
