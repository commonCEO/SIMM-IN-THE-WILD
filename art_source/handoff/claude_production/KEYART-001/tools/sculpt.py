"""sculpt: soft solid foliage for the painted trees. A piece is a body with a few plump lobes. The branches of the pines are melted together like clay, meshed from
their distance function and thinned (pieces). The leaf balls of the oaks are meshed leaf by leaf, every leaf a smooth egg set into the ball (eggs). Every vertex knows its place: which lobe it belongs to, how far along it lies (0 root, 1 tip), how far across (-1 to 1) and how open
it lies (0 deep in a crease, 1 free). The builders of the trees set the pieces and turn these numbers into places in the palette."""
import os
import numpy as np
from clay import *


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Lobe:
    """A round finger along a line of points with a radius at each point."""

    def __init__(self, pts, radii, glow=1.0):
        self.pts, self.radii, self.glow = np.asarray(pts, float), np.asarray(radii, float), glow
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.pts, axis=0), axis=1))])
        self.s = s / s[-1]

    def far(self, P, k=0.0):
        return tube(P, self.pts, self.radii, k)

    def place(self, P):
        """Distance from the skin of the lobe, and how far along it the nearest point of the middle line lies."""
        best, at = np.full(len(P), 9.0), np.zeros(len(P))
        for a, b, ra, rb, sa, sb in zip(self.pts, self.pts[1:], self.radii, self.radii[1:], self.s, self.s[1:]):
            t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            d = np.linalg.norm(P - a - t[:, None] * (b - a), axis=1) - lerp(ra, rb, t)
            m = d < best
            best, at = np.where(m, d, best), np.where(m, lerp(sa, sb, t), at)
        return best, at


def melt(shapes, k):
    """Smooth union of distance functions."""
    def f(P):
        d = None
        for s in shapes:
            e = s(P)
            d = e if d is None else smin(d, e, k)
        return d.astype(F32)
    return f


def openness(f, V, N, reach):
    """How free a point lies, 0 to 1: at some steps away from the skin, how far the nearest skin is compared with the step."""
    return np.mean([np.clip(f((V + N * r).astype(F32)) / r, 0, 1) for r in reach], 0)


def pieces(tag, parts, reach=(0.03, 0.07, 0.13)):
    """Meshes, thins and measures all parts at once. A part carries lobes (list of Lobe): afterwards lobe, along, near and open are arrays, one value for every vertex."""
    src = open(os.path.join(HERE, 'sculpt.py')).read()

    def work():
        build(parts, uv=False, hide_depth=None, log=lambda *a: None)
        for p in parts:
            d, at = zip(*[q.place(p.V) for q in p.lobes])
            d, at = np.array(d), np.array(at)
            p.lobe = d.argmin(0)
            p.along = at[p.lobe, np.arange(len(p.V))]
            p.near = np.sort(d, 0)[:2].T
            p.open = openness(p.f, p.V, p.N, reach)
    cached(tag + src, parts, work)
    return parts





