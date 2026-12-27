#!/usr/bin/env python3
"""posyfit.py scene.png ids.png painting.png [step] : fits the colours of the painted flower groups (GROUPS in build_posies.py), thing by thing, and writes posies.json, which build_posies.py reads.
posyfit.py --start painting.png : a first guess without a picture of the scene. The same guess goes to every thing that a tree, a person or the grass covers in the scene.
scene.png: the finished look (shot.sh out.png 2048x1270 --set=hud:0), ids.png: the same view with --plain --set=ids:1 (which model fills a pixel).
The mean colour of the inner part of every blossom, cushion and blade is compared in both pictures in linear light, and the colour of the thing goes the step (0.8) of the way.
Only one colour for each thing is kept, in thousandths of linear light. No pixel of the painting is stored."""
import json, os, sys
import numpy as np
from PIL import Image
import build_posies as B

lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)
srgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)
FILE = os.path.join(B.HERE, 'posies.json')
yy, xx = np.mgrid[0:1270, 0:2048]


def box(x0, y0, x1, y1):
    return np.s_[max(int(y0), 0):min(int(y1) + 2, 1270), max(int(x0), 0):min(int(x1) + 2, 2048)]


def ellipse(px, py, rx, ry, f):
    s = box(px - rx * f, py - ry * f, px + rx * f, py + ry * f)
    m = np.zeros((1270, 2048), bool)
    m[s] = ((xx[s] + 0.5 - px) / rx) ** 2 + ((yy[s] + 0.5 - py) / ry) ** 2 <= f * f
    return m


def strip(x0, y0, x1, y1, w, a=0.15, b=0.85):
    d = np.array([x1 - x0, y1 - y0], float)
    L = np.hypot(*d)
    s = box(min(x0, x1) - w, min(y0, y1) - w, max(x0, x1) + w, max(y0, y1) + w)
    m = np.zeros((1270, 2048), bool)
    t, q = ((xx[s] + 0.5 - x0) * d[0] + (yy[s] + 0.5 - y0) * d[1]) / L ** 2, ((xx[s] + 0.5 - x0) * d[1] - (yy[s] + 0.5 - y0) * d[0]) / L
    m[s] = (t > a) & (t < b) & (np.abs(q) <= max(w, 1.0))
    return m


def masks():
    """The pixels that are measured for every thing: (group, kind, number) -> mask"""
    heads = np.zeros((1270, 2048), bool)
    for g in B.GROUPS.values():
        for h in g.get('b', []):
            heads |= ellipse(*h[:4], 1.25)
    out = {}
    for name, g in B.GROUPS.items():
        blades = np.zeros((1270, 2048), bool)
        for q in g.get('l', []):
            blades |= strip(*q[:4], q[4] * 0.5, 0, 1)
        for i, h in enumerate(g.get('b', [])):
            out[name, 'b', i] = ellipse(*h[:4], 0.60)
        for i, q in enumerate(g.get('l', [])):
            m = strip(*q[:4], q[4] * 0.33)
            out[name, 'l', i] = m & ~heads if (m & ~heads).sum() > 8 else m
        for i, q in enumerate(g.get('c', [])):
            m = ellipse(*q[:4], 0.80)
            for r in (heads | blades, heads):
                if (m & ~r).sum() > 14:
                    m = m & ~r
                    break
            out[name, 'c', i] = m
    return out


def main():
    start = sys.argv[1] == '--start'
    P = lin(np.asarray(Image.open(sys.argv[2 if start else 3]).convert('RGB')).astype(float) / 255)
    items = json.load(open(os.path.join(B.HERE, '..', 'layout.json')))['items']
    place = {i['part']: (k + 1, i) for k, i in enumerate(items) if i['asset'] == 'posies'}
    old = json.load(open(FILE)) if os.path.exists(FILE) and not start else {}
    if not start:
        S = lin(np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) / 255)
        ids = np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((2048, 1270), Image.NEAREST)).astype(float)
        who = np.round((ids[..., 0] - 8) / 16) + 16 * np.round((ids[..., 1] - 8) / 16)
        who[(np.abs(ids[..., :2] - 8 - 16 * np.round((ids[..., :2] - 8) / 16)).max(2) > 2) | (np.abs(ids[..., 2] - 48) > 3)] = 0
        mine = np.isin(who, [k for k, i in place.values()])
    step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.8
    out, off, hidden = {n: {k: [None] * len(g[k]) for k in ('b', 'c', 'l') if g.get(k)} for n, g in B.GROUPS.items()}, {}, []
    for (name, kind, i), m in masks().items():
        goal, seen = P[m].mean(0), None
        t = lin(np.array(place['POSY_' + name][1].get('tone', [1, 1, 1]), float))
        c = goal / t / (1.6 if kind == 'b' else 1.1)                              # the first guess
        if not start and i < len(old.get(name, {}).get(kind, [])):
            if mine[m].mean() > 0.22:
                seen = S[m].mean(0)
                c = np.array(old[name][kind][i]) / 1000 * np.clip((goal + 0.004) / (seen + 0.004), 0.3, 3.0) ** step
                off[name, kind, i] = (srgb(seen) - srgb(goal)) * 255
            else:
                hidden.append('%s %s%d' % (name, kind, i))
        if kind != 'b':
            c[1] = max(c[1], 0.92 * c[0])                                         # leaves stay green or olive where the painting has a blurred blossom
        out[name][kind][i] = [int(round(v)) for v in np.clip(c, 0.002, 0.98) * 1000]
    json.dump(out, open(FILE, 'w'), indent=None, separators=(',', ':'), sort_keys=True)
    if off:
        e = np.array(list(off.values()))
        print('mean distance of blossoms, cushions, blades from the painting:', [round(float(np.abs(np.array([v for k, v in off.items() if k[1] == q])).mean()), 1) for q in 'bcl'], 'of 255; mean', e.mean(0).round(1))
        print('farthest:', '; '.join('%s %s%d %s' % (*k, off[k].round().astype(int)) for k in sorted(off, key=lambda k: -np.abs(off[k]).mean())[:16]))
        print('hidden:', ', '.join(hidden))
    print(sum(len(k) for g in out.values() for k in g.values()), 'colours in posies.json')


if __name__ == '__main__':
    main()
