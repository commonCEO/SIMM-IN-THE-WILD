"""ENV-005 pine PA001 review sheets (Fable). Deterministic; resize, crop and paste only. Run from the repo root.

  python3 pa001_sheet.py <pa001_dir> <p005_dir> <out_dir>

Reads <pa001_dir>/renders/pa001_{clay,color}_{close,low}.png and <p005_dir>/renders/p005_{clay,color}_{close,low}.png
(render_codex_cams.py: Codex's orthographic close camera, about 35.7 degrees down, and the low one, about 10 degrees
down; 6.5 m, 1000 px, 96 samples, the same neutral rig; P005's are the committed frames, used in place),
<pa001_dir>/renders/{p005,pa001}_albedo_close.png (../../ENV-003/scripts/render_albedo_close.py: base colour as flat
emission at the close camera), and the albedo atlas inside each GLB. The approved reference is read from Codex's
branch with `git cat-file` at run time and is not stored here.
Writes:
  pa001_p005_matched.png      rows close and low: P005 colour, PA001 colour, P005 clay, PA001 clay. Third row: the
                              reference pine crop, P005 paint only, PA001 paint only, and the clay difference.
  pa001_gameplay_scale.png    reference crop round that pine at 1:1 beside P005 and PA001 at about 174 px/m (from
                              the close camera: 1000 px over 6.5 m is 153.8 px/m), then all three at 2x nearest.
  pa001_terminal_detail.png   one lower-tier edge: colour at close and low, paint only at close; P005 above PA001,
                              3x nearest, no added sharpening.
  pa001_atlas_crop.png        the whole albedo atlas of each at a quarter size, and the 256 px window with the most
                              lit texels (x 768 to 1024, y 1792 to 2048, image rows top down) at 3x nearest.
"""
import io, json, struct, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

d, d5, out = sys.argv[1], sys.argv[2], sys.argv[3]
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


def atlas(glb):
    b = open(glb, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    j, blob = json.loads(b[20:20 + n]), b[28 + n:]
    v = j["bufferViews"][[x for x in j["images"] if x["name"] == "pine_p005_albedo"][0]["bufferView"]]
    return Image.open(io.BytesIO(blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB")


C = (150, 60, 850, 980)          # the tree's column in the 1000 px orthographic frames
tiles = []
for view, deg in (("close", "35.7"), ("low", "10")):
    for label, path in ((f"P005 colour, {deg} degrees down", f"{d5}/renders/p005_color_{view}.png"),
                        (f"PA001 colour, {deg} degrees down", f"{d}/renders/pa001_color_{view}.png"),
                        (f"P005 clay, {deg} degrees down", f"{d5}/renders/p005_clay_{view}.png"),
                        (f"PA001 clay, {deg} degrees down", f"{d}/renders/pa001_clay_{view}.png")):
        tiles.append((label, load(path, C)))
ca = np.asarray(load(f"{d5}/renders/p005_clay_close.png", C)).astype(int)
cb = np.asarray(load(f"{d}/renders/pa001_clay_close.png", C)).astype(int)
diff = np.clip(np.abs(ca - cb) * 16, 0, 255).astype(np.uint8)
ndiff = int((ca != cb).any(-1).sum())
tiles += [("approved reference, pine (a lit painting)", ref.crop((1580, 40, 1990, 660))),
          ("P005 paint only (no light), 35.7 degrees", load(f"{d}/renders/p005_albedo_close.png", C)),
          ("PA001 paint only (no light), 35.7 degrees", load(f"{d}/renders/pa001_albedo_close.png", C)),
          (f"clay close, P005 minus PA001, x16: {ndiff} px differ", Image.fromarray(diff))]
sheet(tiles, 4, 420).save(f"{out}/pa001_p005_matched.png")

GP = 243 / 1.40
k = GP / (1000 / 6.5)
gcrop = ref.crop((1520, 0, 2040, 700))
w, h = gcrop.size
tiles = [("reference 1:1", gcrop)]
for label, path in (("P005", f"{d5}/renders/p005_color_close.png"), ("PA001", f"{d}/renders/pa001_color_close.png")):
    im = load(path).resize((round(1000 * k), round(1000 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    pc = Image.new("RGB", (w, h), (110, 110, 110))
    pc.paste(im, (w // 2 - cx, h // 2 - cy))
    tiles.append((f"{label} {GP:.0f} px/m, close camera, neutral rig", pc))
g = Image.new("RGB", (3 * w * 2, h + 22 + 2 * h + 22), BG)
dr = ImageDraw.Draw(g)
for i, (label, t) in enumerate(tiles):
    g.paste(t, (i * w, 22))
    dr.text((i * w + 6, 5), label, fill=FG)
    g.paste(t.resize((2 * w, 2 * h), Image.NEAREST), (i * 2 * w, h + 44))
    dr.text((i * 2 * w + 6, h + 27), label + ", 2x nearest", fill=FG)
g.save(f"{out}/pa001_gameplay_scale.png")

TD = {"close": (560, 560, 760, 720), "low": (570, 560, 770, 720)}     # a lower-tier edge, right of the trunk (P005's boxes)
tiles = []
for ver, col, alb in (("P005", f"{d5}/renders/p005", f"{d}/renders/p005"), ("PA001", f"{d}/renders/pa001", f"{d}/renders/pa001")):
    for label, path, box in ((f"{ver} colour close", f"{col}_color_close.png", TD["close"]),
                             (f"{ver} colour low", f"{col}_color_low.png", TD["low"]),
                             (f"{ver} paint only close", f"{alb}_albedo_close.png", TD["close"])):
        im = load(path, box)
        tiles.append((label + ", 3x nearest", im.resize((im.size[0] * 3, im.size[1] * 3), Image.NEAREST)))
sheet(tiles, 3, 480).save(f"{out}/pa001_terminal_detail.png")

AW = (768, 1792, 1024, 2048)
a5, a1 = atlas(f"{d5}/pine_p005.glb"), atlas(f"{d}/pine_p005_pa001.glb")
tiles = [("P005 albedo atlas, quarter size", a5.resize((512, 512), Image.LANCZOS)),
         ("PA001 albedo atlas, quarter size", a1.resize((512, 512), Image.LANCZOS)),
         ("P005 atlas x 768..1024, y 1792..2048, 3x nearest", a5.crop(AW).resize((768, 768), Image.NEAREST)),
         ("PA001 same window, 3x nearest", a1.crop(AW).resize((768, 768), Image.NEAREST))]
sheet(tiles, 2, 768).save(f"{out}/pa001_atlas_crop.png")
print("SHEETS scale", round(k, 4), "clay px differing", ndiff)
