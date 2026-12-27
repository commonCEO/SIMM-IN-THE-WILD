#!/usr/bin/env python3
"""lightfit.py scene.png ids.png painting.png [step] : fits the soft light over every plant of the key art scene and writes light.json, which layout.py reads.

scene.png: the finished look (shot.sh out.png 2048x1270 --set=hud:0), ids.png: the same view with --plain --set=ids:1 (which model fills a pixel).
For each plant the picture is cut into small fields. In each field that the plant fills, its mean colour is compared with the painting in linear light. A
smooth surface of the second degree through the logarithms of these ratios gives, for red, green and blue, one gain and five slopes. Only these numbers
are kept, and the measured part of the plant (span): beyond it the light does not grow any further. No pixel of the painting is stored. The trunk of an
oak or a pine gets such a surface of its own, measured where the painting shows brown wood too. A plant of which little can be seen gets only a gain. From an empty table three rounds of drawing and fitting are enough: after that the picture as a whole does not come closer."""
import json, os, sys
import numpy as np
from PIL import Image
from campose import Cam

cam = Cam(pitch=38.0, fov=22.0, ppm=192.0)
PLANTS = ('bush_foot', 'bush_buds', 'oak', 'oak_smith', 'oak_front', 'oak_low', 'pine', 'pine_tall', 'pine_front', 'pine_right', 'pine_leina', 'pine_back', 'pine_left', 'birch', 'berry_bush', 'berry_bush_b', 'berry_small', 'mound_a', 'mound_b', 'mound_lime', 'mound_dark', 'bush_left', 'bush_birch', 'bush_soft', 'flower_mound', 'edge_glade', 'edge_mound', 'edge_tuft')
WOODS = ('oak', 'oak_smith', 'oak_front', 'oak_low', 'pine', 'pine_tall', 'pine_front', 'pine_right', 'pine_leina', 'pine_back', 'pine_left')
SLOPES = ('right', 'up', 'wide', 'high', 'cross_')
BALLS = ('oak', 'oak_smith')          # in these crowns every leaf ball has its own light and shade (ballfit.py): a steep slope over the whole tree would wash both out
OAKS = ('oak', 'oak_smith', 'oak_front', 'oak_low')      # their gain follows the leaves in the light, because the shade of every ball has a number of its own
lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)
rgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)


def key(i):
    return '%s %.2f %.2f' % (i['asset'], i['pos'][0], i['pos'][2])


def shrink(m, n):
    for _ in range(n):
        q = m.copy()
        q[1:] &= m[:-1]; q[:-1] &= m[1:]; q[:, 1:] &= m[:, :-1]; q[:, :-1] &= m[:, 1:]
        m = q
    return m


def terms(u, v):
    return np.stack([np.ones_like(u), u, v, u * u, v * v, u * v], -1)


def surface(u, v, r, w):
    """Robust fit of a smooth surface to r, with a pull of the slopes towards zero that is stronger for small plants."""
    n = len(u)
    pull = [0] + [0.03 if n > 40 else 0.4 if n > 14 else 90.0] * 2 + [0.05 if n > 90 else 0.5 if n > 40 else 90.0] * 3
    A, k = terms(u, v), w.copy()
    for _ in range(12):
        s = np.linalg.solve((A * k[:, None]).T @ A + np.diag(pull) * w.sum(), (A * k[:, None]).T @ r)
        k = w * np.minimum(1, 0.22 / np.maximum(np.abs(r - A @ s), 1e-6))
    return s


