"""ENV-003 O005 review sheets (Fable). Deterministic; reads only renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes only, no colour,
blur or sharpening changes.

  python3 o005_sheet.py <o004_renders_dir> <o005_renders_dir> <out_dir>

Writes:
  o004_vs_o005_same_camera.png  rows O004 / O005 review / O005 game, rendered with the same fixed camera box
                                (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6), so all rows share exact cameras and light
  o005_gameplay_scale.png       reference oak crop at 1:1 beside O004, O005 review and O005 game reference views
                                resized to 117 px/m (the gameplay scale), same 500 x 400 window
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

d4, d5, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
ROWS = [("O004 (43 clusters, 33,396 tris)", d4, "o004"), ("O005 review", d5, "o005review"),
        ("O005 game", d5, "o005game")]

T = 360
cols = [("clay", "ref"), ("color", "ref"), ("clay", "alt"), ("color", "alt"), ("color", "front")]
sheet = Image.new("RGB", (len(cols) * T, len(ROWS) * (T + 22)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for r, (label, rd, pre) in enumerate(ROWS):
    for c, (mode, view) in enumerate(cols):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        x, y = c * T, r * (T + 22)
        sheet.paste(im, (x, y + 22))
        d.text((x + 6, y + 5), f"{label}: {mode} {view}", fill=(230, 230, 230))
sheet.save(f"{out}/o004_vs_o005_same_camera.png")

box = (-2.2, -1.8, -0.05, 2.2, 2.2, 4.6)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
k = 117.0 / px_per_m
W, H = 500, 400
tiles = [("reference oak crop, 1:1", ref.crop((1220, 0, 1720, 400)))]
for label, rd, pre in ROWS:
    im = Image.open(f"{rd}/{pre}_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((label.split(" (")[0] + ", 117 px/m", im.crop((cx - W // 2, cy - H // 2 - 20, cx + W // 2, cy + H // 2 - 20))))
g = Image.new("RGB", (len(tiles) * W, H + 22), (28, 28, 28))
d = ImageDraw.Draw(g)
for i, (label, im) in enumerate(tiles):
    g.paste(im, (i * W, 22))
    d.text((i * W + 6, 5), label, fill=(230, 230, 230))
g.save(f"{out}/o005_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
