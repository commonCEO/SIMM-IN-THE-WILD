#!/usr/bin/env python3
"""Builds the moss creature of the night: out/moss.glb. usage: python3 build_moss.py [folder, default out]
One small body of moss cushions with a face, and four things that can grow on its head, so that the four of a night look different.
No arms, no legs, no teeth: nothing on it looks like a person. Colours sit on the vertices. Fixed seeds, nothing from outside.
Axes: metres, Y up, +Z towards the front, the origin on the ground.
"""
import hashlib
import os
import sys
import time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import clay as C
from clay import Part, F32, smin, smax

T0 = time.time()
# ------------------------------------------------ shape
MID = np.array([0, 0.225, 0], F32)
RAD = np.array([0.225, 0.225, 0.205], F32)
TOP = np.array([0, 0.452, 0.012], F32)                 # where the things on the head grow
GROW = 1.75                                            # how much larger than drawn here they are: seen from above a head thing looks short
TILT = np.radians(24.0)                                # the face looks up a little: the camera of the game stands high
EYE, EYE_UP, EYE_R = 0.078, 0.028, np.array([0.036, 0.046, 0.020], F32)


def log(*a):
    print(f'{time.time() - T0:6.1f} s', *a, flush=True)


def along(x, y):
    """A place on the face: x to the side, y up, in metres on the skin. Returns the point and the way out of the skin."""
    a, b = x / RAD[0], TILT + y / RAD[1]
    n = np.array([np.sin(a), np.cos(a) * np.sin(b), np.cos(a) * np.cos(b)])
    p = MID + n * RAD
    m = n / RAD
    return p.astype(F32), (m / np.linalg.norm(m)).astype(F32)


def frame(n):
    z = n / np.linalg.norm(n)
    x = np.cross([0, 1, 0], z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1).astype(F32)


def on_face(P):
    """0 far from the face, 1 in the middle of it: an egg lying on its side."""
    q = (P - MID) / RAD
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    x = np.arctan2(q[:, 0], np.hypot(q[:, 1], q[:, 2]))
    y = np.arctan2(q[:, 1], q[:, 2]) - TILT
    y = np.where(np.abs(y) > np.pi, 9, y)
    r = np.hypot(x / 0.72, (y + 0.05) / 0.46)
    return C.step(1.10, 0.86, r)


def cushions():
    """Middle and size of every cushion of moss: a spiral over the body, small ones round the face, long ones that hang at the hem."""
    r = np.random.RandomState(4)
    out = []
    n = 86
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        if y < -0.62:
            continue
        a = i * 2.39996 + r.uniform(-0.18, 0.18)
        d = np.array([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)])
        p = MID + d * RAD
        f = on_face(p[None])[0]
        if f > 0.35:
            continue
        s = r.uniform(0.044, 0.068) * (0.80 if f > 0.02 else 1.0)
        out.append((p - d * 0.016, s))
    return out


BALLS = cushions()
_r = np.random.RandomState(8)
HEM = []
for i in range(15):
    a = i / 15 * 2 * np.pi + _r.uniform(-0.10, 0.10)
    d = np.array([np.sin(a), 0, np.cos(a)])
    HEM.append((d * [0.200, 0, 0.185] + [0, 0.150, 0], d * [0.232, 0, 0.215] + [0, _r.uniform(0.028, 0.062), 0], _r.uniform(0.040, 0.050)))


def f_body(P):
    f = C.ellipsoid(P, MID, RAD * 0.985)
    for a, b, r in HEM:
        f = smin(f, C.cone(P, a, b, r, r * 0.86), 0.022)      # round ends: pointed ones looked like claws
    for p, s in BALLS:
        m = np.linalg.norm(P - p.astype(F32), axis=1) < s + 0.09
        if m.any():
            i = np.flatnonzero(m)
            f[i] = smin(f[i], C.sphere(P[i], p, s), 0.009)
    skin = 1 - on_face(P)
    fuzz = (C.fbm(P, 38.0, 2, 3) - 0.5) * 0.012 + (C.noise(P, 95.0, 5) - 0.5) * 0.004
    f = f - fuzz * skin
    return smax(f, 0.018 - P[:, 1], 0.02).astype(F32)


def eye_frame(side, x=EYE, y=EYE_UP):
    p, n = along(side * x, y)
    return p, n, frame(n)


def f_eyes(P):
    f = None
    for s in (-1, 1):
        p, n, R = eye_frame(s)
        d = C.ellipsoid(P, p + n * 0.004, EYE_R, R)
        f = d if f is None else np.minimum(f, d)
    return f.astype(F32)


