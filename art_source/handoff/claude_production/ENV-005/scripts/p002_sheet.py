"""ENV-005 pine P002 review sheets (Fable). Deterministic; reads P001 and P002 renders made in the same run with the
same rig and cameras, and the approved reference, read from Codex's branch with `git cat-file` at run time and not
stored here. Resize and crop only.

  python3 p002_sheet.py <p002_dir> <out_dir>

Renders: <p002_dir>/renders/p002_* and <p002_dir>/p001_same_rig/renders/p001_* from render_codex_cams.py (Codex's
orthographic close camera, about 35.7 degrees down, and low alternate, about 10 degrees down; size 6.5 m), and
<p002_dir>/renders/p002_{clay,color}_{ref,alt,front}.png from ../../ENV-003/scripts/render_tree.py (box
-1.3,-1.3,0 .. 1.3,1.3,5.6, as P001's packet).
Writes:
  p002_p001_matched.png       rows close and low; columns P001 colour, P002 colour, P001 clay, P002 clay.
  p002_reference_compare.png  the reference pine crop beside P002 colour at the close camera and at P001's ref view,
                              then P002 clay ref, alt and front.
  p002_gameplay_scale.png     reference crop round that pine at 1:1 beside P001 and P002 at about 174 px/m (from the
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
    for label, path in ((f"P001 colour {view}", f"{d}/p001_same_rig/renders/p001_color_{view}.png"),
                        (f"P002 colour {view}", f"{d}/renders/p002_color_{view}.png"),
                        (f"P001 clay {view}", f"{d}/p001_same_rig/renders/p001_clay_{view}.png"),
                        (f"P002 clay {view}", f"{d}/renders/p002_clay_{view}.png")):
        tiles.append((label, load(path, C)))
sheet(tiles, 4, 420).save(f"{out}/p002_p001_matched.png")

R = (130, 0, 770, 900)
tiles = [("approved reference, pine", ref.crop((1580, 40, 1990, 660))),
         ("P002 colour, Codex close camera", load(f"{d}/renders/p002_color_close.png", C)),
         ("P002 colour ref (P001 packet view)", load(f"{d}/renders/p002_color_ref.png", R)),
         ("P002 clay ref", load(f"{d}/renders/p002_clay_ref.png", R)),
         ("P002 clay alt", load(f"{d}/renders/p002_clay_alt.png", R)),
         ("P002 clay front", load(f"{d}/renders/p002_clay_front.png", R))]
sheet(tiles, 3, 400).save(f"{out}/p002_reference_compare.png")

GP = 243 / 1.40
k = GP / (1000 / 6.5)
gcrop = ref.crop((1520, 0, 2040, 700))
w, h = gcrop.size
tiles = [("reference 1:1", gcrop)]
for label, path in (("P001", f"{d}/p001_same_rig/renders/p001_color_close.png"), ("P002", f"{d}/renders/p002_color_close.png")):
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
g.save(f"{out}/p002_gameplay_scale.png")
print("SHEETS scale", round(k, 4))
