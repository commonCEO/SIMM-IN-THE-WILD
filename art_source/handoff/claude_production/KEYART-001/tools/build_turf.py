"""Paints the turf picture: soft overlapping dabs, each about 3 cm wide and 7 to 13 cm long, dark at the root and light at the tip. The picture repeats every 2 m.
A second picture holds the slopes of the same dabs, so that the light of the scene picks them out. No shadow of any object is painted in."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
out = sys.argv[1]
N, SPAN = 1024, 2.0                      # pixels, metres
PX = N / SPAN
MEAN = np.array([0.1950, 0.2386, 0.0528])  # linear average that the shaders and tone.json count on
rng = np.random.default_rng(4)
lin = lambda c: np.where(np.asarray(c, float) / 255 <= 0.04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + 0.055) / 1.055) ** 2.4)
srgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)
DEEP, DARK, MID, LIGHT, DRY = (lin(c) for c in ((98, 116, 40), (128, 140, 50), (164, 167, 66), (198, 192, 84), (214, 196, 98)))

img = np.tile(DARK * 0.55 + MID * 0.45, (N, N, 1)); high = np.zeros((N, N))


def dab(x, z, L, w, turn, bend, lo, hi, up):
    """One blade seen from above: from the root (x, z) towards the back of the scene (minus z), with a soft edge and a round tip."""
    n = int(L * PX * 1.25) + 4
    cx, cz = int(x * PX), int(z * PX)
    gx, gz = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1))
    fx, fz = gx + cx - x * PX, gz + cz - z * PX
    s, c = np.sin(turn), np.cos(turn)
    t = (fx * s - fz * c) / (L * PX)                                        # 0 at the root, 1 at the tip
    q = (fx * c + fz * s) / PX - bend * L * t * t
    wide = w * (0.45 + 0.75 * np.clip(t, 0, 1) - 0.62 * np.clip(t, 0, 1) ** 3)
    a = np.clip((wide / 2 - np.abs(q)) / 0.0085 + 0.5, 0, 1) * np.clip((t + 0.02) / 0.16, 0, 1) * np.clip((1.04 - t) / 0.13, 0, 1)
    a = a * a * (3 - 2 * a) * 0.92
    k = np.clip(t, 0, 1)[..., None]
    col = lo * (1 - k) + hi * k
    ix, iz = (gx + cx) % N, (gz + cz) % N
    img[iz, ix] = img[iz, ix] * (1 - a[..., None]) + col * a[..., None]
    high[iz, ix] = high[iz, ix] * (1 - a) + a * (up * (0.25 + 0.75 * np.clip(t, 0, 1)) + 0.006 * (1 - (2 * q / np.maximum(wide, 1e-4)) ** 2).clip(0, 1))


for count, lo, hi, up in ((2600, DEEP, DARK, 0.010), (2900, DARK, MID, 0.018), (1500, DARK * 0.4 + MID * 0.6, LIGHT, 0.026), (420, MID, DRY, 0.030)):
    xs, zs = rng.random(count) * SPAN, rng.random(count) * SPAN
    for x, z in zip(xs, zs):
        v = 1 + 0.10 * rng.normal()
        dab(x, z, 0.098 * (1 + 0.22 * rng.normal()), 0.030 * (1 + 0.22 * rng.normal()), 0.55 * rng.normal(), 0.45 * rng.normal(), lo * v, hi * v, up)
f = np.fft.fftfreq(N)[:, None] ** 2 + np.fft.fftfreq(N)[None] ** 2
soften = lambda a, r: np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * f)).real      # across the border of the picture too
img = np.stack([soften(img[..., i], 2.6) for i in range(3)], 2)
img *= MEAN / img.mean((0, 1))
Image.fromarray((np.clip(srgb(img), 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, 'turf_basecolor.png'))
h = np.pad(soften(high, 2.6), 1, mode='wrap')
gx, gz = (h[1:-1, 2:] - h[1:-1, :-2]) / 2 * PX, (h[2:, 1:-1] - h[:-2, 1:-1]) / 2 * PX
nx, ny = -gx, gz                                                             # green points to the back of the scene, as in the older turf picture
nz = 1 / np.sqrt(1 + nx ** 2 + ny ** 2)
Image.fromarray(((np.stack([nx * nz, ny * nz, nz], 2) * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, 'turf_normal.png'))
print('turf_basecolor.png', N, 'slope', round(float(np.abs(gx).mean()), 3), 'spread of the light', round(float((img @ [0.2126, 0.7152, 0.0722]).std() / (img @ [0.2126, 0.7152, 0.0722]).mean()), 3))