def arc(side, x, y, w, bend, r):
    pts = []
    for t in np.linspace(-1, 1, 9):
        p, n = along(side * x + t * w, y + bend * (1 - t * t))
        pts.append(p + n * 0.002)
    return pts, [r * (1 - 0.45 * abs(t)) for t in np.linspace(-1, 1, 9)]


def f_closed(P):
    f = None
    for s in (-1, 1):
        pts, rr = arc(s, EYE, EYE_UP - 0.012, 0.036, -0.018, 0.0085)
        d = C.tube(P, pts, rr, 0.004)
        f = d if f is None else np.minimum(f, d)
    return f.astype(F32)


def f_smile(P):
    pts, rr = arc(1, 0.0, -0.034, 0.030, -0.017, 0.0075)
    return C.tube(P, pts, rr, 0.004).astype(F32)


def f_round(P):
    p, n = along(0.0, -0.046)
    return C.ellipsoid(P, p, (0.015, 0.018, 0.009), frame(n)).astype(F32)


# things on the head, each round its own origin
def f_curl(P):
    """The young leaf of a fern, still rolled up."""
    pts, rr = [], []
    for t in np.linspace(0, 1, 7):
        pts.append([0.030 * np.sin(t * 2.4) - 0.028 * t, -0.03 + 0.135 * t, -0.010 * t])
        rr.append(0.0175 - 0.004 * t)
    c = np.array(pts[-1]) + [0.040, -0.002, 0]
    for t in np.linspace(0.06, 1, 22):
        a = np.pi - t * 2 * np.pi * 1.45
        q = 0.041 * (1 - t) ** 0.8 + 0.006
        pts.append([c[0] + q * np.cos(a), c[1] + q * np.sin(a), c[2] + 0.012 * t])
        rr.append(0.0135 + 0.003 * t)
    f = C.tube(P, pts, rr, 0.004)
    for t in (0.35, 0.6, 0.85):                                                   # leaflets, still folded
        for s in (-1, 1):
            b = np.array([0.030 * np.sin(t * 2.4) - 0.028 * t, -0.03 + 0.135 * t, 0])
            f = smin(f, C.cone(P, b, b + [s * 0.034, 0.018, 0.006], 0.0095, 0.0045), 0.006)
    return f.astype(F32)


CAPS = [((-0.034, 0.080, 0.010), 0.050, (-0.10, 1, 0.12)), ((0.046, 0.050, 0.012), 0.036, (0.22, 1, 0.12)), ((0.010, 0.036, 0.052), 0.024, (0.02, 1, 0.35))]


def f_mush(P):
    f = None
    for c, r, up in CAPS:
        c, up = np.array(c), np.array(up) / np.linalg.norm(up)
        R = frame(np.cross([1, 0, 0], up))
        q = C.local(P, c, R)
        cap = C.ellipsoid(P, c, (r, r * 0.78, r), R)
        cap = smax(cap, -(q[:, 1] + r * 0.10), 0.010)
        stem = C.cone(P, c * [0.6, 0, 0.6] + [0, -0.03, 0], c, r * 0.36, r * 0.27)
        d = np.minimum(cap, stem)
        f = d if f is None else np.minimum(f, d)
    return f.astype(F32)


def f_ears(P):
    """Two round leaves on one stalk."""
    f = C.cone(P, (0, -0.03, 0), (0, 0.030, 0), 0.013, 0.010)
    for s, up in ((-1, 0.0), (1, 0.012)):
        a, b = np.array([0, 0.026, 0]), np.array([s * 0.082, 0.078 + up, 0.004])
        n = (b - a) / np.linalg.norm(b - a)
        z = np.array([0, 0.45, 1.0])
        z = z - n * (z @ n)
        z /= np.linalg.norm(z)
        R = np.stack([n, np.cross(z, n), z], 1).astype(F32)
        q = C.local(P, (a + b) / 2, R)
        d = C.ellipsoid(P, (a + b) / 2, (0.060, 0.037, 0.0095), R)
        d = smax(d, -(C.sphere(P, (a + b) / 2 + R[:, 2] * 0.075, 0.0685)), 0.006) if False else d
        d = d + 0.0032 * np.exp(-(q[:, 1] / 0.0045) ** 2) * (q[:, 2] > 0)
        f = smin(f, d, 0.007)
    return f.astype(F32)


BELL = np.array([0.062, 0.088, 0.020])


