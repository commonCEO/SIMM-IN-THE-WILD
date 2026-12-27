"""Leaf mounds for the forest edge and the blueberry bush, after the painting.
Run: python3 build_shrubs.py <out folder> [names]"""
import sys, time, os
from clay import *
from foliage import *

out = sys.argv[1]
t0 = time.time()


def want(name):
    return len(sys.argv) < 3 or name in sys.argv[2:]


GREEN = palette([(0.00, '15240f', '162510', '182711'), (0.20, '2b471e', '2d4920', '304c22'), (0.35, '416429', '44672b', '476a2d'), (0.50, '5e8234', '628536', '668838'), (0.65, '86a03f', '8ba441', '90a743'), (0.80, 'bebe4d', 'c4c24f', 'cac652'), (1.00, 'e6d663', 'ecdb66', 'f1e06a')], streak=0.015)
LIME = palette([(0.00, '232e0b', '25310c', '27330d'), (0.20, '434d13', '465115', '495417'), (0.35, '646a1c', '686f1e', '6c7320'), (0.50, '868427', '8a8929', '8e8d2b'), (0.65, 'a69d36', 'aba338', 'afa83a'), (0.80, 'c4b646', 'cabc48', 'cfc24b'), (1.00, 'dfcf5c', 'e5d560', 'ebdb64')], seed=5, streak=0.015)


HEDGE = 14                                        # leaves of one bunch. build_bare_bush.py takes the lines above this one as its head


def unit(v):
    return v / np.linalg.norm(v)


def plump(n=9, belly=0.62, foot=-0.20, back=-0.02, top=0.13, tip=0.05, side=-0.06, dense=0.45):
    """A round leaf as a flat little cushion that comes out from under the one before it: a rim of n points and a short ridge.
    dense: how much closer the points stand at the round tip than at the foot, which nobody sees. Returns along (0 foot, 1 tip), side (-1 to 1), height, triangles."""
    a = 2 * np.pi * np.arange(n) / n
    a = a - dense * np.sin(a)
    al = 0.5 + 0.5 * np.cos(a)
    sd = np.sin(a) * np.where(al > belly, 1.0, 0.72 + 0.28 * al / belly)
    up = np.interp(al, [0, 0.5, 1], [foot, side, tip])
    al, sd, up = np.r_[al, 0.72, 0.34], np.r_[sd, 0.0, 0.0], np.r_[up, top, back]
    mine = np.where(al[:n] > 0.53, n, n + 1)                                         # which end of the ridge a rim point belongs to
    T = []
    for i in range(n):
        j = (i + 1) % n
        T.append([i, j, mine[i]])
        if mine[i] != mine[j]:
            T.append([j, mine[j], mine[i]])
    return al, sd, up, np.array(T)


def bunch(B, L, c, axis, r, rng, tone, heart, n=HEDGE, reach=1.85, own=0.33, far=0.25, long=1.40, wide=1.28, spread=0.40, round_=0.24, crease=0.13, crown=0.05, pillow=0.0, hide=None):
    """One rounded bunch: plump leaves in a spiral around the top of a ball, small and light in the middle, broad ones hanging over the side, laid over each other like tiles.
    The light runs over the bunch as a whole: own = how much of the leaf's own face shows, far = how much of the whole shrub (heart = its middle).
    pillow: how much the light rolls over every leaf from its middle to its rim, so that it looks like a soft cushion and not like a cut piece of paper.
    hide: centres and radii of the neighbours; a leaf that lies wholly inside one of them is left out."""
    al, sd, up, T = L
    rim = np.r_[np.ones(len(al) - 2), 0, 0] * (0.45 + 0.85 * (1 - al))                     # soft contact shade: a leaf is lightest in its middle and darkest at its foot
    core(B, c, 0.97 * r, tone - 0.06)
    A = frame(axis, (0.3, 0, 1) if abs(axis[1]) > 0.95 else (0, 1, 0))
    X, Y, Z = A[:, 0], A[:, 1], A[:, 2]
    a0, q = rng.random() * 6.28, (1 + 0.07 * rng.normal(size=3)) * [1.03, 0.93, 1.03]
    for k in range(n):
        f = (k + 0.35) / n
        pol, az = reach * f ** 0.62 * (1 + 0.05 * rng.normal()), a0 + k * 2.39996 + 0.16 * rng.normal()
        o = np.cos(az) * X + np.sin(az) * Z
        d0, t0 = np.cos(pol) * Y + np.sin(pol) * o, -np.sin(pol) * Y + np.cos(pol) * o
        s0 = np.cross(t0, d0)
        size = (0.68 + spread * f) * (1 + 0.08 * rng.normal())
        D = d0 + np.outer((al - 0.46) * long * size, t0 + 0.12 * rng.normal() * s0) + np.outer(sd * 0.5 * wide * size, s0)
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        P = c + D * ((1.07 - 0.11 * f + up * size) * r)[:, None] * q
        if P[:, 1].max() < 0.02 or (hide is not None and ((((P[:, None] - hide[0][None]) / hide[1][None]) ** 2).sum(-1) < 1).all(0).any()):
            continue
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        t = T
        if (fn * D[T].mean(1)).sum() < 0:
            t, fn = T[:, ::-1], -fn
        N = np.zeros_like(P)
        for e in range(3):
            np.add.at(N, t[:, e], fn)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        w = P - heart
        w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
        N = own * N + (1 - own) * ((1 - far) * D + far * w) + pillow * (np.outer(2 * al - 1.2, t0) + np.outer(sd, s0))
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        v = tone + round_ * (D @ Y) + crown * (k < 4) + 0.018 * rng.normal() - crease * rim
        B.add(P, N, t, np.stack([np.clip(0.05 + 0.92 * al, 0, 1), np.clip(v, 0.02, 0.98)], 1))


def seats(lobes, gap, r, rng, inside=0.35, close=0.80, bare=0.86, under=-0.55):
    """Places for bunches, spread evenly over rounded lobes (centre, radii), none inside a neighbour, no bare patches: list of place and outward direction."""
    out = []

    def free(p, i):
        return not any((((p - c2) / (r2 - inside * r)) ** 2).sum() < 1 for j, (c2, r2) in enumerate(lobes) if j != i)
    for fill in (False, True):
        for i, (c, R) in enumerate(lobes):
            n = 700 if fill else int(4 * np.pi * (((R[0] * R[1]) ** 1.6 + (R[0] * R[2]) ** 1.6 + (R[1] * R[2]) ** 1.6) / 3) ** (1 / 1.6) / (gap * gap * 0.866))
            k = np.arange(n)
            y, a = 1 - (k + 0.5) / n * 2, k * 2.39996 + (0 if fill else rng.random() * 6.28)
            q = np.stack([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)], 1)
            P, N = c + q * R, q / R
            N /= np.linalg.norm(N, axis=1, keepdims=True)
            ok = [m for m in range(n) if N[m, 1] > under and P[m, 1] > 0.25 * r and free(P[m], i)]
            if not fill:
                for m in ok:
                    if all(((P[m] - e[0]) ** 2).sum() > (close * gap) ** 2 for e in out):
                        out.append((P[m], N[m]))
            while fill and ok:
                d = np.linalg.norm(P[ok][:, None] - np.array([e[0] for e in out])[None], axis=2).min(1)
                m = int(d.argmax())
                if d[m] < bare * gap:
                    break
                out.append((P[ok[m]], N[ok[m]]))
    return out


def dim(B, mid, size, lobes, deep=0.62):
    """Soft shade between the bunches: every ball takes light from its neighbours, the more the closer it stands and the higher. No single leaf throws a shade."""
    for V, N, uv, k in zip(B.V, B.N, B.UV, B.ball):
        if k < 0:
            continue
        w = V - mid[k]
        n = w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
        P = mid[k] + n * size[k]
        u = np.delete(mid, k, 0)[None] - P[:, None]
        far = np.maximum(np.linalg.norm(u, axis=2), 1e-6)
        z = np.delete(size, k)[None]
        cosine = (u * n[:, None]).sum(2) / far
        occ = np.minimum((z / far) ** 2, 1.4) * np.clip((cosine + 0.35) / 1.35, 0, 1) * (0.55 + 0.45 * u[:, :, 1] / far)
        near = step(0.02, 0.16, V[:, 1])                                             # and the ground takes some
        see = np.exp(-1.15 * occ.sum(1)) * (0.72 + 0.28 * near)
        uv[:, 1] = np.clip(uv[:, 1] * (1 - deep + deep * step(0.05, 0.80, see)), 0.02, 0.98)


