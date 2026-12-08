"""ENV-004 W004 review sheets (Fable). Deterministic; reads W003 and W004 renders made with the same rig, box and
cameras, and the approved reference, read from Codex's branch with `git cat-file` at run time and not stored here.
Resize, crop and difference only.

  python3 w004_sheet.py <w003_dir> <w004_dir> <out_dir>

Writes:
  w004_w003_matched.png   rows ref, alt and close (colour, neutral rig); columns W003, W004 and their per-pixel
                          difference x4 (black = identical). Geometry and UVs are identical, so any difference is
                          the bake correction.
  w004_gameplay_scale.png reference crop at 1:1, W003 and W004 colour ref at the same on-screen size (about
                          174 px/m), then the three at 2x nearest.
"""
import io, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

d3, d4, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
rcrop = ref.crop((960, 350, 1260, 640))

T, LBL = 450, 22
CROPS = {"ref": (90, 150, 810, 870), "alt": (90, 150, 810, 870), "close": (0, 0, 900, 900)}
rows = ("ref", "alt", "close")
sheet = Image.new("RGB", (3 * T, len(rows) * (T + LBL)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for r, view in enumerate(rows):
    a = Image.open(f"{d3}/renders/w003_color_{view}.png").convert("RGB").crop(CROPS[view])
    b = Image.open(f"{d4}/renders/w004_color_{view}.png").convert("RGB").crop(CROPS[view])
    diff = np.clip(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)) * 4, 0, 255).astype(np.uint8)
    for c, (im, label) in enumerate(((a, f"W003: colour {view}"), (b, f"W004: colour {view}"),
                                     (Image.fromarray(diff), f"difference x4, {view}"))):
        x, y = c * T, r * (T + LBL)
        sheet.paste(im.resize((T, T), Image.LANCZOS), (x, y + LBL))
        d.text((x + 6, y + 5), label, fill=(230, 230, 230))
sheet.save(f"{out}/w004_w003_matched.png")


def px_per_m(box):
    size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
    rad = math.sqrt(sum(s * s for s in size)) / 2
    half = math.atan(18 / 50)
    dist = rad / math.sin(half) * 1.02
    return 900 / (2 * dist * math.tan(half))


GP = 243 / 1.40
BOX = (-0.70, -0.65, 0.0, 0.70, 0.50, 1.05)
w, h = rcrop.size
tiles = [("reference 1:1", rcrop)]
for label, rd, pre in (("W003", f"{d3}/renders", "w003"), ("W004", f"{d4}/renders", "w004")):
    k = GP / px_per_m(BOX)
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
g.save(f"{out}/w004_gameplay_scale.png")
print("SHEETS ok")
