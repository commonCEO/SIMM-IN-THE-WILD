"""ballfit.py scene.png painting.png [step]: how far the light reaches down every leaf ball of the oaks, how light its other side is and what hue that side has, measured in the painting.

scene.png: the scene without blur and without instruments (shot.sh out.png 2048x1270 --plain --set=hud:0). The builder leaves the places of the painted balls in cache/balls_<tree>.json.
Every ball is compared with the painting where nothing stands in front of it: the mean brightness of its lightest 40 percent moves the edge of the light, the brightness that a
quarter of it stays below moves the shade, red over green in its darker half moves the hue of the shade. Writes leaf_tones.json, which build_oak.py reads.
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
HUD = ((0, 0, 520, 140), (1888, 24, 2030, 148), (584, 1070, 1476, 1236))             # the instruments of the painting


def look(path, blur):
    im = Image.open(path).convert('RGB').filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(float)


def parts(rgb):
    """Of the pixels of a ball: the mean brightness of its lightest 40 percent, the brightness that a quarter of it stays below, red over green in its darker half (logarithm)."""
    v = rgb @ [0.30, 0.59, 0.11]
    q = np.percentile(v, [25, 50, 60])
    low = rgb[v <= q[1]].mean(0)
    return v[v >= q[2]].mean(), q[0], np.log((low[0] + 6) / (low[1] + 6))


def main(scene, painting, step=1.0):
    mine, want = look(scene, 1.6), look(painting, 0.01)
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
        tones[tree] = tones.get(tree) or [[b[6], b[7], b[8]] for b in own]
        off, dark, hue = [], [], []
        for t, i, x, y, r, far, _, _, warm in own:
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
            (la, da, ha), (lb, db, hb) = parts(a), parts(b)
            d, q, h = lb - la, np.log((db + 10) / (da + 10)), hb - ha
            off.append(d)
            dark.append(q)
            hue.append(h)
            lit, deep = tones[tree][i][:2]
            tones[tree][i] = [round(float(np.clip(lit - step * d / 170, -0.3, 1.8)), 3), round(float(np.clip(deep * np.exp(1.5 * step * q), 0.06, 1.0)), 3), round(float(np.clip(warm + 1.2 * step * h, 0.0, 0.6)), 3)]
        show = lambda v: '%.2f (%+.2f)' % (np.abs(v).mean(), np.mean(v))
        print('%-6s %d of %d balls measured, light side off by %.1f (%+.1f), dark side %s, hue of the shade %s' % (tree, len(off), len(own), np.abs(off).mean(), np.mean(off), show(dark), show(hue)))
    json.dump(tones, open(path, 'w'), indent=0, separators=(',', ':'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *map(float, sys.argv[3:4]))
