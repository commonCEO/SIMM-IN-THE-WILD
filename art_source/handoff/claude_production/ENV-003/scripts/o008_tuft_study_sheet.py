"""ENV-003 oak study sheet after O008 (Fable): the reference's left oak, O008 and the study, same camera and scale.

  python3 o008_tuft_study_sheet.py <o008_codex_dir> <study_dir> <study_res> <out.png>      (run from the repo root)

<o008_codex_dir> holds o008_{color,clay}_{close,low}.png at 1000 px, <study_dir> holds p_{color,clay}_{close,low}.png
at <study_res> px, both from render_codex_cams.py (orthographic, 6.5 m across). The reference is read from Codex's
branch with git at run time and is not stored here.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

o8, st, res, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB").crop((0, 100, 520, 480))       # 117 px/m in the picture
BG, FG = (34, 34, 34), (232, 232, 232)


def tile(path, r, ppm, size, cy=0.375):
    im = Image.open(path).convert("RGB")
    k = ppm / (r / 6.5)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cx, cy = int(im.width * 0.455), int(im.height * cy)
    return im.crop((cx - size[0] // 2, cy - size[1] // 2, cx + size[0] // 2, cy + size[1] // 2))


big = (780, 570)                                           # 1.5 x the reference crop: 175.5 px/m
rows = [("Colour, 35.7 degrees down, 1.5 x gameplay scale",
         [("Reference, left oak (lit painting)", ref.resize(big, Image.LANCZOS)),
          ("O008 as delivered", tile(f"{o8}/o008_color_close.png", 1000, 175.5, big)),
          ("Study", tile(f"{st}/p_color_close.png", res, 175.5, big))]),
        ("Clay, same camera",
         [("Reference again, for the clump shapes", ref.resize(big, Image.LANCZOS)),
          ("O008 as delivered", tile(f"{o8}/o008_clay_close.png", 1000, 175.5, big)),
          ("Study", tile(f"{st}/p_clay_close.png", res, 175.5, big))]),
        ("Gameplay scale, 117 px per metre: reference 1:1, then close and low camera",
         [("Reference 1:1", ref),
          ("O008 close", tile(f"{o8}/o008_color_close.png", 1000, 117.0, ref.size)),
          ("Study close", tile(f"{st}/p_color_close.png", res, 117.0, ref.size)),
          ("O008 low", tile(f"{o8}/o008_color_low.png", 1000, 117.0, ref.size, 0.40)),
          ("Study low", tile(f"{st}/p_color_low.png", res, 117.0, ref.size, 0.40))])]
pad, lab = 10, 20
W = max(sum(t.width for _, t in r) + pad * (len(r) + 1) for _, r in rows)
H = 46 + sum(lab * 2 + max(t.height for _, t in r) + pad for _, r in rows)
sh = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sh)
d.text((pad, 8), "ENV-003 oak study after O008: fewer, larger clumps, a fan of narrow leaflets over a body of broad leaves. "
       "Neutral Blender rig.", fill=FG)
d.text((pad, 24), "Proposal evidence, not an asset revision. Not tested in Godot. No parity claim.", fill=FG)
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
