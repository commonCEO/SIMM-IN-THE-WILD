"""ENV-004 tent T001 review sheets (Fable). Deterministic; reads T001 renders on this branch and the approved
reference, read from Codex's branch with `git cat-file` at run time and not stored here. Resize and crop only.

  python3 t001_sheet.py <t001_dir> <out_dir>

Writes:
  t001_reference_compare.png  row 1: approved reference tent crop (enlarged), T001 under the concept-light demo
                              (scripts/look_demo.py, offline, not Godot), T001 neutral light at the same camera.
                              rows 2 and 3: colour and clay at the reference-matched view (azimuth -68, 40 deg down),
                              the alternate view (from the back left) and the straight front view. Neutral rig,
                              box (-1.0,-1.15,0 .. 1.0,1.15,1.80).
  t001_gameplay_scale.png     a wider reference crop round the tent at 1:1 beside T001 colour ref at about 174 px/m
                              (the scale measured on the reference workbench, so it holds at the bench's depth; the
                              reference tent stands further back and reads about a fifth smaller), then both at 2x
                              nearest.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
rcrop = ref.crop((400, 350, 770, 680))
T, LBL = 400, 22
CROP = (60, 60, 840, 840)
sheet = Image.new("RGB", (3 * T, 3 * (T + LBL)), (28, 28, 28))
dr = ImageDraw.Draw(sheet)


def tile(im, c, r, label):
    x, y = c * T, r * (T + LBL)
    sheet.paste(im.resize((T, T), Image.LANCZOS), (x, y + LBL))
    dr.text((x + 6, y + 5), label, fill=(230, 230, 230))


rc = rcrop.resize((T, round(T * rcrop.size[1] / rcrop.size[0])), Image.LANCZOS)
pad = Image.new("RGB", (T, T), (28, 28, 28))
pad.paste(rc, (0, (T - rc.size[1]) // 2))
tile(pad, 0, 0, "approved reference, tent crop")
tile(Image.open(f"{d}/t001_look_concept.png").convert("RGB"), 1, 0, "T001, concept-light demo (offline)")
tile(Image.open(f"{d}/t001_look_neutral.png").convert("RGB"), 2, 0, "T001, same camera, neutral light")
for r, mode in ((1, "color"), (2, "clay")):
    for c, view in enumerate(("ref", "alt", "front")):
        im = Image.open(f"{d}/renders/t001_{mode}_{view}.png").convert("RGB").crop(CROP)
        tile(im, c, r, f"T001: {mode} {view}")
sheet.save(f"{out}/t001_reference_compare.png")

box = (-1.0, -1.15, 0.0, 1.0, 1.15, 1.80)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
GP = 243 / 1.40
k = GP / px_per_m
gcrop = ref.crop((325, 290, 845, 730))
w, h = gcrop.size
im = Image.open(f"{d}/renders/t001_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
cx, cy = im.size[0] // 2, im.size[1] // 2
tiles = [("reference 1:1", gcrop), (f"T001 {GP:.0f} px/m", im.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h)))]
g = Image.new("RGB", (2 * w * 2, h + 22 + 2 * h + 22), (28, 28, 28))
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=(230, 230, 230))
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=(230, 230, 230))
g.save(f"{out}/t001_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