def f_bell(P):
    """A bluebell on a bent stalk."""
    pts = [[0, -0.03, 0], [-0.004, 0.045, 0], [0.006, 0.098, 0.004], [0.036, 0.126, 0.012], [0.060, 0.118, 0.019]]
    f = C.tube(P, pts, [0.0105, 0.0085, 0.0075, 0.0068, 0.0068], 0.004)
    q = P - BELL.astype(F32)
    a = np.arctan2(q[:, 0], q[:, 2])
    r = np.hypot(q[:, 0], q[:, 2])
    y = -q[:, 1]                                                                  # 0 at the top of the bell, down is plus
    w = np.interp(y, [-0.035, -0.026, -0.005, 0.020, 0.040, 0.056], [0.0, 0.020, 0.032, 0.036, 0.046, 0.062]) + 0.006 * np.cos(5 * a) * C.step(0.015, 0.05, y)
    shell = smax((r - w) * 0.80, y - 0.044 - 0.010 * np.cos(5 * a), 0.006)
    shell = smax(shell, -smax((r - w + 0.010) * 0.80, -(y + 0.004), 0.004), 0.004)
    f = smin(f, shell, 0.004)
    f = np.minimum(f, C.cone(P, BELL + [0, 0.01, 0], BELL + [0, -0.040, 0], 0.005, 0.0095))
    for s in (-1, 1):
        n = np.array([s * 0.9, 0.55, 0.25]) / np.linalg.norm([0.9, 0.55, 0.25])
        z = np.array([0, 1, 0.4]) - n * (np.array([0, 1, 0.4]) @ n)
        z /= np.linalg.norm(z)
        f = smin(f, C.ellipsoid(P, np.array([0, 0.004, 0]) + n * 0.040, (0.044, 0.014, 0.006), np.stack([n, np.cross(z, n), z], 1).astype(F32)), 0.004)
    return f.astype(F32)


# ------------------------------------------------ colours
H = C.hexc


def mix(a, b, t):
    t = np.asarray(t)[:, None]
    return a * (1 - t) + b * t


def p_body(P, N):
    q = np.clip(P[:, 1] / 0.48, 0, 1)
    c = mix(np.tile(H('4f7430'), (len(P), 1)), H('8aa83c'), C.step(0.15, 0.95, q))
    d = np.min([np.linalg.norm(P - p.astype(F32), axis=1) - s for p, s in BALLS], axis=0)
    up = np.clip(N[:, 1], 0, 1)
    c = mix(c, H('b4c552'), 0.62 * up * C.step(-0.006, 0.004, d))                 # the round tops of the cushions catch the light
    c = mix(c, H('35542a'), 0.60 * C.step(0.004, 0.020, d))                       # between them it is dark and damp
    n = C.fbm(P, 30.0, 3, 11)
    c = mix(c, H('6f9a4a'), 0.35 * C.step(0.50, 0.70, n))
    c = mix(c, H('c9c768'), 0.45 * C.step(0.66, 0.78, C.noise(P, 62.0, 21)) * C.step(0.30, 0.8, up))     # tips
    f = on_face(P)
    skin = mix(np.tile(H('9db35c'), (len(P), 1)), H('c6cf86'), C.step(0.17, 0.33, P[:, 1]))
    for s in (-1, 1):                                                              # warm cheeks
        k, _ = along(s * 0.112, -0.030)
        skin = mix(skin, H('e88a62'), 0.75 * np.exp(-(np.linalg.norm(P - k, axis=1) / 0.026) ** 2))
    return mix(c, skin, f)


def p_eyes(P, N):
    c = np.tile(H('2a1c14'), (len(P), 1))
    for s in (-1, 1):
        p, n, R = eye_frame(s)
        q = C.local(P, p, R)
        m = (P[:, 0] * s > 0)
        lo = C.step(0.000, -0.034, q[:, 1]) * m
        c = mix(c, H('7a5a34'), 0.75 * lo)
        for x, y, r, k in ((-0.011, 0.017, 0.0115, 1.0), (0.013, -0.016, 0.0065, 0.75)):       # the light comes from the left for both eyes
            c = mix(c, H('fffdf0'), k * m * C.step(r, r * 0.72, np.hypot(q[:, 0] - x, q[:, 1] - y)))
    return c


def flat(h):
    return lambda P, N: np.tile(H(h), (len(P), 1))


def p_curl(P, N):
    return mix(np.tile(H('7f9a3c'), (len(P), 1)), H('c7d56a'), C.step(-0.02, 0.13, P[:, 1]))


def p_mush(P, N):
    c = np.tile(H('efe2c2'), (len(P), 1))
    for k, r, up in CAPS:
        up = np.array(up) / np.linalg.norm(up)
        q = P - np.array(k, F32)
        h = q @ up.astype(F32)
        m = C.step(-0.004, 0.002, h) * (np.linalg.norm(q, axis=1) < r * 1.15)
        cap = mix(np.tile(H('d98a3a'), (len(P), 1)), H('f4c069'), C.step(0.1 * r, 0.75 * r, h))
        for i in range(6):
            a = i * 2.4
            s = np.array(k) + r * 0.80 * np.array([0.62 * np.cos(a) * (0.55 + 0.07 * i), 0.62, 0.62 * np.sin(a) * (0.55 + 0.07 * i)])
            cap = mix(cap, H('fff1cf'), 0.85 * C.step(r * 0.17, r * 0.12, np.linalg.norm((P - s.astype(F32)) * [1, 0.4, 1], axis=1)))
        c = mix(c, cap, m)
    return c


