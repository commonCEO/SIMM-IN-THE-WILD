"""ENV-003 BK001 trunk colour figures (Fable). Mean colour of two patches of bare trunk in the approved reference's two
oaks and in the O008 and BK001 renders at Codex's close camera (neutral rig). The reference is read from Codex's branch
with `git cat-file` at run time and is not stored here. Run from the repository.

  python3 bk001_trunk_colour.py <oak_o008_dir> <oak_bark_bk001_dir> <out.json> [<crops.png>]

The reference is lit by its own warm low sun and the renders by a neutral rig, so the figures compare the colour
family, not an exact match. The optional crops image shows the measured patches so the boxes can be checked by eye.
"""
import colorsys, io, json, subprocess, sys
import numpy as np
from PIL import Image

d8, dk, out = sys.argv[1:4]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
o8 = Image.open(f"{d8}/renders/codex/o008_color_close.png").convert("RGB")
bk = Image.open(f"{dk}/renders/codex/bk001_color_close.png").convert("RGB")
PATCHES = [("reference, left oak, trunk left patch", ref, (165, 560, 195, 640)),
           ("reference, left oak, trunk right patch", ref, (215, 560, 250, 620)),
           ("reference, upper right oak, trunk left patch", ref, (1465, 230, 1490, 300)),
           ("reference, upper right oak, trunk right patch", ref, (1500, 230, 1530, 300)),
           ("O008, close camera, trunk left patch", o8, (464, 660, 500, 740)),
           ("O008, close camera, trunk right patch", o8, (505, 660, 538, 740)),
           ("BK001, close camera, trunk left patch", bk, (464, 660, 500, 740)),
           ("BK001, close camera, trunk right patch", bk, (505, 660, 538, 740))]
rows, crops = [], []
for label, im, box in PATCHES:
    m = (np.asarray(im.crop(box)).reshape(-1, 3) / 255.0).mean(0)
    h, s, v = colorsys.rgb_to_hsv(*m)
    rows.append({"patch": label, "box_px": list(box), "mean_srgb": "#%02X%02X%02X" % tuple(int(round(x * 255)) for x in m),
                 "hue_deg": round(h * 360, 1), "saturation": round(s, 2), "value": round(v, 2)})
    print(f"{label:48s} {rows[-1]['mean_srgb']}  hue {h * 360:5.1f}  sat {s:.2f}  val {v:.2f}")
    crops.append(im.crop(box).resize((120, 240), Image.LANCZOS))
json.dump({"note": "mean of the 8-bit sRGB values in each box; hue, saturation and value of that mean", "patches": rows},
          open(out, "w"), indent=1)
if len(sys.argv) > 4:
    sh = Image.new("RGB", (124 * len(crops), 240), (28, 28, 28))
    for i, c in enumerate(crops):
        sh.paste(c, (i * 124, 0))
    sh.save(sys.argv[4])