def mound(name, spec, pal, seed, r=0.082, gap=0.152, fat=1.12, tilt=0.60, vary=0.18, light=0.42, deep=0.72, rim=10, dense=0.45, lift=0.0, mixed=0.0, **kw):
    """Rounded leafy shrub for the forest edge: many small round bunches on a few lobes, dark between them.
    lift: how far the leaf tips stand off the ball (in radii), so that the outline stays leafy. mixed: how much one bunch differs from the next in tone."""
    rng = np.random.default_rng(seed)
    lobes = [(np.array(c, float), np.array([q, q * 0.92, q]) * fat) for c, q in spec]
    heart = np.mean([c for c, _ in lobes], 0) * [1, 0.35, 1]
    B, L = Bunch(), plump(rim, tip=0.05 + lift, top=0.13 + 0.55 * lift, side=-0.06 + 0.25 * lift, dense=dense)
    B.ball = []                                                                      # which bunch every piece belongs to
    for c, R in lobes:
        core(B, c, 1.0, 0.04, squash=R - 0.62 * r)
        B.ball.append(-1)
    S = seats(lobes, gap, r, rng)
    size = r * (1 + vary * np.clip(rng.normal(size=len(S)), -1.6, 1.2))
    mid = np.array([p - n * z * (0.55 + 0.22 * g) for (p, n), z, g in zip(S, size, rng.normal(size=len(S)))])
    for k, (p, n) in enumerate(S):
        far = np.linalg.norm(mid - mid[k], axis=1)
        near = np.flatnonzero((far < 2.6 * r) & (far > 0))
        hide = (np.concatenate([mid[near], [c for c, _ in lobes]]), np.concatenate([np.repeat(0.90 * size[near][:, None], 3, 1), [R - 0.62 * r for _, R in lobes]]))
        bunch(B, L, mid[k], n * tilt + [0, 0.70, 0], size[k], rng, light + mixed * rng.normal(), heart, hide=hide, **kw)
        B.ball += [k] * (len(B.V) - len(B.ball))
    dim(B, mid, size, lobes, deep)
    nt, V = save_plant(os.path.join(out, name + '.glb'), name, B, pal)
    print(f'{time.time() - t0:5.1f}s', name, len(S), 'bunches', nt, 'triangles', np.round(V.max(0) - V.min(0), 3), 'low', round(float(V[:, 1].min()), 3))


def feathery(name, spec, pal, seed, gap=0.112, long=0.31, leaves=10, size=0.108, slim=0.64, fat=0.90, own=0.25, light=0.52, lift=0.80, inner=0.80, heartv=0.10, dark=(0.25, 0.85, 1.45), vary=0.055, pillow=0.0):
    """Loose bush: many arching sprigs with plump oval leaves to both sides and one at the tip. They point up and out with their tips lifted off, faces to the outside. Light at the tips, dark inside."""
    rng = np.random.default_rng(seed)
    lobes = [(np.array(c, float) * [1, 1.10, 1], np.array([q, q * 1.14, q]) * fat) for c, q in spec]
    heart = np.mean([c for c, _ in lobes], 0) * [1, 0.35, 1]
    B = Bunch()
    al, sd, up, T = plump(10, belly=0.45, foot=-0.04, back=0.09, top=0.16, tip=-0.02, side=-0.03, dense=0.25)
    for c, R in lobes:
        core(B, c - [0, 0.02, 0], 1.0, heartv, squash=R * inner)
        B.V[-1][:, 1] = np.maximum(B.V[-1][:, 1], -0.02)
    stem = np.array([f for i in (0, 3) for k in range(3) for f in ([i + k, i + (k + 1) % 3, i + 3 + k], [i + (k + 1) % 3, i + 3 + (k + 1) % 3, i + 3 + k])])
    sprigs = seats(lobes, gap, 0.08, rng, under=-0.35)
    for p, n in sprigs:
        n = unit(n + 0.35 * unit(p - heart))
        any_ = rng.normal(size=3)
        lay = 0.60 * unit(any_ - n * np.dot(any_, n)) - [0, 1.0, 0]
        lay = unit(lay - n * np.dot(lay, n))                                         # the way the sprig lies on the bush: falling outwards
        ax = unit(lay + lift * (1 + 0.25 * rng.normal()) * n + [0, 0.25 * max(n[1], 0), 0])
        flip = 1 if rng.random() < 0.5 else -1
        run = long * (1 + 0.14 * rng.normal())
        while p[1] + run * (0.55 * ax[1] - 0.16 * n[1]) < 0.045:                     # a low sprig bends up: nothing lies flat on the ground
            ax = unit(ax + [0, 0.12, 0])
        face = unit(n - ax * np.dot(n, ax))
        side, turn = np.cross(ax, face), flip
        root = p - ax * run * 0.45 - n * 0.02
        root[1] = max(root[1], 0.012)
        tint = vary * rng.normal()
        ring = np.array([np.cos(w) * side + np.sin(w) * face for w in (0.52, 2.62, 4.71)])          # a short soft stem in leaf colour under the leaves holds them together
        S = np.concatenate([root + ax * run * f - n * run * 0.16 * f * abs(f) - 0.004 * face + z * ring for f, z in ((-0.15, 0.008), (0.45, 0.007), (0.97, 0.002))])
        S[:, 1] = np.maximum(S[:, 1], 0.0)
        B.add(S, np.tile(ring, (3, 1)), stem, np.tile([0.3, 0.8 * light], (9, 1)))
        for j in range(leaves):
            e = j == leaves - 1
            f = (j + 0.8) / leaves
            q = root + ax * run * f - n * run * 0.16 * f * f
            a = 0.0 if e else (1.15 - 0.55 * f) * (1 + 0.12 * rng.normal())
            s = 0 if e else (1 if (j % 2) else -1) * turn
            d = unit(np.cos(a) * ax + np.sin(a) * s * side + 0.08 * rng.normal() * face)
            z = unit(face + 0.16 * rng.normal(size=3) + 0.22 * s * side)
            z = unit(z - d * np.dot(z, d))
            w = np.cross(d, z)
            ln = size * (0.80 + 0.28 * np.sin(np.pi * min(f, 1))) * (1 + 0.12 * rng.normal())
            P = q - 0.022 * unit(ax + 0.6 * d) + np.outer(al * (ln + 0.022), d) + np.outer(sd * 0.5 * slim * ln, w) + np.outer((up - 0.16 * al ** 2) * ln, z)
            P[:, 1] += np.clip(al, 0, 1) * max(0.0, ((0.004 - P[:, 1]) / np.maximum(al, 0.25)).max())             # its low leaves bend up too and keep their round shape
            P[:, 1] = np.maximum(P[:, 1], 0.0)
            fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            t = T
            if (fn @ z).sum() < 0:
                t, fn = T[:, ::-1], -fn
            N = np.zeros_like(P)
            for i in range(3):
                np.add.at(N, t[:, i], fn)
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            r = P - heart
            r /= np.linalg.norm(r, axis=1, keepdims=True)
            N = own * N + (1 - own) * (0.45 * z + 0.55 * r) + pillow * (np.outer(2 * al - 1, d) + np.outer(sd, w))
            N /= np.linalg.norm(N, axis=1, keepdims=True)
            deep = np.min([np.sqrt((((P - c) / R) ** 2).sum(1)) for c, R in lobes], 0)                # 0 in the middle of a lobe, 1 at its skin
            v = (light + tint) * (dark[0] + (1 - dark[0]) * step(dark[1], dark[2], deep)) * (0.70 + 0.30 * step(0.0, 0.25, P[:, 1])) + 0.14 * (al - 0.5) + 0.02 * rng.normal()
            B.add(P, N, t, np.stack([np.clip(0.05 + 0.92 * al, 0, 1), np.clip(v, 0.02, 0.98)], 1))
    nt, V = save_plant(os.path.join(out, name + '.glb'), name, B, pal)
    print(f'{time.time() - t0:5.1f}s', name, len(sprigs) * leaves, 'leaves', nt, 'triangles', np.round(V.max(0) - V.min(0), 3), 'low', round(float(V[:, 1].min()), 3))


DARK = palette([(0.00, '19332e', '1b352f', '1c3731'), (0.20, '284239', '29443b', '2b473d'), (0.35, '365246', '385549', '3a584b'), (0.50, '4a6651', '4d6a54', '506d57'), (0.65, '607c5d', '648060', '678463'), (0.80, '738d64', '779267', '7b966b'), (1.00, '8da070', '91a573', '96aa77')], seed=7, streak=0.015)
OLIVE = palette([(0.00, '080d06', '080e07', '090f07'), (0.20, '273106', '293307', '2a3507'), (0.40, '667118', '697519', '6d791a'), (0.60, '8a8a19', '8e8f1a', '93931b'), (0.80, 'b0a821', 'b6ae23', 'bbb324'), (1.00, 'c8bc34', 'cfc236', 'd5c838')], seed=9, streak=0.015)
CALM = dict(own=0.24, crown=0.02, pillow=0.60)                                      # soft cushions; the light still runs over every bunch as a whole
if want('mound_dark'):
    mound('mound_dark', [((0, 0.27, 0), 0.31), ((0.30, 0.19, 0.05), 0.24), ((-0.29, 0.18, 0.03), 0.23), ((0.04, 0.15, 0.27), 0.21)], DARK, 8, r=0.118, gap=0.200, fat=1.05, rim=9, n=28, reach=1.95, dense=0.55, long=0.98, wide=0.86, spread=0.30, own=0.24, crease=0.06, crown=0.02, light=0.36, round_=0.42, deep=0.80, lift=0.14, mixed=0.04, pillow=0.50)
