"""ART-010 QB001: turn Chromium's renders into the delivered icon PNGs.

Usage: python3 qb001_finish.py <raw render dir> <packet dir>

For each icon: keep every visible texel (alpha above 0) exactly as rendered; give every alpha 0 texel the colour of
its nearest visible texel (chessboard distance, ties to the neighbour with the highest alpha, then the first in a
fixed order), so bilinear filtering of the straight alpha texture never pulls in black or white; write an 8 bit
RGBA PNG with an sRGB chunk and no other ancillary chunk. Deterministic.
"""
import os
import struct
import sys
import zlib

import numpy as np
from PIL import Image

NAMES = ["hand", "axe", "pickaxe", "bow", "torch", "rod"]
ORDER = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)]


def bleed(rgba):
    a = rgba[..., 3].astype(np.int32)
    rgb = rgba[..., :3].copy()
    done = a > 0
    best_a = np.where(done, a, -1)
    H, W = a.shape
    while not done.all():
        cand_rgb = np.zeros_like(rgb)
        cand_a = np.full(a.shape, -1, np.int32)
        for dx, dy in ORDER:
            src_rgb = np.zeros_like(rgb)
            src_a = np.full(a.shape, -1, np.int32)
            ys0, ys1 = max(0, dy), H + min(0, dy)
            xs0, xs1 = max(0, dx), W + min(0, dx)
            src_rgb[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx] = rgb[ys0:ys1, xs0:xs1]
            sa = np.where(done, best_a, -1)
            src_a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx] = sa[ys0:ys1, xs0:xs1]
            take = src_a > cand_a
            cand_rgb[take] = src_rgb[take]
            cand_a[take] = src_a[take]
        new = (~done) & (cand_a >= 0)
        if not new.any():
            break
        rgb[new] = cand_rgb[new]
        best_a[new] = cand_a[new]
        done = done | new
    out = rgba.copy()
    out[..., :3] = np.where((a > 0)[..., None], rgba[..., :3], rgb)
    return out


def png_bytes(rgba):
    H, W = rgba.shape[:2]
    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(H))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"sRGB", b"\x00")
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    raw, pk = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(pk, "icons"), exist_ok=True)
    for n in NAMES:
        im = np.asarray(Image.open(os.path.join(raw, n + ".png")).convert("RGBA")).astype(np.uint8)
        out = bleed(im)
        assert (out[..., 3] == im[..., 3]).all()
        vis = im[..., 3] > 0
        assert (out[vis] == im[vis]).all()
        with open(os.path.join(pk, "icons", n + ".png"), "wb") as fh:
            fh.write(png_bytes(out))
    print("finished", len(NAMES), "icons")


if __name__ == "__main__":
    main()
