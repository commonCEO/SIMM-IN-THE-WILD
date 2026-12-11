"""ENV-005 pine look study, pass 6 sheet (Fable): reference pine, P005 as held, the look study as reported (pass 5)
and pass 6, same camera and scale.

  python3 p005_look_pass6_sheet.py <p005_renders_dir> <p005_albedo.png> <pass5_dir> <pass6_dir> <out.png>

Run from the repo root. <p005_renders_dir> holds p005_color_{close,low}.png. Each pass folder holds
look_color_{close,low}.png and look_albedo_close.png. All renders are 1000 px over 6.5 m (render_codex_cams.py for
the lit views, ../../ENV-003/scripts/render_albedo_close.py for the paint-only views). The reference is read from
Codex's branch with git at run time and is not stored here.
"""
import io, subprocess, sys
from PIL import Image, ImageDraw

p5r, p5alb, d5, d6, out = sys.argv[1:6]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB").crop((1640, 110, 1940, 560))     # the right-hand pine
SIZE = (450, 675)                                           # 1.5 x the crop: 175.5 px/m at the sheets' 117 px/m
refb = ref.resize(SIZE, Image.LANCZOS)
BG, FG = (34, 34, 34), (232, 232, 232)


def tile(path, cy=0.47):
    im = Image.open(path).convert("RGB")
    k = 175.5 / (im.width / 6.5)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    cx, cy = im.width // 2, int(im.height * cy)
    return im.crop((cx - SIZE[0] // 2, cy - SIZE[1] // 2 - 1, cx + SIZE[0] // 2, cy + SIZE[1] // 2))


rows = [("Colour, 35.7 degrees down, 1.5 x gameplay scale, neutral Blender rig",
         [("Reference, right-hand pine (lit painting)", refb),
          ("P005 as held", tile(f"{p5r}/p005_color_close.png")),
          ("Look study as reported (pass 5)", tile(f"{d5}/look_color_close.png")),
          ("Pass 6", tile(f"{d6}/look_color_close.png"))]),
        ("Paint only (base colour, no light), same camera",
         [("Reference again (it is lit)", refb),
          ("P005", tile(p5alb)),
          ("Pass 5", tile(f"{d5}/look_albedo_close.png")),
          ("Pass 6", tile(f"{d6}/look_albedo_close.png"))]),
        ("Colour, about 10 degrees down",
         [("Reference again", refb),
          ("P005", tile(f"{p5r}/p005_color_low.png", 0.52)),
          ("Pass 5", tile(f"{d5}/look_color_low.png", 0.52)),
          ("Pass 6", tile(f"{d6}/look_color_low.png", 0.52))])]
pad, lab = 10, 20
W = max(sum(t.width for _, t in r) + pad * (len(r) + 1) for _, r in rows)
H = 46 + sum(lab * 2 + max(t.height for _, t in r) + pad for _, r in rows)
sh = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sh)
d.text((pad, 8), "ENV-005 pine look study, pass 6: paint only on the held P005 mesh. A wider lit fringe on each tier, "
       "less groove darkening.", fill=FG)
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
