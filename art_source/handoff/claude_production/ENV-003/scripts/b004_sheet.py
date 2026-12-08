"""ENV-003 B004 review sheets (Fable). Deterministic; reads only renders on this branch plus the approved reference,
which is read from Codex's branch with `git cat-file` at run time and is not stored here. Resizes and crops only,
no colour, blur or sharpening changes.

  python3 b004_sheet.py <b004_dir>

Writes into <b004_dir>:
  b003_vs_b004_same_camera.png  rows B003 (CONTROL) / B004: clay and colour ref and alt, colour front; both rendered
                                with the same fixed camera box (-1.31,-1.61,-0.02 .. 1.72,1.39,5.02) and light rig
  b004_coverage_maps.png        flat ID maps, B003 above B004, front / ref / alt (green leaves, magenta support cores,
                                red see-through holes inside the crown, grey wood)
  b003_vs_b004_crown_crop.png   1:1 crown crops of the 900 px ref renders, colour and clay
  b004_gameplay_scale.png       reference birch crop at 1:1 beside B003 and B004 ref views at 117 px/m
"""
import io, json, math, subprocess, sys
from PIL import Image, ImageDraw

d = sys.argv[1]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
ROWS = [("B003 CONTROL", d + "/renders/control", "b003"), ("B004 REVIEW", d + "/renders", "b004")]

T = 360
cols = [("clay", "ref"), ("color", "ref"), ("clay", "alt"), ("color", "alt"), ("color", "front")]
sheet = Image.new("RGB", (len(cols) * T, len(ROWS) * (T + 22)), (28, 28, 28))
dr = ImageDraw.Draw(sheet)
for r, (label, rd, pre) in enumerate(ROWS):
    for c, (mode, view) in enumerate(cols):
        im = Image.open(f"{rd}/{pre}_{mode}_{view}.png").convert("RGB").resize((T, T), Image.LANCZOS)
        x, y = c * T, r * (T + 22)
        sheet.paste(im, (x, y + 22))
        dr.text((x + 6, y + 5), f"{label}: {mode} {view}", fill=(230, 230, 230))
sheet.save(f"{d}/b003_vs_b004_same_camera.png")

T2 = 400
CR = (150, 0, 750, 900)
g = Image.new("RGB", (3 * T2 * 2 // 3, 2 * (T2 + 22)), (28, 28, 28))
dr = ImageDraw.Draw(g)
for r, tag in enumerate(("b003", "b004")):
    cov = json.load(open(f"{d}/coverage/{tag}_cover.json"))["views"]
    for c, v in enumerate(("front", "ref", "alt")):
        im = Image.open(f"{d}/coverage/{tag}_cover_{v}.png").convert("RGB").crop(CR).resize((T2 * 2 // 3, T2), Image.LANCZOS)
        x, y = c * T2 * 2 // 3, r * (T2 + 22)
        g.paste(im, (x, y + 22))
        dr.text((x + 6, y + 5), f"{tag.upper()} {v}: core {100 * cov[v]['core_share']:.0f}%, holes {100 * cov[v]['see_through_share']:.0f}%",
                fill=(230, 230, 230))
g.save(f"{d}/b004_coverage_maps.png")

CROP = (220, 60, 700, 620)
cw, ch = CROP[2] - CROP[0], CROP[3] - CROP[1]
cc = Image.new("RGB", (2 * cw, 2 * (ch + 22)), (28, 28, 28))
dr = ImageDraw.Draw(cc)
for r, (label, rd, pre) in enumerate(ROWS):
    for c, mode in enumerate(("color", "clay")):
        im = Image.open(f"{rd}/{pre}_{mode}_ref.png").convert("RGB").crop(CROP)
        x, y = c * cw, r * (ch + 22)
        cc.paste(im, (x, y + 22))
        dr.text((x + 6, y + 5), f"{label}: {mode} ref, 1:1 crown crop", fill=(230, 230, 230))
cc.save(f"{d}/b003_vs_b004_crown_crop.png")

box = (-1.31, -1.61, -0.02, 1.72, 1.39, 5.02)
size = [box[3] - box[0], box[4] - box[1], box[5] - box[2]]
rad = math.sqrt(sum(s * s for s in size)) / 2
half = math.atan(18 / 50)
dist = rad / math.sin(half) * 1.02
px_per_m = 900 / (2 * dist * math.tan(half))
k = 117.0 / px_per_m
W, H = 520, 600
tiles = [("reference birch crop, 1:1", ref.crop((1380, 640, 1900, 1240)))]
for label, rd, pre in ROWS:
    im = Image.open(f"{rd}/{pre}_color_ref.png").convert("RGB").resize((round(900 * k), round(900 * k)), Image.LANCZOS)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    tiles.append((label + ", 117 px/m", im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))))
g = Image.new("RGB", (len(tiles) * W, H + 22), (28, 28, 28))
dr = ImageDraw.Draw(g)
for i, (label, im) in enumerate(tiles):
    g.paste(im, (i * W, 22))
    dr.text((i * W + 6, 5), label, fill=(230, 230, 230))
g.save(f"{d}/b004_gameplay_scale.png")
print("SHEETS", round(px_per_m, 2), "px/m at render;", "scale", round(k, 4))
