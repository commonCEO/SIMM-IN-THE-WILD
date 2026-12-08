"""ENV-005 pine P003 review sheets (Fable). Deterministic; reads P002 and P003 renders made in the same run with the
same rig and cameras, and the approved reference, read from Codex's branch with `git cat-file` at run time and not
stored here. Resize and crop only.

  python3 p003_sheet.py <p003_dir> <out_dir>

Renders: <p003_dir>/renders/p003_* and <p003_dir>/p002_same_rig/renders/p002_* from render_codex_cams.py (Codex's
orthographic close camera, about 35.7 degrees down, and low alternate, about 10 degrees down; size 6.5 m), and
<p003_dir>/renders/p003_{clay,color}_{ref,alt,front}.png from ../../ENV-003/scripts/render_tree.py (box
-1.7,-1.7,0 .. 1.7,1.7,5.6, wider than P001/P002's for the 3.2 m canopy).
Writes:
  p003_p002_matched.png       rows close and low; columns P002 colour, P003 colour, P002 clay, P003 clay.
  p003_reference_compare.png  the reference pine crop beside P003 colour at the close camera and at the ref view,
                              then P003 clay ref, alt and front.
  p003_gameplay_scale.png     reference crop round that pine at 1:1 beside P002 and P003 at about 174 px/m (from the
                              close camera: 1000 px over 6.5 m is 153.8 px/m), then all three at 2x nearest.
"""
import io, subprocess, sys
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


C = (150, 60, 850, 980)          # the tree's column in the 1000 px orthographic frames
tiles = []
for view in ("close", "low"):
    for label, path in ((f"P002 colour {view}", f"{d}/p002_same_rig/renders/p002_color_{view}.png"),
                        (f"P003 colour {view}", f"{d}/renders/p003_color_{view}.png"),
                        (f"P002 clay {view}", f"{d}/p002_same_rig/renders/p002_clay_{view}.png"),
                        (f"P003 clay {view}", f"{d}/renders/p003_clay_{view}.png")):
        tiles.append((label, load(path, C)))
sheet(tiles, 4, 420).save(f"{out}/p003_p002_matched.png")

R = (130, 0, 770, 900)
tiles = [("approved reference, pine", ref.crop((1580, 40, 1990, 660))),
         ("P003 colour, Codex close camera", load(f"{d}/renders/p003_color_close.png", C)),
         ("P003 colour ref view", load(f"{d}/renders/p003_color_ref.png", R)),
         ("P003 clay ref", load(f"{d}/renders/p003_clay_ref.png", R)),
         ("P003 clay alt", load(f"{d}/renders/p003_clay_alt.png", R)),
         ("P003 clay front", load(f"{d}/renders/p003_clay_front.png", R))]
sheet(tiles, 3, 400).save(f"{out}/p003_reference_compare.png")

GP = 243 / 1.40
k = GP / (1000 / 6.5)
gcrop = ref.crop((1520, 0, 2040, 700))
w, h = gcrop.size
tiles = [("reference 1:1", gcrop)]
for label, path in (("P002", f"{d}/p002_same_rig/renders/p002_color_close.png"), ("P003", f"{d}/renders/p003_color_close.png")):
    im = load(path).resize((round(1000 * k), round(1000 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    pc = Image.new("RGB", (w, h), (110, 110, 110))
    pc.paste(im, (w // 2 - cx, h // 2 - cy))
    tiles.append((f"{label} {GP:.0f} px/m, close camera", pc))
g = Image.new("RGB", (3 * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/p003_gameplay_scale.png")
print("SHEETS scale", round(k, 4))
