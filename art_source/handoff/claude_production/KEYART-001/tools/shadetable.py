#!/usr/bin/env python3
"""shadetable.py scene.png mask.png painting.png [step 1.0] [name ...] : the shade that the painting shows on the ground around a few things, in fields of 8 pixels.
scene.png: the finished look without instruments; mask.png: everything that stands in magenta (--set=mask:1,tufts:0,talls:0). Writes shade.json: for every
field how light, and how red and how blue against green (logarithm, percent). layout.py lays it on the ground (assets/ground_shade.png); there the sun of the scene throws no shade of its own.
Run it three times with a new scene each time, the first time with an empty table."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

CELL = 8
BOX = dict(leina=(688, 392, 1016, 512), bench=(976, 464, 1432, 672), bronkings=(1384, 640, 1624, 736), tent=(424, 552, 848, 728), stone=(768, 944, 920, 1016))
WEAK = np.array([0.54, 0.78, 1.08])              # how much of a factor on the ground is left after the colour grade of the picture (in logarithm; red, green, blue)


def load(p, m='RGB'):
    return Image.open(p).convert(m).resize((2048, 1270), Image.LANCZOS if m == 'RGB' else Image.NEAREST)


def spread(v, w, rounds=400):
    """Fields without free ground take the mean of their neighbours."""
    out = np.where(w > 0, v, (v * w).sum() / max(w.sum(), 1e-6))
    for _ in range(rounds):
        p = np.pad(out, 1, 'edge')
        m = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
        out = np.where(w > 0, v, m)
    return out


def main():
    a = sys.argv[1:]
    step = float(a[3]) if len(a) > 3 and a[3].replace('.', '').isdigit() else 1.0
    names = [n for n in a[3:] if n in BOX] or list(BOX)
    S, P = [np.asarray(load(p)).astype(float) for p in (a[0], a[2])]
    mk = np.asarray(Image.open(a[1]).convert('RGB').resize((2048, 1270), Image.NEAREST)).astype(int)
    stands = Image.fromarray((((mk[..., 0] > 150) & (mk[..., 2] > 150) & (mk[..., 1] < 90)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    free = np.asarray(stands) == 0
    ls, lp = np.log(S + 3), np.log(P + 3)
    T = json.load(open('shade.json')) if os.path.exists('shade.json') else {}
    for n in names:
        x0, y0, x1, y1 = BOX[n]
        R, C = (y1 - y0) // CELL, (x1 - x0) // CELL
        old = T.get(n, {})
        zero = np.zeros((R, C))
        G = np.array(old.get('light', zero), float) / 100
        L = np.stack([G + np.array(old.get('red', zero), float) / 100, G, G + np.array(old.get('blue', zero), float) / 100], 2)
        want, w = np.zeros((R, C, 3)), np.zeros((R, C))
        for r in range(R):
            for c in range(C):
                ya, xa = y0 + r * CELL - 1, x0 + c * CELL - 1
                f = free[ya:ya + CELL + 2, xa:xa + CELL + 2]
                if f.sum() < 24: continue
                want[r, c] = np.median(lp[ya:ya + CELL + 2, xa:xa + CELL + 2][f], 0) - np.median(ls[ya:ya + CELL + 2, xa:xa + CELL + 2][f], 0)
                w[r, c] = 1
        L2 = np.clip(L + step * want / WEAK, -3.1, 0.35)
        L2 = np.stack([spread(L2[..., k], w) for k in range(3)], 2)
        off = np.abs(want[w > 0]).mean(0)
        print('%-10s %d of %d fields free, off by %.3f %.3f %.3f before (red, green, blue, logarithm, mean amount), darkest %.2f' % (n, w.sum(), w.size, *off, L2[..., 1].min()))
        pc = lambda v: np.round(v * 100).astype(int).tolist()
        T[n] = dict(box=list(BOX[n]), light=pc(L2[..., 1]), red=pc(L2[..., 0] - L2[..., 1]), blue=pc(L2[..., 2] - L2[..., 1]))
    json.dump(T, open('shade.json', 'w'), separators=(',', ':'))


main()
