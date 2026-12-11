"""Leaf-scale against clump-scale contrast inside a crown, for a render or a crop of the approved reference.

Run from the repository root with plain python3 (numpy and PIL):

  python3 crown_detail_contrast.py \
      "<label>=<image or REF>[@<mask image>]:<x0,y0,x1,y1 or full>:<pixels per metre>[:<hue_min,hue_max>]" ...

REF is read from Codex's branch with git cat-file and is never written to disk. With @<mask image> the foliage mask
comes from that image (the colour render of the same camera) while the luma comes from the first one: this is how
a clay render is measured, which shows what shape and light contribute without any paint.

What it measures. The image is resampled to 130 px/m. Foliage is every pixel with hue 45 to 130 degrees (or the
window given, for example 85,170 for the pine) and saturation above 0.2. Luma (Rec. 709 weights on the stored sRGB values) is blurred inside that mask with three
Gaussians: 0.015 m, 0.06 m and 0.25 m. Two differences follow:

  leaf band  = blur(0.015 m) - blur(0.06 m)   detail the size of one leaflet
  clump band = blur(0.06 m)  - blur(0.25 m)   light and dark the size of one clump

The RMS of each band over the mask (eroded by 0.06 m so the outline does not count) is printed, with their ratio,
and each band again as a share of the mean luma (so a clay render and a colour render can be compared).
A crown that reads as soft clumps has a low leaf band next to its clump band. The pixels-per-metre figure of the
reference is an estimate: the oak sheets use 117 with 163 as the other bound, and the study 2 table used 130. From
110 to 165 the two reference oak crowns give 0.15 to 0.18 (leaf), 0.23 to 0.24 (clump) and a ratio of 0.63 to 0.77.
"""
import io
import subprocess
import sys

import numpy as np
from PIL import Image

REF_SPEC = "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"
TARGET = 130.0


def load(src):
    if src == "REF":
        raw = subprocess.run(["git", "cat-file", "-p", REF_SPEC], capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(raw)).convert("RGB")
    return Image.open(src).convert("RGB")


def blur(a, sigma):
    r = max(1, int(round(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    p = np.pad(a, ((r, r), (0, 0)), mode="edge")
    a = sum(k[i] * p[i:i + a.shape[0]] for i in range(2 * r + 1))
    p = np.pad(a, ((0, 0), (r, r)), mode="edge")
    return sum(k[i] * p[:, i:i + a.shape[1]] for i in range(2 * r + 1))


def prep(src, box, ppm):
    im = load(src)
    if box != "full":
        im = im.crop(tuple(int(v) for v in box.split(",")))
    s = TARGET / ppm
    im = im.resize((max(8, round(im.width * s)), max(8, round(im.height * s))), Image.LANCZOS)
    return np.asarray(im).astype(np.float64) / 255.0


def measure(label, src, box, ppm, hue=(45.0, 130.0)):
    src, _, msrc = src.partition("@")
    lum = prep(src, box, ppm)
    a = prep(msrc, box, ppm) if msrc else lum
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn
    dd = np.where(d > 1e-6, d, 1.0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.where(mx == r, (g - b) / dd, np.where(mx == g, 2 + (b - r) / dd, 4 + (r - g) / dd))
    h = (h / 6.0) % 1.0 * 360.0
    sat = np.where(mx > 0, d / np.where(mx > 0, mx, 1.0), 0.0)
    mask = ((h >= hue[0]) & (h <= hue[1]) & (sat > 0.2) & (d > 1e-6)).astype(np.float64)
    luma = 0.2126 * lum[..., 0] + 0.7152 * lum[..., 1] + 0.0722 * lum[..., 2]

    def mblur(sig_m):
        sg = sig_m * TARGET
        return blur(luma * mask, sg) / np.maximum(blur(mask, sg), 1e-4)

    b0, b1, b2 = mblur(0.015), mblur(0.06), mblur(0.25)
    core = blur(mask, 0.06 * TARGET) > 0.92
    n = int(core.sum())
    leaf = float(np.sqrt(np.mean((b0 - b1)[core] ** 2)))
    clump = float(np.sqrt(np.mean((b1 - b2)[core] ** 2)))
    mean = float(luma[core].mean())
    print("%-22s leaf band %.4f  clump band %.4f  leaf/clump %.2f  mean luma %.3f  of mean: leaf %.2f clump %.2f  (%d px)"
          % (label, leaf, clump, leaf / clump, mean, leaf / mean, clump / mean, n))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        label, rest = arg.split("=", 1)
        parts = rest.split(":")
        hue = (45.0, 130.0)
        if len(parts) >= 4 and parts[-1].count(",") == 1:          # optional hue window as the last field
            hue = tuple(float(v) for v in parts.pop().split(","))
        src, box, ppm = ":".join(parts[:-2]), parts[-2], parts[-1]
        measure(label, src, box, float(ppm), hue)