def leaf_ball(name, seed, tris, rings, body=0.86, soft=0.014, h=0.040, odd=1.0, lean=0.58, hang=0.45):
    """A painted leaf ball of radius 1: a smooth ball out of which plump egg-shaped leaves grow. They fan out from +Y, the middle of the light, and droop; the upper lie over the lower.
    rings: number of leaves, where they begin and end (angle from +Y, radians), radius of a leaf, how high its back stands at the root and at the tip.
    lean: how far +Y leans towards +Z from the true upright, hang: how much of its way a leaf gives to its weight."""
    r = np.random.default_rng(700 + seed)
    down = np.array([0.0, -np.cos(lean), np.sin(lean)])
    lobes, ph = [], r.random() * 6.28
    for ri, (n, a0, a1, wide, low, high) in enumerate(rings):
        ph += np.pi / n + 0.25 * r.uniform(-1, 1)
        for i in range(n):
            j = 1 + 0.16 * odd * r.uniform(-1, 1)
            az, pol = ph + 2 * np.pi * (i + 0.18 * odd * r.uniform(-1, 1)) / n, a0 + 0.07 * odd * r.normal()
            e = np.array([np.sin(pol) * np.sin(az), np.cos(pol), np.sin(pol) * np.cos(az)])
            turn, P = 0.22 * odd * r.normal(), [e]
            for _ in range(5):                                                  # step by step over the ball, away from the middle and down
                t = e * np.cos(pol) - [0, 1, 0]
                t = t / max(np.linalg.norm(t), 1e-6)
                t = np.cos(turn) * t + np.sin(turn) * np.cross(e, t)
                g = down - e * (down @ e)
                t = t * (1 - hang) + hang * g
                e = e + unit(t) * (a1 - a0) * j / 5
                e = e / np.linalg.norm(e)
                pol = np.arccos(np.clip(e[1], -1, 1))
                P.append(e)
            u = np.linspace(0, 1, 6)
            fat = wide * j ** 0.5 * (1 + 0.12 * odd * r.uniform(-1, 1)) * np.array([0.55, 0.86, 1.04, 1.08, 0.98, 0.76])
            top = lerp(low, high * (1 + 0.02 * r.normal()), u ** 0.9)
            lobes.append(Lobe(np.array(P) * (top - fat)[:, None], fat))
    flat = 1 + np.array([0.04, 0.05, 0.04]) * r.uniform(-1, 1, 3)

    def f(P):
        d = None
        for q in lobes:
            e = q.far(P)
            d = e if d is None else smin(d, e, soft)
        return smin(d, ellipsoid(P, (0, 0, 0), body * flat), 2 * soft).astype(F32)
    p = Part(name, f, (-1.25, -1.15, -1.25), (1.25, 1.25, 1.25), h, tris, None, keep=lambda V: V @ -down > -0.92)
    p.lobes, p.body = lobes, body
    return p


def ico(n):
    """Points and triangles of a round ball of radius 1, every triangle of the twenty cut in four n times."""
    a = (1 + 5 ** 0.5) / 2
    V = [np.array(v, float) / np.hypot(1, a) for v in ((-1, a, 0), (1, a, 0), (-1, -a, 0), (1, -a, 0), (0, -1, a), (0, 1, a), (0, -1, -a), (0, 1, -a), (a, 0, -1), (a, 0, 1), (-a, 0, -1), (-a, 0, 1))]
    T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, W = {}, []

        def half(i, j):
            k = (min(i, j), max(i, j))
            if k not in mid:
                m = V[i] + V[j]
                V.append(m / np.linalg.norm(m))
                mid[k] = len(V) - 1
            return mid[k]
        for a_, b_, c_ in T:
            x, y, z = half(a_, b_), half(b_, c_), half(c_, a_)
            W += [(a_, x, z), (b_, y, x), (c_, z, y), (x, y, z)]
        T = W
    return np.array(V), np.array(T)


LOOK = np.array([[np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)] for e, n in ((-0.10, 16), (0.18, 20), (0.42, 20), (0.70, 14), (1.10, 8)) for a in 2 * np.pi * (np.arange(n) + 0.5 * (n % 4 == 0)) / n])


