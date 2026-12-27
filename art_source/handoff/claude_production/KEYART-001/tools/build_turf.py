"""Paints the turf picture as the painting shows a lawn: tufts of short soft dabs that lean to the right, dark dents at their feet, calm places in between. The picture repeats every 3.57 m.
The dabs are laid out as the camera sees them (the floor is pressed together from front to back), so a dab is as wide and as long as a painted one.
A second picture holds the slopes of the same dabs, so that the light of the scene picks them out. No shadow of any object is painted in.
The fourth channel of the first picture is the height of the bare stone: small bumps and worn strokes, pits and a few scratches (ground.gdshader turns it into slopes)."""
import sys, os
import numpy as np
from PIL import Image
out = sys.argv[1]
N, SPAN = 1024, 1 / 0.28                   # pixels, metres
PPM, DEPTH = 192.0, 0.6157               # pixels of the painting per metre at Simm's feet, and how much of a length from front to back is left
SX, SY = SPAN * PPM, SPAN * PPM * DEPTH  # size of the picture in pixels of the painting
MEAN = np.array([0.1950, 0.2386, 0.0528])  # linear average that the shaders and tone.json count on
GAIN = 2.5                                # how strong light and dark are
rng = np.random.default_rng(4)
lin = lambda c: np.where(np.asarray(c, float) / 255 <= 0.04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + 0.055) / 1.055) ** 2.4)
srgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)
DENT, DEEP, DARK, MID, LIGHT, DRY = (lin(c) for c in ((84, 98, 40), (116, 128, 48), (140, 148, 55), (164, 167, 66), (200, 194, 84), (222, 206, 102)))
fx, fy = np.fft.fftfreq(N, SX / N)[None], np.fft.fftfreq(N, SY / N)[:, None]          # waves per painted pixel


def field(sx, sy=None, turn=0.0, seed=0):
    """Even noise without a border: soft over sx by sy painted pixels, the long side turned up to the right. Mean 0, spread 1."""
    r = np.random.default_rng(seed).normal(size=(N, N))
    sy = sx if sy is None else sy
    c, s = np.cos(turn), np.sin(turn)
    u, v = fx * c - fy * s, fx * s + fy * c
    a = np.fft.ifft2(np.fft.fft2(r) * np.exp(-2 * np.pi ** 2 * ((u * sx) ** 2 + (v * sy) ** 2))).real
    return (a - a.mean()) / a.std()


soften = lambda a, r: np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * r ** 2 * (fx ** 2 + fy ** 2))).real      # across the border of the picture too
lively = np.clip(0.86 + 0.36 * field(26, seed=11), 0.30, 1.40)                           # where the lawn is ruffled and where it is calm
img = np.tile(DARK * 0.35 + MID * 0.65, (N, N, 1)) * np.exp(0.10 * lively * field(6, 4, 0.7, 12))[..., None]
high = np.zeros((N, N))


def lay(x, y, reach):
    """The part of the picture around a place given in painted pixels, and how far each of its points is from it."""
    n, m = int(reach / SX * N) + 3, int(reach / SY * N) + 3
    cx, cy = int(x / SX * N), int(y / SY * N)
    gx, gy = np.meshgrid(np.arange(-n, n + 1), np.arange(-m, m + 1))
    return (gy + cy) % N, (gx + cx) % N, (gx + cx + 0.5) / N * SX - x, (gy + cy + 0.5) / N * SY - y


def dent(x, y, w, h, turn, k):
    iy, ix, dx, dy = lay(x, y, 1.6 * w)
    c, s = np.cos(turn), np.sin(turn)
    a = k * np.exp(-1.5 * (((dx * c - dy * s) / w) ** 2 + ((dx * s + dy * c) / h) ** 2))
    img[iy, ix] = img[iy, ix] * (1 - a[..., None]) + DENT * a[..., None]
    high[iy, ix] *= 1 - a


def dab(x, y, L, w, turn, bend, lo, hi, up, k):
    """One blade: from the root (x, y) up the picture, turned to the right by turn, with soft edges and a round tip."""
    iy, ix, dx, dy = lay(x, y, 1.25 * L)
    s, c = np.sin(turn), np.cos(turn)
    t = (dx * s - dy * c) / L                                               # 0 at the root, 1 at the tip
    q = dx * c + dy * s - bend * L * t * t
    tc = np.clip(t, 0, 1)
    wide = w * (0.50 + 0.80 * tc - 0.62 * tc ** 3)
    a = np.clip((wide / 2 - np.abs(q)) / 1.5 + 0.5, 0, 1) * np.clip((t + 0.05) / 0.35, 0, 1) * np.clip((1.05 - t) / 0.18, 0, 1)
    a = a * a * (3 - 2 * a) * k
    col = lo * (1 - tc[..., None]) + hi * tc[..., None]
    img[iy, ix] = img[iy, ix] * (1 - a[..., None]) + col * a[..., None]
    high[iy, ix] = high[iy, ix] * (1 - a) + a * up * (0.25 + 0.75 * tc)


