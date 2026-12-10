"""ENV-003 O007 review sheets (Fable). Deterministic; reads only renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes and crops only,
no colour, blur or sharpening changes.

  python3 o007_sheet.py <o006_dir> <o007_dir>

Reads  <o006_dir>/renders/o006_{clay,color}_{ref,alt,front}.png        (O006 packet, 900 px, fixed box)
       <o007_dir>/renders/o007_{clay,color}_{ref,alt,front}.png        (same script, box and light rig)
       <o007_dir>/renders/codex/{o006,o007}_{clay,color}_{close,low}.png   (Codex's two cameras, 1000 px, ortho 6.5 m)
       <o007_dir>/renders/detail/{o006,o007}_{clay,color}_detail.png   (one lobe, same tight box for both)
Writes into <o007_dir>:
  o007_o006_matched.png       rows O006 / O007: clay and colour ref and alt, colour front; same fixed camera box
                              (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6) and neutral light rig
  o007_codex_cams.png         rows O006 / O007 at Codex's cameras, whole frames (the whole tree fits at ortho 6.5 m)
  o007_gameplay_scale.png     both reference oak crops at 1:1 beside O006 and O007 at 117 px/m (Codex close camera)
  o007_lobe_detail.png        one lobe, O006 above O007, clay and colour
  o007_reference_compare.png  the reference's left oak beside O006 and O007 (Codex close camera, colour), same height
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

d6, d7 = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG = (28, 28, 28), (230, 230, 230)
ROWS = [("O006 (held PC REVIEW)", f"{d6}/renders", "o006"), ("O007 REVIEW", f"{d7}/renders", "o007")]


def grid(tiles, cols, tw, th, path):
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * (th + 22)), BG)
    dr = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        sh.paste(im, (x, y + 22))
        dr.text((x + 6, y + 5), label, fill=FG)
    sh.save(path)


T = 380
tiles = []
for label, rd, pre in ROWS:
    for mode, view in (("clay", "ref"), ("color", "ref"), ("clay", "alt"), ("color", "alt"), ("color", "front")):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        tiles.append((f"{label}: {mode} {view}", im))
grid(tiles, 5, T, T, f"{d7}/o007_o006_matched.png")

T = 500
tiles = []
for label, _, pre in ROWS:
    for mode, view in (("clay", "close"), ("color", "close"), ("clay", "low"), ("color", "low")):
        im = Image.open(f"{d7}/renders/codex/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        tiles.append((f"{label}: {mode}, Codex {view} camera, whole frame", im))
grid(tiles, 4, T, T, f"{d7}/o007_codex_cams.png")

# gameplay scale: Codex close camera is 1000 px over 6.5 m = 153.85 px/m; 117 px/m is the oak sheets' scale
k = 117.0 / (1000 / 6.5)
W, H = 520, 580
tiles = [("reference, left oak, 1:1", ref.crop((0, 120, 520, 700))),
         ("reference, upper right oak, 1:1", ref.crop((1220, 0, 1740, 400)).crop((0, 0, 520, 400)))]
pad = Image.new("RGB", (W, H), BG)
pad.paste(tiles[1][1], (0, 0))
tiles[1] = (tiles[1][0], pad)
for label, _, pre in ROWS:
    im = Image.open(f"{d7}/renders/codex/{pre}_color_close.png").convert("RGB")
    im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((f"{label}: Codex close camera at 117 px/m", im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))))
grid(tiles, 4, W, H, f"{d7}/o007_gameplay_scale.png")

T = 640
tiles = []
for label, _, pre in ROWS:
    for mode in ("clay", "color"):
        im = Image.open(f"{d7}/renders/detail/{pre}_{mode}_detail.png").convert("RGB").resize((T, T), Image.LANCZOS)
        tiles.append((f"{label}: {mode}, one lobe (right shoulder), same box and camera", im))
grid(tiles, 2, T, T, f"{d7}/o007_lobe_detail.png")

H = 640
r = ref.crop((0, 100, 540, 720))
r = r.resize((round(r.size[0] * H / r.size[1]), H), Image.LANCZOS)
tiles = [("approved reference: left oak (crop, enlarged)", r)]
for label, _, pre in ROWS:
    im = Image.open(f"{d7}/renders/codex/{pre}_color_close.png").convert("RGB").crop((180, 130, 820, 870))
    im = im.resize((round(im.size[0] * H / im.size[1]), H), Image.LANCZOS)
    tiles.append((f"{label}: Codex close camera, neutral rig", im))
wmax = max(t[1].size[0] for t in tiles)
tiles = [(l, (lambda p: (p.paste(i, ((wmax - i.size[0]) // 2, 0)), p)[1])(Image.new("RGB", (wmax, H), BG))) for l, i in tiles]
grid(tiles, 3, wmax, H, f"{d7}/o007_reference_compare.png")
print("SHEETS written")
