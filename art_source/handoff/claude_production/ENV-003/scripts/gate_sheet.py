"""ENV-003 foliage gate comparison sheet (Fable). Run from the repo root:

  python3 gate_sheet.py <renders_dir> <out_png>                         (G001: rows A and B from one folder)
  python3 gate_sheet.py --rows <out_png> <dir>/<prefix>=<label> ...      (any rows, e.g. G001 A beside G002)

Rows: (1) the approved reference oak crops, resized only; (2) method A and (3) method B at the identical front,
reference and alternate cameras in clay and neutral colour; (4) gameplay size: a 1:1 crop of the reference oak beside
the A and B reference-view renders scaled to the same pixels per metre.

Gameplay scale: the reference oak crown spans about 490 px of the 2048 px reference. Taking it as the 4.2 m review
envelope gives about 117 px/m (a 3.0 m crown would give about 163 px/m; the smaller figure is used, so the insets
are, if anything, a little small). The renders use the fixed box -0.15,-0.95,0,1.90,0.80,1.30 with render_tree.py's
camera (50 mm lens, 36 mm sensor, distance = radius / sin(fov/2) x 1.02), which gives 277 px/m at 900 px.
The reference is read from Codex's branch with git cat-file at run time and is not stored on this branch.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

if sys.argv[1] == "--rows":
    out = sys.argv[2]
    ROWS = [(spec.split("=", 1)[0], spec.split("=", 1)[1]) for spec in sys.argv[3:]]
else:
    rdir, out = sys.argv[1:3]
    ROWS = [(f"{rdir}/g001_a", "A volume + broad leaves"), (f"{rdir}/g001_b", "B branch-led sprays")]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")

box = [-0.15, -0.95, 0.0, 1.90, 0.80, 1.30]
rad = math.dist(box[:3], box[3:]) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
render_ppm = 900 / (2 * dist * math.tan(half))
REF_PPM = 117.0
k = REF_PPM / render_ppm

T = 360
H = 24
tiles = [[("reference oak crop (resized)", ref.crop((1220, 0, 1720, 400))),
          ("reference oak crop (resized)", ref.crop((0, 100, 520, 700)))]]
for pre, lab in ROWS:
    row = []
    for mode in ("clay", "color"):
        for view in ("front", "ref", "alt"):
            row.append((f"{lab}: {mode} {view}", Image.open(f"{pre}_{mode}_{view}.png").convert("RGB")))
    tiles.append(row)


def at_game_scale(path):
    im = Image.open(path).convert("RGB")
    s = max(1, round(900 * k))
    im = im.resize((s, s), Image.LANCZOS)
    c = s // 2
    return im.crop((c - T // 2, c - T // 2, c + T // 2, c + T // 2)) if s > T else im


game = [("reference 1:1 (gameplay size)", ref.crop((60, 160, 60 + T, 160 + T)))]
for pre, lab in ROWS:
    for mode in ("color", "clay"):
        game.append((f"{lab.split()[0]} {mode} ref at {REF_PPM:.0f} px/m", at_game_scale(f"{pre}_{mode}_ref.png")))
tiles.append(game)

cols = max(len(r) for r in tiles)
sheet = Image.new("RGB", (cols * T, len(tiles) * (T + H)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for r, row in enumerate(tiles):
    for c, (label, im) in enumerate(row):
        x, y = c * T, r * (T + H)
        if r < len(tiles) - 1:
            im = im.resize((T, int(T * im.height / im.width)) if im.width >= im.height
                           else (int(T * im.width / im.height), T), Image.LANCZOS)
        cell = Image.new("RGB", (T, T), (40, 40, 40))
        cell.paste(im, ((T - im.width) // 2, (T - im.height) // 2))
        sheet.paste(cell, (x, y + H))
        d.text((x + 6, y + 6), label, fill=(230, 230, 230))
sheet.save(out)
print("SHEET", out, sheet.size, f"render {render_ppm:.1f} px/m, inset scale {k:.3f}")
