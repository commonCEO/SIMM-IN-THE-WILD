"""ENV-004 tent T002 review sheets (Fable). Deterministic; reads T001 and T002 renders on this branch and the approved
reference, read from Codex's branch with `git cat-file` at run time and not stored here. Resize and crop only.

  python3 t002_sheet.py <t001_dir> <t002_dir> <out_dir>

All T001 and T002 renders come from ENV-003/scripts/render_tree.py with the same neutral rig, the same box
(-1.0,-1.15,0 .. 1.0,1.15,1.80) and the same cameras, so they match pixel for pixel in scale; the close canvas views
use box (0.1,-0.9,0 .. 1.15,0.9,1.15) for both. Writes:
  t002_t001_matched.png       columns ref (azimuth -68, 40 deg down), alt (from the back left), front, close canvas;
                              rows T001 colour, T002 colour, T001 clay, T002 clay. Neutral light only.
  t002_reference_compare.png  approved reference tent crop, T002 under the concept-light demo (scripts/look_demo.py,
                              offline, not Godot; the warm look, shown apart), T002 and T001 neutral at that camera.
  t002_gameplay_scale.png     a wider reference crop round the tent at 1:1 beside T001 and T002 colour ref at about
                              174 px/m (scale measured on the reference workbench, so it holds at the bench's depth;
                              the reference tent stands further back), then all three at 2x nearest.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

d1, d2, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
T, LBL, BG, FG = 360, 22, (28, 28, 28), (230, 230, 230)
CROP = (60, 60, 840, 840)
VIEWS = ("ref", "alt", "front", "close")


def render(ver, mode, view):
    base = d1 if ver == "t001" and view != "close" else d2
    return Image.open(f"{base}/renders/{ver}_{mode}_{view}.png").convert("RGB").crop(CROP)


def grid(cols, rows):
    im = Image.new("RGB", (cols * T, rows * (T + LBL)), BG)
    return im, ImageDraw.Draw(im)


def tile(sheet, dr, im, c, r, label):
    x, y = c * T, r * (T + LBL)
    sheet.paste(im.resize((T, T), Image.LANCZOS), (x, y + LBL))
    dr.text((x + 6, y + 5), label, fill=FG)


sheet, dr = grid(4, 4)
for r, (ver, mode) in enumerate((("t001", "color"), ("t002", "color"), ("t001", "clay"), ("t002", "clay"))):
    for c, view in enumerate(VIEWS):
        tile(sheet, dr, render(ver, mode, view), c, r, f"{ver.upper()}: {mode} {view}, neutral")
sheet.save(f"{out}/t002_t001_matched.png")

rcrop = ref.crop((400, 350, 770, 680))
rc = rcrop.resize((T, round(T * rcrop.size[1] / rcrop.size[0])), Image.LANCZOS)
pad = Image.new("RGB", (T, T), BG)
pad.paste(rc, (0, (T - rc.size[1]) // 2))
sheet, dr = grid(4, 1)
tile(sheet, dr, pad, 0, 0, "approved reference, tent crop")
tile(sheet, dr, Image.open(f"{d2}/t002_look_concept.png").convert("RGB"), 1, 0, "T002, concept-light demo (offline)")
tile(sheet, dr, Image.open(f"{d2}/t002_look_neutral.png").convert("RGB"), 2, 0, "T002, same camera, neutral light")
tile(sheet, dr, Image.open(f"{d1}/t001_look_neutral.png").convert("RGB"), 3, 0, "T001, same camera, neutral light")
sheet.save(f"{out}/t002_reference_compare.png")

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
tiles = [("reference 1:1", gcrop)]
for ver, base in (("t001", d1), ("t002", d2)):
    im = Image.open(f"{base}/renders/{ver}_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)),
                                                                                  Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((f"{ver.upper()} {GP:.0f} px/m", im.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h))))
n = len(tiles)
g = Image.new("RGB", (n * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/t002_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
