"""ENV-007 berry bush BR001 review sheets (Fable). Deterministic; resize and crop only. The approved reference is read
from Codex's branch with `git cat-file` at run time and not stored here. No earlier berry bush model is in the shared
channel, so there is no same-rig before/after pair: BR001 is compared with the reference crop only.

  python3 br001_sheet.py <br001_dir> <out_dir>

Renders:
  <br001_dir>/renders/br001_{clay,color}_{ref,alt,front,low}.png from ../../ENV-003/scripts/render_tree.py, box
  -0.45,-0.40,0 .. 0.45,0.40,0.70, views ref (-100 az, 36 down), alt (40 az, 22 down), front (-90 az, 8 down),
  low (-75 az, 10 down)
  <br001_dir>/renders/br001_{clay,color}_{close,low}.png from ../../ENV-005/scripts/render_codex_cams.py (Codex's
  orthographic close camera, about 35.7 degrees down, and low alternate, about 10 degrees down; size 6.5 m)
Writes:
  br001_reference_compare.png  the reference berry shrubs beside BR001 colour and clay at the ref and low views, then
                               alt and front.
  br001_codex_cams.png         BR001 clay and colour at Codex's close and low cameras, cropped round the bush, 3x nearest.
  br001_gameplay_scale.png     reference crop round the two shrubs at 1:1 beside BR001 at about 174 px/m from the close
                               camera (1000 px over 6.5 m is 153.8 px/m), then both at 2x nearest.
"""
import io, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

d, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22


def load(path, crop=None):
    im = Image.open(path).convert("RGB")
    return im.crop(crop) if crop else im


def sheet(tiles, cols, T):
    rows = (len(tiles) + cols - 1) // cols
    g = Image.new("RGB", (cols * T, rows * (T + LBL)), BG)
    dr = ImageDraw.Draw(g)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * T, (i // cols) * (T + LBL)
        w = round(im.size[0] * T / im.size[1])
        im = im.resize((w, T), Image.LANCZOS)
        if w > T:
            im = im.crop(((w - T) // 2, 0, (w - T) // 2 + T, T))
        g.paste(im, (x + (T - im.size[0]) // 2, y + LBL))
        dr.text((x + 6, y + 5), label, fill=FG)
    return g


REF_BUSH = (330, 660, 570, 880)               # the left berry shrub, lower left of the camp
REF_BUSH2 = (550, 780, 740, 940)              # the right one, beside the path
R = d + "/renders/br001_"
W = Image.open(R + "color_ref.png").size[0]
C = (int(W * 0.10), int(W * 0.14), int(W * 0.90), int(W * 0.94))
tiles = [("approved reference, berry shrub (left)", ref.crop(REF_BUSH)),
         ("BR001 colour ref", load(R + "color_ref.png", C)), ("BR001 clay ref", load(R + "clay_ref.png", C)),
         ("approved reference, berry shrub (right)", ref.crop(REF_BUSH2)),
         ("BR001 colour low", load(R + "color_low.png", C)), ("BR001 clay low", load(R + "clay_low.png", C)),
         ("BR001 colour alt", load(R + "color_alt.png", C)), ("BR001 clay alt", load(R + "clay_alt.png", C)),
         ("BR001 colour front", load(R + "color_front.png", C))]
sheet(tiles, 3, 420).save(f"{out}/br001_reference_compare.png")

# Codex's cameras: project the bush's centre (Godot (0, 0.3, 0)) into the close and low frames
PXM = 1000 / 6.5


def project(pos, X, tgt=np.array([0.0, 2.4, 0.0])):
    f = (tgt - pos) / np.linalg.norm(tgt - pos)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    X = X - tgt
    return 500 + X @ r * PXM, 500 - X @ u * PXM


CAMS = {"close": np.array([4.0, 11.5, 12.0]), "low": np.array([4.0, 4.0, 8.0])}
tiles = []
for v, pos in CAMS.items():
    cx, cy = project(pos, np.array([0.0, 0.30, 0.0]))
    box = (round(cx - 90), round(cy - 80), round(cx + 90), round(cy + 80))
    for kind in ("clay", "color"):
        im = load(R + f"{kind}_{v}.png", box)
        tiles.append((f"BR001 {kind} {v} camera, 3x nearest", im.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST)))
sheet(tiles, 2, 480).save(f"{out}/br001_codex_cams.png")

GP = 243 / 1.40                               # reference gameplay scale, px per metre (as the pine and rock packets)
k = GP / PXM
gcrop = ref.crop((300, 620, 780, 980))
w, h = gcrop.size
cx, cy = project(CAMS["close"], np.array([0.0, 0.30, 0.0]))
im = load(R + "color_close.png")
im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
pc = Image.new("RGB", (w, h), (110, 110, 110))
pc.paste(im, (round(w / 2 - cx * k), round(h / 2 - cy * k)))
tiles = [("reference 1:1", gcrop), (f"BR001 {GP:.0f} px/m, close camera", pc)]
g = Image.new("RGB", (2 * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/br001_gameplay_scale.png")
print("SHEETS scale", round(k, 4), "bush px", round(cx, 1), round(cy, 1))
