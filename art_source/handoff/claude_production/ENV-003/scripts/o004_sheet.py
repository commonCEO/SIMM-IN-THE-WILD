"""ENV-003 O004 review sheets (Fable). Deterministic; reads only renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes only, no colour,
blur or sharpening changes.

  python3 o004_sheet.py <renders_dir> <out_dir>

Writes:
  o003_vs_o004_same_camera.png  rows O003 / O004 / O004 control colours, all rendered with the same fixed camera box
                                (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6), so the three rows share exact cameras
  o004_gameplay_scale.png       reference oak crop at 1:1 beside O003 and O004 reference views resized to 117 px/m
                                (the gameplay scale), cropped to the same 500 x 400 window
  o003_vs_o004_base.png         trunk base from the front colour view, O003 left and O004 right, same crop, 2x
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

rdir, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")

# Sheet 1: same-camera rows
T = 360
cols = [("clay", "ref"), ("color", "ref"), ("clay", "alt"), ("color", "alt"), ("color", "front")]
rows = [("O003", "o003box"), ("O004", "o004"), ("O004 control colours (same geometry)", "o004control")]
sheet = Image.new("RGB", (len(cols) * T, len(rows) * (T + 22)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for r, (label, pre) in enumerate(rows):
    for c, (mode, view) in enumerate(cols):
        m = "o004" if (pre == "o004control" and mode == "clay") else pre   # identical geometry: clay is O004's
        im = Image.open(f"{rdir}/{m}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        x, y = c * T, r * (T + 22)
        sheet.paste(im, (x, y + 22))
        d.text((x + 6, y + 5), f"{label}: {mode} {view}", fill=(230, 230, 230))
sheet.save(f"{out}/o003_vs_o004_same_camera.png")

# Sheet 2: gameplay scale. Camera from render_tree.py: lens 50, sensor 36, distance rad / sin(fov / 2) * 1.02.
box = (-2.2, -1.8, -0.05, 2.2, 2.2, 4.6)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))          # at the box centre plane
k = 117.0 / px_per_m
W, H = 500, 400
tiles = [("reference oak crop, 1:1", ref.crop((1220, 0, 1720, 400)))]
for label, pre in (("O003 colour ref, 117 px/m", "o003box"), ("O004 colour ref, 117 px/m", "o004"),
                   ("O004 clay ref, 117 px/m", "o004")):
    mode = "clay" if "clay" in label else "color"
    im = Image.open(f"{rdir}/{pre}_{mode}_ref.png").convert("RGB")
    im = im.resize((round(900 * k), round(900 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((label, im.crop((cx - W // 2, cy - H // 2 - 20, cx + W // 2, cy + H // 2 - 20))))
g = Image.new("RGB", (len(tiles) * W, H + 22), (28, 28, 28))
d = ImageDraw.Draw(g)
for i, (label, im) in enumerate(tiles):
    g.paste(im, (i * W, 22))
    d.text((i * W + 6, 5), label, fill=(230, 230, 230))
g.save(f"{out}/o004_gameplay_scale.png")
b = Image.new("RGB", (1360, 440))
for i, pre in enumerate(("o003box", "o004")):
    im = Image.open(f"{rdir}/{pre}_color_front.png").convert("RGB").crop((280, 580, 620, 800))
    b.paste(im.resize((680, 440), Image.LANCZOS), (i * 680, 0))
b.save(f"{out}/o003_vs_o004_base.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
