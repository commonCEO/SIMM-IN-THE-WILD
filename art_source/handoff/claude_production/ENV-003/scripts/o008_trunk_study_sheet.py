"""ENV-003 oak trunk proportion study sheet (Fable): the whole reference oak beside BK001 as delivered, study 2's
crown on BK001's trunk, and the trunk study (study 2's crown lowered and flattened on a rebuilt trunk).
Render previews only: no combined tree is stored and none is an asset.

  python3 o008_trunk_study_sheet.py <bk001_codex_dir> <combined_dir> <trunk_study_dir> <out.png>

Run from the repo root. <bk001_codex_dir> holds bk001_color_{close,low}.png. <combined_dir> holds
p_color_{close,low}.png of study 2's crown on BK001's trunk (o008_study2_preview_glb.py with 0 0 0).
<trunk_study_dir> holds p_color_{close,low}.png and p_clay_close.png of the trunk study
(o008_trunk_study_blend.py, build_bark_bk001.py, o008_trunk_study_preview_glb.py). All renders are 1000 px over
6.5 m from render_codex_cams.py. The reference is read from Codex's branch with git at run time.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

bk, cb, ts, out = sys.argv[1:5]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
full = Image.open(io.BytesIO(raw)).convert("RGB")
SIZE = (650, 725)                                           # 1.25 x the whole-tree crop
refb = full.crop((0, 120, 520, 700)).resize(SIZE, Image.LANCZOS)
TSIZE = (650, 520)                                          # trunk close-up tiles
reft = full.crop((60, 380, 460, 700)).resize(TSIZE, Image.LANCZOS)      # 1.625 x: the waist comes out near 166 px
BG, FG = (34, 34, 34), (232, 232, 232)


def tile(path, cy):
    im = Image.open(path).convert("RGB")
    k = 146.25 / (im.width / 6.5)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cx, cy = int(im.width * 0.49), int(im.height * cy)
    return im.crop((cx - SIZE[0] // 2, cy - SIZE[1] // 2, cx + SIZE[0] // 2, cy + SIZE[1] // 2 + 1))


def trunk_tile(path):
    """The trunk at 1.6 x the render: the flare's ground line at three quarters of the tile's height."""
    im = Image.open(path).convert("RGB")
    k = 1.6 * 1000 / im.width
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cx, gy = int(im.width * 0.507), int(im.height * 0.815)
    y0 = gy - int(TSIZE[1] * 0.75)
    return im.crop((cx - TSIZE[0] // 2, y0, cx + TSIZE[0] // 2, y0 + TSIZE[1]))


rows = [("35.7 degrees down, 1.25 x gameplay scale, neutral Blender rig",
         [("Reference, left oak (lit painting)", refb),
          ("BK001 as delivered: O008 crown, painted bark", tile(f"{bk}/bk001_color_close.png", 0.50)),
          ("Preview: study 2 crown on BK001's trunk", tile(f"{cb}/p_color_close.png", 0.50)),
          ("Trunk study: crown lower and flatter, rebuilt trunk", tile(f"{ts}/p_color_close.png", 0.50))]),
        ("About 10 degrees down",
         [("Reference again (its own camera is the steeper one)", refb),
          ("BK001 as delivered", tile(f"{bk}/bk001_color_low.png", 0.47)),
          ("Preview: study 2 crown on BK001's trunk", tile(f"{cb}/p_color_low.png", 0.47)),
          ("Trunk study", tile(f"{ts}/p_color_low.png", 0.47))]),
        ("The trunk, 35.7 degrees down, enlarged",
         [("Reference", reft),
          ("Study 2 crown on BK001's trunk", trunk_tile(f"{cb}/p_color_close.png")),
          ("Trunk study, BK001's bark builder run on the rebuilt trunk", trunk_tile(f"{ts}/p_color_close.png")),
          ("Trunk study, clay", trunk_tile(f"{ts}/p_clay_close.png"))])]
pad, lab = 10, 20
W = max(sum(t.width for _, t in r) + pad * (len(r) + 1) for _, r in rows)
H = 46 + sum(lab * 2 + max(t.height for _, t in r) + pad for _, r in rows)
sh = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sh)
d.text((pad, 8), "ENV-003 oak trunk proportion study: study 2's crown moved down 0.50 m and flattened to 0.80 of its "
       "height, on a trunk rebuilt from an edited copy of the skeleton (fork at 1.05 m, round sections, toes drawn "
       "out of the bole).", fill=FG)
d.text((pad, 24), "Render previews, not assets. Proposal evidence. Not tested in Godot. No parity claim.", fill=FG)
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
