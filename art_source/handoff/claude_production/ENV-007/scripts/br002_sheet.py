"""ENV-007 berry bush BR002 review sheets (Fable). Deterministic; resize, crop and line drawing only. The approved
reference is read from Codex's branch with `git cat-file` at run time and not stored here.

  python3 br002_sheet.py <br001_dir> <br002_dir> <out_dir>

Renders (BR001's were made with the same scripts, boxes, sizes and samples, so each pair is the same rig):
  <dir>/renders/br00N_{clay,color}_{ref,alt,front,low}.png  ../../ENV-003/scripts/render_tree.py, box
      -0.45,-0.40,0 .. 0.45,0.40,0.70, 1000 px, 128 samples; ref (-100 az, 36 down), alt (40 az, 22 down),
      front (-90 az, 8 down), low (-75 az, 10 down)
  <br002_dir>/renders/codex/br002_{clay,color}_{close,low}.png and
  <br002_dir>/renders/br001_same_rig/br001_{clay,color}_{close,low}.png  ../../ENV-005/scripts/render_codex_cams.py,
      Codex's orthographic close camera (about 35.7 degrees down) and low alternate (about 10 degrees down), 6.5 m,
      1000 px, 96 samples, the same rig for both versions
  <br002_dir>/renders/leaf_{three_quarter,grazing}.png  br002_leaf_detail.py
Writes:
  br002_br001_matched.png      BR001 and BR002, clay and colour, at the four packet views.
  br002_codex_cams.png         BR001 and BR002, clay and colour, at Codex's close and low cameras, cropped round the
                               bush found in each colour render, 3x nearest.
  br002_reference_compare.png  the reference berry shrubs beside BR002 colour and clay.
  br002_gameplay_scale.png     reference crop at 1:1 beside BR001 and BR002 at about 174 px/m from the close camera,
                               then all three at 2x nearest.
  br002_leaf_detail.png        one BR001 and one BR002 leaf (each builder's own leaf code, mid of its shipped ranges,
                               same length) in clay, three-quarter and grazing; their true cross-sections a little below
                               mid-blade (t = 0.42 of the length) plotted to scale from the vertices; and the same crop
                               of the two bushes' colour ref renders at 2x.
"""
import io, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

d1, d2, out = sys.argv[1], sys.argv[2], sys.argv[3]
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


R1, R2 = d1 + "/renders/br001_", d2 + "/renders/br002_"
# Codex's cameras sit in their own folders: in the BR001 packet the close/low render and the packet "low" view share
# a file name, so its Codex low frame was overwritten. BR001 is re-rendered here under the same rig instead.
CR1, CR2 = d2 + "/renders/br001_same_rig/br001_", d2 + "/renders/codex/br002_"
W = Image.open(R2 + "color_ref.png").size[0]
C = (int(W * 0.10), int(W * 0.14), int(W * 0.90), int(W * 0.94))

# 1. same rig, BR001 and BR002, packet views
tiles = []
for v in ("ref", "alt", "front", "low"):
    for kind in ("clay", "color"):
        tiles += [(f"BR001 {kind} {v}", load(R1 + f"{kind}_{v}.png", C)), (f"BR002 {kind} {v}", load(R2 + f"{kind}_{v}.png", C))]
sheet(tiles, 4, 400).save(f"{out}/br002_br001_matched.png")

# 2. Codex's cameras: project the bush's centre (Godot (0, 0.3, 0)) into the close and low frames
PXM = 1000 / 6.5


def project(pos, X, tgt=np.array([0.0, 2.4, 0.0])):
    f = (tgt - pos) / np.linalg.norm(tgt - pos)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    X = X - tgt
    return 500 + X @ r * PXM, 500 - X @ u * PXM


