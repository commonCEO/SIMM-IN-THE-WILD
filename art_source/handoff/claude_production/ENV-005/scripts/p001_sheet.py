"""ENV-005 pine P001 review sheets (Fable). Deterministic; reads P001 renders on this branch and the approved reference,
read from Codex's branch with `git cat-file` at run time and not stored here. Resize and crop only.

  python3 p001_sheet.py <p001_dir> <out_dir>

All P001 renders come from ENV-003/scripts/render_tree.py, neutral rig, box (-1.3,-1.3,0 .. 1.3,1.3,5.6).
Writes:
  p001_reference_compare.png  row 1: the approved reference's pine right of the bench (crop, enlarged), P001 colour at
                              the reference-like view, P001 under the concept-light demo (look_demo.py, offline, not
                              Godot; the warm look, shown apart). Rows 2 and 3: colour and clay at ref, alt, front.
  p001_gameplay_scale.png     a reference crop round that pine at 1:1 beside P001 colour ref at about 174 px/m (the
                              scale measured on the reference workbench; the pine stands at about the bench's depth),
                              then both at 2x nearest.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
T, LBL, BG, FG = 380, 22, (28, 28, 28), (230, 230, 230)
CROP = (130, 0, 770, 900)          # the tree's column in the 900 px renders (aspect 640:900)
TW = round(T * 640 / 900)


def grid(cols, rows):
    im = Image.new("RGB", (cols * TW, rows * (T + LBL)), BG)
    return im, ImageDraw.Draw(im)


def tile(sheet, dr, im, c, r, label):
    x, y = c * TW, r * (T + LBL)
    w = round(im.size[0] * T / im.size[1])
    im = im.resize((w, T), Image.LANCZOS)
    if w > TW:
        im = im.crop(((w - TW) // 2, 0, (w - TW) // 2 + TW, T))
    sheet.paste(im, (x + (TW - im.size[0]) // 2, y + LBL))
    dr.text((x + 6, y + 5), label, fill=FG)


sheet, dr = grid(3, 3)
tile(sheet, dr, ref.crop((1580, 40, 1990, 660)), 0, 0, "approved reference, pine")
tile(sheet, dr, Image.open(f"{d}/renders/p001_color_ref.png").convert("RGB").crop(CROP), 1, 0, "P001 colour ref, neutral")
tile(sheet, dr, Image.open(f"{d}/p001_look_concept.png").convert("RGB"), 2, 0, "P001 concept-light demo (offline)")
for r, mode in ((1, "color"), (2, "clay")):
    for c, view in enumerate(("ref", "alt", "front")):
        tile(sheet, dr, Image.open(f"{d}/renders/p001_{mode}_{view}.png").convert("RGB").crop(CROP), c, r,
             f"P001: {mode} {view}, neutral")
sheet.save(f"{out}/p001_reference_compare.png")

box = (-1.3, -1.3, 0.0, 1.3, 1.3, 5.6)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
GP = 243 / 1.40
k = GP / px_per_m
gcrop = ref.crop((1520, 0, 2040, 700))
w, h = gcrop.size
im = Image.open(f"{d}/renders/p001_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
cx, cy = im.size[0] // 2, im.size[1] // 2
pc = Image.new("RGB", (w, h), (110, 110, 110))
pc.paste(im, (w // 2 - cx, h // 2 - cy))
tiles = [("reference 1:1", gcrop), (f"P001 {GP:.0f} px/m", pc)]
g = Image.new("RGB", (2 * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/p001_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
