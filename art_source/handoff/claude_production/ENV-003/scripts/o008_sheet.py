"""ENV-003 O008 review sheets (Fable). Deterministic; reads only renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes and crops only,
no colour, blur or sharpening changes.

  python3 o008_sheet.py <o007_dir> <o008_dir>

Reads  <o007_dir>/renders/o007_{clay,color}_{ref,alt,front}.png        (O007 packet, 900 px, fixed box)
       <o007_dir>/renders/codex/o007_{clay,color}_{close,low}.png      (O007 packet, Codex's two cameras, 1000 px)
       <o008_dir>/renders/o008_{clay,color}_{ref,alt,front}.png        (same script, box and light rig)
       <o008_dir>/renders/codex/o008_{clay,color}_{close,low}.png      (same script and cameras)
       <o008_dir>/renders/detail/{o007,o008}_{clay,color}_{detail,dlow}.png   (one lobe, same tight box for both)
Writes into <o008_dir>:
  o008_codex_cams.png         rows O007 / O008 at Codex's cameras (close 35.7 degrees down, low alternate), clay and
                              colour, whole frames. The comparison Codex asked for.
  o008_gameplay_scale.png     both reference oak crops at 1:1 beside O007 and O008 at 117 px/m (Codex close camera,
                              same light), and the two at the low camera
  o008_o007_matched.png       rows O007 / O008: clay and colour ref and alt, colour front; same fixed camera box
                              (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6) and neutral light rig
  o008_lobe_detail.png        one lobe, O007 above O008, clay and colour, from above and from low
  o008_reference_compare.png  the reference's left oak beside O007 and O008 (Codex close camera, colour), same height
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

d7, d8 = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG = (28, 28, 28), (230, 230, 230)
ROWS = [("O007 (held working REVIEW)", f"{d7}/renders", "o007"), ("O008 REVIEW", f"{d8}/renders", "o008")]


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
grid(tiles, 5, T, T, f"{d8}/o008_o007_matched.png")

# Codex's cameras, cropped to the tree (the same crop for every tile) so the clumps can be read
T = 640
tiles = []
for label, rd, pre in ROWS:
    for mode, view in (("clay", "close"), ("color", "close"), ("clay", "low"), ("color", "low")):
        im = Image.open(f"{rd}/codex/{pre}_{mode}_{view}.png").convert("RGB").crop((180, 150, 820, 790))
        tiles.append((f"{label}: {mode}, Codex {view} camera (crop 640 px of 1000, 1:1)", im))
grid(tiles, 4, T, T, f"{d8}/o008_codex_cams.png")

# gameplay scale: Codex close camera is 1000 px over 6.5 m = 153.85 px/m; 117 px/m is the oak sheets' scale
k = 117.0 / (1000 / 6.5)
W, H = 520, 580
tiles = [("reference, left oak, 1:1", ref.crop((0, 120, 520, 700)))]
pad = Image.new("RGB", (W, H), BG)
pad.paste(ref.crop((1220, 0, 1740, 400)), (0, 0))
tiles.append(("reference, upper right oak, 1:1", pad))
for view in ("close", "low"):
    for label, rd, pre in ROWS:
        im = Image.open(f"{rd}/codex/{pre}_color_{view}.png").convert("RGB")
        im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
        cx, cy = im.size[0] // 2, im.size[1] // 2
        tiles.append((f"{label}: Codex {view} camera at 117 px/m",
                      im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))))
grid(tiles, 3, W, H, f"{d8}/o008_gameplay_scale.png")

T = 600
tiles = []
for label, _, pre in ROWS:
    for mode, view in (("clay", "detail"), ("color", "detail"), ("clay", "dlow"), ("color", "dlow")):
        im = Image.open(f"{d8}/renders/detail/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        tiles.append((f"{label}: {mode}, right shoulder, {'from above' if view == 'detail' else 'from low'}", im))
grid(tiles, 4, T, T, f"{d8}/o008_lobe_detail.png")

H = 640
r = ref.crop((0, 100, 540, 720))
r = r.resize((round(r.size[0] * H / r.size[1]), H), Image.LANCZOS)
tiles = [("approved reference: left oak (crop, enlarged)", r)]
for label, rd, pre in ROWS:
    im = Image.open(f"{rd}/codex/{pre}_color_close.png").convert("RGB").crop((180, 130, 820, 870))
    im = im.resize((round(im.size[0] * H / im.size[1]), H), Image.LANCZOS)
    tiles.append((f"{label}: Codex close camera, neutral rig", im))
wmax = max(t[1].size[0] for t in tiles)
tiles = [(l, (lambda p: (p.paste(i, ((wmax - i.size[0]) // 2, 0)), p)[1])(Image.new("RGB", (wmax, H), BG))) for l, i in tiles]
grid(tiles, 3, wmax, H, f"{d8}/o008_reference_compare.png")
print("SHEETS written")
