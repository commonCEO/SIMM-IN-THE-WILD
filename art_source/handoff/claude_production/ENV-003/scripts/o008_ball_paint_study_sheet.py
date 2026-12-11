"""ENV-003 oak study 2 sheet (Fable): reference, O008, study 1 and study 2 at the same camera and scale.

  python3 o008_ball_paint_study_sheet.py <o008_codex_dir> <o008_albedo.png> <study1_dir> <study2_dir> <out.png>

Run from the repo root. <o008_codex_dir> holds o008_{color,clay}_{close,low}.png at 1000 px. Each study folder holds
p_{color,clay}_{close,low}.png and p_albedo_close.png at 1100 px. <o008_albedo.png> is O008's paint-only view at
1100 px. Lit views come from render_codex_cams.py, paint-only views from render_albedo_close.py (orthographic, 6.5 m
across). The reference is read from Codex's branch with git at run time and is not stored here.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

o8, o8alb, s1, s2, out = sys.argv[1:6]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB").crop((0, 100, 520, 480))       # about 117 px/m in the picture
BG, FG = (34, 34, 34), (232, 232, 232)


def tile(path, r, ppm, size, cy=0.375):
    im = Image.open(path).convert("RGB")
    k = ppm / (r / 6.5)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cx, cy = int(im.width * 0.455), int(im.height * cy)
    return im.crop((cx - size[0] // 2, cy - size[1] // 2, cx + size[0] // 2, cy + size[1] // 2))


big = (650, 475)                                           # 1.25 x the reference crop: 146.25 px/m
refb = ref.resize(big, Image.LANCZOS)
rows = [("Colour, 35.7 degrees down, 1.25 x gameplay scale, neutral Blender rig",
         [("Reference, left oak (lit painting)", refb),
          ("O008 as delivered", tile(f"{o8}/o008_color_close.png", 1000, 146.25, big)),
          ("Study 1: fan over body, light per leaf", tile(f"{s1}/p_color_close.png", 1100, 146.25, big)),
          ("Study 2: denser fan, light per ball", tile(f"{s2}/p_color_close.png", 1100, 146.25, big))]),
        ("Paint only (base colour, no light), same camera",
         [("Reference again (it is lit, for the clump gradient)", refb),
          ("O008", tile(o8alb, 1100, 146.25, big)),
          ("Study 1", tile(f"{s1}/p_albedo_close.png", 1100, 146.25, big)),
          ("Study 2", tile(f"{s2}/p_albedo_close.png", 1100, 146.25, big))]),
        ("Clay, same camera",
         [("Reference again, for the clump shapes", refb),
          ("O008", tile(f"{o8}/o008_clay_close.png", 1000, 146.25, big)),
          ("Study 1", tile(f"{s1}/p_clay_close.png", 1100, 146.25, big)),
          ("Study 2", tile(f"{s2}/p_clay_close.png", 1100, 146.25, big))]),
        ("Gameplay scale, 117 px per metre: reference 1:1, then close and low camera",
         [("Reference 1:1", ref),
          ("O008 close", tile(f"{o8}/o008_color_close.png", 1000, 117.0, ref.size)),
          ("Study 2 close", tile(f"{s2}/p_color_close.png", 1100, 117.0, ref.size)),
          ("O008 low", tile(f"{o8}/o008_color_low.png", 1000, 117.0, ref.size, 0.40)),
          ("Study 2 low", tile(f"{s2}/p_color_low.png", 1100, 117.0, ref.size, 0.40))])]
pad, lab = 10, 20
W = max(sum(t.width for _, t in r) + pad * (len(r) + 1) for _, r in rows)
H = 46 + sum(lab * 2 + max(t.height for _, t in r) + pad for _, r in rows)
sh = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sh)
d.text((pad, 8), "ENV-003 oak study 2 after O008: the leaf paint takes its light from the leaf's place on the clump's "
       "ball, and the top fan has more, shorter, wider leaflets.", fill=FG)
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