n = 2300                                                                    # tufts, from the back to the front
xs, ys = rng.random(n) * SX, np.sort(rng.random(n)) * SY
for x, y in zip(xs, ys):
    v = lively[int(y / SY * N) % N, int(x / SX * N) % N] * rng.uniform(0.55, 1.25)
    lit = rng.normal()                                                      # some tufts stand in the light, some are dull
    if rng.random() < 0.55 * v:
        dent(x + rng.uniform(1, 5), y + rng.uniform(-1, 2.5), rng.uniform(4, 9), rng.uniform(2.2, 4.0), rng.uniform(-0.1, 0.9), min(0.75 * v, 0.8) * rng.uniform(0.4, 1))
    for i in range(int(rng.integers(4, 9))):
        f = np.clip(0.55 + 0.22 * lit + 0.30 * rng.normal(), 0, 1)
        lo, hi = DEEP * (1 - f) + DARK * f, (MID * (1 - 2 * f) + LIGHT * 2 * f) if f < 0.5 else (LIGHT * (2 - 2 * f) + DRY * (2 * f - 1))
        still = DARK * 0.35 + MID * 0.65
        e = min(v, 1.0)
        dab(x + rng.normal() * 5.0, y + rng.normal() * 1.8, 9.5 * (1 + 0.28 * rng.normal()), 3.7 * (1 + 0.20 * rng.normal()), 0.50 + 0.50 * rng.normal(), 0.30 * rng.normal(),
            still * (1 - e) + lo * e, still * (1 - e) + hi * e, 0.026 * (0.4 + 0.6 * e) * (0.6 + 0.8 * f), 0.90)
img = np.stack([soften(img[..., i], 0.55) for i in range(3)], 2)
l = np.log(img / img.mean((0, 1)))
img = np.exp(l[..., 1:2] * GAIN + (l - l[..., 1:2]) * [0.60, 1, 0.55])            # the painting keeps nearly one hue in its light and dark dabs
img *= MEAN / img.mean((0, 1))

# the stone: worn strokes up to the right, fine grain, soft hollows, pits and scratches. 0.5 is the middle, the whole range is 24 mm
rough = np.clip(0.75 + 0.55 * field(18, seed=21), 0.12, 1.9)
stone = rough * (0.30 * field(3.0, 1.5, 0.8, 22) + 0.46 * field(1.2, 1.2, 0, 23) + 0.40 * field(3.6, 1.7, -0.1, 26) + 0.42 * field(5.5, 3.6, 0.6, 24) + 0.45 * field(15, 11, 0.3, 25))
pits = np.zeros((N, N))
for i in range(900):
    x, y, w = rng.random() * SX, rng.random() * SY, rng.uniform(0.9, 2.6)
    iy, ix, dx, dy = lay(x, y, 3.4 * w * 2.2)
    c, s, long = np.cos(0.7 + 0.5 * rng.normal()), np.sin(0.7), rng.uniform(1.0, 2.2)
    pits[iy, ix] += rng.uniform(0.6, 2.4) * np.exp(-0.5 * (((dx * c - dy * s) / (w * long)) ** 2 + ((dx * s + dy * c) / w) ** 2))
for i in range(70):                                                         # thin worn lines
    x, y, L, a, b = rng.random() * SX, rng.random() * SY, rng.uniform(10, 34), rng.normal() * 0.55 + 0.35, rng.normal() * 0.02
    for t in np.linspace(-0.5, 0.5, int(L)):
        px, py = x + t * L * np.cos(a), y - t * L * np.sin(a) + b * (t * L) ** 2
        iy, ix, dx, dy = lay(px, py, 4.0)
        pits[iy, ix] += 0.75 * (1 - 4 * t * t) * np.exp(-0.5 * (dx ** 2 + dy ** 2) / 0.8 ** 2)
stone = stone - pits
stone = np.clip(0.5 + 0.10 * (stone - stone.mean()), 0.04, 1.0)             # never clear: the import would change the colour of clear pixels
rgba = np.concatenate([np.clip(srgb(img), 0, 1), stone[..., None]], 2)
Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'turf_basecolor.png'))
PX = N / SPAN
h = np.pad(soften(high, 0.75), 1, mode='wrap')
gx, gz = (h[1:-1, 2:] - h[1:-1, :-2]) / 2 * PX, (h[2:, 1:-1] - h[:-2, 1:-1]) / 2 * PX
nx, ny = -gx, gz                                                             # green points to the back of the scene, as in the older turf picture
nz = 1 / np.sqrt(1 + nx ** 2 + ny ** 2)
Image.fromarray(((np.stack([nx * nz, ny * nz, nz], 2) * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, 'turf_normal.png'))
l = img @ [0.2126, 0.7152, 0.0722]
hx = np.diff(stone, axis=1) * PX * 0.024
print('turf_basecolor.png', N, 'slope', round(float(np.abs(gx).mean()), 3), 'spread of the light', round(float(l.std() / l.mean()), 3), 'stone spread', round(float(stone.std()), 3), 'slope', round(float(hx.std()), 3))
