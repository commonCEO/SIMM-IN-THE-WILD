"""ENV-003 oak studies after O007 (Fable): sheets. Reads only renders in <study_dir>/renders plus O007's packet renders
and the approved reference (read from Codex's branch with `git cat-file` at run time, not stored here). Resizes and
crops only.

  python3 o007_study_sheet.py <o007_dir> <study_dir>

Reads  <study_dir>/renders/{base,spiral,up,spiral_up}_clay_{cx,front}.png   (render_tree.py, 720 px, fixed box)
       <study_dir>/renders/{o007_warm_bark,study_warm_bark,study_painted_bark}_color_close.png  (Codex close camera, 1000 px)
       <study_dir>/renders/study_painted_bark_color_low.png                  (Codex low camera)
       <o007_dir>/renders/codex/o007_color_close.png
Writes <study_dir>/study_clump_clay.png   four clump layouts in clay, Codex-like 35.7 degree view above, front below
       <study_dir>/study_gameplay.png     reference 1:1, O007, O007 with gained bark, spiral study with gained bark,
                                          spiral study with painted bark (close and low cameras), all at 117 px/m
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

d7, ds = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG = (28, 28, 28), (230, 230, 230)


def grid(tiles, cols, tw, th, path):
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * (th + 22)), BG)
    dr = ImageDraw.Draw(sh)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * tw, (i // cols) * (th + 22)
        sh.paste(im, (x, y + 22))
        dr.text((x + 6, y + 5), label, fill=FG)
    sh.save(path)


NAMES = [("base", "O007 as delivered: five rings, pole out of the lobe"), ("spiral", "study: spiral, pole out of the lobe"),
         ("up", "study: five rings, pole to the sky"), ("spiral_up", "study: spiral, pole to the sky")]
tiles = []
for view, box, tag in (("cx", (0.13, 0.08, 0.87, 0.62), "35.7 degrees down"), ("front", (0.13, 0.18, 0.87, 0.72), "front")):
    for key, label in NAMES:
        im = Image.open(f"{ds}/renders/{key}_clay_{view}.png").convert("RGB")
        w, h = im.size
        tiles.append((f"{label}; {tag}", im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))))
tw, th = tiles[0][1].size
grid(tiles, 4, tw, th, f"{ds}/study_clump_clay.png")

k = 117.0 / (1000 / 6.5)                                  # Codex close camera, 1000 px over 6.5 m, to 117 px/m
W, H = 520, 580
tiles = [("reference, left oak, 1:1", ref.crop((0, 120, 520, 700)))]
for label, path in (("O007 as delivered", f"{d7}/renders/codex/o007_color_close.png"),
                    ("study: O007 with gained bark", f"{ds}/renders/o007_warm_bark_color_close.png"),
                    ("study: spiral clumps, sky poles, gained bark", f"{ds}/renders/study_warm_bark_color_close.png"),
                    ("study: spiral clumps, sky poles, painted bark", f"{ds}/renders/study_painted_bark_color_close.png"),
                    ("same, Codex low camera", f"{ds}/renders/study_painted_bark_color_low.png")):
    im = Image.open(path).convert("RGB")
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    cx, cy = im.width // 2, round(im.height * 0.47)
    tiles.append((f"{label}; 117 px/m", im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))))
grid(tiles, 3, W, H, f"{ds}/study_gameplay.png")
print("STUDY SHEETS written")
