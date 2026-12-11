"""ENV-005 pine proportion study sheet (Fable). Evidence only: render previews of a scratch build, not an asset.

  python3 p005_proportion_study_sheet.py <p005_with_figure.png> <study_with_figure.png> <study_renders_dir> <out.png>

Run from the repo root. The first two are 1000 px close-camera renders from render_pitch_sweep.py with
SWEEP_PROXY=1.35,<offset> (P005 as delivered, and the study from p005_proportion_study.py), so each carries the
plain 1.35 m stand-in figure, which is 195 px tall there. <study_renders_dir> holds s_{clay,color}_{close,low}.png of
the study from render_codex_cams.py. The reference is read from Codex's branch with git at run time.
Row 1: everything drawn so that the player (269 px in the reference) and the figure are the same height.
Row 2: the reference pine at 1:1 beside the study at the same player height, from the close and the low camera.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

p005f, studyf, sdir, out = sys.argv[1:5]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG = (34, 34, 34), (232, 232, 232)
FIG = 160                                        # the player's height in row 1, px
KR, KA = FIG / 269.0, FIG / 195.0


def scaled(im, k):
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def ours(path, box, k):
    return scaled(Image.open(path).convert("RGB").crop(box), k)


row1 = [("Reference: right-hand pine; the smith is 290 px tall, the player 269 px", scaled(ref.crop((1180, 40, 2048, 770)), KR)),
        ("P005 as delivered: 5.49 m tall, crown about 3.2 m wide", ours(p005f, (150, 60, 1000, 880), KA)),
        ("Proportion study: 2.89 m tall, crown about 1.8 m wide (scratch, not an asset)", ours(studyf, (150, 60, 1000, 880), KA))]
K2 = 269.0 / 195.0                               # row 2: the figure would be as tall as the reference's player at 1:1
row2 = [("Reference pine at 1:1", ref.crop((1560, 40, 2048, 640))),
        ("Study, close camera, same player height", ours(f"{sdir}/s_color_close.png", (320, 395, 680, 835), K2)),
        ("Study, low camera", ours(f"{sdir}/s_color_low.png", (320, 425, 680, 885), K2)),
        ("Study, clay, close camera", ours(f"{sdir}/s_clay_close.png", (320, 395, 680, 835), K2))]
W = max(sum(t[1].width for t in row) + 12 * (len(row) + 1) for row in (row1, row2))
h1, h2 = max(t[1].height for t in row1), max(t[1].height for t in row2)
sheet = Image.new("RGB", (W, 66 + h1 + 30 + h2 + 24), BG)
d = ImageDraw.Draw(sheet)
for i, ln in enumerate([
        "Pine proportion study. P005's builder run at the size and proportions the reference implies beside a 1.35 m player (the "
        "player's height in Codex's game manifest). Lobe sizes are unchanged in metres.",
        "Row 1: every tile drawn so that the player and the plain 1.35 m stand-in figure are the same height. Close camera, "
        "35.7 degrees. Row 2: the reference pine at 1:1 and the study at the same player height.",
        "On screen at the close camera, reference / P005 / study: crown height over width 1.13 / 1.48 / 1.13; whole height over "
        "crown width 1.38 / 1.60 / 1.40; trunk width over crown width 0.15 / 0.08 / 0.15."]):
    d.text((12, 8 + 14 * i), ln, fill=FG)
y = 58
for row, h in ((row1, h1), (row2, h2)):
    x = 12
    for label, im in row:
        d.text((x, y), label, fill=FG)
        sheet.paste(im, (x, y + 16))
        x += im.width + 12
    y += h + 30
sheet.save(out)
print("wrote", out, sheet.size)
