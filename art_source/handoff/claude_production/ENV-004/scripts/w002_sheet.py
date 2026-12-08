"""ENV-004 W002 review sheets (Fable). Deterministic; reads only W001 and W002 renders on this branch plus the approved
reference, read from Codex's branch with `git cat-file` at run time and not stored here. Resize and crop only.

  python3 w002_sheet.py <w001_dir> <w002_dir> <out_dir>

Writes:
  w002_same_camera.png       approved reference workbench crop, then rows W001 (CONTROL) and W002: colour and clay
                             ref, colour and clay alt, colour front. Same neutral rig and fixed camera box
                             (-0.75,-0.55,0 .. 0.75,0.50,0.95) for both.
  w002_gameplay_scale.png    reference crop at 1:1, W001 and W002 colour ref at the same on-screen size (about
                             174 px/m), then the three at 2x nearest.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

d1, d2, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
rcrop = ref.crop((960, 350, 1260, 640))
ROWS = [("W001 CONTROL", f"{d1}/renders", "w001"), ("W002", f"{d2}/renders", "w002")]
COLS = [("color", "ref"), ("clay", "ref"), ("color", "alt"), ("clay", "alt"), ("color", "front")]
T = 360
CROP = (90, 150, 810, 870)
sheet = Image.new("RGB", (len(COLS) * T, (T + 22) * 3), (28, 28, 28))
d = ImageDraw.Draw(sheet)
rc = rcrop.resize((T, round(T * rcrop.size[1] / rcrop.size[0])), Image.LANCZOS)
sheet.paste(rc, (0, 22))
d.text((6, 5), "approved reference, workbench crop (enlarged)", fill=(230, 230, 230))
for r, (label, rd, pre) in enumerate(ROWS):
    for c, (mode, view) in enumerate(COLS):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").crop(CROP).resize((T, T), Image.LANCZOS)
        x, y = c * T, (r + 1) * (T + 22)
        sheet.paste(im, (x, y + 22))
        d.text((x + 6, y + 5), f"{label}: {mode} {view}", fill=(230, 230, 230))
sheet.save(f"{out}/w002_same_camera.png")

box = (-0.75, -0.55, 0.0, 0.75, 0.50, 0.95)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
GP = 243 / 1.40
k = GP / px_per_m
w, h = rcrop.size
tiles = [("reference 1:1", rcrop)]
for label, rd, pre in ROWS:
    im = Image.open(f"{rd}/{pre}_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((f"{label} {GP:.0f} px/m", im.crop((cx - w // 2, cy - h // 2 - 10, cx - w // 2 + w, cy - h // 2 - 10 + h))))
g = Image.new("RGB", (3 * w * 2, h + 22 + 2 * h + 22), (28, 28, 28))
d = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    d.text((i * w + 6, 5), label, fill=(230, 230, 230))
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    d.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=(230, 230, 230))
g.save(f"{out}/w002_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
