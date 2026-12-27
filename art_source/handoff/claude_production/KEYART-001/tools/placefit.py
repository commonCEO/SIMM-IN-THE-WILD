"""placefit.py scene.png ids.png painting.png [step] [names]: how light and how yellow the painting shows the leaves of the trees, place by place.

scene.png: the finished look without instruments; ids.png: the same view with every plant in its number (shot.sh --set=ids:1). For each model one tree of the scene is compared
with the painting, only where the picture shows its leaves. Both pictures are blurred to about the width of a branch end. The result is a small table over the picture, one pair of numbers for
every 12 pixels: gain of the light and shift of the hue. Writes place_light.json together with the place of the tree. shown.py lays it on the leaves when the tree is built.
"""
import json
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HUD = ((0, 0, 526, 146), (1884, 18, 2034, 154), (582, 1066, 1480, 1240))                    # the instruments of the painting
TREES = dict(pine=(4.95, -1.70), pine_tall=None, pine_front=None, pine_right=None, pine_leina=None, pine_back=None, pine_left=None)  # the tree that is measured, by its place on the ground, where a model stands more than once
CELL = 12
GREY = np.array([0.30, 0.59, 0.11])


def blur(a, s):
    """Gaussian blur of a table with numbers of any size."""
    r = int(3 * s + 1)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k = (k / k.sum()).astype(np.float32)
    for ax in (0, 1):
        p = np.pad(a, [(r, r) if n == ax else (0, 0) for n in range(a.ndim)], 'edge')
        n = a.shape[ax]
        a = sum(k[j] * np.take(p, np.arange(j, j + n), ax) for j in range(2 * r + 1))
    return a


def main(scene, ids, painting, step=0.7, names=None):
    want, mine = [np.asarray(Image.open(p).convert('RGB').resize((2048, 1270), Image.LANCZOS)).astype(np.float32) for p in (painting, scene)]
    who = np.asarray(Image.open(ids).convert('RGB').resize((2048, 1270), Image.NEAREST)).astype(int)
    number = np.round((who[..., 0] - 8) / 16) + 16 * np.round((who[..., 1] - 8) / 16)          # 1 is the first entry of the layout, see clearing.gd
    items = json.load(open(HERE + '/../layout.json'))['items']
    path = HERE + '/place_light.json'
    out = json.load(open(path)) if os.path.exists(path) else {}
    for name in (names.split(',') if names else TREES):
        at = TREES[name]
        own = [(n, i) for n, i in enumerate(items) if i['asset'] == name]
        n, i = min(own, key=lambda q: 0 if at is None else np.hypot(q[1]['pos'][0] - at[0], q[1]['pos'][2] - at[1]))
        m = (number == n + 1) & (who[..., 2] > 128)                                         # blue: leaves are light, wood is dark
        for x0, y0, x1, y1 in HUD + ((0, 0, 8, 1270), (2038, 0, 2048, 1270), (0, 0, 2048, 6), (0, 1262, 2048, 1270)):
            m[y0:y1, x0:x1] = False
        m[(want[..., 0] > 0.885 * want[..., 1]) & (want[..., 1] > 45)] = False                 # there the painting shows grass or birch leaves
        m = m.astype(np.float32)
        ys, xs = np.nonzero(m)
        x0, y0 = int(xs.min() // CELL * CELL) - CELL, int(ys.min() // CELL * CELL) - CELL
        w, h = int((xs.max() - x0) // CELL) + 3, int((ys.max() - y0) // CELL) + 3
        much = blur(m, 5.0)
        a, b = [blur(p * m[..., None], 5.0) / np.maximum(much, 1e-3)[..., None] for p in (want, mine)]
        light = np.log((a @ GREY + 7) / (b @ GREY + 7))
        hue = np.log((a[..., 0] + 7) / (a[..., 1] + 7)) - np.log((b[..., 0] + 7) / (b[..., 1] + 7))
        gx, gy = np.meshgrid(np.clip(x0 + CELL * np.arange(w), 0, 2047), np.clip(y0 + CELL * np.arange(h), 0, 1269))
        see = np.clip(much[gy, gx] * 1.6 - 0.15, 0, 1)
        sheets = []
        for q in (light, hue):                                                              # beside the visible part the table fades out within three squares: nothing is guessed behind the tool bar
            t, k = q[gy, gx] * see, see.copy()
            for s in (0.7, 1.4):
                far = blur(q[gy, gx] * see, s) / np.maximum(blur(see, s), 1e-4)
                fill = (1 - np.clip(k, 0, 1)) * np.clip(blur(see, s) * 2.2, 0, 1)
                t, k = t + far * fill, k + fill
            sheets.append(t)
        old = out.get(name)
        v = np.zeros((h, w)), np.zeros((h, w))
        if old and old['box'][:2] == [x0, y0] and len(old['light']) == w * h:
            v = [np.reshape(old[k], (h, w)) / 100 for k in ('light', 'hue')]
        elif old:                                                                           # the visible part has changed: the old table is read at the new places
            ow, oh = old['box'][2:]
            fx, fy = np.clip((gx - old['box'][0]) / CELL, 0, ow - 1).round().astype(int), np.clip((gy - old['box'][1]) / CELL, 0, oh - 1).round().astype(int)
            v = [np.reshape(old[k], (oh, ow))[fy, fx] / 100 for k in ('light', 'hue')]
        new = np.clip(v[0] + step * sheets[0] / 1.2, -1.1, 0.75), np.clip(v[1] + step * sheets[1] / 0.45, -0.5, 0.6)
        out[name] = dict(place={k: i[k] for k in ('pos', 'yaw', 'scale', 'lean', 'tilt', 'squash') if k in i}, box=[x0, y0, w, h], light=[int(round(100 * q)) for q in new[0].ravel()], hue=[int(round(100 * q)) for q in new[1].ravel()])
        print('%-11s light off by %.3f (mean %+.3f), hue by %.3f (mean %+.3f)' % (name, (np.abs(sheets[0]) * see).sum() / see.sum(), (sheets[0] * see).sum() / see.sum(), (np.abs(sheets[1]) * see).sum() / see.sum(), (sheets[1] * see).sum() / see.sum()))
    json.dump(out, open(path, 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main(*sys.argv[1:4], *map(float, sys.argv[4:5]), *sys.argv[5:6])
