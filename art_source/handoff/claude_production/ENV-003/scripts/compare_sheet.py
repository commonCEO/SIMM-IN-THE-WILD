"""ENV-003 comparison sheet (Fable). Unaltered reference crops beside the candidate renders.

  python3 compare_sheet.py <renders_dir> <prefix> <species oak|birch> <out_png>

The reference is read from Codex's branch with `git cat-file` at run time and is not stored on this branch.
Crops are resized only (no colour, blur or sharpening changes). Candidate tiles are the neutral renders as written.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

rdir, pre, species, out = sys.argv[1:5]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
CROPS = {"oak": [(1220, 0, 1720, 400), (0, 100, 520, 700)], "birch": [(1380, 640, 1900, 1240)]}[species]
T = 420
tiles = [("reference crop", ref.crop(c)) for c in CROPS]
for mode, view in (("clay", "ref"), ("color", "ref"), ("clay", "alt"), ("color", "alt"), ("color", "front")):
    tiles.append((f"{pre} {mode} {view}", Image.open(f"{rdir}/{pre}_{mode}_{view}.png").convert("RGB")))
cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * T, rows * (T + 22)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for k, (label, im) in enumerate(tiles):
    w, h = im.size
    s = T / max(w, h)
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    x, y = (k % cols) * T, (k // cols) * (T + 22)
    sheet.paste(im, (x + (T - im.size[0]) // 2, y + 22 + (T - im.size[1]) // 2))
    d.text((x + 6, y + 5), label, fill=(230, 230, 230))
sheet.save(out)
print("SHEET", out, sheet.size)