if want('mound_a'):
    mound('mound_a', [((0, 0.24, 0), 0.30), ((0.36, 0.17, 0.06), 0.24), ((-0.34, 0.18, 0.05), 0.25), ((0.10, 0.14, 0.32), 0.22), ((-0.16, 0.16, -0.27), 0.23)], GREEN, 3, r=0.120, gap=0.204, fat=1.05, n=30, reach=1.95, long=0.98, wide=0.84, spread=0.30, light=0.27, round_=0.46, crease=0.08, deep=0.86, lift=0.14, mixed=0.05, own=0.26, crown=0.04, pillow=0.50)
if want('mound_b'):
    feathery('mound_b', [((0, 0.17, 0), 0.24), ((0.235, 0.13, 0.03), 0.20), ((-0.195, 0.10, 0.06), 0.19), ((0.05, 0.10, 0.22), 0.18)], OLIVE, 4, gap=0.105, long=0.26, leaves=8, size=0.088, fat=0.865, light=0.51, lift=1.02, inner=0.92, heartv=0.14, dark=(0.12, 0.90, 1.32), vary=0.14, pillow=0.45)
if want('mound_lime'):
    mound('mound_lime', [((0, 0.22, 0), 0.27), ((0.33, 0.16, 0.05), 0.22), ((-0.31, 0.17, 0.02), 0.23), ((0.02, 0.13, 0.29), 0.20)], LIME, 6, r=0.116, gap=0.196, fat=1.05, n=30, reach=1.95, long=0.98, wide=0.84, spread=0.30, light=0.33, round_=0.46, crease=0.08, deep=0.90, lift=0.14, mixed=0.05, own=0.26, crown=0.02, pillow=0.50)


# ---- the blueberry bush. Its leaves, berries and blossoms stand where the painting shows them, read off at its three places there:
# millimetres right of and above the foot, in the plane of the picture. Leaf: base right, up, tip right, up, width, painted brightness 0 to 100
BUSH_LEAVES = ((
    (-79, 554, -208, 610, 42, 88), (-125, 508, -203, 559, 42, 89), (-180, 457, -231, 513, 42, 93), (-23, 453, -32, 628, 51, 76), (-14, 379, -37, 536, 55, 32), (23, 420, 14, 577, 55, 74),
    (74, 490, 125, 656, 69, 77), (92, 503, 5, 573, 51, 66), (115, 485, 166, 550, 42, 48), (134, 457, 208, 527, 37, 54), (180, 406, 268, 531, 51, 82), (249, 393, 282, 508, 46, 67),
    (268, 365, 351, 439, 51, 104), (277, 420, 351, 480, 32, 79), (296, 323, 388, 383, 46, 43), (282, 300, 388, 323, 42, 38), (333, 273, 453, 217, 42, 101), (360, 236, 416, 102, 74, 36),
    (314, 115, 393, 32, 60, 42), (-222, 416, -319, 503, 42, 104), (-296, 383, -328, 503, 32, 76), (-259, 379, -420, 374, 37, 73), (-296, 342, -406, 346, 28, 71), (-305, 296, -448, 282, 65, 66),
    (-351, 231, -462, 203, 37, 75), (-360, 185, -467, 148, 32, 75), (-342, 143, -420, 115, 37, 61), (-305, 115, -365, -18, 69, 51), (-356, 106, -402, 28, 42, 88), (-309, -42, -448, -74, 46, 82),
    (-254, -74, -333, -106, 37, 76), (-217, -102, -254, -148, 32, 75), (-157, 370, -259, 333, 46, 95), (-176, 300, -106, 388, 69, 47), (42, 259, 14, 406, 139, 70), (-157, 300, -189, 180, 74, 100),
    (69, 277, 55, 185, 55, 33), (148, 273, 120, 157, 65, 51), (143, 268, 208, 226, 60, 69), (212, 268, 319, 259, 60, 57), (-162, 152, -79, 97, 60, 25), (55, 166, -42, 115, 51, 46),
    (268, 199, 342, 152, 60, 64), (-236, 115, -277, -9, 69, 104), (-37, 97, -42, -42, 106, 37), (231, 88, 305, 42, 69, 56), (286, 9, 393, -55, 69, 42), (-120, -69, -189, -162, 65, 104),
    (-9, -92, -69, -199, 83, 81), (5, -88, -106, -55, 42, 40), (-148, -46, -208, -69, 32, 32), (120, -111, 208, -115, 51, 57), (162, -148, 125, -180, 28, 62), (162, 411, 106, 374, 42, 82),
    (-222, 115, -162, 42, 55, 14), (-134, 65, -171, -18, 51, 19), (65, -139, 65, -236, 46, 112)), (
    (-135, 400, -168, 562, 108, 96), (-216, 357, -205, 508, 54, 69), (22, 362, 38, 573, 70, 73), (-11, 341, -16, 514, 49, 57), (205, 422, 216, 654, 81, 59), (254, 443, 259, 632, 38, 33),
    (178, 351, 368, 378, 76, 54), (-314, 357, -362, 422, 38, 104), (-216, 308, -422, 314, 59, 53), (-189, 395, -324, 341, 59, 46), (-368, 205, -470, 162, 38, 65), (-362, 119, -438, 103, 49, 70),
    (324, 227, 427, 184, 76, 58), (308, 157, 416, 108, 65, 45), (286, 86, 378, 70, 54, 44), (-108, 330, -259, 281, 70, 71), (-151, 259, -222, 151, 81, 96), (70, 341, -27, 254, 70, 70),
    (108, 114, 92, 254, 146, 40), (297, 243, 205, 216, 65, 68), (-335, 59, -422, -32, 92, 65), (-211, 59, -292, -49, 81, 85), (-178, 108, -86, 54, 65, 46), (38, 124, -32, 81, 54, 38),
    (-38, 54, -43, -81, 81, 43), (-324, -54, -395, -124, 59, 79), (-324, -70, -238, -97, 43, 37), (-238, -97, -314, -151, 49, 85), (-119, -114, -227, -200, 54, 104), (-27, -119, -54, -249, 76, 104),
    (97, -130, 195, -232, 59, 59), (205, 32, 303, -22, 70, 59)))
BUSH_BERRIES = (                                                                    # middle right, up, radius, how deep (1 on the outside)
    ((-141, 434, 48, 0.72), (79, 462, 39, 0.72), (178, 328, 45, 0.78), (-72, 226, 69, 0.72), (-337, 212, 54, 0.78), (-249, 185, 41, 0.80), (-286, 262, 36, 0.78), (81, 79, 55, 0.76), (222, 157, 37, 0.78), (233, -9, 37, 0.78)),
    ((-141, 395, 50, 0.72), (178, 297, 51, 0.78), (-57, 189, 70, 0.72), (-326, 165, 50, 0.78), (-263, 186, 38, 0.80), (-296, 92, 38, 0.78), (84, 49, 50, 0.76), (200, 92, 42, 0.78), (227, -70, 42, 0.78)),
    ((-139, 157, 53, 0.76), (-43, 322, 48, 0.76), (52, 357, 40, 0.74), (14, 252, 36, 0.78)))
BUSH_BLOOMS = (((-72, 306, 0.95), (23, 328, 0.98), (-291, 312, 0.93)), ((-81, 270, 0.95), (-303, 236, 0.93), (114, 378, 0.93)), ((95, 300, 0.93),))
BUSH_TWIGS = (                                                                      # three stems of unequal thickness from the foot up into the leaves
    (((66, -150), (52, -62), (60, 10), (80, 70)), ((74, -140), (96, -50), (138, 16), (170, 60)), ((56, -146), (20, -84), (-14, -20), (-40, 40))),
    (((50, -172), (46, -112), (66, -40), (80, 40)), ((58, -166), (92, -100), (136, -40), (170, 20)), ((44, -168), (4, -122), (-56, -90), (-110, -30))))
BUSH_SKY = (                                                                        # the jagged outline on top as painted, right and up: no leaf stands higher than this line
    ((-480, 330), (-419, 385), (-362, 392), (-334, 508), (-290, 470), (-240, 470), (-205, 620), (-140, 575), (-80, 535), (-39, 640), (12, 540), (62, 570), (124, 668), (148, 545), (228, 515), (335, 440), (410, 340), (480, 300)),
    ((-480, 190), (-411, 325), (-352, 415), (-290, 395), (-228, 420), (-205, 530), (-170, 575), (-112, 525), (-52, 462), (-12, 490), (34, 585), (82, 520), (136, 505), (180, 585), (222, 664), (252, 640), (278, 440), (350, 400), (420, 300), (480, 210)))
BUSH_TIERS = [((-352 + 34 * i + 48 * j, -14 - 34 * i - 7 * j), (-458 + 34 * i + 50 * j, -36 - 34 * i - 9 * j)) for i in range(3) for j in range(3)]     # flat tiers of narrow yellow leaves at the lower left of the first side
BUSH_CROWNS = (                                                                     # groups of longer pointed leaves at the top and the shoulders: foot right, up, tip right, up, brightness
    ((-100, 480, -203, 606, 96), (8, 440, -30, 628, 76), (84, 484, 128, 656, 78), (-222, 392, -322, 505, 94), (216, 396, 292, 512, 68), (-300, 300, -432, 372, 76), (300, 300, 420, 360, 44)),
    ((-140, 408, -176, 562, 88), (24, 400, 36, 573, 76), (204, 444, 222, 652, 60), (-296, 330, -372, 420, 80), (268, 340, 372, 392, 52), (-350, 176, -468, 164, 66), (340, 170, 430, 180, 44)))
