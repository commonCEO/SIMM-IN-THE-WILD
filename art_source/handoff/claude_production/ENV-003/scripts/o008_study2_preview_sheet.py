"""ENV-003 oak preview sheet (Fable): the whole reference oak beside BK001 as delivered and beside study 2's crown
set on BK001's trunk. A render preview only: the combined tree is not stored and is not an asset.

  python3 o008_study2_preview_sheet.py <bk001_codex_dir> <combined_dir> <proportion_dir> <out.png>

Run from the repo root. <bk001_codex_dir> holds bk001_color_{close,low}.png. <combined_dir> and <proportion_dir>
hold p_color_{close,low}.png of the two scratch GLBs from o008_study2_preview_glb.py (plain, and with the trunk's
proportions changed). All renders are 1000 px over 6.5 m from render_codex_cams.py. The reference is read from
Codex's branch with git at run time.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

bk, cb, pr, out = sys.argv[1:5]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB").crop((0, 120, 520, 700))       # the left oak, whole tree
SIZE = (650, 725)                                           # 1.25 x the crop: 146.25 px/m at the sheets' 117 px/m
refb = ref.resize(SIZE, Image.LANCZOS)
BG, FG = (34, 34, 34), (232, 232, 232)


def tile(path, cy):
    im = Image.open(path).convert("RGB")
    k = 146.25 / (im.width / 6.5)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cx, cy = int(im.width * 0.49), int(im.height * cy)
    return im.crop((cx - SIZE[0] // 2, cy - SIZE[1] // 2, cx + SIZE[0] // 2, cy + SIZE[1] // 2 + 1))


rows = [("35.7 degrees down, 1.25 x gameplay scale, neutral Blender rig",
         [("Reference, left oak (lit painting)", refb),
          ("BK001 as delivered: O008 crown, painted bark", tile(f"{bk}/bk001_color_close.png", 0.50)),
          ("Preview: study 2 crown on BK001's trunk", tile(f"{cb}/p_color_close.png", 0.50)),
          ("Same, bole 0.40 m shorter, 40 % wider, wider flare", tile(f"{pr}/p_color_close.png", 0.50))]),
        ("About 10 degrees down",
         [("Reference again (its own camera is the steeper one)", refb),
          ("BK001 as delivered", tile(f"{bk}/bk001_color_low.png", 0.47)),
          ("Preview: study 2 crown on BK001's trunk", tile(f"{cb}/p_color_low.png", 0.47)),
          ("Same, bole 0.40 m shorter, 40 % wider, wider flare", tile(f"{pr}/p_color_low.png", 0.47))])]
pad, lab = 10, 20
W = max(sum(t.width for _, t in r) + pad * (len(r) + 1) for _, r in rows)
H = 46 + sum(lab * 2 + max(t.height for _, t in r) + pad for _, r in rows)
sh = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sh)
d.text((pad, 8), "ENV-003 oak preview: study 2's crown rendered on BK001's trunk, beside BK001 as delivered, and the "
       "same with the trunk's proportions changed by a smooth deformation. Render previews, not assets.", fill=FG)
d.text((pad, 24), "Proposal evidence. Not tested in Godot. No parity claim.", fill=FG)
y = 46
for title, r in rows:
    d.text((pad, y + 2), title, fill=FG)
    y += lab
    x = pad
    for name, t in r:
        d.text((x, y + 2), name, fill=FG)
        sh.paste(t, (x, y + lab))
        x += t.width + pad
    y += lab + max(t.height for _, t in r) + pad
sh.save(out)
print("WROTE", out, sh.size)
