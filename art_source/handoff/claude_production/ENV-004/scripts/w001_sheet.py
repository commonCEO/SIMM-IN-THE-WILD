"""ENV-004 W001 review sheets (Fable). Deterministic; reads only W001 renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes and crops only,
no colour, blur or sharpening changes.

  python3 w001_sheet.py <w001_dir> <out_dir>

Writes:
  w001_reference_compare.png  approved reference workbench crop (enlarged) beside W001 colour and clay at the
                              reference-like angle, then colour and clay alternate angle and colour front.
                              Neutral light rig, fixed camera box (-0.75,-0.55,0 .. 0.75,0.50,0.95).
  w001_gameplay_scale.png     reference workbench crop at 1:1 beside W001 colour ref at the same on-screen size
                              (about 174 px/m, from the bench's width in the reference), then both at 2x nearest.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

wd, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
RC = (960, 350, 1260, 640)                       # workbench in the approved clearing reference
rcrop = ref.crop(RC)
rd = f"{wd}/renders"

T = 450
CROP = (90, 150, 810, 870)                       # bench area of the 900 px renders
tiles = [("approved reference, workbench crop (enlarged)", rcrop.resize((T, round(T * rcrop.size[1] / rcrop.size[0])),
                                                                        Image.LANCZOS))]
for mode, view in (("color", "ref"), ("clay", "ref"), ("color", "alt"), ("clay", "alt"), ("color", "front")):
    im = Image.open(f"{rd}/w001_{mode}_{view}.png").convert("RGB").crop(CROP).resize((T, T), Image.LANCZOS)
    tiles.append((f"W001 {mode} {view}", im))
sheet = Image.new("RGB", (3 * T, 2 * (T + 22)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for i, (label, im) in enumerate(tiles):
    x, y = (i % 3) * T, (i // 3) * (T + 22)
    sheet.paste(im, (x, y + 22))
    d.text((x + 6, y + 5), label, fill=(230, 230, 230))
sheet.save(f"{out}/w001_reference_compare.png")

box = (-0.75, -0.55, 0.0, 0.75, 0.50, 0.95)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
GP = 243 / 1.40                                  # reference bench is about 243 px wide for its 1.4 m
k = GP / px_per_m
w, h = rcrop.size
im = Image.open(f"{rd}/w001_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
cx, cy = im.size[0] // 2, im.size[1] // 2
gcrop = im.crop((cx - w // 2, cy - h // 2 - 10, cx - w // 2 + w, cy - h // 2 - 10 + h))
g = Image.new("RGB", (2 * w + 4 * w, max(h, 2 * h) + 22), (28, 28, 28))
d = ImageDraw.Draw(g)
row = [("reference 1:1", rcrop), (f"W001 {GP:.0f} px/m", gcrop),
       ("reference 2x nearest", rcrop.resize((2 * w, 2 * h), Image.NEAREST)),
       ("W001 2x nearest", gcrop.resize((2 * w, 2 * h), Image.NEAREST))]
x = 0
for label, t in row:
    g.paste(t, (x, 22))
    d.text((x + 6, 5), label, fill=(230, 230, 230))
    x += t.size[0]
g.save(f"{out}/w001_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
