"""ENV-003 foliage gate G005 template sheet (Fable). Run from the repo root:

  python3 g005_sheet.py <renders_dir> <out_png>                          (G005: p0, t1, t2, t3 from one folder)
  python3 g005_sheet.py --rows <out_png> <dir>/<prefix>=<label> ...       (any rows, e.g. G005 t1 beside G005b)

Rows: (1) the approved reference oak crops, resized only, and a 120 px 1:1 reference crop (gameplay size) with a
3x nearest-neighbour enlargement of the same pixels; then one row per cluster (G004 hand proof p0, templates t1 to
t3): clay and neutral colour at the reference and the lower alternate camera, then the colour reference view at
gameplay size (117 px/m, the G001 to G004 figure) as a 1:1 crop and as a 3x nearest-neighbour enlargement.

Renders use the fixed box -0.36,-0.32,0,0.36,0.32,0.44 with render_tree.py's camera (50 mm lens, 36 mm sensor,
distance = radius / sin(fov/2) x 1.02). The reference is read from Codex's branch with git cat-file at run time and
is not stored on this branch.
"""
import io, math, subprocess, sys
from PIL import Image, ImageDraw

if sys.argv[1] == "--rows":
    out = sys.argv[2]
    ROWS = [(spec.split("=", 1)[0], spec.split("=", 1)[1]) for spec in sys.argv[3:]]
else:
    rdir, out = sys.argv[1:3]
    ROWS = [(f"{rdir}/g005_{t}", lab) for t, lab in (("p0", "G004 hand proof"), ("t1", "G005 t1 lean-heavy"),
                                                     ("t2", "G005 t2 tall back-leaning"), ("t3", "G005 t3 low wide"))]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")

box = [-0.36, -0.32, 0.0, 0.36, 0.32, 0.44]
rad = math.dist(box[:3], box[3:]) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
render_ppm = 900 / (2 * dist * math.tan(half))
REF_PPM = 117.0
k = REF_PPM / render_ppm
T, H, G = 360, 24, 120


def game(im):
    s = max(1, round(900 * k))
    im = im.resize((s, s), Image.LANCZOS)
    c = s // 2
    return im.crop((c - G // 2, c - G // 2, c + G // 2, c + G // 2))


def boxed(im):
    t = Image.new("RGB", (T, T), (40, 40, 40))
    t.paste(im, ((T - im.width) // 2, (T - im.height) // 2))
    return t


r1 = ref.crop((60, 160, 60 + G, 160 + G))
tiles = [[("reference oak crop (resized)", ref.crop((1220, 0, 1720, 400)).resize((T, T * 400 // 500))),
          ("reference oak crop (resized)", ref.crop((0, 100, 520, 700)).resize((T * 520 // 600, T))),
          ("reference 1:1, 120 px (gameplay size)", boxed(r1)),
          ("same reference pixels, 3x", r1.resize((T, T), Image.NEAREST))]]
for pre, lab in ROWS:
    base = pre.rsplit("/", 1)[-1]
    tid = base if sys.argv[1] == "--rows" else base.split("_", 1)[1]   # short id on the G005 sheet
    row = []
    for mode, view in (("clay", "ref"), ("clay", "alt"), ("color", "ref"), ("color", "alt")):
        row.append((f"{lab}: {mode} {view}", Image.open(f"{pre}_{mode}_{view}.png").convert("RGB")))
    g = game(Image.open(f"{pre}_color_ref.png").convert("RGB"))
    row.append((f"{tid} colour ref at 117 px/m, 1:1", boxed(g)))
    row.append((f"{tid} same pixels, 3x", g.resize((T, T), Image.NEAREST)))
    tiles.append(row)

cols = max(len(r) for r in tiles)
W = Image.new("RGB", (cols * T, len(tiles) * (T + H)), (28, 28, 28))
d = ImageDraw.Draw(W)
for r, row in enumerate(tiles):
    for c, (lab, im) in enumerate(row):
        x, y = c * T, r * (T + H)
        d.text((x + 6, y + 6), lab, fill=(230, 230, 230))
        im = im.resize((T, T)) if im.size[0] > T or im.size[1] > T else im
        W.paste(im, (x, y + H))
W.save(out)
print("SHEET", out, W.size, f"render {render_ppm:.1f} px/m, gameplay scale {k:.3f}")
