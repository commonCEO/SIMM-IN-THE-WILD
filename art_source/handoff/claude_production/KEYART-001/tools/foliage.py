"""foliage: thick rounded leaves, leaf balls and palettes for the painted trees and shrubs.

Every leaf vertex gets a place in a small palette image: across = base to tip, down = shade to sun.
Changing the palette recolours the plant (summer, autumn, snow) without touching the mesh.
"""
import numpy as np
from clay import *


def frame(d, up=(0, 1, 0)):
    """Columns: side, along d, normal (as close to up as possible)."""
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    u = np.asarray(up, float)
    n = u - d * (u @ d)
    if np.linalg.norm(n) < 1e-4:
        u = np.array([1.0, 0, 0])
        n = u - d * (u @ d)
    n /= np.linalg.norm(n)
    return np.stack([np.cross(d, n), d, n], 1)


def leaf(na=5, nb=3, round_tip=0.55, width=0.62, thick=0.20, cup=0.22, bend=0.30, point=0.0):
    """Closed, thick leaf along +Y from 0 to 1, top side +Z. Returns V, T, N, t (0 base, 1 tip)."""
    s = np.linspace(0, 1, na + 1)
    prof = np.sin(np.pi * np.clip(s, 0, 1) ** round_tip)
    prof = np.maximum(prof, 0) ** (0.62 + 0.5 * point)
    prof[0], prof[-1] = 0.0, 0.0
    V, t = [], []
    ring = 2 * nb
    for i in range(1, na):
        for k in range(ring):
            a = 2 * np.pi * k / ring
            x = np.cos(a) * width * 0.5 * prof[i]
            z = np.sin(a) * thick * 0.5 * prof[i] ** 0.7
            z += -cup * (abs(x) / (width * 0.5)) ** 2 * width * 0.5
            V.append([x, s[i], z - bend * s[i] ** 2 * 0.5])
            t.append(s[i])
    b = len(V)
    V.append([0, 0.0, 0])
    t.append(0)
    V.append([0, 1.0, -bend * 0.5])
    t.append(1)
    T = []
    for k in range(ring):
        k1 = (k + 1) % ring
        T.append([b, k1, k])
        for i in range(na - 2):
            p, q = i * ring + k, i * ring + k1
            T += [[p, q, p + ring], [q, q + ring, p + ring]]
        e = (na - 2) * ring
        T.append([b + 1, e + k, e + k1])
    V, T, t = np.array(V), np.array(T), np.array(t)
    c = V.mean(0)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (fn * (V[T].mean(1) - c)).sum() < 0:
        T = T[:, ::-1]
        fn = -fn
    n = np.zeros_like(V)
    for k in range(3):
        np.add.at(n, T[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return V, T, n, t


def dome_leaf(na=5, m=4, width=1.0, dome=0.30, bend=0.30, tip=0.0, belly=0.46):
    """Rounded leaf, one curved shell with turned-down rims, along +Y from 0 to 1, top side +Z.
    Half the triangles of a closed leaf; the material is two-sided. tip 0 round, 1 pointed."""
    s = (1 - np.cos(np.pi * np.arange(na + 1) / na)) / 2
    prof = np.sqrt(np.clip(1 - ((s - belly) / np.where(s < belly, belly, 1 - belly)) ** 2, 0, 1))
    if tip > 0:
        prof = np.where(s > belly, prof * (1 - tip) + tip * (1 - np.clip((s - belly) / (1 - belly), 0, 1) ** 1.5), prof)
    V, t = [], []
    for i in range(1, na):
        for k in range(m + 1):
            u = np.sin((k / m - 0.5) * np.pi)  # points crowd towards the rim
            z = dome * width * 0.5 * prof[i] ** 0.8 * (1 - 1.25 * u * u)
            V.append([u * width * 0.5 * prof[i], s[i], z - bend * s[i] ** 2 * 0.5])
            t.append(s[i])
    b = len(V)
    V += [[0, 0, -dome * width * 0.10], [0, 1.0, -bend * 0.5 - dome * width * 0.10]]
    t += [0, 1]
    T = []
    c = m + 1
    for i in range(na - 2):
        for k in range(m):
            p = i * c + k
            T += [[p, p + 1, p + c], [p + 1, p + c + 1, p + c]]
    for k in range(m):
        T.append([b, k + 1, k])
        e = (na - 2) * c + k
        T.append([b + 1, e, e + 1])
    V, T, t = np.array(V), np.array(T), np.array(t)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    f = fn[:, 2] < 0
    T[f] = T[f][:, ::-1]
    fn[f] *= -1
    n = np.zeros_like(V)
    for k in range(3):
        np.add.at(n, T[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return V, T, n, t


class Bunch:
    """Collects instanced pieces with palette coordinates."""

    def __init__(self):
        self.V, self.N, self.T, self.UV, self.n = [], [], [], [], 0

    def add(self, V, N, T, uv):
        self.V.append(V)
        self.N.append(N)
        self.T.append(T + self.n)
        self.UV.append(uv)
        self.n += len(V)

    def leaf(self, L, base, R, size, shade, soft=None, mix_n=0.0, tone=0.0):
        """L from leaf(); R columns side, along, normal; size (length, width, thick) factors."""
        V, T, N, t = L
        s = np.array([size[1], size[0], size[2]])
        P = (V * s) @ R.T + base
        n = (N / s) @ R.T
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        if soft is not None and mix_n > 0:
            o = P - soft
            o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
            n = n * (1 - mix_n) + o * mix_n
            n /= np.linalg.norm(n, axis=1, keepdims=True)
        sh = shade if np.isscalar(shade) else shade
        v = np.clip(sh + 0.10 * (N[:, 2]) + tone, 0.02, 0.98)
        self.add(P, n, T, np.stack([np.clip(0.04 + 0.92 * t, 0, 1), v], 1))

    def arrays(self):
        return (np.concatenate(self.V).astype(F32), np.concatenate(self.N).astype(F32), np.concatenate(self.T), np.concatenate(self.UV).astype(F32))


def petal(na=4, m=2, width=1.0, dome=0.42, bend=0.55, tip=0.55, belly=0.48, crease=0.35):
    """Pointed oval leaf, one shell with a soft midrib ridge, along +Y from 0 to 1, top side +Z."""
    V, T, n, t = dome_leaf(na=na, m=m, width=width, dome=dome, bend=bend, tip=tip, belly=belly)
    return V, T, n, t


def rosette(B, L, c, axis, s, rng, shade_fn, n=6, inner=3, wid=0.50, spread=78, droop=0.35, soft=None, mix_n=0.3, fall=0.16, tone=0.0, up=(0, 1, 0)):
    """Leaves hanging around a knob like the painted oak twigs. s leaf length; axis points away from the twig."""
    A = frame(axis, up if abs(np.dot(axis, up)) < 0.95 * np.linalg.norm(axis) else (0.3, 0, 1))
    ax, X, Z = A[:, 1], A[:, 0], A[:, 2]
    ph0 = rng.random() * 6.28
    sets = [(n, spread, 1.0, 0.0)]
    if inner:
        sets.append((inner, spread * 0.84, 0.72, 0.13))
    for k_, (cnt, pol, sz, lift) in enumerate(sets):
        for k in range(cnt):
            ph = ph0 + k_ * 0.6 + 2 * np.pi * (k + 0.13 * rng.normal()) / cnt
            th = np.radians(pol + 6 * rng.normal())
            o = np.cos(ph) * X + np.sin(ph) * Z
            d = np.cos(th) * ax + np.sin(th) * o + np.array([0, -droop, 0])
            d /= np.linalg.norm(d)
            m = ax * np.sin(th) - o * np.cos(th) + np.array([0, 0.25, 0])     # upper side faces out of the ball
            R = frame(d, m)
            l = s * sz * (1 + 0.10 * rng.normal())
            p = c + ax * s * (0.02 + lift) + o * s * 0.05
            sh = shade_fn(p + d * l * 0.45, R[:, 2]) + tone + 0.04 * rng.normal()
            B.leaf(L, p, R, (l, l * wid, l * wid), sh - fall * L[3] + (0.07 if k_ else 0.0), soft=soft, mix_n=mix_n)


def umbrella(B, L, c, nrm, s, rng, shade, soft, wid=0.62, outer=7, inner=4, under=0.22, crown=0.16, mix_n=0.32):
    """One painted twig end: plump leaves hanging like an umbrella around a knob, bright ones on top, darker towards the ground."""
    ax = np.asarray(nrm, float) + [0, 0.42, 0]
    ax /= np.linalg.norm(ax)
    A = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    ph0 = rng.random() * 6.28
    for cnt, pol, size, lift, add in ((outer, 80, 1.0, 0.0, 0.0), (inner, 47, 0.74, 0.16, crown)):
        for k in range(cnt):
            ph = ph0 + lift * 9 + 2 * np.pi * (k + 0.10 * rng.normal()) / cnt
            o = np.cos(ph) * A[:, 0] + np.sin(ph) * A[:, 2]
            th = np.radians(pol + 5 * rng.normal())
            d = np.cos(th) * ax + np.sin(th) * o + np.array([0, -0.30 if add == 0 else -0.10, 0])
            d /= np.linalg.norm(d)
            m = ax * np.sin(th) - o * np.cos(th) * 0.8 + np.array([0, 0.30, 0])
            R = frame(d, m)
            l = s * size * (1 + 0.09 * rng.normal())
            p = np.asarray(c) + ax * s * lift + o * s * 0.06
            low = np.clip(-o[1] * 0.9 - 0.10, -0.5, 1)                    # leaves on the lower side of the umbrella are in its shade
            B.leaf(L, p, R, (l, l * wid, l * wid), shade + add - under * low - 0.07 * L[3] + 0.035 * rng.normal(), soft=soft, mix_n=mix_n)


def meridian(na=6, wid=0.40, t0=0.10, t1=1.85, dome=0.16):
    """Leaf that lies on a ball of radius 1, from near its pole down over the side; the tip turns in a little.
    Returns unit positions as (polar angle, sideways angle, radius), triangles, along 0..1 and rim 0..1."""
    A, along, rim = [], [], []
    for i in range(na + 1):
        t = i / na
        w = wid * (np.sin(np.pi * min(t * 1.02, 1.0) ** 0.72) ** 0.62 * (1 - 0.42 * max(0.0, t - 0.55) / 0.45) if 0 < i < na else 0.0)
        for u in ((-1, 0, 1) if 0 < i < na else (0,)):
            A.append((t0 + (t1 - t0) * t, u * w, 1.0 + (dome * (1 - 1.35 * abs(u)) * np.sin(np.pi * t) ** 0.5 if 0 < i < na else -0.02)))
            along.append(t)
            rim.append(abs(u) if 0 < i < na else 0.5)
    T = [[0, 1, 2], [0, 2, 3]]
    for i in range(na - 2):
        p = 1 + 3 * i
        for k in (0, 1):
            T += [[p + k, p + k + 3, p + k + 1], [p + k + 1, p + k + 3, p + k + 4]]
    e = 1 + 3 * (na - 2)
    T += [[e, e + 3, e + 1], [e + 1, e + 3, e + 2]]
    return np.array(A), np.array(T), np.array(along), np.array(rim)


OUTER, INNER = meridian(6, 0.47, 0.22, 1.98, 0.18), meridian(5, 0.45, 0.02, 1.08, 0.17)


def cluster(B, c, nrm, s, rng, shade, soft, outer=8, inner=5, tall=0.92):
    """The painted twig end: broad leaves that run from a knob over a ball and hang down, bright on top, dark between and below."""
    ax = np.asarray(nrm, float) * 0.55 + [0, 0.75, 0]
    ax /= np.linalg.norm(ax)
    F = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    X, Z = F[:, 0], F[:, 2]
    ph0 = rng.random() * 6.28
    for (A, T, al, rim), cnt, size, add in ((OUTER, outer, 1.0, 0.0), (INNER, inner, 1.10, 0.13)):
        for k in range(cnt):
            ph = ph0 + size * 7 + 2 * np.pi * (k + 0.09 * rng.normal()) / cnt
            j = 1 + 0.06 * rng.normal()
            pol = A[:, 0] * (1 + 0.05 * rng.normal())
            side = ph + A[:, 1] * (2 * np.pi / cnt) / np.maximum(np.sin(np.clip(pol, 0.35, 2.0)), 0.55) * 1.18
            r = A[:, 2] * s * size * j
            d = np.cos(pol)[:, None] * ax * tall + np.sin(pol)[:, None] * (np.cos(side)[:, None] * X + np.sin(side)[:, None] * Z)
            P = np.asarray(c) + d * r[:, None]
            fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            t = T
            if (fn * d[T].mean(1)).sum() < 0:
                t, fn = T[:, ::-1], -fn
            n = np.zeros_like(P)
            for q in range(3):
                np.add.at(n, t[:, q], fn)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            ball = d / np.linalg.norm(d, axis=1, keepdims=True)
            o = P - soft
            o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
            n = 0.45 * n + 0.38 * ball + 0.17 * o
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            v = shade + add + 0.30 * (ball[:, 1] - 0.35) - 0.13 * rim - 0.10 * np.clip(al - 0.75, 0, 1) * 4 * (add == 0) + 0.03 * rng.normal()
            B.add(P, n, t, np.stack([np.clip(0.10 + 0.80 * (1 - rim * 0.75), 0, 1), np.clip(v, 0.02, 0.98)], 1))


def oval(na=5, dome=0.30, lift=0.10, curl=0.0):
    """One plump oval leaf on a ball: along 0 (base) to 1 (tip), side -1 to 1. Returns along, side, height over the ball, triangles."""
    al, sd, up = [0.0], [0.0], [-0.05]
    for i in range(1, na):
        t = (1 - np.cos(np.pi * i / na)) / 2
        w = np.sqrt(max(0.0, 1 - ((t - 0.54) / (0.54 if t < 0.54 else 0.46)) ** 2)) ** 0.9
        for u in (-1, 0, 1):
            al.append(t)
            sd.append(u * w)
            up.append(lift * np.sin(np.pi * min(t * 0.80, 1.0)) + (dome * w if u == 0 else 0.0) + curl * t * t)
    al.append(1.0)
    sd.append(0.0)
    up.append(lift * 0.45 + curl)
    T = [[0, 1, 2], [0, 2, 3]]
    for i in range(na - 2):
        p = 1 + 3 * i
        for k in (0, 1):
            T += [[p + k, p + k + 3, p + k + 1], [p + k + 1, p + k + 3, p + k + 4]]
    e = 1 + 3 * (na - 2)
    T += [[e, e + 3, e + 1], [e + 1, e + 3, e + 2]]
    return np.array(al), np.array(sd), np.array(up), np.array(T)


BIG, SMALL = oval(5, 0.10, 0.07), oval(5, 0.10, 0.10, 0.03)
# rings of one twig end: leaves, first and last polar angle, half width in ball radii, radius, light added, which leaf
RINGS = ((7, 1.72, 2.46, 0.36, 0.90, -0.20, BIG), (9, 1.12, 1.92, 0.31, 0.96, -0.08, BIG), (8, 0.58, 1.36, 0.265, 1.01, 0.07, BIG), (6, 0.08, 0.80, 0.20, 1.05, 0.22, SMALL))


def twig(B, c, nrm, s, rng, shade, soft, rings=RINGS, tilt=0.62, own=0.62):
    """The painted twig end: a ball of plump oval leaves with gaps between, a flower of small light leaves on top, larger dark ones hanging below."""
    ax = np.asarray(nrm, float) * tilt + [0, 0.70, 0]
    ax /= np.linalg.norm(ax)
    F = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    X, Z = F[:, 0], F[:, 2]
    ph0 = rng.random() * 6.28
    sq = (1 + 0.07 * rng.normal(size=3)) * [1.03, 0.90, 1.03]
    core(B, c, s * 0.95, max(0.05, shade - 0.20), squash=sq)
    for ri, (cnt, a0, a1, wid, rad, add, (al, sd, up, T)) in enumerate(rings):
        for k in range(cnt):
            ph = ph0 + ri * 0.52 + 2 * np.pi * (k + 0.10 * rng.normal()) / cnt
            j = 1 + 0.07 * rng.normal()
            b = a0 + 0.07 * rng.normal()
            pol = b + (a1 - a0) * j * al
            side = ph + sd * wid * j / np.maximum(np.sin(np.clip(pol, 0.30, 2.4)), 0.42) + 0.10 * rng.normal() * al
            r = (rad + up) * s * (1 + 0.03 * rng.normal())
            d = np.cos(pol)[:, None] * ax + np.sin(pol)[:, None] * (np.cos(side)[:, None] * X + np.sin(side)[:, None] * Z)
            P = np.asarray(c) + d * r[:, None] * sq
            fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            t = T
            if (fn * d[T].mean(1)).sum() < 0:
                t, fn = T[:, ::-1], -fn
            n = np.zeros_like(P)
            for q in range(3):
                np.add.at(n, t[:, q], fn)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            o = P - soft
            o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
            n = own * n + (1 - own) * (0.65 * d + 0.35 * o)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            v = shade + add + 0.05 * rng.normal() - 0.11 * np.abs(sd) - 0.16 * np.clip(0.30 - al, 0, 1) / 0.30 + 0.05 * (al > 0.6)
            B.add(P, n, t, np.stack([np.clip(0.06 + 0.92 * al * (1 - 0.40 * np.abs(sd)), 0, 1), np.clip(v, 0.02, 0.98)], 1))


PLUMP, PLUMP3 = oval(4, 0.17, 0.09), oval(4, 0.15, 0.10, 0.02)
# a painted posy: a flower of small light leaves on top, a second row between them, larger dark ones hanging below
POSY = ((6, 1.70, 2.46, 0.37, 0.88, -0.24, PLUMP), (8, 1.16, 2.06, 0.31, 0.95, -0.13, PLUMP), (8, 0.60, 1.52, 0.27, 1.00, 0.03, PLUMP), (6, 0.05, 0.94, 0.235, 1.06, 0.19, PLUMP3))


def sky(V, N, T, cell=0.05, reach=0.9, n=30, lift=1.7, ground=True):
    """How much open sky each vertex sees, 0 to 1, with the whole plant in the way: rays through a grid of small boxes."""
    P = np.concatenate([V, V[T].mean(1), (V[T[:, 0]] + V[T[:, 1]]) / 2, (V[T[:, 1]] + V[T[:, 2]]) / 2, (V[T[:, 2]] + V[T[:, 0]]) / 2])
    lo = P.min(0) - 2 * cell
    dims = np.ceil((P.max(0) - lo) / cell).astype(int) + 3
    occ = np.zeros(dims, bool)
    occ[tuple(((P - lo) / cell).astype(int).T)] = True
    y = 1 - (np.arange(n) + 0.5) / n * 1.05                       # directions from straight up to just under the horizon
    a = np.arange(n) * 2.39996
    D = np.stack([np.sqrt(np.maximum(1 - y * y, 0)) * np.cos(a), y, np.sqrt(np.maximum(1 - y * y, 0)) * np.sin(a)], 1)
    see = np.zeros(len(V))
    total = 0.0
    S0 = V + N * cell * lift
    for d in D:
        free = np.ones(len(V))
        for k in range(1, int(reach / cell) + 1):
            q = ((S0 + d * cell * k - lo) / cell).astype(int)
            ok = ((q >= 0) & (q < dims)).all(1)
            hit = np.zeros(len(V), bool)
            hit[ok] = occ[tuple(q[ok].T)]
            free = np.where(hit, np.minimum(free, (k * cell / reach) ** 1.5), free)
        w = 0.35 + 0.65 * d[1]
        see += w * free
        total += w
    return see / total


def posy(B, c, nrm, s, rng, shade, soft, rings=POSY, tilt=0.55, own=0.56, crown=None, far=0.45, hide=None):
    """The painted twig end at its true size: a small ball of plump oval leaves. crown: centre of the whole tree, so one side of the crown turns away from the sun.
    hide: centres and radii (one row of three each) of neighbouring balls; a leaf that lies wholly inside one of them is left out."""
    ax = np.asarray(nrm, float) * tilt + [0, 0.70, 0]
    ax /= np.linalg.norm(ax)
    F = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    X, Z = F[:, 0], F[:, 2]
    ph0 = rng.random() * 6.28
    sq = (1 + 0.08 * rng.normal(size=3)) * [1.04, 0.92, 1.04]
    core(B, c, s * 0.93, max(0.04, shade - 0.24), squash=sq)
    for ri, (cnt, a0, a1, wid, rad, add, (al, sd, up, T)) in enumerate(rings):
        for k in range(cnt):
            ph = ph0 + ri * 0.45 + 2 * np.pi * (k + 0.11 * rng.normal()) / cnt
            j = 1 + 0.08 * rng.normal()
            pol = a0 + 0.07 * rng.normal() + (a1 - a0) * j * al
            side = ph + sd * wid * j / np.maximum(np.sin(np.clip(pol, 0.30, 2.4)), 0.42) + 0.12 * rng.normal() * al
            r = (rad + up) * s * (1 + 0.035 * rng.normal())
            d = np.cos(pol)[:, None] * ax + np.sin(pol)[:, None] * (np.cos(side)[:, None] * X + np.sin(side)[:, None] * Z)
            P = np.asarray(c) + d * r[:, None] * sq
            if hide is not None and ((((P[:, None] - hide[0][None]) / hide[1][None]) ** 2).sum(-1) < 1).all(0).any():
                continue
            fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            t = T
            if (fn * d[T].mean(1)).sum() < 0:
                t, fn = T[:, ::-1], -fn
            n = np.zeros_like(P)
            for q in range(3):
                np.add.at(n, t[:, q], fn)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            o = P - soft
            o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
            w = o if crown is None else P - crown
            w = w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
            n = own * n + (1 - own) * ((1 - far) * (0.7 * d + 0.3 * o) + far * w)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            v = shade + add + 0.045 * rng.normal() - 0.13 * np.abs(sd) - 0.20 * np.clip(0.35 - al, 0, 1) / 0.35 + 0.09 * np.clip(al - 0.35, 0, 0.4) / 0.4 * (1 - np.abs(sd))
            B.add(P, n, t, np.stack([np.clip(0.06 + 0.92 * al * (1 - 0.40 * np.abs(sd)), 0, 1), np.clip(v, 0.02, 0.98)], 1))


def lobed(B, L, lobes, rng, gap, s, sun, draw=None, poke=0.0, sink=0.80, inside=0.25, close=0.74, size_var=0.07, **kw):
    """Umbrellas spread evenly over rounded lobes, each lobe a (centre, radii) pair. Nothing inside a neighbouring lobe or on the underside."""
    placed = []
    for i, (c, r) in enumerate(lobes):
        core(B, c, 1.0, 0.03, squash=np.asarray(r) - sink * s)
        area = 4 * np.pi * (((r[0] * r[1]) ** 1.6 + (r[0] * r[2]) ** 1.6 + (r[1] * r[2]) ** 1.6) / 3) ** (1 / 1.6)
        n = int(area / (gap * gap * 0.866))
        t0_ = rng.random() * 6.28
        for k in range(n):
            y = 1 - (k + 0.5) / n * 2
            a = t0_ + k * 2.39996
            q = np.array([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)])
            p = c + q * r
            nr = q / r
            nr /= np.linalg.norm(nr)
            if nr[1] < -0.62 or any((((p - c2) / (r2 - inside * s)) ** 2).sum() < 1 for j, (c2, r2) in enumerate(lobes) if j != i):
                continue
            if any(((p - e) ** 2).sum() < (close * gap) ** 2 for e in placed):
                continue
            placed.append(p)
            kk = dict(kw, rings=kw.get('rings', POSY if draw is posy else RINGS)[1:]) if draw in (twig, posy) and nr[1] > (0.10 if draw is posy else 0.40) else kw      # the hanging ring is hidden on top of the crown
            (draw or cluster)(B, p - nr * s * (0.62 - poke * rng.normal()), nr, s * (1 + size_var * rng.normal()), rng, sun(p, nr), c, **kk)
    return len(placed)


def cushions(B, lobes, rng, gap, s, sun, rings, poke=0.4, sink=1.05, inside=0.10, close=0.84, size_var=0.13, under=-0.62, skip=None, bare=0.80, **kw):
    """Leaf cushions (posy) spread evenly over rounded lobes, each lobe a (centre, radii) pair. Every cushion knows its neighbours and leaves out what lies inside them.
    skip(p): True where no cushion may sit, for windows that show the branches. bare: the farthest a point of a lobe may be from its next cushion, in gaps."""
    spots = []
    for i, (c, r) in enumerate(lobes):
        core(B, c, 1.0, 0.03, squash=np.asarray(r) - sink * s)
        area = 4 * np.pi * (((r[0] * r[1]) ** 1.6 + (r[0] * r[2]) ** 1.6 + (r[1] * r[2]) ** 1.6) / 3) ** (1 / 1.6)
        n = int(area / (gap * gap * 0.866))
        t0_ = rng.random() * 6.28
        for k in range(n):
            y = 1 - (k + 0.5) / n * 2
            a = t0_ + k * 2.39996
            q = np.array([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)])
            p = c + q * r
            nr = q / r
            nr /= np.linalg.norm(nr)
            if nr[1] < under or any((((p - c2) / (r2 - inside * s)) ** 2).sum() < 1 for j, (c2, r2) in enumerate(lobes) if j != i):
                continue
            if any(((p - e[0]) ** 2).sum() < (close * gap) ** 2 for e in spots) or (skip is not None and skip(p)):
                continue
            spots.append((p, nr, c))
    # no bare patches: where the next cushion is too far away, one more is set
    for i, (c, r) in enumerate(lobes):
        k = np.arange(700)
        y = 1 - (k + 0.5) / 350
        q = np.stack([np.sqrt(1 - y * y) * np.cos(k * 2.39996), y, np.sqrt(1 - y * y) * np.sin(k * 2.39996)], 1)
        P, N = c + q * r, q / r
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        ok = N[:, 1] > under * 0.75
        for j, (c2, r2) in enumerate(lobes):
            if j != i:
                ok &= (((P - c2) / (r2 - inside * s)) ** 2).sum(1) > 1
        if skip is not None:
            ok &= np.array([not skip(p) for p in P])
        P, N = P[ok], N[ok]
        while len(P):
            far = np.linalg.norm(P[:, None] - np.array([e[0] for e in spots])[None], axis=2).min(1)
            a = int(far.argmax())
            if far[a] < bare * gap:
                break
            spots.append((P[a], N[a], c))
    size = s * (1 + size_var * rng.normal(size=len(spots)))
    mid = np.array([p - nr * z * (0.62 - poke * g) for (p, nr, c), z, g in zip(spots, size, rng.normal(size=len(spots)))])
    mids, radii = np.array([c for c, r in lobes]), np.array([np.asarray(r) - 0.30 * s for c, r in lobes])
    for k, (p, nr, c) in enumerate(spots):
        dist = np.linalg.norm(mid - mid[k], axis=1)
        near = np.flatnonzero((dist < 2.4 * s) & (dist > 0))
        hide = (np.concatenate([mid[near], mids]), np.concatenate([np.repeat(0.94 * size[near][:, None], 3, 1), radii]))
        posy(B, mid[k], nr, size[k], rng, sun(p, nr), c, rings=rings[1:] if nr[1] > 0.10 else rings, hide=hide, **kw)
    return len(spots)


def palette(rows, w=128, h=128, seed=3, streak=0.03):
    """rows: list of (v, base hex, middle hex, tip hex), v 0 shade to 1 sun."""
    v = np.linspace(0, 1, h)
    u = np.linspace(0, 1, w)
    vs = np.array([r[0] for r in rows])
    cols = np.array([[hexc(c) for c in r[1:]] for r in rows])  # rows, 3 stops, rgb
    lin = srgb_to_linear(cols)
    img = np.zeros((h, w, 3))
    for c in range(3):
        st = np.stack([np.interp(v, vs, lin[:, k, c]) for k in range(3)], 1)
        img[:, :, c] = np.stack([np.interp(u, [0, 0.55, 1.0], st[i]) for i in range(h)])
    r = np.random.default_rng(seed).random((h, 1, 1)) - 0.5
    return np.clip(linear_to_srgb(img) * (1 + streak * r), 0, 1)


def ball(B, L, c, axis, r, rng, shade_fn, rings=((3, 14, 0.62), (6, 40, 0.86), (9, 68, 1.0), (10, 97, 1.0), (8, 124, 0.92)), leaf_len=0.62, leaf_wid=0.56, lift=14, squash=(1, 1, 1), jitter=1.0, mix_n=0.45, skip=None):
    """A dome of overlapping leaves like the painted leaf balls. rings: (count, polar angle, size)."""
    A = frame(axis, (0, 0, 1) if abs(axis[1]) > 0.9 * np.linalg.norm(axis) else (0, 1, 0))
    ax = A[:, 1]
    X, Z = A[:, 0], A[:, 2]
    ph0 = rng.random() * 6.28
    for ri, (n, pol, sz) in enumerate(rings):
        for k in range(n):
            ph = ph0 + ri * 0.55 + 2 * np.pi * (k + 0.20 * jitter * rng.normal()) / n
            th = np.radians(pol + 5 * jitter * rng.normal())
            out = np.cos(ph) * X + np.sin(ph) * Z
            nrm = np.cos(th) * ax + np.sin(th) * out
            tan = -np.sin(th) * ax + np.cos(th) * out          # away from the crown of the ball
            l = np.radians(lift + 6 * rng.normal())
            d = np.cos(l) * tan + np.sin(l) * nrm
            m = np.cos(l) * nrm - np.sin(l) * tan
            R = np.stack([np.cross(d, m), d, m], 1)
            s = sz * r * (1 + 0.09 * jitter * rng.normal())
            p = c + (nrm * r * 0.90 - tan * s * leaf_len * 0.42) * np.asarray(squash)
            if skip is not None and skip(p + d * s * leaf_len * 0.55 + nrm * 0.02):
                continue
            B.leaf(L, p, R, (s * leaf_len, s * leaf_wid, s * leaf_wid), shade_fn(p + d * s * leaf_len * 0.5, nrm), soft=c, mix_n=mix_n, tone=0.05 * rng.normal())


def core(B, c, r, shade=0.06, squash=(1, 1, 1), n=1):
    """Dark ball inside the leaves so no light shows through."""
    V = np.array([[0, 1, 0], [0.894, 0.447, 0], [0.276, 0.447, 0.851], [-0.724, 0.447, 0.526], [-0.724, 0.447, -0.526], [0.276, 0.447, -0.851], [0.724, -0.447, 0.526], [-0.276, -0.447, 0.851], [-0.894, -0.447, 0], [-0.276, -0.447, -0.851], [0.724, -0.447, -0.526], [0, -1, 0]])
    T = np.array([[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 5, 4], [0, 1, 5], [1, 2, 6], [2, 3, 7], [3, 4, 8], [4, 5, 9], [5, 1, 10], [2, 7, 6], [3, 8, 7], [4, 9, 8], [5, 10, 9], [1, 6, 10], [6, 7, 11], [7, 8, 11], [8, 9, 11], [9, 10, 11], [10, 6, 11]])
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (fn * V[T].mean(1)).sum() < 0:
        T = T[:, ::-1]
    B.add(V * r * np.asarray(squash) + c, V, T, np.stack([np.full(12, 0.2), np.full(12, shade)], 1))


def save_plant(path, name, B, pal, wood=None, wood_size=1024, wood_tint=(0.55, 0.42, 0.34), leaf_rough=0.95, wood_rough=0.95, strength=0.9, extra=(), apart=False):
    """Writes leaves (palette material), baked solid parts and extra patches (V, N, T, UV, image, roughness) into one GLB. apart: wood and leaves become two nodes."""
    g = Glb()
    prims, nt, allV = [], 0, []
    if wood:
        tex = bake(wood, wood_size, tint=wood_tint, strength=strength)
        wt = g.image(png_bytes(tex), name + '_paint')
        wm = g.material(name + '_paint', tex=wt, rough=wood_rough)
        off = np.cumsum([0] + [len(p.V) for p in wood])
        prims.append(g.prim(np.concatenate([p.V for p in wood]), np.concatenate([p.N for p in wood]), np.concatenate([p.T + o for p, o in zip(wood, off)]), wm, uv=np.concatenate([p.UV.reshape(-1, 2) for p in wood])))
        nt += sum(len(p.T) for p in wood)
        allV += [p.V for p in wood]
    for k, (V, N, T, UV, img, rough) in enumerate(extra):
        t = g.image(png_bytes(img), f'{name}_cloth{k}')
        prims.append(g.prim(V.astype(F32), N.astype(F32), T, g.material(f'{name}_cloth{k}', tex=t, rough=rough), uv=UV.astype(F32)))
        nt += len(T)
        allV.append(V)
    if B is not None:
        V, N, T, UV = B.arrays()
        lt = g.image(png_bytes(pal), name + '_palette')
        lm = g.material(name + '_leaves', tex=lt, rough=leaf_rough, two_sided=True)
        prims.append(g.prim(V, N, T, lm, uv=UV))
        nt += len(T)
        allV.append(V)
    if apart:
        root = g.node(name)
        for part, p in zip(('wood', 'leaves'), prims, strict=True):
            g.node(f'{name}_{part}', parent=root, mesh=g.mesh(f'{name}_{part}', [p]))
    else:
        g.node(name, mesh=g.mesh(name, prims))
    g.save(path)
    return nt, np.concatenate(allV)


def sheet(fn, nu, nv, thick, paint, size=512):
    """A cloth patch: fn(u, v) gives points, two sides thick apart. paint(u, v, inside) gives the picture (left half outside, right half inside)."""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij')
    e = 1e-3
    P = fn(u.ravel(), v.ravel())
    du = fn(np.clip(u.ravel() + e, 0, 1), v.ravel()) - fn(np.clip(u.ravel() - e, 0, 1), v.ravel())
    dv = fn(u.ravel(), np.clip(v.ravel() + e, 0, 1)) - fn(u.ravel(), np.clip(v.ravel() - e, 0, 1))
    n = np.cross(dv, du)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    bad = ~np.isfinite(n).all(1) | (np.linalg.norm(n, axis=1) < 0.5)
    n[bad] = n[~bad].mean(0)
    k = len(P)
    idx = np.arange(k).reshape(nu + 1, nv + 1)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    T1 = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    fnm = np.cross(P[T1[:, 1]] - P[T1[:, 0]], P[T1[:, 2]] - P[T1[:, 0]])
    if (fnm * n[T1[:, 0]]).sum() < 0:
        T1 = T1[:, ::-1]
    V = np.concatenate([P + n * thick / 2, P - n * thick / 2])
    N = np.concatenate([n, -n])
    T = np.concatenate([T1, T1[:, ::-1] + k])
    rim = np.concatenate([idx[:, 0], idx[-1, 1:], idx[::-1, -1][1:], idx[0, ::-1][1:]])
    R = []
    for i, j in zip(rim[:-1], rim[1:]):
        R += [[i, j, j + k], [i, j + k, i + k]]
    T = np.concatenate([T, np.array(R)])
    uu, vv = u.ravel(), v.ravel()
    UV = np.concatenate([np.stack([0.01 + 0.48 * uu, 0.01 + 0.98 * vv], 1), np.stack([0.51 + 0.48 * uu, 0.01 + 0.98 * vv], 1)])
    yy, xx = np.meshgrid((np.arange(size) + 0.5) / size, (np.arange(size) + 0.5) / size, indexing='ij')
    ins = xx > 0.5
    pu = np.clip((np.where(ins, xx - 0.5, xx) - 0.01) / 0.48, 0, 1)
    img = paint(pu.ravel(), np.clip((yy.ravel() - 0.01) / 0.98, 0, 1), ins.ravel()).reshape(size, size, 3)
    return V, N, T, UV, np.clip(img, 0, 1)


