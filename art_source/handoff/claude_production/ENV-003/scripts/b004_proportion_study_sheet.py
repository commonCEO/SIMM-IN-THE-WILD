"""ENV-003 birch proportion study sheet (Fable). Evidence only: render previews of a scratch build, not an asset.

  python3 b004_proportion_study_sheet.py <b004_with_figure.png> <study_with_figure.png> <study_low.png> <out.png>

Run from the repo root. The first two are 1000 px close-camera renders from ../../ENV-005/scripts/render_pitch_sweep.py
with SWEEP_PROXY=1.35,<offset> (B004 as delivered, and the study from b004_proportion_study.py), so each carries the
plain 1.35 m stand-in figure, which is 195 px tall there. <study_low.png> is the study from the same script at 10
degrees without the figure. The reference is read from Codex's branch with git at run time; only crops are stored.
Row 1: everything drawn so that the player (269 px in the reference) and the figure are the same height.
Row 2: the reference birch at 1:1 beside the study and B004 at 0.65, at the same player height.
It also prints the measures quoted in the notes: size on screen, the area of white wood in view, trunk width.
"""
import io, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

b004f, studyf, lowf, out = sys.argv[1:5]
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
BASE_Y = 500 + 2.4 * np.cos(np.radians(35.7)) * PXM   # row of the trunk's foot (the camera targets 2.4 m up)


def scaled(im, k):
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def ours(path, box, k):
    return scaled(Image.open(path).convert("RGB").crop(box), k)


def measure(path, x_max):
    """Size, bare trunk and trunk width of the tree in a close-camera render; columns right of x_max hold the figure."""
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
    top, bot = rows[0], rows[-1]
    y_knee = int(BASE_Y - 0.45 * np.cos(np.radians(35.7)) * PXM)
    runs, n, gap = [], 0, 0                     # runs of bark in the knee row; a dark mark may break a run by 4 px
    for v in list(bark[y_knee]) + [False] * 6:
        if v:
            n += 1 + gap if n else 1
            gap = 0
        elif n:
            gap += 1
            if gap > 4:
                runs.append(n)
                n, gap = 0, 0
    return {"width": (cols[-1] - cols[0] + 1) / 195.0, "height": (bot - top + 1) / 195.0,
            "wood": bark.sum() / 195.0 ** 2, "trunk": max(runs) / 195.0 if runs else 0.0}


mb, ms = measure(b004f, 760), measure(studyf, 720)
for name, m in (("B004", mb), ("study", ms)):
    print("MEASURE %s: %.2f by %.2f player heights, white wood in view %.2f square player heights, widest trunk at knee height %.2f"
          % (name, m["width"], m["height"], m["wood"], m["trunk"]))
# The reference's figure is by eye, because its warm painted light does not pass the same colour test: two trunks
# about 55 px wide, in view for about 300 px each, and the branches, over 269 px squared.
REF_WOOD = 0.5

row1 = [("Reference: the birch; the smith is 290 px tall, the player 269 px", scaled(ref.crop((1230, 380, 1960, 1270)), KR)),
        ("B004 as delivered: 4.99 m tall, one trunk forking at 1.25 m", ours(b004f, (150, 120, 1000, 900), KA)),
        ("Proportion study: 2.97 m tall, two trunks from the ground (scratch, not an asset)", ours(studyf, (150, 120, 1000, 900), KA))]
K2 = 269.0 / 195.0                               # row 2: the figure would be as tall as the reference's player at 1:1
row2 = [("Reference birch at 1:1", ref.crop((1380, 650, 1920, 1260))),
        ("Study, close camera, same player height", ours(studyf, (290, 390, 700, 850), K2)),
        ("Study, low camera (10 degrees)", ours(lowf, (290, 400, 710, 890), K2)),
        ("B004 at 0.65, the factor that fits the reference's outline", ours(b004f, (170, 130, 770, 880), K2 * 0.65))]
W = max(sum(t[1].width for t in row) + 12 * (len(row) + 1) for row in (row1, row2))
h1, h2 = max(t[1].height for t in row1), max(t[1].height for t in row2)
sheet = Image.new("RGB", (W, 84 + h1 + 34 + h2 + 28), BG)
d = ImageDraw.Draw(sheet)
for i, ln in enumerate([
        "Birch proportion study. B004's builder run at the size, the trunks and the crown the reference shows beside a 1.35 m player "
        "(the player's height in Codex's game manifest).",
        "Row 1: every tile drawn so that the player and the plain 1.35 m stand-in figure are the same height. Close camera, 35.7 "
        "degrees. Row 2: the reference birch at 1:1 and ours at the same player height.",
        "On screen in player heights, width by height: reference 1.81 by 2.11 (by eye); B004 %.2f by %.2f; study %.2f by %.2f. "
        "White wood in view, in square player heights: reference about %.1f (by eye); B004 %.2f; study %.2f."
        % (mb["width"], mb["height"], ms["width"], ms["height"], REF_WOOD, mb["wood"], ms["wood"]),
        "Trunk width at knee height in player heights: reference about 0.20 for each of two trunks; B004 %.2f; study %.2f. "
        "Blender only, neutral light. Not tested in Godot." % (mb["trunk"], ms["trunk"])]):
    d.text((12, 8 + 17 * i), ln, fill=FG, font=FONT)
y = 80
for row, h in ((row1, h1), (row2, h2)):
    x = 12
    for label, im in row:
        d.text((x, y), label, fill=FG, font=FONT)
        sheet.paste(im, (x, y + 19))
        x += im.width + 12
    y += h + 34
sheet.save(out)
print("wrote", out, sheet.size)