def p_ears(P, N):
    c = mix(np.tile(H('86a63c'), (len(P), 1)), H('c3d865'), C.step(0.01, 0.075, np.abs(P[:, 0])))
    return mix(c, H('e0e79a'), 0.6 * (np.abs(C.fbm(P, 20.0, 2, 4) - 0.5) < 0.03))


def p_bell(P, N):
    q = P - BELL.astype(F32)
    r = np.hypot(q[:, 0], q[:, 2])
    b = (r < 0.075) & (q[:, 1] < 0.024) & (q[:, 1] > -0.062) & (P[:, 0] > 0.008)
    c = np.tile(H('8aa844'), (len(P), 1))
    bell = mix(np.tile(H('b9a6ee'), (len(P), 1)), H('7f8ce6'), C.step(-0.04, 0.02, q[:, 1]))
    bell = np.where((r < 0.011)[:, None] & (q[:, 1] < 0.0)[:, None], H('ffe9a0'), bell)
    return np.where(b[:, None], bell, c)


# ------------------------------------------------ parts
def make():
    out = lambda P: P[:, 2] > 0
    B = Part('body', f_body, (-0.33, 0.0, -0.32), (0.33, 0.52, 0.32), 0.0068, 11000, p_body, loose=True)
    lo, hi = (-0.17, 0.12, 0.08), (0.17, 0.40, 0.26)
    k = dict(loose=True)
    return [B,
            Part('eyes_open', f_eyes, lo, hi, 0.0036, 1500, p_eyes, **k),
            Part('eyes_closed', f_closed, lo, hi, 0.0036, 420, flat('3a2a1a'), **k),
            Part('mouth_smile', f_smile, lo, hi, 0.0032, 260, flat('4a2f1f'), **k),
            Part('mouth_round', f_round, lo, hi, 0.0032, 260, flat('4a2f1f'), **k),
            Part('top_curl', f_curl, (-0.09, -0.06, -0.06), (0.13, 0.19, 0.08), 0.0042, 1300, p_curl, **k),
            Part('top_mushrooms', f_mush, (-0.11, -0.06, -0.09), (0.11, 0.15, 0.10), 0.0042, 1500, p_mush, **k),
            Part('top_leaves', f_ears, (-0.15, -0.06, -0.06), (0.15, 0.15, 0.06), 0.0036, 1100, p_ears, **k),
            Part('top_bell', f_bell, (-0.10, -0.06, -0.08), (0.14, 0.16, 0.10), 0.0034, 1900, p_bell, **k)]


def write(P, path):
    g = C.Glb('build_moss.py')
    mat = g.material('moss', rough=0.95)
    root = g.node('Moss')
    for p in P:
        c = p.paint(p.V, p.N)
        if p.ao is not None:
            shade = 0.42 + 0.58 * np.clip(p.ao, 0, 1)
            c = c * (shade[:, None] ** np.array([1.0, 0.86, 1.05]))
        at = dict(translation=[float(x) for x in TOP]) if p.name.startswith('top_') else {}
        V = p.V * F32(GROW) if at else p.V
        g.node(p.name, root, mesh=g.mesh(p.name, [g.prim(V, p.N, p.T, mat, col=np.clip(c, 0, 1))]), **at)
    g.save(path)


def main():
    out = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'out')
    os.makedirs(out, exist_ok=True)
    P = make()

    def shape():
        C.build(P, hide_depth=None, uv=False, clean=True, log=log)
        for p in P:
            p.ao = None
        for q in P:
            if q.name == 'body' or q.name.startswith('top_'):
                C.shade([q], q.f, workers=2, reach=0.075, n=16, steps=4)
        for q in P:
            if q.ao is None:
                q.ao = np.ones(len(q.V), F32)
    src = C.section(os.path.abspath(__file__), '# ' + '-' * 48 + ' shape', '# ' + '-' * 48 + ' colours') + C.section(os.path.abspath(__file__), 'def make():', 'def write(')
    C.cached(src, P, shape)
    path = os.path.join(out, 'moss.glb')
    write(P, path)
    b = open(path, 'rb').read()
    log('triangles', {p.name: len(p.T) for p in P}, sum(len(p.T) for p in P))
    log(len(b), 'bytes', hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    main()