BUSH_SIDES = ((11.8, 32.2, -6.1), (238.0, 33.8, -4.2), (145.5, 29.3, 7.2))          # how each side is seen in the painting: turn, height and roll in degrees
BUSH_C, BUSH_UP, BUSH_LOW = np.array([0, 0.275, 0]), np.array([0.455, 0.42, 0.455]), np.array([0.455, 0.85, 0.455])     # the dome: rounded above, steep below


def bush_view(side):
    """Right, up and towards the eye for one side, in the space of the bush."""
    a, e, r = np.radians(side)
    V = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    X = np.array([np.cos(a), 0, -np.sin(a)])
    Y = np.cross(V, X)
    return np.stack([np.cos(r) * X + np.sin(r) * Y, np.cos(r) * Y - np.sin(r) * X, V])


def bush_seat(side, u, w, level, rim=0.0, low=-0.035):
    """The point on the dome of this level behind a place in the picture of one side. rim 1: in the plane of the outline instead, upright above the middle. low: not deeper than this."""
    E = bush_view(side)
    P, V = (u * E[0] + w * E[1]) / 1000, E[2]
    for R in (BUSH_UP, BUSH_LOW):
        p, v = (P - BUSH_C) / R, V / R
        a, b, c = v @ v, p @ v, p @ p - level ** 2
        s = (-b + np.sqrt(max(0, b * b - a * c))) / a
        if (P + s * V)[1] >= BUSH_C[1]:
            break
    mid = max((BUSH_C - P) @ V, -(P[0] * V[0] + P[2] * V[2]) / (V[0] ** 2 + V[2] ** 2)) if P @ E[1] > BUSH_C @ E[1] else (BUSH_C - P) @ V
    return P + max(s + (mid - s) * rim, (low - P[1]) / V[1]) * V


def bush_level(P):
    """Level of a point: 1 on the dome, less inside."""
    q = P - BUSH_C
    return np.linalg.norm(q / np.where(q[..., 1:2] > 0, BUSH_UP, BUSH_LOW), axis=-1)


def blade(na=6, m=4, belly=0.46, point=0.30, dome=0.60, arch=0.20, closed=False):
    """Plump oval leaf with a small tip and a softly raised middle, length and width 1 along +Y, upper side +Z, base and tip on the axis. closed: with a flat under side.
    Returns points, triangles, normals, along 0 to 1, rim 0 to 1."""
    s = (1 - np.cos(np.pi * np.arange(na + 1) / na)) / 2
    x = np.clip((s - belly) / (1 - belly), 0, 1)
    prof = np.where(s < belly, np.sqrt(np.clip(1 - ((belly - s) / belly) ** 2, 0, 1)), (1 - point) * np.sqrt(np.clip(1 - x * x, 0, 1)) + point * (1 - x ** 1.8))
    us = np.sin((np.arange(m + 1) / m - 0.5) * np.pi)
    V, al, rim = [[0, 0, 0]], [0.0], [0.0]
    for i in range(1, na):
        for u in us:
            V.append([u * 0.5 * prof[i], s[i], 0.5 * (dome * prof[i] * (1 - 1.1 * u * u) + arch * 4 * s[i] * (1 - s[i]))])
            al.append(s[i])
            rim.append(abs(u))
    V.append([0, 1, 0])
    al.append(1.0)
    rim.append(1.0)
    c, e = m + 1, 1 + (na - 1) * (m + 1)
    T = []
    for k in range(m):
        T.append([0, 2 + k, 1 + k])
        T.append([e, e - c + k, e - c + k + 1])
        for i in range(na - 2):
            p = 1 + i * c + k
            T += [[p, p + 1, p + c], [p + 1, p + c + 1, p + c]]
    V, T, al, rim = np.array(V, float), np.array(T), np.array(al), np.array(rim)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    T[fn[:, 2] < 0] = T[fn[:, 2] < 0][:, ::-1]
    if closed:
        k = np.concatenate([[0], np.ravel([(1 + i * c, i * c + c) for i in range(na - 1)]), [e]])
        j = np.arange(1, 2 * na - 3, 2)
        U = np.concatenate([[[0, 1, 2]], np.stack([j, j + 2, j + 1], 1), np.stack([j + 1, j + 2, j + 3], 1), [[2 * na - 3, 2 * na - 1, 2 * na - 2]]])
        V, T, al, rim = np.concatenate([V, V[k]]), np.concatenate([T, U + len(V)]), np.concatenate([al, al[k]]), np.concatenate([rim, rim[k] * 0.4])
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    n = np.zeros_like(V)
    for k in range(3):
        np.add.at(n, T[:, k], fn)
    return V, T, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), al, rim


# broad plump oval, smaller plump oval, longer and pointed, all closed; simple ones for the second and the third layer
BLADES = dict(broad=blade(8, 4, belly=0.42, closed=True), oval=blade(6, 3, belly=0.37, point=0.56, dome=0.66, closed=True), long=blade(6, 3, belly=0.38, point=0.60, dome=0.62, arch=0.30, closed=True), small=blade(6, 3, belly=0.37, point=0.56, dome=0.66), under=blade(5, 3), deep=blade(4, 2))


def bush_frame(a, b):
    """Across, along and upper side of a leaf from a to b: turned out of the bush, a leaf that points straight out is turned to the sky."""
    d, m = (b - a) / np.linalg.norm(b - a), ((a + b) / 2 - BUSH_C) * [1, 0.7, 1]
    o = m / max(np.linalg.norm(m), 1e-6)
    k = step(0.75, 0.95, abs(d @ o))
    F = frame(d, o * (1 - k) + np.array([0, 1, 0]) * k + [0, 0.02, 0])
    w = 0.42 * (1 - k) * np.sin(211.0 * a[0] + 173.0 * b[1] + 139.0 * a[2])         # every leaf is rolled a little to one side
    return np.stack([np.cos(w) * F[:, 0] + np.sin(w) * F[:, 2], F[:, 1], np.cos(w) * F[:, 2] - np.sin(w) * F[:, 0]], 1)


