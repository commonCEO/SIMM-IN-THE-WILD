"""Colour bands of an asset render against the approved reference (Fable). Plain python3 with numpy and PIL.

Takes the pixels of one hue family inside a crop, sorts them by luma and averages six bands (darkest 10 %, 10 to 25,
25 to 50, 50 to 75, 75 to 90, lightest 10 %). Prints one markdown table row per input: mean colour, hue in degrees
and luma per band. The reference is read from Codex's branch with `git cat-file` at run time and is not stored here.
A measurement aid, not a parity test: the reference is a lit painting and the renders use a neutral rig; grass
behind a reference crop can leak into the mask where its hue matches the asset's.

  python3 colour_bands.py <label>=<image or REF>:<x0,y0,x1,y1 or full>:<hue_min,hue_max> ...
"""
import colorsys, io, subprocess, sys
import numpy as np
from PIL import Image

_ref = None


def ref():
    global _ref
    if _ref is None:
        raw = subprocess.run(["git", "cat-file", "-p",
                              "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                             check=True, capture_output=True).stdout
        _ref = Image.open(io.BytesIO(raw)).convert("RGB")
    return _ref


for arg in sys.argv[1:]:
    label, spec = arg.split("=", 1)
    path, box, hues = spec.rsplit(":", 2)
    im = ref() if path == "REF" else Image.open(path).convert("RGB")
    if box != "full":
        im = im.crop(tuple(int(v) for v in box.split(",")))
    h0, h1 = (float(v) for v in hues.split(","))
    a = np.asarray(im).astype(float) / 255
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    px = a[(hue >= h0) & (hue <= h1) & (sat > 0.22) & (mx > 0.10)]
    lum = 0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2]
    px = px[np.argsort(lum)]
    n, cells = len(px), []
    for q0, q1 in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, .9), (.9, 1.0)):
        c = px[int(q0 * n):max(int(q1 * n), int(q0 * n) + 1)].mean(0)
        cells.append("#%02X%02X%02X %.0f %.2f" % (*(int(round(v * 255)) for v in c), colorsys.rgb_to_hsv(*c)[0] * 360,
                                                 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]))
    print("| %s | %s | %d px |" % (label, " | ".join(cells), n))