CAMS = {"close": np.array([4.0, 11.5, 12.0]), "low": np.array([4.0, 4.0, 8.0])}
def bush_box(path, half_w=90, half_h=80):
    """Centre of the bush in a colour render: the mean of its saturated (green and blue) pixels. Projecting the
    bush's position missed it in the low frame, so the crop follows the render itself."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    sat = a.max(axis=2) - a.min(axis=2)
    ys, xs = np.nonzero(sat > 40)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    return (round(cx - half_w), round(cy - half_h), round(cx + half_w), round(cy + half_h))


tiles = []
for v in CAMS:
    for kind in ("clay", "color"):
        for tag, R in (("BR001", CR1), ("BR002", CR2)):
            box = bush_box(R + f"color_{v}.png")          # the same box for clay and colour of one version
            im = load(R + f"{kind}_{v}.png", box)
            tiles.append((f"{tag} {kind} {v} camera, 3x nearest", im.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST)))
sheet(tiles, 4, 420).save(f"{out}/br002_codex_cams.png")

# 3. reference
REF_BUSH = (330, 660, 570, 880)               # the left berry shrub, lower left of the camp
REF_BUSH2 = (550, 780, 740, 940)              # the right one, beside the path
tiles = [("approved reference, berry shrub (left)", ref.crop(REF_BUSH)),
         ("BR002 colour ref", load(R2 + "color_ref.png", C)), ("BR002 clay ref", load(R2 + "clay_ref.png", C)),
         ("approved reference, berry shrub (right)", ref.crop(REF_BUSH2)),
         ("BR002 colour low", load(R2 + "color_low.png", C)), ("BR002 clay low", load(R2 + "clay_low.png", C)),
         ("BR002 colour alt", load(R2 + "color_alt.png", C)), ("BR002 clay alt", load(R2 + "clay_alt.png", C)),
         ("BR002 colour front", load(R2 + "color_front.png", C))]
sheet(tiles, 3, 420).save(f"{out}/br002_reference_compare.png")

# 4. gameplay scale
GP = 243 / 1.40                               # reference gameplay scale, px per metre (as the pine and rock packets)
k = GP / PXM
gcrop = ref.crop((300, 620, 780, 980))
w, h = gcrop.size
cx, cy = project(CAMS["close"], np.array([0.0, 0.30, 0.0]))
tiles = [("reference 1:1", gcrop)]
for tag, R in (("BR001", CR1), ("BR002", CR2)):
    im = load(R + "color_close.png")
    im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    pc = Image.new("RGB", (w, h), (110, 110, 110))
    pc.paste(im, (round(w / 2 - cx * k), round(h / 2 - cy * k)))
    tiles.append((f"{tag} {GP:.0f} px/m, close camera", pc))
g = Image.new("RGB", (3 * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/br002_gameplay_scale.png")

# 5. leaf detail: renders, true cross-sections from each builder's own leaf code, and bush crops
HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."


def leaf_code(path, start, end):
    src = open(path).read()
    ns = {"np": np, "math": math}
    exec("def sstep(e0, e1, x):\n    t = np.clip((x - e0) / (e1 - e0), 0, 1)\n    return t * t * (3 - 2 * t)\n", ns)
    exec(src[src.index(start):src.index(end)], ns)
    return ns


old = leaf_code(HERE + "/build_berry_bush_br001.py", "ROWS = (", "def place(")
new = leaf_code(HERE + "/build_berry_bush_br002.py", "RINGS = {", "def place(")
L = 0.20
V1, _ = old["leaf_mesh"](L, 0.64 * L, 0.27, 0.095, -0.02, 0.0, 0.0095)
V2, _ = new["leaf_mesh"](L, 0.70 * L, 0.22, 0.05, -0.02, 0.0, 0.008, curl=0.30, res="full")
i1 = old["ROWS"].index(0.42)                  # BR001: 8 vertices per row, 5 on top then 3 underneath
sec1 = V1[[i1 * 8 + j for j in (0, 1, 2, 3, 4, 7, 6, 5)]]
i2 = new["RINGS"]["full"].index(0.42)         # BR002: 14 vertices per ring, already in order round the section
K = 14
sec2 = V2[i2 * K:(i2 + 1) * K]
PW, PH, S = 1200, 240, 3000.0                 # 3000 px per metre: 1 cm is 30 px
plot = Image.new("RGB", (PW, PH), (236, 236, 232))
dp = ImageDraw.Draw(plot)
for k_, (tag, sec, ox) in enumerate((("BR001", sec1, PW * 0.25), ("BR002", sec2, PW * 0.75))):
    pts = [(ox + y * S, PH * 0.62 - z * S) for (_, y, z) in sec]
    dp.polygon(pts, fill=(150, 150, 146), outline=(30, 30, 30))
    dp.line(pts + [pts[0]], fill=(30, 30, 30), width=2)
    for p in pts:
        dp.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=(200, 40, 40))
    dp.text((ox - 190, 10), f"{tag} true section at 0.42 of the length, {len(sec)} points round it", fill=(20, 20, 20))
dp.line((40, PH - 30, 40 + 0.01 * S, PH - 30), fill=(20, 20, 20), width=3)
dp.text((40, PH - 24), "1 cm", fill=(20, 20, 20))
Lr = d2 + "/renders/leaf_"
CB = (int(W * 0.30), int(W * 0.26), int(W * 0.62), int(W * 0.50))
tiles = [("BR001 leaf, three-quarter (clay, same light)", load(Lr + "three_quarter.png").crop((0, 0, 450, 540))),
         ("BR002 leaf, three-quarter (clay, same light)", load(Lr + "three_quarter.png").crop((450, 0, 900, 540))),
         ("BR001 leaf, grazing", load(Lr + "grazing.png").crop((0, 0, 450, 540))),
         ("BR002 leaf, grazing", load(Lr + "grazing.png").crop((450, 0, 900, 540))),
         ("BR001 colour ref, same crop", load(R1 + "color_ref.png", CB)),
         ("BR002 colour ref, same crop", load(R2 + "color_ref.png", CB)),
         ("BR001 clay ref, same crop", load(R1 + "clay_ref.png", CB)),
         ("BR002 clay ref, same crop", load(R2 + "clay_ref.png", CB))]
top = sheet(tiles, 4, 300)
g = Image.new("RGB", (max(top.size[0], PW), top.size[1] + PH + LBL), BG)
g.paste(top, (0, 0))
g.paste(plot, ((g.size[0] - PW) // 2, top.size[1] + LBL))
ImageDraw.Draw(g).text((6, top.size[1] + 5), "true cross-sections, to scale (red dots: the vertices)", fill=FG)
g.save(f"{out}/br002_leaf_detail.png")
print("SHEETS scale", round(k, 4), "bush px", round(cx, 1), round(cy, 1))