def bush_leaf(kind, a, b, wide, light, own=0.50, up=0.55):
    """One leaf from base a to tip b. light 0 to 1: its place in the palette. Returns points, normals, triangles, palette places."""
    V, T, N, al, rim = BLADES[kind]
    F, l = bush_frame(a, b), np.linalg.norm(b - a)
    s = np.array([wide, l, wide])
    P = (V * s) @ F.T + a
    n = (N / s) @ F.T
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    q = P - BUSH_C + [0, 0.25, 0]
    n = own * n + (1 - own) * (q / np.linalg.norm(q, axis=1, keepdims=True) * (1 - up) + [0, up, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    v = light + 0.05 * rim ** 2 - 0.14 * np.clip(0.40 - al, 0, 1) / 0.40
    return P, n, T, np.stack([0.03 + 0.94 * np.clip(al ** 1.2 + 0.22 * rim ** 2 * (0.3 + 0.7 * al), 0, 1), v], 1)


def bush_sheet(a, b, wide):
    """A leaf in short: base, along, across, height of its raised middle."""
    F = bush_frame(a, b)
    return np.stack([a, b - a, F[:, 0] * wide, F[:, 2] * wide * 0.30])


def bush_dots(K):
    """27 points on a leaf."""
    t, s = [x.reshape(-1, 1) for x in np.meshgrid([0.06, 0.16, 0.28, 0.40, 0.52, 0.64, 0.76, 0.86, 0.95], [-0.70, 0, 0.70], indexing='ij')]
    r = np.sqrt(4 * t * (1 - t))
    return K[0] + t * K[1] + s * r / 2 * K[2] + r * (1 - s * s) * K[3]


def bush_over(K, E, Q):
    """How far leaves lie in front of points in a view (right, up, towards the eye), less than 0 behind them, nan beside them. One row per leaf."""
    k, q = K @ E.T, (Q @ E.T)[None]
    A, D, X, Z = (k[:, i, None] for i in range(4))
    for _ in range(2):                                                              # once more with the raised middle
        d = q - A - (0 if _ == 0 else r * (1 - s * s) * 1.0)[..., None] * Z if _ else q - A
        det = D[..., 0] * X[..., 1] - D[..., 1] * X[..., 0]
        det = np.where(np.abs(det) < 1e-6, 1e-6, det)
        t = (d[..., 0] * X[..., 1] - d[..., 1] * X[..., 0]) / det
        r = np.sqrt(np.clip(4 * t * (1 - t), 1e-6, 1))
        s = np.clip(2 * (D[..., 0] * d[..., 1] - D[..., 1] * d[..., 0]) / det / r, -9, 9)
    z = A[..., 2] + t * D[..., 2] + s * r / 2 * X[..., 2] + r * (1 - s * s) * Z[..., 2] - q[..., 2]
    return np.where((t > 0) & (t < 1) & (np.abs(s) < 1), z, np.nan)


def bush_plan(rng):
    """Where everything stands, in metres: leaves (name, blade, base, tip, width, light), berries (middle, radius), blossoms (place, direction), twigs (points, radii).
    Everything is laid down one after the other, and no leaf may hide more than a little of what the painting shows from the side it belongs to."""
    views = [bush_view(s) for s in BUSH_SIDES]
    of = [k for k, t in enumerate(BUSH_BERRIES) for _ in t]
    berries = [(bush_seat(s, u, w, q), r / 1000) for s, t in zip(BUSH_SIDES, BUSH_BERRIES) for u, w, r, q in t]
    blooms = [(p, (p - BUSH_C) / np.linalg.norm(p - BUSH_C)) for s, t in zip(BUSH_SIDES, BUSH_BLOOMS) for p in [bush_seat(s, u, w, q) for u, w, q in t]]
    twigs = []
    for side, rows, flip in ((BUSH_SIDES[0], BUSH_TWIGS[0], 1), (BUSH_SIDES[1], BUSH_TWIGS[1], 1), (BUSH_SIDES[2], BUSH_TWIGS[0], -1)):
        for r, pts in zip(((0.020, 0.017, 0.014, 0.010), (0.013, 0.011, 0.009, 0.006), (0.011, 0.010, 0.008, 0.006)), rows):
            twigs.append(([bush_seat(side, flip * u, w, q, 0.0, -0.03) for (u, w), q in zip(pts, (0.70, 0.68, 0.58, 0.42))], list(r)))
    C, Rb = np.array([c for c, r in berries]), np.array([r for c, r in berries])
    leaves, sheets = [], np.zeros((0, 4, 3))
    # what the painting shows of each side, as points: place, thing, hidden or not; for every thing the share that may be hidden
    seen, limit, fruit = [[np.zeros((0, 3)), np.zeros(0, int), np.zeros(0, bool)] for _ in views], [], []

    def show(S, v, may):
        P, who, gone = seen[v]
        limit.append(may)
        now = (bush_over(sheets, views[v], S) > 0.004).any(0) if len(sheets) else np.zeros(len(S), bool)
        seen[v] = [np.concatenate([P, S]), np.concatenate([who, np.full(len(S), len(limit) - 1)]), np.concatenate([gone, now])]

    def hides(K, more=1.0):
        """What a new leaf would hide: worst case above the allowed share (0 or less if all is well), and how much fruit of the wrong side it hides."""
        bad, wrong = -1.0, 0.0
        for v, E in enumerate(views):
            P, who, gone = seen[v]
            h = bush_over(K[None], E, P)[0] > 0.004
            if h.any():
                n, old, new = (np.bincount(who, w, len(limit)) for w in (np.ones(len(who)), gone, gone | h))
                n = np.maximum(n, 1)
                bad = max(bad, np.where(new > old, np.maximum((new / n) - np.array(limit), (new - old) / n - more), -1).max())
            if v < 2:
                P, gone = fruit[v]
                wrong += ((bush_over(K[None], E, P)[0] > 0.004) & ~gone).sum() / 24
        return bad, wrong

    def hidden(K, E):
        """Share of a new leaf that lies behind others in a view, and whether it runs through one."""
        S = bush_dots(K)
        z = bush_over(sheets, E, S) if len(sheets) else np.full((1, len(S)), np.nan)
        q, c = S @ E.T, C @ E.T
        ball = (np.hypot(q[:, None, 0] - c[None, :, 0], q[:, None, 1] - c[None, :, 1]) < Rb) & (q[:, None, 2] < c[None, :, 2])
        return ((z > 0.004).any(0) | ball.any(1)).mean(), int((((z > 0.006).sum(1) > 1) & ((z < -0.006).sum(1) > 1)).sum())

    def cuts(K, gap=0.004):
        """Does a leaf run through a berry?"""
        return (np.linalg.norm(bush_dots(K)[:, None] - C[None], axis=2) < Rb + gap).any()

    def runs(K):
        """How many leaves does a new one run through, or they through it, in the big pictures?"""
        if not len(sheets):
            return 0
        n = np.zeros(len(sheets), bool)
        S, D = bush_dots(K), np.concatenate([bush_dots(k) for k in sheets])
        for E in views[:2]:
            z = bush_over(sheets, E, S)
            n |= ((z > 0.007).sum(1) > 0) & ((z < -0.007).sum(1) > 0)
            z = bush_over(K[None], E, D)[0].reshape(len(sheets), -1)
            n |= ((z > 0.007).sum(1) > 0) & ((z < -0.007).sum(1) > 0)
        return int(n.sum())

    def add(name, kind, a, b, wide, light, v=-1, may=0.35):
        nonlocal sheets
        if kind == 'oval' and wide > 0.088:
            kind = 'broad'
        K = bush_sheet(a, b, wide)
        for w, E in enumerate(views):
            seen[w][2] |= bush_over(K[None], E, seen[w][0])[0] > 0.004
            if w < 2:
                fruit[w][1] |= bush_over(K[None], E, fruit[w][0])[0] > 0.004
        leaves.append((name, kind, a, b, wide, light))
        sheets = np.concatenate([sheets, K[None]])
        if v >= 0:
            show(bush_dots(K), v, may)

    def close(p, far, sort='ABCPRFWN'):
        return any(np.linalg.norm(p - (q[2] + q[3]) / 2) < far for q in leaves if q[0][0] in sort)
    # berries, blossoms and twigs come first
    k = np.arange(120) + 0.5
    ball = np.stack([np.sqrt(1 - (1 - k / 60) ** 2) * np.cos(k * 2.39996), 1 - k / 60, np.sqrt(1 - (1 - k / 60) ** 2) * np.sin(k * 2.39996)], 1)
    for (c, r), v in zip(berries, of):
        show(c + ball[ball @ views[v][2] > 0.05] * r, v, 0.14)
    bloom_of = [k for k, t in enumerate(BUSH_BLOOMS) for _ in t]
    for (p, q), v in zip(blooms, bloom_of):
        show(p + ball[ball @ views[v][2] > 0.2] * 0.024, v, 0.15)
    for i, (pts, r) in enumerate(twigs):
        show(np.concatenate([a + (b - a) * np.linspace(0, 1, 5)[:, None] for a, b in zip(pts[:2 - (i % 3 > 0)], pts[1:])] or [pts[0][None]]), i // 3, 0.40 if i < 6 else 1.0)
    for w in (0, 1):
        P = np.concatenate([c + ball[ball @ views[w][2] > 0.05][::2] * r for (c, r), v in list(zip(berries, of)) + [((p, 0.024), v) for (p, q), v in zip(blooms, bloom_of)] if v != w])
        fruit.append([P, np.zeros(len(P), bool)])
    # outline of the painted bush in both big pictures: distance from its middle for 36 directions
    edge = []
    for s, t in zip(BUSH_SIDES, BUSH_LEAVES):
        q = np.array([(tu, tw - 200) for bu, bw, tu, tw, *_ in t], float)
        r, f = np.hypot(q[:, 0], q[:, 1]) / 1000, np.degrees(np.arctan2(q[:, 1], q[:, 0]))
        edge.append(np.array([max([0.36] + [x for x, y in zip(r, f) if abs((y - 10 * i + 180) % 360 - 180) < 7]) for i in range(36)]))

    def out(p, v=-1, more=0.07):
        """How far a point stands out of the painted outline, the worse of both big pictures. v: the picture it belongs to, in the other one it may stand out more."""
        q = [(p @ views[k][0], p @ views[k][1] - 0.2) for k in (0, 1)]
        return max(np.hypot(x, y) - edge[k][int(round(np.degrees(np.arctan2(y, x)) / 10)) % 36] - more * (v == 1 - k) for k, (x, y) in enumerate(q))

    def front(p):
        """1 where a place looks straight at one of the big pictures."""
        n = (p - BUSH_C) / (np.where(p[1] > BUSH_C[1], BUSH_UP, BUSH_LOW) ** 2)
        return max(n / np.linalg.norm(n) @ views[k][2] for k in (0, 1))

    # that outline in steps of 2 mm. Around the fruit of the other sides it is raised, so that leaves can stand behind and before it
    grid, sky = np.arange(-0.6, 0.6, 0.002), []
    for v, t in enumerate(BUSH_SKY):
        y = np.interp(grid, *np.array(t).T / 1000)
        for (c, r), k, more in [(q, k, 0.012) for q, k in zip(berries, of)] + [((p, 0.024), k, 0.020) for (p, q), k in zip(blooms, bloom_of)]:
            if k != v:
                m = np.abs(grid - c @ views[v][0]) < r + 0.012
                y[m] = np.maximum(y[m], c @ views[v][1] + r * np.sqrt(np.clip(1 - ((grid[m] - c @ views[v][0]) / (r + 0.03)) ** 2, 0, 1)) + more)
        sky.append(y)

    def high(K, v=-1):
        """How far a leaf stands above the painted outline on top, the worse of both big pictures. A leaf that belongs to one of them may stand a little higher in the other."""
        D = bush_dots(K)
        return max((D @ E[1] - np.interp(D @ E[0], grid, sky[k])).max() - 0.07 * (v == 1 - k) for k, E in enumerate(views[:2]))

    def sink(a, b, wide, more=0.0):
        """Moves a leaf towards the middle of the bush until it is below that outline."""
        for _ in range(12):
            if high(bush_sheet(a, b, wide)) <= more:
                break
            m = (a + b) / 2 - BUSH_C
            a, b = a - 0.06 * m, b - 0.06 * m
        return a, b
    # leaves read off the painting, the biggest first; the third side takes the face of the first one turned round
    todo = [(k, i, f) for k, (t, f) in enumerate(((BUSH_LEAVES[0], 1), (BUSH_LEAVES[1], 1), (BUSH_LEAVES[0], -1))) for i in range(len(t))]
    todo.sort(key=lambda q: (q[0] == 2, -BUSH_LEAVES[q[0] % 2][q[1]][4]))
    for k, i, flip in todo:
        bu, bw, tu, tw, wide, light = BUSH_LEAVES[k % 2][i]
        s, bu, tu = BUSH_SIDES[k], bu * flip, tu * flip
        j = rng.normal(size=3)
        z0 = float(step(0.80, 0.97, bush_level(bush_seat(s, tu, tw, 0.5, 1.0))))         # near the outline a leaf lies in its plane
        if k == 2 and z0 > 0.5:
            continue
        flat = np.hypot(tu - bu, tw - bw) / 1000
        long = z0 > 0.5 and tw > 330                                                # the fringe on top comes from the crowns below
        if long:
            continue
        wide = max(wide / 1000 * 1.08, min(0.70 * flat, 0.070)) if wide < 100 else wide / 1000
        best = None
        for z in (z0, z0 - 0.3, z0 + 0.3, z0 - 0.6, z0 + 0.6, z0 - 0.9):
            for top in (1.0, 1.08, 0.92):
                if not 0 <= z <= 1.6:
                    continue
                a = bush_seat(s, bu, bw, top - np.clip(1.0 * flat, 0.08, 0.18), z, 0.02)
                b = bush_seat(s, tu, tw, top + 0.02 * j[0], z)
                b[1] = min(b[1], 0.78)
                K = bush_sheet(a, b, wide)
                bad, wrong = hides(K, 0.28)
                own, through = hidden(K, views[k])
                far = max(out(p) for p in bush_dots(K)[1::3])
                if np.linalg.norm(b - a) > 1.5 * flat + 0.03 or high(K, k) > 0.02:      # not drawn out in depth to a blade
                    continue
                if k == 2 and (front((a + b) / 2) > 0.65 or far > 0.03) or bush_level((a + b) / 2) < 0.80 and not long:
                    continue
                score = own + 0.10 * abs(z - z0) + 1.0 * abs(top - 1) - 0.25 * wrong + 3 * max(0, bad) + 0.12 * through + 8 * max(0, far - 0.015) + cuts(K)
                if bad < (0.12 if wide > 0.1 and k < 2 else 0.05 if k < 2 else 0.0) and own < 0.55 and (best is None or score < best[0]):
                    best = score, a, b
        if best:
            add(f'{"ABC"[k]}{i}', 'long' if long else 'oval', best[1], best[2], wide, (0.12 + 0.62 * light / 100 + 0.02 * j[1]) * (0.6 if k == 2 and tw < 40 else 1), k)
    # crowns: five to seven longer pointed leaves from one place, up and outwards, where the painting has them, then on the sides it does not show
    crowns = []
    for v, rows in enumerate(BUSH_CROWNS):
        for bu, bw, tu, tw, t in rows:
            tries = [(bush_seat(BUSH_SIDES[v], bu, bw, 0.74, z), bush_seat(BUSH_SIDES[v], tu, tw, 1.06, z)) for z in (1.0, 0.8, 1.2, 0.65, 1.4, 0.5)]
            fit = [max(0, high(bush_sheet(p, q, 0.07), v)) + 0.2 * cuts(bush_sheet(p, q, 0.07)) + 0.01 * i + max(0, np.linalg.norm(q - p) - 0.24) + max(0, q[1] - 0.75) for i, (p, q) in enumerate(tries)]
            crowns.append((*tries[int(np.argmin(fit))], 0.14 + 0.62 * t / 100, 6, v))
    for n, y, r0, t0, light in ((3, 0.450, 0.09, 0.4, 0.58), (7, 0.385, 0.250, 0.1, 0.52), (7, 0.270, 0.325, 0.3, 0.44)):
        for i in range(n):
            o = np.array([np.sin(t0 + 2 * np.pi * i / n), 0, np.cos(t0 + 2 * np.pi * i / n)])
            p = o * r0 + [0, y, 0]
            d = o * (0.35 + 1.1 * r0 / 0.325) + [0, 1.0, 0]
            crowns.append((p, p + 0.19 * d / np.linalg.norm(d), light, 5, -1))
    seat = []
    for p, tip, light, m, v in crowns:
        if any(np.linalg.norm(p - q) < (0.150 if v < 0 else 0.10) for q in seat):
            continue
        seat.append(p)
        long = np.linalg.norm(tip - p)
        o = (tip - p) / long
        A, ph = frame(o, (0.2, 0.1, 1) if abs(o[1]) > 0.95 else (0, 1, 0)), rng.random() * 6.28
        for j in range(m):
            f = ph + 2 * np.pi * (j + 0.16 * rng.normal()) / (m - 1)
            for th, l, skip in ((0, 1.0, 0), (0, 1.0, 0.04), (0, 0.94, 0.07), (8, 1.0, 0.04)) if j == 0 else ((34, 0.84, 0), (24, 0.88, 0), (46, 0.78, 0), (34, 0.86, 0.04), (24, 0.88, 0.06), (34, 0.66, 0), (18, 0.76, 0)) if v < 0 else ((24, 0.74, 0), (17, 0.78, 0), (32, 0.62, 0), (24, 0.60, 0), (14, 0.66, 0), (36, 0.50, 0)):
                th = np.radians(th + 5 * rng.normal() * (j > 0))
                d = np.cos(th) * o + np.sin(th) * (np.cos(f) * A[:, 0] + np.sin(f) * A[:, 2])
                a, wide = p + 0.024 * (d - o * (d @ o)) - 0.01 * o, 0.070 * (0.80 + 0.20 * l) * (1 + 0.06 * rng.normal())
                b = a + d * long * l
                a = a + d * skip
                if v < 0:
                    a, b = sink(a, b, wide)
                K = bush_sheet(a, b, wide)
                if any([high(K, v) > (0.025 if j == 0 else 0.0), out(b, v) > (0.03 if j == 0 else 0.014), b[1] > 0.75, cuts(K), any(np.linalg.norm(b - q[3]) < 0.045 for q in leaves), hides(K, 0.16)[0] > (0.06 if j == 0 else 0.0), runs(K) > (1 if v >= 0 and p[1] > 0.4 else 0)]):
                    continue
                add(f'H{len(leaves)}', 'long', a, b, wide, light - 0.05 * (j > 0) + 0.04 * rng.normal())
                break
    # a leaf behind every blossom, so that none floats
    for i, (p, q) in enumerate(blooms):
        if any(np.linalg.norm(p - c) < z + 0.012 for c, z in berries) or close(p, 0.035):
            continue
        for f in (3.1, 2.6, -2.6, 2.0, -2.0, 1.2, -1.2, 0.0):
            A = frame(q, (0, 1, 0))
            o = np.sin(f) * A[:, 0] - np.cos(f) * A[:, 2]
            a, b = p - q * 0.030 - o * 0.050, p - q * 0.012 + o * 0.052
            K = bush_sheet(a, b, 0.066)
            if hides(K, 0.14)[0] <= 0.0 and not cuts(K, 0.0) and high(K) < -0.02 and out(a) < 0.05 and out(b) < 0.05:
                add(f'E{i}', 'oval', a, b, 0.066, 0.50 + 0.05 * rng.normal())
                break
        else:                                                                       # high up it sits at the tip of a leaf that rises out of the bush
            for f in (0.66, 0.74, 0.58):
                a, b = BUSH_C + (p - BUSH_C) * f, p - q * 0.004
                if not cuts(bush_sheet(a, b, 0.072), -0.004):
                    break
            add(f'E{i}', 'long', a, b, 0.072, 0.52 + 0.05 * rng.normal())
    # one to three small leaves over the rim of every berry
    for i, ((c, r), v) in enumerate(zip(berries, of)):
        for turn in range(3):
            P, who, gone = seen[v]
            if gone[who == i].mean() > 0.03:
                break
            best, E = None, views[v]
            for f in np.radians([-75, -105, -45, -135, -15, 195, 165, 15]):
                o = np.cos(f) * E[0] + np.sin(f) * E[1]
                x = np.cross(E[2], o)
                x = x * (1 if x[1] < 0 else -1) + 0.25 * o
                m = c + o * (r + 0.006) + E[2] * r * 0.6
                l = 0.046 + 0.006 * rng.random()
                a, b = m - x * l - E[2] * 0.012, m + x * l + E[2] * 0.012
                K = bush_sheet(a, b, 0.072)
                bad, wrong = hides(K)
                own, through = hidden(K, E)
                if bad <= 0.0 and b[1] > -0.03 and not cuts(K, 0.0) and high(K) < 0.02:
                    now = (gone | (bush_over(K[None], E, P)[0] > 0.004))[who == i].mean()
                    score = abs(now - 0.09) + 0.5 * own + 0.15 * through - 0.05 * wrong
                    if best is None or score < best[0]:
                        best = score, a, b
            if best is None:
                break
            add(f'P{i}{turn}', 'oval', best[1], best[2], 0.072, 0.40 + 0.05 * rng.normal(), v)
    # berries that show at the wrong side get a leaf in front
    for i, ((c, r), v) in enumerate(zip(berries, of)):
        for w in (0, 1):
            E = views[w]
            q = c + ball[ball @ E[2] > 0.05] * r
            if w == v or (bush_over(sheets, E, q) > 0.004).any(0).mean() > 0.75:
                continue
            top = c[1] > 0.36                                                       # up there it is a pointed one that stands up
            for f in np.radians([90, 70, 110, 50, 130, 30, 150] if top else [-80, 90, -40, -120, 45, 135, 0, 180]):
                o = np.cos(f) * E[0] + np.sin(f) * E[1]
                m = c + E[2] * (r + 0.010)
                a, b = m - o * 0.060 - E[2] * 0.02, m + o * 0.060 + E[2] * 0.01
                if top:
                    b = b + o * 0.030 - E[2] * 0.02
                K = bush_sheet(a, b, 0.095)
                if hides(K)[0] <= 0.0 and b[1] > -0.03 and not cuts(K, -0.004) and max(bush_level(a), bush_level(b)) < 1.12 and high(K) < 0.03 and hidden(K, E)[1] < 2:
                    add(f'W{i}{w}', 'long' if top else 'oval', a, b, 0.095, (0.50 if top else 0.36) + 0.05 * rng.normal())
                    break
    # flat tiers of narrow yellow leaves at the lower left of the first side
    for i, (p, q) in enumerate(BUSH_TIERS):
        a, b = bush_seat(BUSH_SIDES[0], *p, 0.84, 0.35, -0.02), bush_seat(BUSH_SIDES[0], *q, 1.0, 0.55, -0.02)
        K = bush_sheet(a, b, 0.050)
        if not cuts(K) and hides(K, 0.2)[0] <= 0.10:
            add(f'T{i}', 'small', a, b, 0.050, 0.80 + 0.06 * rng.normal())
    # a few dark leaves in front of the stem at the third side
    for i, (p, q, w) in enumerate((((-40, -40), (-52, -130), 0.080), ((-90, -30), (-100, -112), 0.070), ((10, -60), (4, -148), 0.066), ((-60, 30), (-38, -52), 0.074))):
        a, b = bush_seat(BUSH_SIDES[2], *p, 0.84), bush_seat(BUSH_SIDES[2], *q, 0.95, 0.0, -0.02)
        K = bush_sheet(a, b, w)
        if not cuts(K) and hides(K, 0.2)[0] <= 0.0:
            add(f'S{i}', 'small', a, b, w, 0.22 + 0.04 * rng.normal())
    # small light leaves all the way round at the foot, then the sides that the painting does not show, then a pointed fringe on top
    for sort, kind, n, y0, r0, y1, r1, wide, light, face in (
            ('F', 'small', 13, 0.070, 0.320, -0.025, 0.390, 0.076, 0.52, 0.95), ('F', 'small', 14, 0.160, 0.345, 0.075, 0.425, 0.074, 0.46, 0.80),
            ('R', 'small', 14, 0.250, 0.370, 0.170, 0.430, 0.072, 0.38, 0.62), ('R', 'small', 13, 0.340, 0.350, 0.280, 0.420, 0.072, 0.38, 0.62), ('R', 'small', 10, 0.440, 0.285, 0.395, 0.365, 0.070, 0.38, 0.62),
            ('R', 'small', 7, 0.515, 0.130, 0.500, 0.230, 0.074, 0.40, 1.0), ('N', 'small', 9, 0.530, 0.170, 0.540, 0.265, 0.074, 0.52, 1.0), ('N', 'small', 15, 0.440, 0.300, 0.400, 0.390, 0.076, 0.50, 1.0),
            ('N', 'small', 15, 0.330, 0.355, 0.265, 0.430, 0.078, 0.42, 1.0), ('N', 'small', 14, 0.220, 0.360, 0.150, 0.425, 0.076, 0.36, 1.0)):
        for k in range(n):
            for turn in range(7):
                t = 2 * np.pi * (k + 0.5 * (n % 2) + 0.35 * rng.uniform(-1, 1)) / n
                o, g = np.array([np.sin(t), 0, np.cos(t)]), 1 + 0.05 * rng.normal(size=3)
                a, b = o * r0 + [0, y0, 0], o * r1 * min(g[0], 1.03) + [0, y1 + 0.02 * rng.normal() * (y1 > 0), 0]
                b = b + np.cross(o, [0, 1, 0]) * (0.03 if sort == 'F' else 0.065) * rng.normal()      # turned in all directions
                for _ in range(4):                                                  # not beyond the painted outline
                    if out(b) > 0.012:
                        b = a + (b - a) * 0.93
                z = (0.58, 1.12, 0.74, 0.95)[(k * 3 + turn) % 4] if sort == 'F' else 1.0        # clearly unequal
                b, back = a + (b - a) * z, max(0, o @ views[2][2] - 0.35) if sort == 'F' else 0.0
                if back:                                                            # small and deep green at the foot of the third side
                    b = a + (b - a) * 0.80
                a, b = sink(a, b, wide * g[2] * z)
                g[2] *= z
                K = bush_sheet(a, b, wide * g[2])
                if out(b) > 0.012 or front((a + b) / 2) > face or cuts(K) or close((a + b) / 2, 0.058) or hides(K, 0.12)[0] > 0 or runs(K):
                    continue
                add(f'{sort}{len(leaves)}', kind, a, b, wide * g[2], light * (1 - 0.8 * back) + (0.13 if sort == 'F' else 0.08) * rng.normal())
                break
    # second layer: smaller darker leaves behind the gaps, third layer: the dark inside, down to the ground
    for sort, kind, n, level, l, wide, light in (('U', 'under', 50, 0.80, 0.100, 0.074, 0.17), ('D', 'deep', 56, 0.64, 0.130, 0.105, 0.08)):
        for i in range(n):
            y = 1 - (i + 0.5) / n * 1.42
            t = i * 2.39996 + 0.25 * rng.normal()
            q = np.array([np.sqrt(1 - y * y) * np.cos(t), y, np.sqrt(1 - y * y) * np.sin(t)])
            m = BUSH_C + q * np.where(y > 0, BUSH_UP, BUSH_LOW * [1, 0.60, 1]) * level
            m[1] = max(m[1], 0.035)
            d = -np.array([0, 1, 0]) + 0.35 * q * [1, 0, 1] + 0.45 * rng.normal(size=3)
            d = d - 0.85 * q * (d @ q)                                              # nearly along the shell
            d = d / np.linalg.norm(d) * l * (1 + 0.10 * rng.normal())
            a, b = m - d / 2, m + d / 2
            b[1] = max(b[1], -0.035)
            a, b = sink(a, b, wide, -0.012)
            K = bush_sheet(a, b, wide)
            if sort == 'U' and (cuts(K, -0.008) or hides(K, 0.10)[0] > 0 or close(m, 0.030)):
                continue
            leaves.append((f'{sort}{i}', kind, a, b, wide, light + (0.12 if sort == 'U' else 0.05) * rng.random()))
    for i in range(20):                                                             # small dark leaves on the ground
        t = 2 * np.pi * (i + 0.3 * rng.normal()) / 20
        o = np.array([np.sin(t), 0, np.cos(t)])
        wide = 0.070 + 0.035 * rng.random()
        a, b = o * 0.20 + [0, 0.03 + 0.05 * rng.random(), 0], o * (0.295 + 0.025 * rng.normal()) - [0, 0.030, 0]
        if hides(bush_sheet(a, b, wide), 0.25)[0] > 0:
            a, b = o * 0.16 + [0, 0.04, 0], o * 0.25 - [0, 0.035, 0]
        leaves.append((f'G{i}', 'under', a, b, wide, 0.05 + 0.07 * rng.random()))
    # no leaf stays loose: seen from the dark inside, what touches nothing moves inwards until it does
    D = np.array([bush_dots(bush_sheet(a, b, w)) for _, _, a, b, w, _ in leaves])
    held = np.array([q[0][0] in 'DG' for q in leaves])
    far = np.full(len(leaves), 9.0)

    def reach(P):
        for i in np.where(~held)[0]:
            far[i] = min(far[i], np.sqrt(((D[i][:, None] - P[None]) ** 2).sum(2)).min())
    reach(D[held].reshape(-1, 3))
    moves = np.zeros(len(leaves), int)
    while not held.all():
        i = int(np.argmin(np.where(held, 9, far)))
        if far[i] > 0.026 and moves[i] < 12:
            moves[i] += 1
            what, kind, a, b, w, light = leaves[i]
            m = ((a + b) / 2 - BUSH_C) * [1, 0.5, 1]
            m = min(far[i] - 0.016, 0.012) * m / np.linalg.norm(m)
            if cuts(bush_sheet(a - m, b - m, w), -0.002) and not cuts(bush_sheet(a, b, w), -0.002):       # it lies on a berry already
                moves[i] = 99
                continue
            leaves[i], D[i], far[i] = (what, kind, a - m, b - m, w, light), D[i] - m, 9.0
            P = D[held].reshape(-1, 3)
            far[i] = np.sqrt(((D[i][:, None] - P[None]) ** 2).sum(2)).min()
            if far[i] > 0.026:
                continue
        held[i] = True
        reach(D[i])
    # a blossom that no leaf touches now sits at the tip of a leaf that rises out of the bush
    for i, (p, q) in enumerate(blooms):
        if np.linalg.norm(D.reshape(-1, 3) - p, axis=1).min() < 0.015 or any(np.linalg.norm(p - c) < z + 0.016 for c, z in berries):
            continue
        tries = [(BUSH_C + (p - BUSH_C) * f + t * np.cross(q, [0, 1, 0]), p + q * 0.002) for f in (0.66, 0.74, 0.58) for t in (0, 0.03, -0.03, 0.05, -0.05)]
        k = [cuts(bush_sheet(a, b, 0.066), -0.004) + max(0, hides(bush_sheet(a, b, 0.066), 0.2)[0]) for a, b in tries]
        leaves.append((f'E{i}b', 'long', *tries[int(np.argmin(k))], 0.066, 0.50))
    return leaves, berries, blooms, twigs


def bush_shade(P, E, K, reach=0.085, wide=0.018):
    """Soft contact shade 0 to 1 at points from the leaves K that lie over them in the direction E[2]."""
    s = 0
    for f in range(5):
        o = 0 if f == 4 else wide * (np.cos(f * np.pi / 2 + 0.6) * E[0] + np.sin(f * np.pi / 2 + 0.6) * E[1])
        z = bush_over(K, E, P + o)
        s = s + np.nanmax(np.where(z > 0.004, 1 - z / reach, 0), 0).clip(0, 1) / 5
    return s


def berry(name, seed, size=1.0):
    """Broad low dome of plump leaves in three layers with dark gaps between, long pointed ones all around the rim, bunches of blueberries inside the leaves on every side, forked twigs at the foot."""
    leaves, bs, fl, arms = bush_plan(np.random.default_rng(seed))
    bs, fl = [(c * size, r * size) for c, r in bs], [(c * size, q) for c, q in fl]
    arms = [([p * size for p in pts], [x * size for x in r]) for pts, r in arms]
    B = Bunch()
    # the dark inside
    k = 10
    ring = [(-0.05, 0.15), (0.10, 0.20), (0.28, 0.24), (0.42, 0.19), (0.50, 0.09)]
    V = np.array([[r * np.cos(2 * np.pi * (j + 0.5 * i) / k), y, r * np.sin(2 * np.pi * (j + 0.5 * i) / k)] for i, (y, r) in enumerate(ring) for j in range(k)] + [[0, 0.53, 0]])
    T = [[i * k + j, (i + 1) * k + j, i * k + (j + 1) % k] for i in range(4) for j in range(k)] + [[i * k + (j + 1) % k, (i + 1) * k + j, (i + 1) * k + (j + 1) % k] for i in range(4) for j in range(k)] + [[4 * k + j, 5 * k, 4 * k + (j + 1) % k] for j in range(k)]
    T = np.array(T)
    N = (V - [0, 0.1, 0]) / np.linalg.norm(V - [0, 0.1, 0], axis=1, keepdims=True)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    T[(f * N[T].mean(1)).sum(1) < 0] = T[(f * N[T].mean(1)).sum(1) < 0][:, ::-1]
    B.add(V * size, N, T, np.stack([np.full(len(V), 0.3), np.interp(V[:, 1], (0.0, 0.25), (0.02, 0.07))], 1))
    K = np.array([bush_sheet(a, b, wide) for _, _, a, b, wide, _ in leaves])
    for i, (what, kind, a, b, wide, light) in enumerate(leaves):
        P, n, T, uv = bush_leaf(kind, a, b, wide, light)
        E = bush_frame(a, b).T
        uv[:, 1] = np.clip(uv[:, 1] * (1 - 0.45 * bush_shade(P, E, np.delete(K, i, 0))), 0.02, 0.98)
        B.add(P * size, n, T, uv)
    LPAL = palette([(0.0, '1a1408', '1d180a', '221e0c'), (0.07, '131a06', '192208', '212b0c'), (0.25, '1c2806', '2f400a', '4c5e12'), (0.50, '3a4c0a', '64780f', 'a4aa28'), (0.75, '747e10', 'aaac1e', 'd4cc42'), (1.0, '9a7a0a', 'c89e14', 'e8c840')], seed=9)

    def berries_f(P):
        d = np.full(len(P), 9.0, F32)
        for c, r in bs:
            d = np.minimum(d, sphere(P, c, r))
        return d

    def berries_p(P, N):
        k = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) - r for c, r in bs]), 0)
        c = np.array([b[0] for b in bs], F32)[k]
        n, o = (P - c) / np.linalg.norm(P - c, axis=1, keepdims=True), c * [1, 0, 1]
        o = o / np.linalg.norm(o, axis=1, keepdims=True)
        t = (n * (0.42 * o + np.array([0, 0.79, 0]) - 0.45 * np.stack([o[:, 2], o[:, 1], -o[:, 0]], 1))).sum(1)             # highlight at the upper left as one looks at it from outside
        t = np.degrees(np.arccos(np.clip(t, -1, 1)))
        tone = np.array([hexc(h) for h in ('f4f8fc', 'dfeaf8', '8cb6ea', '4a7ed0', '2a56aa', '193a80', '122a62', '0e1f4c')])
        return np.stack([np.interp(t, (0, 9, 19, 33, 54, 80, 108, 180), tone[:, k]) for k in range(3)], 1)

    def flowers_f(P):
        d = np.full(len(P), 9.0, F32)
        for c, q in fl:
            A = frame(q, (0.3, 1, 0.1))
            for k in range(5):
                a = k * 2 * np.pi / 5
                o = np.cos(a) * A[:, 0] + np.sin(a) * A[:, 2]
                d = np.minimum(d, ellipsoid(P, c + o * 0.016 * size, np.array([0.0145, 0.0085, 0.0145]) * size, A))
            d = np.minimum(d, sphere(P, c + A[:, 1] * 0.004 * size, 0.0100 * size))
        return d

    def flowers_p(P, N):
        k = np.argmin(np.stack([np.linalg.norm(P - c, axis=1) for c, q in fl]), 0)
        r = np.linalg.norm(P - np.array([f[0] for f in fl], F32)[k], axis=1)
        t = step(0.0125 * size, 0.0105 * size, r)[:, None]
        return hexc('fbf8ee') * (1 - t) + hexc('f0cf6a') * t

    def twigs_f(P):
        d = np.full(len(P), 9.0, F32)
        for pts, r in arms:
            d = smin(d, tube(P, pts, r, 0.01 * size), 0.012 * size)
        return d
    lo, hi = np.array([-0.5, -0.06, -0.5]) * size, np.array([0.5, 0.78, 0.5]) * size
    parts = [Part('berries', berries_f, lo, hi, 0.0095 * size, 3300, berries_p, texel=1.0),
             Part('flowers', flowers_f, lo, hi, 0.0052 * size, 620, flowers_p, texel=1.0),
             Part('twigs', twigs_f, lo, hi, 0.009 * size, 380, lambda P, N: (lambda t: (hexc('84431f') * (1 - t) + hexc('3b2a16') * t) * (1 + 0.18 * noise(P, 30.0, 2))[:, None])(step(-0.01, 0.13, P[:, 1])[:, None]), texel=0.6)]

    def make():
        build(parts, hide_depth=None)
        shade(parts, union(parts), reach=0.05, n=12, steps=3)
        for p in parts[1:]:
            p.ao = 0.7 + 0.3 * p.ao
    cached(section(__file__, 'def berry(', '# end berry') + repr([np.round(q, 5).tolist() for w in (bs, fl, arms) for r in w for q in r]) + name, parts, make)
    for p in parts:                                                                 # the leaves over a berry shade it
        for m, r in bs if p.name == 'berries' else []:
            k, o = np.linalg.norm(p.V - m, axis=1) < r * 1.05, m / size - BUSH_C
            p.ao[k] *= 1 - 0.70 * bush_shade(p.V[k] / size, frame((0, 1, 0), o / np.linalg.norm(o)).T, K, 0.07)
    for p in parts[:-1]:                                                            # softer light on berries and blossoms: they look a little more to the sky
        p.N = p.N * 0.7 + np.array([0, 0.3, 0], F32)
        p.N /= np.linalg.norm(p.N, axis=1, keepdims=True)
    nt, V = save_plant(os.path.join(out, name + '.glb'), name, B, LPAL, parts, wood_size=512, wood_tint=(0.5, 0.5, 0.6))
    print(f'{time.time() - t0:5.1f}s', name, nt, 'triangles', len(B.arrays()[2]), 'in leaves', np.round(V.max(0) - V.min(0), 2), 'lowest', round(float(V[:, 1].min()), 3), 'with', ', '.join(p.name for p in parts))
# end berry


if want('berry_bush'):
    berry('berry_bush', 21)
