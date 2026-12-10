"""ENV-005 pine look study sheet (Fable). Reference pine crop at 1:1, P005 as held and the paint-only study, at
gameplay scale, Codex's close and low cameras. Resize and crop only. The approved reference is read from Codex's
branch with `git cat-file` at run time and is not stored here.

  python3 p005_look_sheet.py <p005_codex_dir> <p005_prefix> <study_codex_dir> <study_prefix> <out.png>

Both render folders come from render_codex_cams.py at 1000 px with the same sample count. Gameplay scale here: the
renders are reduced to 0.757 (116 px per metre), at which the pine at the close camera is as tall on screen as the
reference pine (about 520 px). Run from inside the repository.
"""
import io, os, subprocess, sys
from PIL import Image, ImageDraw

P5, P5PRE, ST, STPRE, OUT = sys.argv[1:6]
SCALE = 0.757
REF_BOX = (1600, 60, 1980, 620)                              # the right-hand pine of the approved reference
BOX = {"close": (255, 90, 785, 850), "low": (250, 20, 780, 885)}
BG, FG = (38, 38, 38), (232, 232, 232)

raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB").crop(REF_BOX)


def cell(folder, prefix, cam):
    im = Image.open(os.path.join(folder, "%s_color_%s.png" % (prefix, cam))).convert("RGB").crop(BOX[cam])
    return im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS)


rows = [(cam, [("Reference pine, crop at 1:1 (lit painting)", ref),
               ("P005 as held, %s camera" % cam, cell(P5, P5PRE, cam)),
               ("Study: P005, foliage albedo repainted, %s camera" % cam, cell(ST, STPRE, cam))]) for cam in ("close", "low")]
CW = max(im.width for _, cells in rows for _, im in cells) + 16
CH = [max(im.height for _, im in cells) + 30 for _, cells in rows]
sheet = Image.new("RGB", (CW * 3, 44 + sum(CH)), BG)
dr = ImageDraw.Draw(sheet)
dr.text((8, 6), "ENV-005 P005-LOOK study: paint only. Geometry, UVs, normal map and bark are P005's. Neutral Blender rig, "
                "Codex's cameras, 116 px per metre.", fill=FG)
dr.text((8, 22), "Proposal evidence, not an asset revision. Not tested in Godot. No parity claim.", fill=FG)
y = 44
for (cam, cells), h in zip(rows, CH):
    for i, (label, im) in enumerate(cells):
        dr.text((i * CW + 8, y + 8), label, fill=FG)
        sheet.paste(im, (i * CW + (CW - im.width) // 2, y + 30))
    y += h
sheet.save(OUT)
print("WROTE", OUT, sheet.size)
