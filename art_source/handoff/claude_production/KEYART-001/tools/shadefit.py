#!/usr/bin/env python3
"""shadefit.py scene.png mask.png painting.png [name ...] : the shade that a bush throws on the ground, as a few soft ovals.
Compares painting and scene where the ground is visible around each bush (mask.png shows everything that stands in magenta) and looks for the ovals
(place, half sizes, turn, strength) that bring the scene closest. Prints entries for "soles" in layout.py: [x, z, half width, half depth, turn, strength, tint]."""
import sys
import numpy as np
from PIL import Image
from campose import Cam

BOX = dict(two_bushes=(340, 740, 800, 960, 4), berry_small=(1660, 600, 1850, 710, 2))          # the first field holds berry_bush and berry_bush_b, whose shades meet
WEAK = np.array([0.54, 0.78, 1.08])              # how much of a factor on the ground is left after the colour grade of the picture (in logarithm; red, green, blue)
cam = Cam(pitch=38.0, fov=22.0, ppm=192.0)
pic = lambda p, m='RGB': np.asarray(Image.open(p).convert(m).resize((2048, 1270), Image.LANCZOS if m == 'RGB' else Image.NEAREST)).astype(float)


def blur(a, w, s):
    """Mean of a with the weights w in a soft window of s pixels."""
    r = int(3 * s); g = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum()
    f = lambda q: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, q, g, 'same'), g, 'same')
    d = f(w) + 1e-6
    return np.stack([f(a[..., i] * w) / d for i in range(3)], 2), d


def cover(p, X, Z):
    x, z, a, b, t, s = p
    c, n = np.cos(np.radians(t)), np.sin(np.radians(t))
    u, v = ((X - x) * c - (Z - z) * n) / a, ((X - x) * n + (Z - z) * c) / b
    k = np.clip((np.hypot(u, v) - 0.35) / 0.65, 0, 1)
    return s * (1 - k * k * (3 - 2 * k))


def main():
    scene, mask, paint = [pic(p) for p in sys.argv[1:4]]
    names = sys.argv[4:] or list(BOX)
    free = 1.0 - ((mask[..., 0] > 200) & (mask[..., 2] > 200) & (mask[..., 1] < 60))
    for name in names:
        x0, y0, x1, y1, n = BOX[name]
        P, S, W = paint[y0:y1, x0:x1], scene[y0:y1, x0:x1], free[y0:y1, x0:x1]
        light = lambda q: q.max(2) - q.min(2) < 70                                                         # the white and pink dots of the flowers do not count
        W = W * ~(light(P) & (P.mean(2) > 150)) * ~(light(S) & (S.mean(2) > 150))
        p, d = blur(P, W, 4.0); s, _ = blur(S, W, 4.0)
        ok = (d > 0.45) & (W > 0)
        ys, xs = np.nonzero(ok); pick = np.arange(0, len(ys), 5); ys, xs = ys[pick], xs[pick]
        want = np.log((p[ys, xs] + 3) / (s[ys, xs] + 3))
        G = np.array([cam.ground(x + x0, y + y0) for x, y in zip(xs, ys)]); X, Z = G[:, 0], G[:, 2]
        rng = np.random.default_rng(3)
        tint = np.exp(np.log(np.array([0.30, 0.42, 0.50])) / 1.0)

        def miss(q, tn):
            k = np.zeros(len(X))
            for o in q: k = 1 - (1 - k) * (1 - cover(o, X, Z))
            got = WEAK * np.log(1 + (tn - 1) * k[:, None])
            return float((np.clip(want, -1.6, 0.05) - got).__pow__(2).mean()), got
        lo, hi = np.array([X.min(), Z.min(), 0.10, 0.06, -60, 0.0]), np.array([X.max(), Z.max(), 0.62, 0.40, 60, 0.95])
        best, val = None, 9e9
        for start in range(12 * n):
            q = [lo + (hi - lo) * rng.random(6) for _ in range(n)]; tn = tint.copy(); v = miss(q, tn)[0]; step = 0.25
            for it in range(500 * n):
                r = [np.clip(o + rng.normal(size=6) * step * (hi - lo) * (rng.random(6) < 0.5), lo, hi) for o in q]
                t2 = np.clip(tn * np.exp(rng.normal(size=3) * step * 0.4), 0.06, 0.95)
                w = miss(r, t2)[0]
                if w < v: q, tn, v = r, t2, w
                elif it % 60 == 59: step = max(step * 0.72, 0.008)
            if v < val: best, val, bt = q, v, tn
        base = float((np.clip(want, -1.6, 0.05) ** 2).mean())
        print('%s: %d points, mean square of the logarithm %.4f, with %d ovals %.4f; light painted %s scene %s' % (name, len(X), base, n, val, np.round(p[ys, xs].mean(0)), np.round(s[ys, xs].mean(0))))
        best = sorted(best, key=lambda o: o[0])
        print('   soles=[%s]' % ', '.join('[%.3f, %.3f, %.3f, %.3f, %.0f, %.2f, [%s]]' % (*o, ', '.join('%.2f' % c for c in bt)) for o in best))


main()
