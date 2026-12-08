"""ENV-003 O006 review sheets (Fable). Deterministic; reads only renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes and crops only,
no colour, blur or sharpening changes.

  python3 o006_sheet.py <look_renders_dir> <o006_dir> <out_dir>

Writes:
  o006_same_camera.png      rows O005-LOOK (CONTROL) / O006 filled REVIEW: clay and colour ref and alt, colour
                            front; same fixed camera box (-2.2,-1.8,-0.05 .. 2.2,2.2,4.6) and neutral light rig
  o006_core_id_maps.png     flat ID maps, control above O006, views ref_l / ref / ref_r / alt / front, with the
                            core share of each (magenta = exposed interior volume, green = O005 leaves, cyan = fill
                            clump leaves, orange = patch leaves, brown = trunk)
  o006_crown_crop.png       1:1 crown crops from the 900 px colour and clay ref renders, control above O006
  o006_gameplay_scale.png   reference oak crop at 1:1 beside control and O006 ref views at 117 px/m
"""
import io, json, math, subprocess, sys
from PIL import Image, ImageDraw

dl, d6, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
ROWS = [("O005-LOOK CONTROL", dl, "o005look"), ("O006 filled REVIEW", d6 + "/renders", "o006")]
rep = json.load(open(d6 + "/oak_o006_core_report.json"))

T = 360
cols = [("clay", "ref"), ("color", "ref"), ("clay", "alt"), ("color", "alt"), ("color", "front")]
sheet = Image.new("RGB", (len(cols) * T, len(ROWS) * (T + 22)), (28, 28, 28))
d = ImageDraw.Draw(sheet)
for r, (label, rd, pre) in enumerate(ROWS):
    for c, (mode, view) in enumerate(cols):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        x, y = c * T, r * (T + 22)
        sheet.paste(im, (x, y + 22))
        d.text((x + 6, y + 5), f"{label}: {mode} {view}", fill=(230, 230, 230))
sheet.save(f"{out}/o006_same_camera.png")

V = ["ref_l", "ref", "ref_r", "alt", "front"]
T2 = 340
CR = (150, 120, 750, 720)
g = Image.new("RGB", (len(V) * T2, 2 * (T2 + 22)), (28, 28, 28))
d = ImageDraw.Draw(g)
for r, (tag, key, label) in enumerate((("control", "control_o005_look", "CONTROL"), ("o006", "o006", "O006"))):
    for c, v in enumerate(V):
        im = Image.open(f"{d6}/coremaps/coremap_{tag}_{v}.png").convert("RGB").crop(CR).resize((T2, T2), Image.LANCZOS)
        x, y = c * T2, r * (T2 + 22)
        g.paste(im, (x, y + 22))
        d.text((x + 6, y + 5), f"{label} {v}: core {100 * rep[key][v]['core_share']:.1f}%", fill=(230, 230, 230))
g.save(f"{out}/o006_core_id_maps.png")

CROP = (170, 120, 730, 520)
cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
cc = Image.new("RGB", (2 * cw, 2 * (ch + 22)), (28, 28, 28))
d = ImageDraw.Draw(cc)
for r, (label, rd, pre) in enumerate(ROWS):
    for c, mode in enumerate(("color", "clay")):
        im = Image.open(f"{rd}/{pre}_{mode}_ref.png").convert("RGB").crop(CROP)
        x, y = c * cw, r * (ch + 22)
        cc.paste(im, (x, y + 22))
        d.text((x + 6, y + 5), f"{label}: {mode} ref, 1:1 crown crop", fill=(230, 230, 230))
cc.save(f"{out}/o006_crown_crop.png")

box = (-2.2, -1.8, -0.05, 2.2, 2.2, 4.6)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
k = 117.0 / px_per_m
W, H = 500, 400
tiles = [("reference oak crop, 1:1", ref.crop((1220, 0, 1720, 400)))]
for label, rd, pre in ROWS:
    im = Image.open(f"{rd}/{pre}_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((label + ", 117 px/m", im.crop((cx - W // 2, cy - H // 2 - 20, cx + W // 2, cy + H // 2 - 20))))
g = Image.new("RGB", (len(tiles) * W, H + 22), (28, 28, 28))
d = ImageDraw.Draw(g)
for i, (label, im) in enumerate(tiles):
    g.paste(im, (i * W, 22))
    d.text((i * W + 6, 5), label, fill=(230, 230, 230))
g.save(f"{out}/o006_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