def main():
    scene, ids, paint = (Image.open(p).convert('RGB') for p in sys.argv[1:4])
    step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.9
    ids = np.asarray(ids.resize((1024, 635), Image.NEAREST)).astype(float)
    half = lambda im: np.asarray(im.resize((1024, 635), Image.BOX)).astype(float) / 255
    S, P = lin(half(scene)), lin(half(paint))
    items = json.load(open('../layout.json'))['items']
    size = json.load(open('../assets/manifest.json'))['models']
    old = json.load(open('light.json')) if os.path.exists('light.json') else {}
    hud = np.zeros(ids.shape[:2], bool)
    for x0, y0, x1, y1 in ((5, 2, 258, 68), (947, 14, 1012, 72), (296, 538, 734, 616)):
        hud[y0:y1, x0:x1] = True
    n = np.round((ids[..., 0] - 8) / 16) + 16 * np.round((ids[..., 1] - 8) / 16)
    R, G, B = (np.asarray(paint.resize((1024, 635), Image.BOX)).astype(float)[..., c] for c in range(3))
    # what the painting shows between the branches of a tree is not the tree: grass (as much red as green) in a conifer, dark conifers in the yellow birch, yellow birch leaves in the dark bushes
    grass = (R > 0.885 * G) & (G > 45)
    other = dict(pine=grass, pine_tall=grass, pine_front=grass, pine_right=grass, pine_leina=grass, pine_back=grass, pine_left=grass, birch=(G > 1.16 * R) & (B > 0.50 * G), mound_dark=(R > 0.80 * G) & (G > 50))
    good = (np.abs(ids[..., 0] - 8 - 16 * np.round((ids[..., 0] - 8) / 16)) < 3) & (np.abs(ids[..., 1] - 8 - 16 * np.round((ids[..., 1] - 8) / 16)) < 3)
    leaf = np.abs(ids[..., 2] - 208) < 4
    trunk = np.abs(ids[..., 2] - 48) < 4
    brown = shrink((R > 1.12 * G) & (G > 1.25 * B), 1)
    out, F = {}, 8
    yy, xx = np.mgrid[0:635, 0:1024]
    for i, it in enumerate(items):
        if it['asset'] not in PLANTS:
            continue
        k = key(it)
        was = old.get(k, {})
        tone = np.array(was.get('tone', it.get('tone', [1, 1, 1])), float)
        g = {a: np.array(was.get('light', {}).get(a, [0, 0, 0]), float) for a in SLOPES}
        g['span'] = was.get('light', {}).get('span', [-1.3, 1.3, -1.3, 1.3])
        box = size[it['asset']]
        wide = (box['high'][0] - box['low'][0]) / 2 * it['scale']
        mid = np.array(it['pos']) + [0, 0.5 * box['high'][1] * it['scale'], 0]
        px, py = cam.project(mid)
        per = cam.s / cam.depth(mid)                       # painting pixels per metre at the plant
        U, V = (xx * 2 + 1 - px) / per / wide, (py - yy * 2 - 1) / per / wide
        mine = good & (n == i + 1) & ~hud
        note = ''
        m = mine & leaf
        m = shrink(m, 1 if it['asset'] == 'mound_dark' else 2 if it['asset'][:4] == 'pine' else 6 if m.sum() > 12000 else 4 if m.sum() > 5000 else 2)            # the inside only: at the edge the painting may show something else
        if it['asset'] in other:
            m = m & ~other[it['asset']]
        rows = []
        if m.sum() >= 700:
            for y in range(int(yy[m].min()) // F * F, 635, F):
                for x in range(int(xx[m].min()) // F * F, 1024, F):
                    q = m[y:y + F, x:x + F]
                    c = q.mean() if q.size else 0
                    if c >= 0.45:
                        rows.append((U[min(y + F // 2, 634), min(x + F // 2, 1023)], V[min(y + F // 2, 634), min(x + F // 2, 1023)], c * c, *S[y:y + F, x:x + F][q].mean(0), *P[y:y + F, x:x + F][q].mean(0)))
        if len(rows) >= 6:
            q = np.array(rows)
            u, v = q[:, 0], q[:, 1]
            r = np.clip(np.log((q[:, 6:9] + 0.004) / (q[:, 3:6] + 0.004)), -1.3, 1.3)
            s = np.array([surface(u, v, r[:, c], q[:, 2]) for c in range(3)])
            if it['asset'] in OAKS and m.sum() > 2000:
                a, b = (x[m][np.argsort(x[m] @ [0.2126, 0.7152, 0.0722])][int(0.80 * m.sum()):int(0.97 * m.sum())].mean(0) for x in (S, P))
                s[:, 0] = np.clip(np.log((b + 0.004) / (a + 0.004)), -0.5, 0.5)
            tone = rgb(np.clip(lin(tone) * np.exp(step * s[:, 0]), 0.02, 16))
            for a, name in enumerate(SLOPES):
                most = 1.5 if it['asset'][:4] == 'pine' else 0.15 if it['asset'] in BALLS else 0.9
                g[name] = np.clip(g[name] + step * s[:, a + 1], -most, most)
            g['span'] = [round(float(x), 3) for x in (*np.percentile(u, [3, 97]), *np.percentile(v, [3, 97]))]
            note = '%d fields, gain %s, green slopes %s' % (len(q), np.exp(s[:, 0]).round(2), s[1, 1:].round(2))
        elif (m := shrink(mine & leaf, 1 if it['asset'] == 'mound_dark' else 2) & ~other.get(it['asset'], hud)).sum() >= 40:                                  # little to see of it: only its brightness and a little of its colour
            r = np.log((P[m].mean(0) + 0.004) / (S[m].mean(0) + 0.004))
            r = np.clip(r.mean() + np.clip(r - r.mean(), -0.25, 0.25), -1.0, 1.0)
            tone = rgb(np.clip(lin(tone) * np.exp(step * r), 0.02, 16))
            note = '%d pixels, gain %s' % (m.sum(), np.exp(r).round(2))
        if note or was:
            out[k] = dict(tone=[round(float(v), 3) for v in tone], light=dict(height=round(mid[1] - it['pos'][1], 3), unit=round(wide, 3), **{a: [round(float(v), 3) for v in g[a]] for a in g}))
            if note:
                print(k, '|', note)
            if 'wood' in was:
                out[k]['wood'] = was['wood']
        if it['asset'] not in WOODS:
            continue
        m = shrink(mine & trunk, 2) & brown
        rows, E, foot = [], 5, np.array(it['pos']) + [0, 0.20 * box['high'][1] * it['scale'], 0]
        px, py = cam.project(foot)
        per, half_ = cam.s / cam.depth(foot), 0.25 * wide
        U, V = (xx * 2 + 1 - px) / per / half_, (py - yy * 2 - 1) / per / half_
        if m.sum() >= 200:
            for y in range(int(yy[m].min()) // E * E, 635, E):
                for x in range(int(xx[m].min()) // E * E, 1024, E):
                    q = m[y:y + E, x:x + E]
                    c = q.mean() if q.size else 0
                    if c >= 0.45:
                        rows.append((U[min(y + E // 2, 634), min(x + E // 2, 1023)], V[min(y + E // 2, 634), min(x + E // 2, 1023)], c * c, *S[y:y + E, x:x + E][q].mean(0), *P[y:y + E, x:x + E][q].mean(0)))
        if len(rows) >= 12:
            old_ = was.get('wood', {})
            q = np.array(rows)
            r = np.clip(np.log((q[:, 6:9] + 0.004) / (q[:, 3:6] + 0.004)), -1.3, 1.3)
            s = np.array([surface(q[:, 0], q[:, 1], r[:, c], q[:, 2]) for c in range(3)])
            tone = np.array(old_.get('tone', [a * b for a, b in zip(it.get('tone', [1, 1, 1]), it.get('bark', [1, 1, 1]))]), float)
            tone = rgb(np.clip(lin(tone) * np.exp(step * s[:, 0]), 0.02, 16))
            g = {name: np.clip(np.array(old_.get(name, [0, 0, 0]), float) + step * s[:, a + 1], -0.9, 0.9) for a, name in enumerate(SLOPES)}
            g['span'] = [float(x) for x in (*np.percentile(q[:, 0], [3, 97]), *np.percentile(q[:, 1], [3, 97]))]
            if k not in out:                               # its leaves lie outside the picture or behind the instruments
                out[k] = dict(tone=[round(float(v), 3) for v in it.get('tone', [1, 1, 1])], light=dict(height=round(mid[1] - it['pos'][1], 3), unit=round(wide, 3), span=[-1.3, 1.3, -1.3, 1.3], **{a: [0, 0, 0] for a in SLOPES}))
            out[k]['wood'] = dict(tone=[round(float(v), 3) for v in tone], height=round(foot[1] - it['pos'][1], 3), unit=round(half_, 3), **{a: [round(float(v), 3) for v in g[a]] for a in g})
            print(k, '| wood,', '%d fields, gain %s, green slopes %s' % (len(q), np.exp(s[:, 0]).round(2), s[1, 1:].round(2)))
    json.dump(out, open('light.json', 'w'), indent=0, sort_keys=True)
    print(len(out), 'plants in light.json')


if __name__ == '__main__':
    main()
