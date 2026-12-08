"""ENV-004 W003 review sheets (Fable). Deterministic; reads W002 and W003 renders on this branch, the W003 look demo,
and the approved reference, read from Codex's branch with `git cat-file` at run time and not stored here. Resize and
crop only.

  python3 w003_sheet.py <w002_dir> <w003_dir> <out_dir>

Writes:
  w003_reference_compare.png  row 1: approved reference workbench crop (enlarged), W003 under the concept-light demo
                              (scripts/look_demo.py, an offline preview, not Godot).
                              rows 2 and 3: W002 colour, W003 colour, W003 clay, at the ref and alt views of the
                              neutral review rig. W002 framed by its box (-0.75,-0.55,0 .. 0.75,0.50,0.95), W003 by
                              (-0.70,-0.65,0 .. 0.70,0.50,1.05).
  w003_gameplay_scale.png     reference crop at 1:1, W002 and W003 colour ref at the same on-screen size (about
                              174 px/m), then the three at 2x nearest.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

d2, d3, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
rcrop = ref.crop((960, 350, 1260, 640))
T = 400
CROP = (90, 150, 810, 870)
LBL = 22
sheet = Image.new("RGB", (3 * T, 3 * (T + LBL)), (28, 28, 28))
d = ImageDraw.Draw(sheet)


def tile(im, c, r, label):
    x, y = c * T, r * (T + LBL)
    sheet.paste(im.resize((T, T), Image.LANCZOS), (x, y + LBL))
    d.text((x + 6, y + 5), label, fill=(230, 230, 230))


tile(rcrop.resize((T, round(T * rcrop.size[1] / rcrop.size[0])), Image.LANCZOS).crop((0, 0, T, T)), 0, 0,
     "approved reference, workbench crop")
tile(Image.open(f"{d3}/w003_look_concept.png").convert("RGB"), 1, 0, "W003, concept-light demo (offline)")
tile(Image.open(f"{d3}/w003_look_neutral.png").convert("RGB"), 2, 0, "W003, same camera, neutral light")
for r, view in ((1, "ref"), (2, "alt")):
    for c, (label, rd, pre, mode) in enumerate((("W002", f"{d2}/renders", "w002", "color"),
                                                 ("W003", f"{d3}/renders", "w003", "color"),
                                                 ("W003", f"{d3}/renders", "w003", "clay"))):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").crop(CROP)
        tile(im, c, r, f"{label}: {mode} {view}")
sheet.save(f"{out}/w003_reference_compare.png")


def px_per_m(box):
    size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
    rad = math.sqrt(sum(s * s for s in size)) / 2
    half = math.atan(18 / 50)
    dist = rad / math.sin(half) * 1.02
    return 900 / (2 * dist * math.tan(half))


GP = 243 / 1.40
w, h = rcrop.size
tiles = [("reference 1:1", rcrop)]
for label, rd, pre, box in (("W002", f"{d2}/renders", "w002", (-0.75, -0.55, 0.0, 0.75, 0.50, 0.95)),
                            ("W003", f"{d3}/renders", "w003", (-0.70, -0.65, 0.0, 0.70, 0.50, 1.05))):
    k = GP / px_per_m(box)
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
g.save(f"{out}/w003_gameplay_scale.png")
print("SHEETS ok")