def eggs(tag, parts, along=6, around=6, ball=2, point=0.0, flat=0.86, first=999, reach=(0.04, 0.09, 0.16)):
    """Meshes leaf balls leaf by leaf: every leaf is a smooth egg of its own with its thick end at the tip, set into the ball. So its edge is clean and the line between two leaves is thin and dark.
    along, around: quads of a leaf from the root to the tip and over its back. point: 0 for a round thick end, 1 for an oval leaf with a soft point. flat: how high its back is against half its width. first: number of leaves with the full mesh, the ones after them have one quad less each way. Measures the same numbers as pieces()."""
    src = open(os.path.join(HERE, 'sculpt.py')).read()

    def leaf(q, along, around):
        th, ph = np.linspace(0, np.pi, along + 1), np.radians(np.linspace(-112, 112, around + 1))
        L = np.linalg.norm(q.pts, axis=1)
        e = q.pts / L[:, None]
        wide = q.radii.max()
        run = np.arccos(np.clip((e[:-1] * e[1:]).sum(1), -1, 1)).sum()
        far = 0.62 * wide                                                       # the round ends reach beyond the middle line
        def at(x):                                                              # place on the middle line, x from -far to run + far
            k = np.clip(x / run, 0, 1) * (len(e) - 1)
            i = min(int(k), len(e) - 2)
            a, b = e[i], e[i + 1]
            t = unit(b - a)
            f = k - i + (x - np.clip(x, 0, run)) / run * (len(e) - 1)
            m = unit(a + f * (b - a))
            return m, unit(t - m * (t @ m)), lerp(L[0] + 0.55 * wide, L[-1] + 0.80 * wide, np.clip(x / run, 0, 1) ** 0.9)
        def skin(a, b):
            x = -far + (run + 2 * far) * 0.5 * (1 - np.cos(a))
            m, t, top = at(x)
            k = a / np.pi
            w = wide * 1.06 * np.sin(a) * lerp(0.80 + 0.26 * step(0.0, 0.8, k) - 0.04 * step(0.8, 1.0, k), (0.86 + 0.18 * step(0.0, 0.45, k)) * (1 - 0.40 * step(0.50, 0.95, k)), point)
            h = flat * w
            return m * (top - flat * wide + (h - 0.35 * wide * (1 - np.sin(a))) * np.cos(b)) + np.cross(m, t) * w * np.sin(b)
        V = np.array([[skin(a, b) for b in ph] for a in th])
        N = np.zeros_like(V)
        for i, a in enumerate(th):
            for j, b in enumerate(ph):
                a_ = np.clip(a, 0.10, np.pi - 0.10)
                N[i, j] = unit(np.cross(skin(a_, b + 0.02) - skin(a_, b - 0.02), skin(a_ + 0.02, b) - skin(a_ - 0.02, b)))
        N *= np.sign((N * unit(V)).sum(-1)[along // 2, around // 2])
        n = around + 1
        T = [(i * n + j, i * n + j + 1, i * n + n + j + 1) for i in range(1, along) for j in range(around)] + [(i * n + j, i * n + n + j + 1, i * n + n + j) for i in range(along - 1) for j in range(around)]
        T = np.array(T)
        F = np.cross(V.reshape(-1, 3)[T[:, 1]] - V.reshape(-1, 3)[T[:, 0]], V.reshape(-1, 3)[T[:, 2]] - V.reshape(-1, 3)[T[:, 0]])
        turn = (F * N.reshape(-1, 3)[T].mean(1)).sum(1) < 0
        T[turn] = T[turn][:, ::-1]
        return V.reshape(-1, 3), N.reshape(-1, 3), T, np.repeat(0.5 * (1 - np.cos(th)), n)

    def work():
        for p in parts:
            Vs, Ns, Ts, lobe, up, near, k = [], [], [], [], [], [], 0
            V, T = ico(ball)
            for i, (v, n, t, a) in enumerate([(V * p.body, V, T, np.zeros(len(V)))] + [leaf(q, along - (k >= first), around - (k >= first)) for k, q in enumerate(p.lobes)]):
                Vs.append(v); Ns.append(n); Ts.append(t + k); up.append(a)
                lobe.append(np.full(len(v), i - 1)); near.append(np.full(len(v), 0.0 if i else 9.0))
                k += len(v)
            V, N, T = np.concatenate(Vs).astype(F32), np.concatenate(Ns).astype(F32), np.concatenate(Ts)
            lobe, up, near = np.concatenate(lobe), np.concatenate(up), np.concatenate(near)
            own, at = lobe.copy(), np.arange(len(V))

            def others(P):                                                      # distance to everything but the leaf itself
                d = np.array([q.far(P) for q in p.lobes] + [np.linalg.norm(P, axis=1) - p.body])
                d[own, at] = 9.0
                return d
            d = others(V.astype(F32))
            lobe = np.where(own < 0, d.argmin(0), own)                          # the ball takes the number of the leaf that lies nearest
            p.open = np.mean([np.clip(others((V + N * r).astype(F32)).min(0) / r, 0, 1) for r in reach], 0)
            gone = d.min(0) < -0.050                                            # deep inside the others: nobody ever sees it
            p.V, p.N, p.T, p.lobe, p.along, p.near = V, N, T[~gone[T].all(1)], lobe, up, np.stack([near, near], 1)
    cached(tag + str((along, around, ball, point, flat, first, reach)) + 'eggs' + src, parts, work)
    return parts
