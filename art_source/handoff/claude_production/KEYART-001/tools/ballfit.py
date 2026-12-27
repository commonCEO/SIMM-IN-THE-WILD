"""ballfit.py scene.png painting.png [step]: four numbers for every leaf ball of the oaks, measured in the painting.

scene.png: the scene without blur and without instruments (shot.sh out.png 2048x1270 --plain --set=hud:0). The builder leaves the places of the painted balls in cache/balls_<tree>.json.
Every ball is compared with the painting where nothing stands in front of it. The brightness half way between its dark and its light parts divides it into leaves in the light and leaves
in the shade. The share of the light part moves the edge of the light, its brightest pixels move the brightness of the lit leaves, the mean of the dark part moves the shade, red over
green in its darker pixels the hue of the shade. Writes leaf_tones.json, which build_oak.py reads.
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = np.array([0.30, 0.59, 0.11])
HUD = ((0, 0, 520, 140), (1888, 24, 2030, 148), (584, 1070, 1476, 1236))             # the instruments of the painting


def look(path, blur):
    im = Image.open(path).convert('RGB').filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(float)


def middle(rgb):
    """The brightness half way between the dark and the light parts of a ball."""
    q = np.percentile(rgb @ GREY, [10, 95])
    return q.mean()


def parts(rgb, T):
    """Of the pixels of a ball: the share that is lighter than T, the mean of its lightest 15 percent, the mean of what is darker than T, and red over green in its darker part (logarithm)."""
    v = rgb @ GREY
    q = np.percentile(v, [8, 42, 85])
    low = rgb[(v >= q[0]) & (v <= q[1])].mean(0)                                # without the deepest gaps, and without the golden grooves between leaves in the light
    return (v > T).mean(), v[v >= q[2]].mean(), v[v <= max(T, v.min() + 1)].mean(), np.log((low[0] + 6) / (low[1] + 6))


def main(scene, painting, step=1.0):
    mine, want = look(scene, 1.6), look(painting, 0.8)
    H, W = want.shape[:2]
    free = np.ones((H, W), bool)
    for x0, y0, x1, y1 in HUD:
        free[y0:y1, x0:x1] = False
    path = HERE + '/leaf_tones.json'
    tones = json.load(open(path)) if os.path.exists(path) else {}
    balls = []
    for tree in ('left', 'smith', 'front', 'low'):
        d = json.load(open(HERE + '/../cache/balls_%s.json' % tree))
        balls += [(tree, i, *b) for i, b in enumerate(d)]
    for tree in ('left', 'smith', 'front', 'low'):
        own = [b for b in balls if b[0] == tree]
        tones[tree] = tones.get(tree) or [list(b[6:10]) for b in own]
        share, peaks, dark, hue = [], [], [], []
        for t, i, x, y, r, far, _, _, warm, peak in own:
            x0, x1, y0, y1 = int(max(0, x - r)), int(min(W, x + r + 1)), int(max(0, y - r)), int(min(H, y + r + 1))
            if x1 - x0 < 8 or y1 - y0 < 8:
                continue
            Y, X = np.mgrid[y0:y1, x0:x1]
            m = (np.hypot(X - x, Y - y) < 0.88 * r) & free[y0:y1, x0:x1]
            for o in balls:
                if o[5] < far - 0.02 and np.hypot(o[2] - x, o[3] - y) < o[4] + r:
                    m &= np.hypot(X - o[2], Y - o[3]) > 0.94 * o[4]
            if m.sum() < 0.12 * np.pi * r * r:
                continue
            a, b = mine[y0:y1, x0:x1][m], want[y0:y1, x0:x1][m]
            T = middle(b)
            (fa, pa, da, ha), (fb, pb, db, hb) = parts(a, T), parts(b, T)
            q = np.log((db + 10) / (da + 10))
            share.append(fb - fa)
            peaks.append(pb - pa)
            dark.append(q)
            hue.append(hb - ha)
            lit, deep = tones[tree][i][:2]
            new = np.clip(lit + 1.3 * step * (fa - fb), -0.3, 1.5), np.clip(deep * np.exp(1.5 * step * q), 0.03, 1.0), np.clip(warm + 1.2 * step * (hb - ha), 0.0, 0.6), np.clip(peak + step * (pb - pa) / 130, 0.0, 1.15)
            tones[tree][i] = [round(float(v), 3) for v in new]
        show = lambda v, n=2: '%.*f (%+.*f)' % (n, np.abs(v).mean(), n, np.mean(v))
        print('%-6s %d of %d balls measured, lit share off by %s, lit leaves %s of 255, shade %s, its hue %s' % (tree, len(share), len(own), show(share), show(peaks, 1), show(dark), show(hue)))
    json.dump(tones, open(path, 'w'), indent=0, separators=(',', ':'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]))
