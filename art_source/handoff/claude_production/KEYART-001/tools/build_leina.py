"""Leina, sculpted in code after the approved painting and bound to the original 20-bone rig.

Run: python3 build_leina.py <leina_original_rig.glb> <out.glb> [--quick]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
import json
import os
import sys
import time
import numpy as np
from clay import *

src, out = sys.argv[1], sys.argv[2]
QUICK = '--quick' in sys.argv
Q = 1.35 if QUICK else 1.0
t0 = time.time()

# rig points in rest pose (metres)
HIPS, SPINE, CHEST, HEAD = 0.5991, 0.7298, 0.9150, 1.0675
SHOULDER, ELBOW, WRIST = np.array([0.182, 1.0185, 0.0]), np.array([0.2248, 0.8388, 0.0]), np.array([0.2248, 0.7081, 0.015])
KNEE, ANKLE = np.array([0.1065, 0.3704, 0.010]), np.array([0.1092, 0.1743, 0.0])
PONY, PTIP = np.array([0.0, 1.4161, -0.145]), np.array([0.0, 1.2854, -0.190])

SKIN = hexc('ee9272')
BLUSH = hexc('dd5a3c')
HAIR, HAIR_D, HAIR_L = hexc('973c18'), hexc('481405'), hexc('cc7436')
SHIRT = hexc('cc7626')
CREAM = hexc('dcc09a')
CORAL, CORAL_D, CORAL_L = hexc('b04228'), hexc('6e2214'), hexc('c95a38')
OLIVE, OLIVE_L = hexc('35370e'), hexc('727a1e')
GLOVE, CUFF = hexc('bb7844'), hexc('594a16')
BOOT = hexc('422817')


def col(P, c):
    return np.repeat(np.asarray(c, F32)[None], len(P), 0)


def mix(a, b, t):
    return a * (1 - t[:, None]) + np.asarray(b, F32) * t[:, None]


def gauss(P, c, r):
    return np.exp(-(((P - np.asarray(c, F32)) / np.asarray(r, F32)) ** 2).sum(1))


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def dash(s, period, duty):
    f = np.abs(((s / period) % 1.0) - 0.5) * 2
    return step(duty + 0.12, duty - 0.12, f)


def ray(f, o, d, lift=0.0, far=0.6, n=1201):
    """Outermost point on o + s d where f is lift."""
    s = np.linspace(0, far, n)
    q = (np.asarray(o, float) + s[:, None] * np.asarray(d, float)).astype(F32)
    i = np.flatnonzero(f(q) < lift)
    return q[i[-1]].astype(float)


# ================================================================ strands of hair
def smooth_line(C, n):
    """n points on a Catmull-Rom curve through C (any number of columns)."""
    C = np.asarray(C, float)
    m = len(C)
    u = np.linspace(0, m - 1, n)
    i = np.minimum(u.astype(int), m - 2)
    f = (u - i)[:, None]
    p0, p1, p2, p3 = C[np.maximum(i - 1, 0)], C[i], C[i + 1], C[np.minimum(i + 2, m - 1)]
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


class Lock:
    """A flat strand along a curve: half widths W, half thicknesses H and at every point the direction N of its thin side. tone = (colour, how much of it)."""

    def __init__(self, C, W, H, N, n=14, seed=0, tone=None):
        m = len(C)
        self.C = smooth_line(C, n)
        t = np.linspace(0, 1, n)
        s = np.linspace(0, 1, m)
        self.W = np.interp(t, s, W) if len(W) == m else np.interp(t, np.linspace(0, 1, len(W)), W)
        self.H = np.interp(t, np.linspace(0, 1, len(H)), H)
        T = np.gradient(self.C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        if callable(N):
            N = np.array([N(c) for c in self.C])
        elif np.ndim(N) == 2:
            N = np.stack([np.interp(t, s, np.asarray(N, float)[:, k]) for k in range(3)], 1)
        else:
            N = np.repeat(np.asarray(N, float)[None], n, 0)
        N = N - T * (N * T).sum(1, keepdims=True)
        self.N = N / np.linalg.norm(N, axis=1, keepdims=True)
        self.S = np.cross(T, self.N)
        self.T = T
        r = np.maximum(self.W, self.H)[:, None]
        self.lo, self.hi = (self.C - r).min(0) - 0.002, (self.C + r).max(0) + 0.002
        self.seed, self.tone = seed, tone
        for k in 'CWHNST':
            setattr(self, k, getattr(self, k).astype(F32))
        self.D = self.C[1:] - self.C[:-1]
        self.L = (self.D ** 2).sum(1)

    def at(self, P, full=False):
        """Distance; with full also the place across (-1..1) and along (0..1)."""
        out_ = np.linalg.norm(np.maximum(np.maximum(self.lo - P, P - self.hi), 0), axis=1).astype(F32) + F32(0.010)
        near = np.flatnonzero(out_ < 0.030)
        X, Y = np.zeros(len(P), F32), np.zeros(len(P), F32)
        if len(near):
            q = P[near].astype(F32)
            best = np.full(len(q), 9.0, F32)
            seg, tt = np.zeros(len(q), int), np.zeros(len(q), F32)
            for k in range(len(self.D)):
                a = q - self.C[k]
                t = np.clip((a @ self.D[k]) / self.L[k], 0, 1)
                e = ((a - t[:, None] * self.D[k]) ** 2).sum(1)
                m = e < best
                best[m], seg[m], tt[m] = e[m], k, t[m]
            w = tt[:, None]

            def mid(A):
                return A[seg] * (1 - tt) + A[seg + 1] * tt if A.ndim == 1 else A[seg] * (1 - w) + A[seg + 1] * w
            r = q - mid(self.C)
            W, H = mid(self.W), mid(self.H)
            a, b, c = (r * mid(self.S)).sum(1), (r * mid(self.N)).sum(1), (r * mid(self.T)).sum(1)
            k0 = np.sqrt((a / W) ** 2 + (b / H) ** 2 + (c / H) ** 2)
            k1 = np.sqrt((a / W ** 2) ** 2 + (b / H ** 2) ** 2 + (c / H ** 2) ** 2)
            out_[near] = np.where(k0 < 1e-4, -H, k0 * (k0 - 1) / np.maximum(k1, 1e-6))
            X[near], Y[near] = a / W, (seg + tt) / len(self.D)
        return (out_, X, Y) if full else out_


def strands_paint(locks, P, N, shade=1.0, soft=0.0011):
    """Every strand in its own tone, softly blended where two meet: streaks along it, a light crest, dark sides where the next one covers it."""
    D = [s.at(P, True) for s in locks]
    low = np.min([d for d, _, _ in D], 0)
    c, w = np.zeros((len(P), 3), F32), np.zeros(len(P), F32)
    for s, (d, x, y) in zip(locks, D):
        i = np.flatnonzero(d - low < 6 * soft)
        if len(i):
            k = np.exp(-(d[i] - low[i]) / soft)
            q = streaks(x[i], y[i], np.full(len(i), s.seed + 1, F32), shade)
            if s.tone:
                q = mix(q, hexc(s.tone[0]) * (0.80 + 0.35 * q.mean(1, keepdims=True) / 0.33), np.full(len(i), s.tone[1], F32))
            c[i] += k[:, None] * q
            w[i] += k
    return c / w[:, None]


def strands_f(locks, P, k):
    d = None
    for s in locks:
        e = s.at(P)
        d = e if d is None else smin(d, e, k)
    return d


def nearest(locks, extra=()):
    """Region numbers for the unwrap: which lock (or extra shape) a point belongs to."""
    return lambda P: np.argmin(np.stack([s.at(P) for s in locks] + [f(P) for f in extra]), 0)


def streaks(X, Y, I, shade=1.0):
    """Soft single hairs along a strand, only a little lighter or darker than the rest."""
    q = np.stack([X * 1.5 + I * 7.31, Y * 1.3 + I * 1.7, I * 3.1], 1)
    a = noise(q, 1.0, 5) * 0.6 + noise(q * np.array([2.6, 1.6, 1.0], F32), 1.0, 9) * 0.4
    c = col(X, HAIR) * (1 + 0.08 * noise(np.stack([I * 5.7, I * 0, I * 0], 1), 1.0, 3)[:, None])
    c = mix(c, HAIR_L, 0.30 * step(-0.30, 0.60, a) * step(1.0, 0.35, np.abs(X)))
    c = mix(c, HAIR_D, 0.18 * step(-0.10, -0.70, a))
    return mix(c, HAIR_D, 0.24 * shade * step(0.55, 1.0, np.abs(X)))


# ================================================================ head
HC = np.array([0.0, 1.262, -0.005])
EYE = np.array([0.0580, 1.2525, 0.1160])
EYE_R = np.array([0.0238, 0.0266, 0.0280])
MW = 0.0600                                                            # half width of the smile
JAW = np.array([1.2235, 0.0200, 0.1200, 0.0867, 0.1243])               # lower face: y, z, half width, half height, half depth
CHIN = np.array([1.1343, 0.0787, 0.0663, 0.0373, 0.0631])
CHEEK = np.array([0.0640, 1.1906, 0.0962, 0.0472, 0.0437, 0.0356])     # x, y, z and the three radii
NOSE = np.array([1.1915, 0.1462, 0.0222, 0.0122, 0.0136])              # y, z and the three radii of the round tip


def smile(x):
    u = np.abs(x) / MW
    return 1.1622 + 0.0212 * np.minimum(u, 1.15) ** 2.0, np.sqrt(np.clip(1 - u ** 2, 0, 1))


GAPE = [0.0050, 0.0105, 0.0008]                                        # the mouth is modelled open and closed afterwards: half height and depth as modelled, half height at rest


def gape(x):
    """Half height and depth of the open mouth, by the place across."""
    full = smile(x)[1]
    return GAPE[0] * np.sqrt(full), GAPE[1] * full ** 0.7


def skull(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 1.2860, -0.0120), (0.1480, 0.1450, 0.1540))
    d = smin(d, ellipsoid(M, (0, JAW[0], JAW[1]), tuple(JAW[2:])), 0.050)
    return smin(d, ellipsoid(M, (0, CHIN[0], CHIN[1]), tuple(CHIN[2:])), 0.050)


EAR_C, EAR_R = np.array([0.1318, 1.2010, -0.0030]), np.array([0.0165, 0.0435, 0.0400])


def ear_f(M):
    """The plane of the ear leaves the head towards the back, its bowl looks forward and outward."""
    Re = rot(0, -46, -16)
    n, t = Re[:, 0], Re[:, 2]                                                                      # out of the bowl; along the ear towards the face
    e = ellipsoid(M, EAR_C, EAR_R, Re)
    e = smin(e, ellipsoid(M, EAR_C + [0, -0.0320, 0] + t * 0.0100, (0.0130, 0.0165, 0.0190), Re), 0.014)
    e = smax(e, -ellipsoid(M, EAR_C + [0, 0.0050, 0] + n * 0.0110 + t * 0.0070, (0.0105, 0.0205, 0.0175), Re), 0.010)
    return smin(e, ellipsoid(M, EAR_C + [0, -0.0120, 0] + t * 0.0300, (0.0095, 0.0120, 0.0100), Re), 0.010)


def face_f(P, whole=False):
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, tuple(CHEEK[:3]), tuple(CHEEK[3:])), 0.045)                          # cheeks lifted by the smile
    d = smax(d, -ellipsoid(M, EYE + [0.0030, 0.001, 0.0430], (0.0390, 0.0430, 0.0290)), 0.030)      # soft eye sockets
    d = smin(d, ellipsoid(M, (0.053, 1.2190, 0.1275), (0.0320, 0.0100, 0.0120)), 0.034)          # smiling lower lid
    d = smin(d, cone(M, (0, 1.216, 0.133), (0, 1.200, 0.143), 0.003, 0.007), 0.026)              # nose
    d = smin(d, ellipsoid(P, (0.0020, NOSE[0], NOSE[1]), tuple(NOSE[2:])), 0.019)
    ym, full = smile(P[:, 0])
    s, front = d, P[:, 2] > 0.05
    a, deep = gape(P[:, 0])
    low = np.hypot((P[:, 1] - ym + a + 0.0095) * 0.55, s + 0.004) - 0.0066 * full + 0.020 * step(0.95, 0.20, full)
    d = smin(d, np.where(front, low, 1), 0.014)                                                  # lower lip and the shade below it
    if whole:
        return d
    slot = smax(np.abs(P[:, 1] - ym) * 0.92 - a, -s - deep, 0.003)
    slot = slot + 0.030 * step(0.96, 1.06, np.abs(P[:, 0]) / MW)
    return np.where(front, smax(d, -slot, 0.0034), d)


def head_f(P):
    return smin(face_f(P), ear_f(mirror(P)), 0.012)


SHO = [0.0300, 1.0133, -0.0080, 0.0959, 0.9907, -0.0030, 0.0380, 0.0570]                            # shoulder line: inner point, outer point, radii


TORSO = [1.18, 0.0920, 0.0900, 0.0030]                                                               # width against depth, radius at the chest and at the waist, shift to the front


def torso(P):
    M = mirror(P)
    S = M / np.array([TORSO[0], 1.0, 1.0], F32)
    d = cone(S, (0, 0.940, TORSO[3] - 0.004), (0, 0.735, TORSO[3] + 0.004), TORSO[1], TORSO[2])
    return smin(d, cone(M, tuple(SHO[:3]), tuple(SHO[3:6]), SHO[6], SHO[7]), 0.050)


STRAP_Y = [0.900, 0.930, 0.948, 0.970, 1.000, 1.028, 1.054, 1.080]
STRAP_X = ([0.0675, 0.0680, 0.0692, 0.0739, 0.0805, 0.0870, 0.0885, 0.0885], [0.0800, 0.0800, 0.0795, 0.0750, 0.0640, 0.0520, 0.0490, 0.0490])      # near and far side
STRAP_W = 0.0180


def strap_x(P):
    """Distance of the straps from the middle, in front and behind."""
    y, z, near = P[:, 1], P[:, 2], P[:, 0] < 0
    f = np.where(near, np.interp(y, STRAP_Y, STRAP_X[0]), np.interp(y, STRAP_Y, STRAP_X[1])).astype(F32)
    b = np.where(near, 0.0840, 0.0580) - np.where(near, 0.062, 0.036) * step(1.02, 0.86, y)
    return lerp(b, f, step(-0.034, 0.018, z)).astype(F32)


def collar(P):
    """Positive where the shirt has ended: between the straps in front, at the neck behind."""
    front = smin(P[:, 1] - 0.932, strap_x(P) - 0.002 - np.abs(P[:, 0]), 0.012)
    return lerp((P[:, 1] - 1.068) * 0.75, front, step(-0.030, 0.030, P[:, 2]))


NECK = [0.0540, 0.0500]


def throat_f(P):
    d = smin(cone(P, (0, 0.995, -0.012), (0, 1.135, -0.002), NECK[0], NECK[1]), torso(P) + 0.0050, 0.036)
    return smax(d, np.maximum(0.905 - P[:, 1], np.abs(P[:, 0]) - 0.104), 0.010)


SL_A, SL_M, SL_B = np.array([0.0980, 0.9800, -0.002]), np.array([0.1416, 0.9461, 0.0005]), np.array([0.2127, 0.8409, 0.0])      # sleeve: at the neck, on the shoulder, at the hem
SL_R = [0.0459, 0.0515, 0.0440]
SL_D = unit([0.1130, -0.1150, 0.0020])


def shirt_f(P):
    M = mirror(P)
    d = torso(P)
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    d = smin(d, smin(cone(M, SL_A, SL_M, SL_R[0], SL_R[1]), cone(M, SL_M, SL_B + SL_D * 0.03, SL_R[1], SL_R[2]), 0.020), 0.036) + folds(P) * step(1.050, 1.000, P[:, 1])
    d = smax(d, np.where(M[:, 0] > 0.15, along, -1), 0.006)
    d = smax(d, -cone(M, SL_B + SL_D * 0.018, SL_B + SL_D * 0.08, 0.0415, 0.0460), 0.005)           # hollow only as deep as one can look in
    d = smin(d, ring(M, SL_B - SL_D * 0.007, SL_D, 0.0500, 0.0066, 1.7), 0.005)                    # hem of the sleeve
    d = smin(d, cone(M, (0, 1.020, -0.010), (0, 1.078, -0.010), 0.0690, 0.0620) + 0.050 * step(-0.045, 0.012, P[:, 2]), 0.030)          # the collar only stands up behind
    up = collar(P)
    s = d
    d = smax(d, up, 0.005)
    d = smin(d, smax(np.hypot(up + 0.002, s + 0.0005) - 0.0068, np.abs(M[:, 0]) - 0.100, 0.012), 0.005)
    return smax(d, 0.715 - P[:, 1], 0.01)


FRECKLES = [(-0.0440, 1.2050, 0.0016), (-0.0550, 1.1995, 0.0013), (-0.0630, 1.2070, 0.0016), (0.0440, 1.2040, 0.0014), (0.0550, 1.2075, 0.0016), (0.0630, 1.2000, 0.0013)]


def head_paint(P, N):
    """Peach skin that turns orange towards jaw and hair, red cheeks and ears, a warm line for the smile."""
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.014 * fbm(P, 24, 2, 3)[:, None])
    c = mix(c, hexc('f6b184'), 0.55 * gauss(M, (0.030, 1.290, 0.150), (0.060, 0.040, 0.060)))      # forehead
    c = mix(c, hexc('d5743f'), 0.36 * step(1.152, 1.092, P[:, 1]))                                  # jaw
    c = mix(c, hexc('d0703c'), 0.40 * step(0.026, 0.002, front_f(P)) * step(1.11, 1.16, P[:, 1]))   # shade of the hair on the skin
    c = mix(c, BLUSH, np.where(P[:, 0] < 0, 0.42, 0.12) * gauss(M, (0.083, 1.1890, 0.112), (0.036, 0.026, 0.055)))
    c = mix(c, hexc('f9bd92'), 0.55 * gauss(M, (0.060, 1.2090, 0.135), (0.026, 0.011, 0.040)))      # light on the cheek below the eye
    c = mix(c, hexc('e2693f'), 0.34 * gauss(M, (0.0, 1.1750, 0.160), (0.030, 0.0080, 0.026)))        # under the tip of the nose
    c = mix(c, hexc('fcc8a0'), 0.70 * gauss(P, (0.000, 1.1930, 0.172), (0.022, 0.0115, 0.022)))     # light on the nose
    c = mix(c, hexc('f3cf9c'), 0.60 * gauss(P, (-0.0900, 1.2540, 0.1010), (0.0120, 0.0150, 0.0200)))   # light at the outer corner of the near eye
    e = ear_f(M)
    c = mix(c, hexc('f8d29a'), 0.55 * step(0.006, -0.002, e) * step(0.140, 0.155, M[:, 0]) * step(1.196, 1.222, P[:, 1]))
    c = mix(c, hexc('c8602a'), 0.62 * step(0.006, -0.002, e) * step(0.140, 0.155, M[:, 0]))
    c = mix(c, hexc('b25428'), 0.70 * step(1.088, 1.048, P[:, 1]))
    c = mix(c, hexc('c9713f'), 0.42 * gauss(M, (0.056, 1.298, 0.135), (0.040, 0.013, 0.05)))        # upper lid
    ym, full = smile(P[:, 0])
    v, front = P[:, 1] - ym, step(0.06, 0.09, P[:, 2])
    a = gape(P[:, 0])[0]
    lip = np.abs(v) - a                                                                            # distance from the edge of the lips
    c = mix(c, hexc('d57440'), 0.62 * front * np.exp(-(np.maximum(lip, 0) / 0.0100) ** 2) * step(1.16, 0.72, M[:, 0] / MW))
    c = mix(c, hexc('f3a27c'), 0.50 * front * np.exp(-((v + a + 0.0095) / 0.0042) ** 2 - (P[:, 0] / 0.026) ** 2))
    c = mix(c, hexc('c4552c'), 0.40 * front * np.exp(-((v + a + 0.0205) / 0.0048) ** 2 - (P[:, 0] / 0.028) ** 2))
    c = mix(c, hexc('b4582f'), 0.55 * front * np.exp(-(np.maximum(lip, 0) / 0.0030) ** 2) * step(MW + 0.006, MW - 0.008, M[:, 0]))
    deep = -face_f(P, True)
    c = mix(c, hexc('5c1c16'), front * step(0.0012, 0.0040, deep) * step(0.0022, 0.0002, lip) * step(MW * 0.98, MW * 0.70, M[:, 0]))
    c = mix(c, hexc('c0594a'), 0.85 * front * step(0.0045, 0.0070, deep) * step(-0.0024, -0.0036, v) * step(MW * 0.62, MW * 0.40, M[:, 0]))                                      # tongue
    c = mix(c, hexc('c25c33'), 0.40 * gauss(M, (MW + 0.0045, 1.1885, 0.120), (0.0090, 0.0090, 0.03)))
    fr = np.zeros(len(P), F32)
    for fx, fy, r in FRECKLES:
        fr = np.maximum(fr, step(r + 0.0007, r - 0.0007, np.hypot(P[:, 0] - fx, P[:, 1] - fy)) * (P[:, 2] > 0.05))
    return mix(c, hexc('bd6236'), 0.40 * fr)


def hp(az, el, lift=0.0):
    """Point on the head in direction (az from the front towards +x, el upwards), lift above the skin."""
    a, e = np.radians([az, el])
    return ray(skull, HC, [np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], lift, 0.3)


def outward(c):
    return unit(np.asarray(c) - HC)


# ---- hair on the head: combed back to the ponytail
AX = unit(PONY - np.array([0.0, 1.283, -0.012]))
E1 = np.array([1.0, 0, 0])
E2 = np.cross(AX, E1)


def comb(P):
    """Angle round the ponytail and distance from it on the head."""
    q = P - np.array([0.0, 1.283, -0.012], F32)
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    return np.arctan2(q @ E1.astype(F32), q @ E2.astype(F32)), np.arccos(np.clip(q @ AX.astype(F32), -1, 1))


def comb_noise(P, R, seed, along=0.9):
    a, t = comb(P)
    a = a + 0.10 * np.sin(t * 3.1)
    return noise(np.stack([np.cos(a) * R, np.sin(a) * R, t * along], 1), 1.0, seed)


HY = [1.02, 1.08, 1.12, 1.16, 1.20, 1.235, 1.28, 1.33, 1.37, 1.40, 1.44]
HZ = [-0.110, -0.092, -0.074, -0.056, -0.034, 0.000, 0.030, 0.055, 0.070, 0.080, 0.090]


# where the swept hair of the front ends towards the back, by height
FY, FZ = [1.16, 1.235, 1.28, 1.33, 1.37, 1.41, 1.45, 1.48], [-0.075, -0.026, -0.006, 0.000, -0.010, -0.030, -0.055, -0.070]


def clumps(s, seed):
    """Broad locks side by side along the number s, each lying on its neighbour: a short rounded edge, then a long gentle slope. Returns the height 0..1 and the lock's own number 0..1."""
    i = np.floor(s)
    f = s - i
    h = np.modf(np.abs(np.sin(i * 12.9898 + seed * 78.233) * 43758.5453))[0].astype(F32)
    return step(0.0, 0.34 + 0.12 * h, f) * (1 - f ** 2.6) ** 0.9, h


def turn_about(P, axis, start):
    """Angle from the axis and the way round it, from the direction start."""
    q = P - HC.astype(F32)
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    a = unit(axis)
    x = unit(np.asarray(start) - a * np.dot(start, a))
    y = np.cross(a, x)
    return np.arccos(np.clip(q @ a.astype(F32), -1, 1)), np.arctan2(q @ y.astype(F32), q @ x.astype(F32))


# The hair in front is swept from a parting above the far eye. Its strands run in circles round a point on the cheek, traced from the painting.
PART = 0.036
SWEEP = ((np.array([0.466, -0.441, 0.767]), 1, 74.0, [(-0.4, 5.0), (0.05, 0.5), (0.28, -2.5), (0.55, -5.5), (0.72, -5.0), (0.88, -1.5), (1.04, 2.0), (1.23, 4.0), (1.45, 3.5), (1.60, 2.0), (2.2, 5.0)]),
         (np.array([-0.680, -0.391, 0.619]), -1, 95.5, [(-0.4, 1.0), (0.05, 0.3), (0.19, 1.4), (0.34, 0.8), (0.53, -0.4), (0.70, -2.0), (0.90, -3.0), (1.20, 0.0), (1.8, 6.0)]))
TOP_ = np.array([PART, 1.391, 0.101]) - HC


def swept(P, k):
    """Distance to the hair on one side of the parting, its locks, fine strands, the way along them and the distance from the hairline (positive in the hair)."""
    axis, side, r0, table = SWEEP[k]
    th, al = turn_about(P, axis, TOP_)
    al = al * side
    base = np.radians(r0 + np.interp(al, [a for a, _ in table], [b for _, b in table])).astype(F32)
    R = np.linalg.norm(P - HC.astype(F32), axis=1)
    s = (th - np.radians(r0)) * 0.165 / (0.0350 if k == 0 else 0.0330) + (0.62 if k == 0 else 0.45) * al + 0.16 * np.sin(al * 2.6 + 1.0)
    big, own = clumps(s, 3 + k)
    fine = s * 0.0350 / 0.0046
    tip = np.where(big > 0, big, 0) ** 1.6
    rough = 0.0165 if k else lerp(0.0040, 0.0140, step(0.95, 1.25, al))                            # the hairline over the brow is even, beside the face it runs out in tips
    edge = (th - base) * R + rough * (tip - 0.45) + 0.004 * (own - 0.5) * (rough / 0.0165) * step(0.0, 0.35, big)
    return th, al, big, own, fine, edge.astype(F32)


def cap_edge(P):
    """Distance from the hairline over the face, negative on the skin."""
    a, b = swept(P, 0)[5], swept(P, 1)[5]
    return np.where(P[:, 0] < PART, a, b)


def full_side(P):
    """The hair on the far side of the parting is fuller: extra thickness, from nothing at the parting to the side of the head."""
    x, y = P[:, 0], P[:, 1]
    return 0.0150 * step(0.020, 0.115, x) * step(1.236, 1.285, y) + 0.0050 * step(1.345, 1.400, y) * step(-0.080, 0.020, x) + 0.0040 * step(0.060, 0.110, x) * step(1.270, 1.300, y) * step(1.395, 1.350, y)


def front_f(P, sheet=False):
    s = skull(P)
    out_ = np.full(len(P), 0.05, F32)
    near = np.flatnonzero(s < 0.075)
    q, s = P[near], s[near]
    d = None
    back = q[:, 2] - np.interp(q[:, 1], FY, FZ).astype(F32) + 0.040 * step(0.030, 0.100, q[:, 0])      # the swept hair ends beside the head, behind it the hair is drawn to the tail; on the far side it reaches further round
    thin = 0.22 + 0.78 * step(0.004, 0.056, back)
    low = np.interp(q[:, 2], [-0.10, -0.04, 0.045, 0.075, 0.095, 0.110, 0.13], [1.300, 1.258, 1.250, 1.247, 1.232, 1.216, 1.200]).astype(F32)          # above the near ear the locks go back
    low = np.where(q[:, 0] > 0, np.interp(q[:, 2], [-0.10, -0.04, 0.02, 0.05, 0.08, 0.12], [1.300, 1.262, 1.246, 1.250, 1.264, 1.292]).astype(F32), low)      # on the far side it ends beside the eye
    for k in (0, 1):
        th, al, big, own, fine, edge = swept(q, k)
        h = 0.0250 + (0.0026 * big + 0.0018 * (own - 0.5) * step(0.0, 0.35, big)) * (1 - 0.85 * step(0.045, 0.085, q[:, 0])) + full_side(q)
        h = h * thin * ((0.30 + 0.70 * step(0.0, 0.026, edge)) * (0.45 + 0.55 * step(0.0, 0.040, q[:, 1] - low)) if k else (0.20 + 0.80 * step(0.0, 0.034, edge)) * (0.24 + 0.76 * step(0.0, 0.050, q[:, 1] - low))) - 0.0032 * np.exp(-((q[:, 0] - PART) / 0.0070) ** 2) * step(0.0, 0.04, q[:, 1] - 1.36) * step(1.440, 1.405, q[:, 1])
        e = (s - h) * 0.80
        e = smax(e, -edge * 0.85, 0.007)
        e = smax(e, (q[:, 0] - PART) * (1 if k == 0 else -1) - 0.040 * step(1.392, 1.428, q[:, 1]), 0.0045)
        d = e if d is None else smin(d, e, 0.0060)
    d = smax(d, (low - q[:, 1]) * 0.8, 0.012)
    d = smax(d, -back * 0.8, 0.004)
    out_[near] = d if sheet else tuft_f(q, d)
    return out_


NAPE = [([[-0.1133, 1.2045, -0.1557], [-0.1143, 1.1469, -0.1379], [-0.1086, 1.0892, -0.1165], [-0.1018, 1.0412, -0.0974], [-0.1030, 0.9980, -0.0843]], [0.0110, 0.0165, 0.0175, 0.0135, 0.0040]),
        ([[-0.0899, 1.1998, -0.1414], [-0.0880, 1.1470, -0.1235], [-0.0817, 1.0942, -0.1033], [-0.0764, 1.0510, -0.0866], [-0.0764, 1.0173, -0.0759]], [0.0110, 0.0160, 0.0165, 0.0125, 0.0040]),
        ([[-0.0633, 1.1855, -0.1223], [-0.0580, 1.1423, -0.1056], [-0.0518, 1.0991, -0.0884], [-0.0474, 1.0655, -0.0753], [-0.0483, 1.0319, -0.0651]], [0.0100, 0.0135, 0.0135, 0.0100, 0.0040])]


CAM_H = unit([-0.463, 0.269, 0.845])                                                                 # on the head: towards the camera of the key picture


def nape_f(P):
    """The dark hair behind the near ear, down to the shoulder."""
    d = strands_f(BEHIND, P, 0.0022)
    for c, r in NAPE:                                                                                # a closed ground under the single locks
        d = smin(d, tube(P, np.asarray(c) - CAM_H * 0.0070, np.asarray(r) * 0.80, 0.012), 0.0060)
    return d


def cap_f(P):
    s = skull(P)
    big, own, fine, r = combed(P)
    d = s - 0.0205 - (0.0022 * big + 0.0014 * (own - 0.5) * step(0.0, 0.35, big)) * (1 - 0.85 * step(0.060, 0.100, P[:, 0]) * step(-0.060, -0.020, P[:, 2])) - full_side(P)
    edge = P[:, 2] - np.interp(P[:, 1], HY, HZ).astype(F32) - 0.008 * noise(P * np.array([16, 26, 16], F32), 1.0, 25)
    d = smax(d, edge * 0.85, 0.018)
    d = d + 0.0055 * step(0.0050, -0.0040, front_f(P))                                              # stays well below the swept hair where that covers it
    return smin(smax(d, 1.075 - P[:, 1], 0.020), nape_f(P), 0.0120)


def combed(P):
    """Locks of the hair that is drawn back to the tail: height, own number, fine strands, way along."""
    a, r = comb(P)
    s = np.mod(a / (2 * np.pi) * 20 + 0.18 * np.sin(r * 3.0), 20)
    big, own = clumps(s, 11)
    return big, own, s * 8.0, r


def hair_colours(P, N, big, fine, own, along, much=0.36):
    """Copper hair, combed and soft: strands only a little lighter or darker than the rest. The run of light over the whole head comes with the measured touches."""
    n = noise(np.stack([fine * 0.55 + own * 37, along * 1.5, own * 11], 1).astype(F32), 1.0, 31)
    m = noise(np.stack([fine * 1.5, along * 2.4, own * 5 + 3], 1).astype(F32), 1.0, 32)
    c = col(P, HAIR) * (1 + 0.05 * fbm(P, 9, 2, 24)[:, None])
    c = mix(c, HAIR_L, much * 0.50 * step(0.45, 1.0, big + 0.22 * n))
    c = mix(c, HAIR_D, much * 0.62 * step(0.42, 0.0, big))
    c = mix(c, HAIR_L, much * 0.60 * step(0.20, 0.70, n) * step(0.10, 0.5, big))
    c = mix(c, HAIR_D, much * 0.50 * step(-0.20, -0.70, n))
    return c * (1 + 0.09 * m)[:, None] * (0.95 + 0.10 * own)[:, None]


def front_paint(P, N):
    c = np.zeros((len(P), 3), F32)
    L = P[:, 0] < PART
    for k, m in ((0, L), (1, ~L)):
        if m.any():
            th, al, big, own, fine, edge = swept(P[m], k)
            q = hair_colours(P[m], N[m], big, fine, own, al)
            c[m] = mix(q, HAIR_D, 0.26 * step(0.012, 0.001, edge))
    c = mix(c, HAIR_D, 0.38 * np.exp(-((P[:, 0] - PART) / 0.0060) ** 2) * step(1.36, 1.39, P[:, 1]) * step(1.435, 1.405, P[:, 1]))
    k = step(-0.0010, 0.0050, front_f(P, True) - np.stack([q.at(P) for q in TUFT]).min(0))
    c = c * (1 - k[:, None]) + strands_paint(TUFT, P, N) * k[:, None]
    c = mix(c, hexc('d07a40'), 0.70 * np.maximum(gauss(P, (-0.1057, 1.2870, 0.1000), (0.0130, 0.0150, 0.025)), gauss(P, (-0.1170, 1.2570, 0.0900), (0.0110, 0.0150, 0.025))))
    lit = gauss(P, (-0.080, 1.405, 0.030), (0.060, 0.045, 0.080))
    c = mix(c, hexc('f3c090'), 0.60 * lit)
    return far_side(P, hair_tone(P, c, (0.80, 0.66, 0.60), 1.200, 1.370, 0.0))


def cap_paint(P, N):
    big, own, fine, r = combed(P)
    c = hair_colours(P, N, big, fine, own, r)
    c = mix(c, HAIR_D, 0.30 * step(1.17, 1.09, P[:, 1]))
    k = step(0.008, 0.001, nape_f(P)) * step(1.215, 1.165, P[:, 1])
    seen = step(-0.45, 0.10, N @ CAM_H.astype(F32))[:, None]
    c = mix(c, strands_paint(BEHIND, P, N) * (np.array([0.42, 0.56, 0.95], F32) * seen + np.array([0.86, 0.84, 0.88], F32) * (1 - seen)), 0.96 * k)
    c = mix(c, HAIR_D, 0.45 * step(0.075, 0.035, np.linalg.norm(P - PONY.astype(F32), axis=1)))
    c = mix(c, hexc('f3c090'), 0.60 * gauss(P, (-0.080, 1.405, 0.030), (0.060, 0.045, 0.080)))          # the light of the front hair runs on over the cap
    return far_side(P, hair_tone(P, c, (0.80, 0.66, 0.62), 1.180, 1.375, 0.0))


def on(*pts):
    return [hp(*p) if len(p) == 3 else np.asarray(p[0], float) for p in pts]


TUFT = [                                                                # one wavy tuft from the parting over the near brow to the ear, traced from the painting: its locks grow out of the swept hair
    Lock([[0.0448, 1.4120, 0.0792], [0.0225, 1.3939, 0.1223], [0.0001, 1.3730, 0.1417], [-0.0170, 1.3525, 0.1467], [-0.0216, 1.3296, 0.1463]], [0.0059, 0.0123, 0.0138, 0.0108, 0.0027], [0.0045, 0.0080, 0.0085, 0.0062, 0.0020], outward, 20, 40),  # over the inner end of the brow
    Lock([[0.0397, 1.4208, 0.0670], [0.0010, 1.4064, 0.1134], [-0.0267, 1.3835, 0.1338], [-0.0442, 1.3559, 0.1405], [-0.0426, 1.3228, 0.1438]], [0.0059, 0.0123, 0.0142, 0.0118, 0.0027], [0.0045, 0.0080, 0.0085, 0.0062, 0.0020], outward, 20, 41),
    Lock([[0.0226, 1.4263, 0.0633], [-0.0237, 1.4119, 0.1065], [-0.0550, 1.3866, 0.1253], [-0.0708, 1.3541, 0.1328], [-0.0655, 1.3157, 0.1384]], [0.0064, 0.0138, 0.0162, 0.0133, 0.0027], [0.0045, 0.0080, 0.0085, 0.0062, 0.0020], outward, 20, 42),
    Lock([[-0.0025, 1.4298, 0.0594], [-0.0523, 1.4120, 0.0925], [-0.0811, 1.3837, 0.1080], [-0.0950, 1.3463, 0.1171], [-0.0889, 1.3001, 0.1277]], [0.0064, 0.0138, 0.0162, 0.0133, 0.0027], [0.0045, 0.0080, 0.0085, 0.0062, 0.0020], outward, 20, 43),
    Lock([[-0.0325, 1.4285, 0.0543], [-0.0838, 1.4053, 0.0823], [-0.1112, 1.3697, 0.0991], [-0.1220, 1.3222, 0.1068], [-0.1129, 1.2685, 0.1148]], [0.0064, 0.0138, 0.0162, 0.0133, 0.0027], [0.0045, 0.0080, 0.0085, 0.0062, 0.0020], outward, 20, 44),
    Lock([[-0.1041, 1.3888, 0.0568], [-0.1383, 1.3432, 0.0693], [-0.1522, 1.2956, 0.0556], [-0.1521, 1.2586, 0.0360], [-0.1452, 1.2302, 0.0298]], [0.0069, 0.0167, 0.0226, 0.0192, 0.0049], [0.0045, 0.0080, 0.0080, 0.0062, 0.0020], outward, 20, 45),  # over the top of the near ear
    Lock([[-0.0783, 1.4073, 0.0599], [-0.1241, 1.3632, 0.0794], [-0.1403, 1.3058, 0.0842], [-0.1363, 1.2554, 0.0771], [-0.1252, 1.2226, 0.0574], [-0.1211, 1.1929, 0.0401]], [0.0069, 0.0157, 0.0236, 0.0230, 0.0175, 0.0045], [0.0045, 0.0080, 0.0080, 0.0068, 0.0058, 0.0034], outward, 20, 46),  # in front of the near ear
]


def tuft_f(P, d):
    """The swept hair d with the locks of the tuft: grown together at the root, free at the tip."""
    for q in TUFT:
        e, x, y = q.at(P, True)
        d = smin(d, e, lerp(0.0150, 0.0050, step(0.10, 0.70, y)))
    return d


STRAND = [[-0.1284, 1.2333, 0.0626], [-0.1247, 1.2040, 0.0477], [-0.1253, 1.1747, 0.0315], [-0.1377, 1.1371, 0.0408], [-0.1502, 1.0942, 0.0476], [-0.1542, 1.0538, 0.0583]]     # thin and loose before the near ear
CURL_F = [[0.1464, 1.3913, -0.0035], [0.1613, 1.3555, 0.0161], [0.1700, 1.3221, 0.0315], [0.1788, 1.2958, 0.0447], [0.1818, 1.2719, 0.0540], [0.1738, 1.2508, 0.0563], [0.1609, 1.2383, 0.0532]]      # beside the far temple
FRINGE = []                                                             # filled below, when the bundles are known


def hair_tone(P, c, dark, lo, hi, pale):
    k = step(lo, hi, P[:, 1])[:, None]
    c = c * (np.asarray(dark, F32) * (1 - k) + k)
    return mix(c, hexc('efc090'), np.broadcast_to(np.asarray(pale, F32), len(P)))


def far_side(P, c):
    """The hair on the far side lies in the shade of the head: browner, as painted."""
    k = step(0.075, 0.140, P[:, 0]) * step(1.440, 1.370, P[:, 1])
    return c * (1 - k[:, None] * np.array([0.30, 0.20, -0.30], F32))


def fringe_f(P):
    return strands_f(FRINGE, P, 0.0026)


def fringe_paint(P, N):
    c = strands_paint(FRINGE, P, N)
    a = step(1.055, 1.125, P[:, 1])[:, None]
    c = np.where(P[:, :1] < 0, c * (np.array([0.60, 0.61, 0.69], F32) * (1 - a) + np.array([0.87, 0.91, 1.0], F32) * a), c)       # the near strand is darker towards its end
    c = mix(c, hexc('ae5420'), 0.85 * step(1.150, 1.190, P[:, 1]) * (P[:, 0] < 0))                    # and leaves the lock before the ear in its colour
    return hair_tone(P, c, (0.84, 0.70, 0.66), 1.235, 1.375, 0.26 * step(1.365, 1.430, P[:, 1]) * step(0.3, 0.9, N[:, 1] - 0.35 * N[:, 0]))


# ---- ponytail: a core and strands round it, some leave it with a curl


TC = np.array([[0.0161, 1.4737, -0.1849], [0.0129, 1.4722, -0.2299], [0.0097, 1.4506, -0.2756], [0.0107, 1.4131, -0.3113], [0.0189, 1.3683, -0.3348], [0.025, 1.3133, -0.3367], [0.03, 1.2554, -0.3247], [0.0289, 1.2018, -0.3181], [0.0271, 1.1524, -0.3098], [0.0257, 1.1036, -0.299], [0.0285, 1.0605, -0.2861], [0.0318, 1.0236, -0.2693], [0.0326, 0.9912, -0.2554], [0.0289, 0.9596, -0.2482]])
TR = np.array([0.0252, 0.0383, 0.0484, 0.0524, 0.0605, 0.0625, 0.0605, 0.063, 0.0706, 0.0756, 0.0736, 0.0635, 0.0474, 0.0282])
CURL = [                                                               # centre lines and half widths of the ends that leave the mass, traced from the painting
    ([[0.0164, 1.4894, -0.2305], [0.0117, 1.472, -0.2759], [0.0085, 1.4452, -0.3157], [0.0028, 1.4187, -0.3545], [0.0055, 1.3891, -0.3897], [-0.0046, 1.36, -0.408], [-0.006, 1.3294, -0.4168], [-0.0019, 1.3023, -0.4175]],
     [0.0161, 0.0197, 0.0197, 0.0187, 0.0151, 0.0116, 0.0076, 0.003]),                                            # crest
    ([[0.0286, 1.3476, -0.3154], [0.02, 1.3105, -0.3509], [0.0059, 1.2776, -0.3854], [-0.0033, 1.2454, -0.4134], [-0.0046, 1.2138, -0.4327], [-0.0091, 1.1854, -0.4378], [-0.0098, 1.1592, -0.4317], [-0.0076, 1.1437, -0.4207]],
     [0.0171, 0.0222, 0.0202, 0.0156, 0.0136, 0.0111, 0.0076, 0.003]),                                            # upper
    ([[0.0269, 1.2491, -0.3357], [0.0196, 1.2036, -0.3483], [0.0112, 1.1646, -0.3652], [0.0019, 1.1305, -0.3831], [-0.0052, 1.0997, -0.3966], [-0.0102, 1.071, -0.3992], [-0.0082, 1.0465, -0.3902], [-0.0047, 1.0324, -0.3779]],
     [0.0171, 0.0217, 0.0197, 0.0161, 0.0136, 0.0106, 0.0071, 0.003]),                                            # middle
    ([[0.0383, 1.0779, -0.2612], [0.0323, 1.034, -0.2695], [0.0237, 0.9957, -0.2837], [0.0145, 0.9629, -0.3003], [0.0048, 0.9354, -0.3135], [-0.0029, 0.9109, -0.3193], [-0.0079, 0.8879, -0.3166], [-0.009, 0.8771, -0.3109]],
     [0.0182, 0.0232, 0.0217, 0.0177, 0.0141, 0.0101, 0.0066, 0.003]),                                            # low
    ([[0.0413, 1.05, -0.2495], [0.0353, 1.0052, -0.2519], [0.0283, 0.9678, -0.2557], [0.0212, 0.9368, -0.2556], [0.0167, 0.9145, -0.2521], [0.014, 0.8938, -0.243], [0.0135, 0.883, -0.2354]],
     [0.0192, 0.0222, 0.0177, 0.0126, 0.0091, 0.0061, 0.003]),                                            # end
    ([[0.0499, 1.0661, -0.2294], [0.0458, 1.0226, -0.2272], [0.0389, 0.9876, -0.2318], [0.0314, 0.9575, -0.2374], [0.0246, 0.9334, -0.2403]],
     [0.0171, 0.0212, 0.0166, 0.0101, 0.003]),                                            # inner
    ([[0.0164, 1.4894, -0.2305], [0.0226, 1.5058, -0.2049], [0.028, 1.5115, -0.1778], [0.0325, 1.5042, -0.1571], [0.0305, 1.4896, -0.1421]],
     [0.0121, 0.0136, 0.0126, 0.0096, 0.0035]),                                            # tuft
]
CAM_T, OUT_T = unit([-0.937, 0.233, 0.260]), unit([-0.36, -0.26, -0.90])                             # at the tail: towards the camera of the key picture, and its outer side


def bundle(C, W, seed, cam=None, tone=None):
    """An end of the tail: three thin strands that lie together at first and part towards their tips, each of its own length."""
    n = 40
    cam = CAM_T if cam is None else cam
    c, w = smooth_line(C, n), np.maximum(smooth_line(np.asarray(W, float)[:, None], n)[:, 0], 0.0010)
    d = np.gradient(c, axis=0)
    a = np.cross(d, cam)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    g, out_ = np.linspace(0, 1, n), []
    for k, (o, end, near) in enumerate(((-0.52, 0.90, -0.25), (0.02, 1.0, 0.30), (0.52, 0.83, -0.10))):
        u = np.linspace(0, 1, 12)
        t = u * end
        at = lambda V: np.stack([np.interp(t, g, V[:, i]) for i in range(3)], 1)
        ww = np.interp(t, g, w)
        P = at(c) + at(a) * (o * ww * (1 + 0.35 * u ** 2))[:, None] + cam * (near * ww)[:, None]
        h = ww * 0.66 * np.interp(u, [0, 0.55, 0.80, 1], [1, 1, 0.80, 0.34])
        out_.append(Lock(P, h, np.maximum(h * 0.80, 0.0018), cam, 24, seed + k, tone))
    return out_


TAIL_N, TAIL_TW = 7, 0.42                                               # locks round the tail and how far they wind along it


def tail_place(P):
    """Nearest place on the tail's axis: distance, thickness there, lock number and the way along."""
    C, R = smooth_line(TC, 49).astype(F32), smooth_line(TR[:, None], 49)[:, 0].astype(F32)
    best, t = np.full(len(P), 9.0, F32), np.zeros(len(P), F32)
    for k in range(48):
        D = C[k + 1] - C[k]
        f = np.clip(((P - C[k]) @ D) / (D @ D), 0, 1)
        e = ((P - C[k] - f[:, None] * D) ** 2).sum(1)
        m = e < best
        best[m], t[m] = e[m], (k + f[m]) / 48
    g = np.linspace(0, 1, 49)
    c = np.stack([np.interp(t, g, C[:, i]) for i in range(3)], 1).astype(F32)
    T = np.gradient(C, axis=0)
    T = np.stack([np.interp(t, g, T[:, i]) for i in range(3)], 1)
    T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    X = np.array([1.0, 0, 0]) - T * T[:, :1]
    X = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)
    Y = np.cross(T, X)
    o = P - c
    a = np.arctan2((o * Y).sum(1), (o * X).sum(1)) / (2 * np.pi)
    s = a * TAIL_N + TAIL_TW * TAIL_N * t + 0.42 * np.sin(2 * np.pi * 1.25 * t + 0.6) + 0.10 * np.sin(2 * np.pi * 3.1 * t)
    return np.sqrt(best), np.interp(t, g, R).astype(F32), np.mod(s, TAIL_N).astype(F32), t


ROOT = np.array([[0.0040, 1.4520, -0.1860], [-0.0105, 1.4320, -0.2000], [-0.0212, 1.4086, -0.2115], [-0.0387, 1.3649, -0.2290], [-0.0553, 1.3153, -0.2395], [-0.0530, 1.2550, -0.2440], [-0.0573, 1.1823, -0.2139], [-0.0612, 1.1464, -0.1958]])


ROOT_R = np.array([0.0100, 0.0200, 0.0260, 0.0280, 0.0260, 0.0235, 0.0200, 0.0110])
ROOTS = bundle(ROOT, ROOT_R * 1.10, 70) + bundle(ROOT[1:-1] + CAM_T * 0.0030, ROOT_R[1:-1] * 0.80, 74)


def root_f(P):
    """The dark hair between the tail and the head, as painted: it hangs from the tie behind the near ear."""
    return smin(strands_f(ROOTS, P, 0.0022), tube(P, ROOT - CAM_T * 0.0070, ROOT_R * 0.84, 0.014), 0.0060)


def tail_mass(P):
    """The closed mass of the tail: seven broad soft locks side by side, with finer ones on them."""
    r, R, s, t = tail_place(P)
    f = s - np.floor(s)
    fine = 0.5 + 0.5 * np.cos(2 * np.pi * (3 * s + 0.8 * np.sin(2 * np.pi * 1.3 * t)))
    return (r - R * (0.915 + 0.085 * (1 - np.abs(2 * f - 1) ** 2.4)) - 0.0016 * fine) * 0.85


BEHIND = [q for k, (c, w) in enumerate(NAPE) for q in bundle(c, w, 80 + 3 * k, CAM_H)]
FRINGE += bundle(STRAND, [0.0062, 0.0080, 0.0088, 0.0105, 0.0100, 0.0050], 24, CAM_H, ('8a6038', 0.80)) + bundle(CURL_F, [0.0110, 0.0150, 0.0175, 0.0185, 0.0165, 0.0120, 0.0040], 9, CAM_H, ('8a4f28', 0.60))
TAIL = [q for k, (c, w) in enumerate(CURL) for q in bundle(c, w, 20 + 3 * k)]
TIE_C, TIE_A = np.array([0.0, 1.4260, -0.1600]), unit([0, 0.62, -0.78])


def tie_f(P):
    return ring(P, TIE_C, TIE_A, 0.0290, 0.0075, 1.5)


def tail_f(P):
    d = smin(smin(tail_mass(P), root_f(P), 0.0060), strands_f(TAIL, P, 0.0022), 0.0090)
    return smin(d, tie_f(P), 0.003)


def tail_group(P):
    """Regions for the unwrap: the locks of the mass, then every curl."""
    r, R, s, t = tail_place(P)
    A = np.stack([tail_mass(P)] + [q.at(P) for q in TAIL] + [tie_f(P), root_f(P)])
    g = np.argmin(A, 0)
    return np.where(g == 0, np.floor(s / 2).astype(int) + 4 * (t * 3).astype(int), 20 + g)


def tail_paint(P, N):
    r, R, s, t = tail_place(P)
    i = np.floor(s)
    own = np.modf(np.abs(np.sin(i * 12.9898 + 3.1) * 43758.5453))[0].astype(F32)
    c = hair_colours(P, N, 1 - np.abs(2 * (s - i) - 1) ** 2.4, s * 9.0, own, t * 5.0, 0.55)
    ends = np.stack([q.at(P) for q in TAIL]).min(0)
    k = step(-0.001, 0.004, tail_mass(P) - ends)[:, None]
    c = c * (1 - k) + strands_paint(TAIL, P, N, shade=0.8) * k
    c = mix(c, HAIR_D, 0.30 * step(0.080, 0.030, np.linalg.norm(P - PONY.astype(F32), axis=1)))
    c = hair_tone(P, c, (0.80, 0.66, 0.60), 1.020, 1.330, 0.0)
    c = mix(c, strands_paint(ROOTS, P, N) * np.array([0.50, 0.42, 0.55], F32), 0.95 * step(-0.004, 0.006, tail_mass(P) - root_f(P)))
    return mix(c, hexc('4e1c0e'), step(0.0025, 0.0005, tie_f(P)))


# ================================================================ clothes
def folds(P, a=0.0040, b=0.0022):
    q = P * np.array([11.0, 25.0, 11.0], F32)
    return a * noise(q, 1.0, 5) + b * noise(q, 2.1, 9)


def shirt_paint(P, N):
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 18, 3, 11)[:, None])
    c = mix(c, hexc('a4620f'), 0.55 * step(0.25, -0.6, N[:, 1]))
    c = mix(c, hexc('9a560d'), 0.45 * step(0.30, 0.95, fbm(P * np.array([10, 7, 10], F32), 1.0, 2, 12)))
    M = mirror(P)
    c = mix(c, hexc('84470a'), 0.62 * step(0.128, 0.084, M[:, 0]) * step(-0.03, 0.03, P[:, 2]) * step(0.990, 0.950, P[:, 1]))
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    out_ = step(0.165, 0.185, M[:, 0])
    c = mix(c, hexc('e0a040'), 0.45 * step(-0.022, -0.016, along) * out_)
    c = mix(c, hexc('b87a1c'), 0.55 * step(0.0022, 0.0008, np.abs(along + 0.0185)) * out_)
    c = mix(c, hexc('dc9c52'), 0.75 * step(0.30, 0.85, N @ unit([-0.80, 0.45, 0.40]).astype(F32)) * (P[:, 0] < -0.12))
    band = step(0.013, 0.007, np.abs(collar(P))) * step(0.12, 0.10, M[:, 0]) * step(0.94, 0.955, P[:, 1])
    return mix(c, hexc('e0a040'), 0.45 * band)




# ---- arms: a wide cream sleeve that turns in the yellow one and hangs down, a thin wrist, a glove
FIST = np.array([0.2248, 0.6060, 0.0230])
SAG = np.array([-0.0100, 0.0064, 0.0110])                                                          # how the near sleeve hangs away from the arm (x outward)
UR = [0.0280, 0.0412, 0.0375]                                                                      # its radii at the elbow, in the middle, at the end
FAR_S = [((0.2248, 0.8380, -0.0180), 0.0395), ((0.2248, 0.6850, -0.0065), 0.0478)]                 # the far sleeve: a wide tube along the forearm
HEM_P, HEM_N = np.array([0.2470, 0.7330, -0.0225]), np.array([0.4406, -0.8025, -0.4023])           # and the plane of its hem, which the key picture sees from the side


def hem(P):
    """Distance beyond the hem of the cream sleeves, positive where the cloth has ended."""
    return np.where(P[:, 0] < 0, 0.7190 + 0.35 * P[:, 2] - P[:, 1], (P - HEM_P.astype(F32)) @ HEM_N.astype(F32)).astype(F32)


def under_out(P):
    """The outside of the cream sleeves, without their hem."""
    near = P[:, 0] < 0
    M = mirror(P)
    q = M - (SAG * step(0.860, 0.770, P[:, 1])[:, None]).astype(F32)
    a, b, e = ELBOW, np.array([0.2248, 0.7560, 0.0095]), np.array([0.2248, 0.7000, 0.0150])
    d = smin(cone(q, a - SL_D * 0.045, a, 0.0360, UR[0]), cone(q, a, b, UR[0], UR[1]), 0.012)
    d = smin(d, cone(q, b, e, UR[1], UR[2]), 0.012)
    f = smin(cone(M, a - SL_D * 0.045, a, 0.0370, 0.0330), cone(M, FAR_S[0][0], FAR_S[1][0], FAR_S[0][1], FAR_S[1][1]), 0.014)
    d = np.where(near, d, f) + folds(P, 0.0028, 0.0016) * step(0.720, 0.760, P[:, 1])
    return d - 0.0016 * step(-0.0190, -0.0160, hem(P))                                             # the turned-up hem


def under_f(P):
    """Cream sleeves: wide, hanging, open at the hem."""
    d, end = under_out(P), hem(P)
    return smax(smax(d, end, 0.0050), -smax(d + 0.0100, -end - 0.0170, 0.006), 0.0030)


def under_paint(P, N):
    end = hem(P)
    c = col(P, CREAM) * (1 + 0.025 * fbm(P, 22, 2, 15)[:, None])
    c = mix(c, hexc('a8794e'), 0.50 * np.exp(-((end + 0.0185) / 0.0016) ** 2))
    c = mix(c, hexc('6a4428'), 0.80 * step(-0.0030, -0.0100, end) * step(-0.0060, -0.0090, under_out(P)))        # inside the sleeve
    return mix(c, hexc('b28a60'), 0.45 * step(0.2, -0.7, N[:, 1]))


def wrist_f(P):
    M = mirror(P)
    return cone(M, (0.2248, 0.7950, 0.0050), (0.2248, 0.6620, 0.0190), 0.0205, 0.0170)


GS = 0.86
GZ, GO, GR = 0.93, 0.0005, 0.0190                                                                  # near hand: length along the bar, shift along it, radius of the wrist
HT, HV, HK = np.array([0, 0, 1.0]), np.array([0, 1.0, 0]), np.array([1.0, 0, 0])                    # thumb forward, forearm up, back of the hand away from the body
# the raised hand in the frame of the flower stem: right of it, along it, towards the viewer. Knuckle and tip of each finger (right, along) and its radius; the thumb
FARQ = np.array([[0.5, 0.0, -0.8660254], [-0.8660254, 0.0, -0.5], [0.0, 1.0, 0.0]])
FAR_FINGERS = [((0.0290, 0.0272), (0.0215, 0.0312), 0.0126), ((0.0326, 0.0045), (0.0152, 0.0090), 0.0136), ((0.0290, -0.0193), (0.0078, -0.0146), 0.0132), ((0.0168, -0.0412), (0.0018, -0.0366), 0.0116)]
FAR_THUMB = [(-0.0285, 0.0330, 0.002), (-0.0262, 0.0500, 0.004), (-0.0155, 0.0702, 0.012), (0.0030, 0.0766, 0.020), (0.0165, 0.0713, 0.019)]


def hand_q(P):
    """The near glove's own frame: the bar it holds runs along z."""
    M = mirror(P)
    q = (FIST + (M - FIST) / GS).astype(F32)
    return np.stack([q[:, 0], q[:, 1], (FIST[2] + (q[:, 2] - FIST[2] - GO) / GZ).astype(F32)], 1)


def near_glove(P):
    """A closed hand round a bar along z, with a narrow wrist and a short cuff."""
    q = hand_q(P)

    def at(a, b, d):
        return FIST + HT * a + HV * b + HK * d
    d = box(q, at(-0.003, 0.026, 0.012), (0.024, 0.030, 0.043), 0.021)
    d = smin(d, cone(q, at(-0.006, 0.100, -0.002), at(-0.004, 0.054, 0.002), 0.0185, 0.0215), 0.020)
    for o, rr in [(0.0355, 0.0150), (0.0110, 0.0165), (-0.0140, 0.0162), (-0.0385, 0.0146)]:
        f = tube(q, [at(o, 0.024, 0.030), at(o, -0.014, 0.031), at(o, -0.030, 0.006), at(o, -0.014, -0.021)], [rr * 1.05, rr, rr * 0.96, rr * 0.90], 0.009)
        d = smin(d, f, 0.0130)
    th = tube(q, [at(0.012, 0.052, -0.010), at(0.028, 0.022, -0.024), at(0.022, -0.010, -0.034)], [0.0180, 0.0165, 0.0150], 0.010)
    d = smin(d, th, 0.009)
    u, v = q - at(-0.006, 0, -0.003).astype(F32), q[:, 1] - FIST[1]
    cu = np.hypot(u[:, 0], u[:, 2]) - GR - 0.0045 * step(0.090, 0.112, v)                         # the cuff, a little wider at its edge
    cu = smax(smax(cu, v - 0.152, 0.004), 0.072 - v, 0.004)
    return smin(d, cu, 0.004) * GS


def far_outer(q):
    """Thumb and fingers of the raised hand, traced from the painting: the thumb arches over the stem, four fingers close round it in one soft bunch."""
    fi = None
    for (a, h), (b, g), r in FAR_FINGERS:
        f = tube(q, [(a - 0.0300, h + 0.002, -0.0260), (a - 0.0060, h + 0.001, -0.0220), (a, h, -0.0030), ((a + b) / 2 + 0.003, (h + g) / 2, 0.0140), (b, g, 0.0175)], [r * 1.05, r, r, r * 0.96, r * 0.86], 0.009)
        fi = f if fi is None else smin(fi, f, 0.0150)
    return smin(fi, tube(q, FAR_THUMB, [0.0168, 0.0160, 0.0155, 0.0145, 0.0122], 0.010), 0.0030)


def far_glove(P):
    q = local(P, FIST, FARQ).astype(F32)
    d = smin(box(q, (-0.0010, -0.0040, -0.0220), (0.0190, 0.0300, 0.0125), 0.0120), ellipsoid(q, (0.0, 0.0380, -0.0140), (0.0280, 0.0280, 0.0120)), 0.010)      # the palm, and the web between thumb and finger
    d = smin(d, cone(q, (-0.0693, -0.0040, -0.0400), (-0.0274, -0.0040, -0.0205), 0.0200, 0.0225), 0.018)
    d = smin(d, far_outer(q), 0.0080)
    q = (P - FIST).astype(F32)
    y = q[:, 1]
    cu = (np.hypot(q[:, 0] + 0.0010, q[:, 2] - np.interp(y, [0.014, 0.105], [0.002, -0.0250])) - np.interp(y, [0.014, 0.090, 0.104, 0.125], [0.0235, 0.0310, 0.0305, 0.0200])).astype(F32) * 0.95
    cu = smax(smax(cu, y - 0.1450, 0.004), 0.0500 - y, 0.004)
    return smin(d, cu, 0.004)


def glove_f(P):
    return np.where(P[:, 0] < 0, near_glove(P), far_glove(P)).astype(F32)


def glove_paint(P, N):
    far = P[:, 0] > 0
    v = np.where(far, 0.0, hand_q(P)[:, 1] - FIST[1]).astype(F32)
    n = (1 + 0.05 * fbm(P, 34, 3, 17)[:, None])
    a = mix(hexc('d08c3c'), hexc('dcc88e'), step(0.000, 0.040, v)) * n
    a = mix(a, hexc('8f5222'), 0.45 * step(0.1, -0.8, N[:, 1]))
    a = mix(a, hexc('c8b878'), step(0.0695, 0.0725, v))
    a = mix(a, hexc('9a5c2a'), 0.55 * step(0.0018, 0.0006, np.abs(v - 0.0665)))
    # the raised hand: orange outside, one dark fold between thumb and fingers, the olive cuff cut off aslant
    q = local(P, FIST, FARQ).astype(F32)
    b = col(P, hexc('ec7c3e')) * n
    b = mix(b, hexc('8f4a1c'), 0.25 * step(0.1, -0.8, N[:, 1]))
    b = mix(b, hexc('5a1c0a'), 0.85 * step(0.0270, 0.0140, np.hypot(q[:, 0] - 0.28 * q[:, 1], q[:, 2])) * step(0.000, 0.020, q[:, 1]))
    b = mix(b, hexc('4a1c0c'), 0.92 * step(0.0010, 0.0060, far_outer(q)) * step(-0.0300, -0.0180, q[:, 2]) * step(-0.004, 0.016, q[:, 1]))
    e = q[:, 0] + 0.42 * q[:, 1] + 0.0300
    b = mix(b, CUFF * n, step(0.0020, -0.0020, e))
    b = mix(b, hexc('5a4418'), 0.50 * step(0.0024, 0.0008, np.abs(e)))
    c = np.where(far[:, None], b, a)
    return mix(c, hexc('3a3614'), 0.70 * step(0.724, 0.746, P[:, 1]))                              # in the shade of the sleeve


# ---- dungarees
HEM = [0.1985, 0.0820]                                                                             # height of the trouser hem and how round it is
LEG = [0.0816, 0.0710, 0.0840, 0.0043, -0.0053]                                                    # radii at hip, knee, hem; extra for the near and for the far leg


CREASE = np.array([(0.590, 0.0150), (0.550, 0.0092), (0.525, 0.0042), (0.500, 0.0010), (0.475, 0.0002), (0.450, 0.0016), (0.400, 0.0030)])       # height and place of the near leg's edge


def crease_x(y):
    return np.interp(y, CREASE[::-1, 0], CREASE[::-1, 1])


def hollow(P):
    """0 to 1: the dark hollow between the legs as painted: a hard edge along the near leg, a soft one towards the far leg, pointed at the top."""
    y = P[:, 1]
    t = P[:, 0] - crease_x(y)
    k = step(0.566, 0.510, y)
    return step(-0.0024, 0.0024, t) * np.exp(-(np.maximum(t - 0.0015 - 0.0055 * k, 0) / (0.0030 + 0.0120 * k)) ** 2) * step(0.572, 0.548, y)


def legs(P):
    y0 = P[:, 1]
    M = mirror(P)
    side = step(-0.030, 0.030, P[:, 0]) * (LEG[4] - LEG[3]) + LEG[3]
    d = ellipsoid(M, (0, 0.6420, 0.0), (0.124, 0.1140, 0.100))
    d = smin(d, cone(M, (0.064, 0.600, 0.0), (0.1060, 0.372, 0.008), LEG[0], LEG[1]) - side * step(0.60, 0.50, P[:, 1]), 0.03)
    d = smin(d, cone(M, (0.1060, 0.372, 0.008), (0.1095, 0.216, 0.0020), LEG[1], LEG[2]) - side, 0.02)
    d = smin(d, cone(P, GUSSET[0], GUSSET[1], GUSSET[2], GUSSET[3]), 0.030)                          # the cloth between the thighs, closed down to the painted gap
    t = P[:, 0] - crease_x(y0) - 0.0090
    return d + 0.0110 * np.exp(-(t / np.where(t < 0, 0.0115, 0.0190)) ** 2) * step(0.580, 0.530, y0) * step(-0.01, 0.02, P[:, 2])


GUSSET = ((0.0, 0.590, 0.010), (0.0070, 0.4750, 0.010), 0.0560, 0.0430)


def env(P):
    """The body the belt, bags and pockets lie on."""
    return smin(torso(P) - 0.0125 * step(0.84, 0.76, P[:, 1]), legs(P), 0.022)


def bib_region(P):
    x, y = np.abs(P[:, 0]), P[:, 1]
    f = smax((x - lerp(0.0780, 0.0880, step(0.93, 0.80, y)) - 0.0100 * step(-0.02, 0.05, P[:, 0])) * 0.9, y - 0.9460, 0.014)
    b = smax((x - lerp(0.105, 0.030, np.clip((y - 0.765) / 0.13, 0, 1))) * 0.8, y - 0.885, 0.014)
    return smin(y - 0.768, lerp(b, f, step(-0.030, 0.030, P[:, 2])), 0.035)


PK = (0.0, 0.862, 0.041, 0.036)                                                                   # pocket on the bib: x, y, half width, half height


def frame_d(P, x0, y0, hw, hh, r):
    dx, dy = np.abs(P[:, 0] - x0) - (hw - r), np.abs(P[:, 1] - y0) - (hh - r)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


PATCH = np.array([-0.0980, 0.3370, 0.0800])


def patch_d(P):
    return np.hypot((P[:, 0] - PATCH[0]) * 1.22, (P[:, 1] - PATCH[1]) * 0.90) - 0.0355 - 0.0012 * np.sin(np.arctan2(P[:, 1] - PATCH[1], P[:, 0] - PATCH[0]) * 5 + 0.6)


TOE = rot(0, 14, 0)
FS = np.array([0.860, 0.850, 0.850], F32)


def foot(P):
    """The boot's own frame; the toe springs up a little from the ground."""
    q = local(mirror(P), (0.1105, 0, -0.004), TOE) / FS
    return np.stack([q[:, 0], q[:, 1] - 0.62 * np.maximum(q[:, 2] - 0.075, 0) ** 2, q[:, 2]], 1).astype(F32)


# ---- boots
BT = [0.0605, 0.0603, 0.0780, 0.0698, 0.1068, 0.0870, 0.0480, 0.0955, 0.0592, 0.0618, 0.0616]      # shaft radii at the top and above the ankle, instep, toe and heel radii


BX = [0.0160, -0.0037, 0.0056, 0.0628, 0.0146, 0.1330, 0.0115, -0.0347]                                   # centres across and along the foot: ankle, instep, toe, heel


def shaft_q(q):
    return cone(q, (0, 0.262, -0.012), (BX[0], 0.105, BX[1]), BT[0], BT[1])


def boot_q(q):
    d = smax(shaft_q(q), np.hypot(q[:, 0], q[:, 2] + 0.012) - lerp(0.0720, 0.0500, step(0.242, 0.266, q[:, 1])), 0.004)      # narrow where it is inside the trousers
    u = np.stack([q[:, 0], np.where(q[:, 1] < 0.066, 0.066 + 0.42 * (q[:, 1] - 0.066), q[:, 1]), q[:, 2]], 1)
    d = smin(d, ellipsoid(u, (BX[2], 0.074, BX[3]), tuple(BT[2:5])), 0.045)
    d = smin(d, ellipsoid(u, (BX[4], 0.066, BX[5]), tuple(BT[5:8])), 0.035)
    d = smin(d, ellipsoid(u, (BX[6], 0.066, BX[7]), tuple(BT[8:11])), 0.035)
    d = d + 0.0035 * np.exp(-((q[:, 1] - 0.128 + 0.25 * q[:, 2]) / 0.010) ** 2) * step(-0.02, 0.05, q[:, 2])      # one soft crease over the instep
    d = d + 0.0022 * np.exp(-((q[:, 1] - 0.156 + 0.10 * q[:, 2]) / 0.008) ** 2)
    return smax(d, 0.016 - q[:, 1], 0.006)


def sole_f(P):
    q = foot(P)
    f2 = np.stack([q[:, 0], np.zeros(len(q), F32), q[:, 2]], 1)
    w = ellipsoid(f2, (BX[4], 0, BX[5]), (BT[5] - 0.0025, 1.0, BT[7] - 0.0020))
    w = smin(w, ellipsoid(f2, (BX[2], 0, BX[3] - 0.003), (BT[2] - 0.0060, 1.0, BT[4] - 0.0120)), 0.03)
    w = smin(w, ellipsoid(f2, (BX[6], 0, BX[7]), (BT[8] - 0.0030, 1.0, BT[10] - 0.0020)), 0.03)
    return smax(w, np.abs(q[:, 1] - 0.0100) - 0.0100, 0.006) * float(FS.min())


def dung_f(P):
    y = P[:, 1]
    low = step(0.360, 0.235, y)
    d = legs(P) + folds(P, 0.0048, 0.0026) * step(0.66, 0.52, y)
    d = d - 0.0026 * low * np.sin((y - 0.17) * 2 * np.pi / 0.040 + 2.2 * noise(P * np.array([9, 4, 9], F32), 1.0, 33))
    d = smin(d, np.where(y < 0.42, shaft_q(foot(P)) * float(FS.min()) - 0.0110, 1.0), 0.020)      # room for the boot all around
    d = smax(d, HEM[0] - y, HEM[1])                                                               # the trousers bulge over the boots
    rg = bib_region(P)
    s = torso(P)
    up = smax(s - 0.0125 - 0.0040 * step(-0.012, -0.008, rg), rg, 0.007)
    pk = frame_d(P, *PK, 0.012)
    up = up - np.where(P[:, 2] > 0, 0.0022 * step(0.0020, -0.0020, pk), 0)
    d = smin(d, up, 0.018)
    pt = patch_d(P)
    return d - np.where(P[:, 2] > 0.02, 0.0030 * step(0.0015, -0.0015, pt), 0)


def dung_paint(P, N):
    x, y, z = P.T
    front = z > 0
    c = col(P, CORAL) * (1 + 0.055 * fbm(P, 12, 3, 41)[:, None])
    c = mix(c, CORAL_L, 0.30 * step(0.1, 0.7, fbm(P, 7, 2, 43)))
    c = mix(c, hexc('8a3a1e'), 0.80 * step(0.765, 0.800, y))                                      # the bib is a little browner, as painted
    rg = bib_region(P)
    s = np.where(np.abs(N[:, 0]) > 0.8, z, x) + y
    c = mix(c, CORAL_D, 0.55 * step(0.0022, 0.0008, np.abs(rg + 0.0135)) * step(0.72, 0.74, y))
    c = mix(c, hexc('d27f4a'), 0.38 * step(0.0020, 0.0008, np.abs(rg + 0.0185)) * dash(s, 0.0115, 0.55) * step(0.775, 0.785, y))
    pk = frame_d(P, *PK, 0.012)
    c = np.where(front[:, None], mix(c, CORAL_D, 0.30 * step(0.0026, 0.0010, np.abs(pk))), c)
    M = mirror(P)
    ax = np.interp(y, [0.2, 0.372, 0.60, 0.72], [0.1095, 0.1060, 0.066, 0.0])
    seam = np.abs(np.arctan2(z - 0.004, M[:, 0] - ax))                                             # seam down the outside of the leg
    c = mix(c, CORAL_D, 0.55 * step(0.030, 0.012, seam) * step(0.70, 0.66, y))
    c = mix(c, CORAL_D, 0.35 * step(0.0030, 0.0010, np.abs(x - 0.010)) * step(0.60, 0.62, y) * step(0.70, 0.68, y) * front)
    c = mix(c, hexc('3c0d04'), 0.92 * hollow(P) * step(0.40, 0.43, y) * step(-0.05, 0.0, z))
    c = mix(c, CORAL_D, 0.42 * step(0.420, 0.210, y))
    inner = step(-0.05, 0.80, -N[:, 0] * np.sign(x)) * step(0.62, 0.52, y)
    c = mix(c, CORAL_D, inner * np.where(x > 0, 0.88, 0.30))                                         # only the far leg is dark on its inner side, as painted
    c = mix(c, hexc('3c1606'), 0.66 * step(0.030, 0.003, bag_f(P)) * front)                          # shade of the bag and of the thigh pocket on the cloth
    q = local(P, PQ_C, PQ_R)
    c = mix(c, hexc('5e1608'), 0.84 * step(0.026, 0.003, pocket_f(P)) * np.maximum(step(PQ_W - 0.016, PQ_W + 0.004, np.abs(q[:, 0])), step(0.018 - PQ_L, -0.006 - PQ_L, q[:, 1])))
    c = mix(c, hexc('d8683f'), 0.35 * step(0.2, 0.9, N[:, 2]) * step(0.36, 0.44, y) * step(0.62, 0.52, y))
    pt = patch_d(P)
    f = (z > 0.02)
    g = mix(col(P, hexc('2f3d1e')) * (1 + 0.08 * fbm(P, 40, 2, 45)[:, None]), hexc('6f8f5c'), 0.8 * step(-0.0080, -0.0260, pt))
    c = np.where((f & (pt < 0.0008))[:, None], g, c)
    ang = np.arctan2(y - PATCH[1], x - PATCH[0]) * 0.030
    return mix(c, hexc('d8a878'), 0.30 * f * step(0.0042, 0.0032, np.abs(pt)) * dash(ang, 0.0125, 0.42))


def straps_f(P):
    s = torso(P)
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    r = smax(x - STRAP_W, np.where(P[:, 2] > 0, 0.905, 0.850) - P[:, 1], 0.008)
    return smax(np.abs(s - (0.0085 + 0.0110 * step(0.965, 0.925, P[:, 1]))) - 0.0062, r * 0.85, 0.006)


def straps_paint(P, N):
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    c = col(P, hexc('963b22')) * (1 + 0.06 * fbm(P, 14, 3, 57)[:, None])
    c = mix(c, CORAL_D, 0.45 * step(STRAP_W - 0.0045, STRAP_W - 0.0005, x))
    return mix(c, hexc('d27f4a'), 0.50 * step(0.0018, 0.0008, np.abs(x - STRAP_W + 0.0053)) * dash(P[:, 1] + P[:, 2], 0.0115, 0.55))


def front_at(x, y, lift):
    return ray(lambda q: torso(q), [x, y, 0], [0, 0, 1.0], lift, 0.3)


# round buttons at the traced places: dark ones on the ends of the straps, light ones below the near strap and at the side of the bib
BUTTON = [((-0.0750, 0.9331, 0.0950), 0.0128), ((0.0843, 0.9229, 0.0936), 0.0128), ((-0.0690, 0.9095, 0.1003), 0.0092), (tuple(front_at(-0.0775, 0.8175, 0.0185)), 0.0112)]


def buckles_f(P):
    d = None
    for b, r in BUTTON:
        e = ellipsoid(P, b, (r, r, 0.0074))
        e = smax(e, -ellipsoid(P, np.add(b, (0, 0, 0.0125)), (r * 0.62, r * 0.62, 0.0072)), 0.0016)       # a shallow dish with a round rim
        d = e if d is None else np.minimum(d, e)
    b = ray(lambda q: dung_f(q), [0, 0.7700, 0], [np.sin(np.radians(58)), 0, np.cos(np.radians(58))], 0.0020, 0.3)
    return np.minimum(d, ellipsoid(mirror(P), b, (0.0085, 0.0085, 0.0085)))


def brass_paint(P, N):
    light = np.max([step(0.0135, 0.0125, np.linalg.norm(P - np.array(b, F32), axis=1)) for b, r in BUTTON[2:]], 0)
    c = mix(col(P, hexc('4a2413')), hexc('e2cdaa'), light) * (1 + 0.06 * fbm(P, 50, 2, 71)[:, None])
    c = mix(c, hexc('d79a72'), 0.5 * step(0.2, 0.9, N[:, 1]))
    return mix(c, hexc('4a1e12'), 0.6 * step(0.1, -0.7, N[:, 1]))


BY = 0.7470


def belt_f(P):
    e = env(P)
    return smax(smax(e - 0.0095, -0.012 - e, 0.004), np.abs(P[:, 1] - BY) - 0.0135, 0.005)


def stand(az, y, lift):
    """Frame on the body at an angle from the front: place, and axes right, up, out."""
    a = np.radians(az)
    n = np.array([np.sin(a), 0, np.cos(a)])
    return ray(env, [0, y, 0], n, lift, 0.35), np.stack([np.array([np.cos(a), 0, -np.sin(a)]), np.array([0, 1.0, 0]), n], 1)


# small uneven lumps side by side: angle round the body, height, size, width, tilt, colour, with a stud or not
POUCH = [stand(az, y, 0.0135) + (s_, w_, rot(0, 0, t_), hexc(h_), k_) for az, y, s_, w_, t_, h_, k_ in (
    (-18, 0.7355, 0.96, 0.95, 6, '4a3018', 0), (-5, 0.7325, 1.08, 0.86, -8, '34340f', 1), (8, 0.7365, 0.92, 1.05, 10, '553519', 0), (20, 0.7335, 1.04, 0.80, -4, '3a2c12', 0), (32, 0.7320, 1.14, 0.96, 6, '3b3c14', 1),
    (47, 0.7365, 0.94, 1.02, -12, '4e3216', 0), (59, 0.7325, 1.06, 0.84, 5, '35320f', 0), (72, 0.7355, 1.10, 0.95, -7, '543618', 1), (88, 0.7330, 1.02, 0.95, 5, '3a3a13', 0), (125, 0.7340, 1.10, 1.00, 5, '4a3018', 1), (-150, 0.7340, 1.10, 1.00, -5, '3a3a13', 1))]


def pouch_q(P, o, R, s_, w_, T):
    q = local(P, o, R) / s_
    return np.stack([(q @ T.astype(F32))[:, 0] / w_, (q @ T.astype(F32))[:, 1], q[:, 2]], 1)


def pouches_f(P):
    d = None
    for o, R, s_, w_, T, _, k in POUCH:
        q = pouch_q(P, o, R, s_, w_, T)
        if k:                                                                      # a small bag with a flap and a stud
            e = smin(box(q, (0, -0.002, 0.0030), (0.0200, 0.0275, 0.0120), 0.0115), ellipsoid(q, (0, -0.0090, 0.0060), (0.0195, 0.0185, 0.0165)), 0.006)
            e = smin(e, box(q, (0, 0.0160, 0.0085), (0.0205, 0.0115, 0.0090), 0.0085), 0.002)
            e = np.minimum(e, sphere(q, (0.002, 0.0070, 0.0185), 0.0038))
        else:                                                                      # a bulb or a root, thicker below
            e = smin(ellipsoid(q, (0, -0.0060, 0.0030), (0.0200, 0.0215, 0.0175)), ellipsoid(q, (0.002, 0.0120, 0.0010), (0.0125, 0.0165, 0.0115)), 0.010)
        e = e * s_ * w_
        d = e if d is None else np.minimum(d, e)
    return d


def pouches_paint(P, N):
    best, c = np.full(len(P), 9.0, F32), col(P, OLIVE)
    for o, R, s_, w_, T, k, st in POUCH:
        q = pouch_q(P, o, R, s_, w_, T)
        e = np.linalg.norm(q, axis=1)
        m = e < best
        best[m] = e[m]
        h = mix(col(P, k), k * 1.6, 0.50 * step(0.0080, 0.0160, q[:, 1]) * step(-0.2, 0.7, N[:, 1] + 0.4 * N[:, 2]))
        h = mix(h, k * 0.42, 0.70 * np.maximum(step(-0.012, -0.027, q[:, 1]), step(0.0140, 0.0200, np.abs(q[:, 0]))))
        if st:
            h = mix(h, k * 0.40, 0.55 * step(0.0030, 0.0008, np.abs(q[:, 1] - 0.0045)))
            h = mix(h, hexc('b48f42'), step(0.0052, 0.0040, np.linalg.norm(q - np.array([0.002, 0.0070, 0.0185], F32), axis=1)))
        c[m] = h[m]
    return c * (1 + 0.24 * noise(P * 95, 1.0, 61)[:, None])


def belt_paint(P, N):
    v = np.abs(P[:, 1] - BY)
    c = col(P, hexc('3c2c12')) * (1 + 0.10 * fbm(P, 18, 3, 51)[:, None])
    return mix(c, hexc('7a5f2c'), 0.55 * step(0.0085, 0.0120, v))


# ---- olive bag at the hip
BAG_C, BAG_R = stand(-60, 0.5980, 0.0285)[0] + np.array([0.0085, 0.0184, 0.0]), stand(-42, 0.5980, 0.0285)[1]
BAG_W, BAG_H, BAG_T = 1.22, 1.0, [0.0695, 0.1206, 0.0270]                                       # width, height and the half sizes of the bag
BAG_R = BAG_R @ rot(-5, 0, 0)


def bag_q(P):
    q = local(P, BAG_C, BAG_R)
    w = BAG_W * (1 + 0.12 * step(0.06, -0.09, q[:, 1]))
    return np.stack([q[:, 0] / w, q[:, 1] / BAG_H, q[:, 2] / (1 + 0.35 * step(0.08, -0.06, q[:, 1]))], 1)


def bag_roll(q):
    """A cloth rolled up on the front edge of the bag."""
    u = np.stack([q[:, 0], q[:, 1], 0.0300 + (q[:, 2] - 0.0300) * 1.35], 1)
    return tube(u, [(-0.0410, 0.1115, 0.0290), (-0.0120, 0.0975, 0.0310), (0.0120, 0.0885, 0.0320), (0.0370, 0.0860, 0.0320)], [0.0092, 0.0118, 0.0128, 0.0118], 0.012) * 0.86


def bag_f(P):
    q = bag_q(P)
    d = smax(box(q, (0, 0, 0), BAG_T, 0.0260), ellipsoid(q, (0, 0.030, 0), (0.0820, 0.1480, 0.0600)), 0.03) + 0.0022 * noise(P * np.array([24, 14, 24], F32), 1.0, 63)
    d = smax(d, q[:, 1] - 0.1010, 0.004)
    d = smin(d, box(q, (0, 0.0900, 0), (0.0600, 0.0090, 0.0285), 0.0080), 0.004)
    d = smax(d, -box(q, (0, 0.1100, 0), (0.0480, 0.0260, 0.0160), 0.010), 0.004)
    return d


def roll_f(P):
    return bag_roll(bag_q(P))


def roll_paint(P, N):
    """A flat wooden handle on the edge of the bag: light from above, brown below, a dull end on the left."""
    t = (bag_q(P)[:, 0] + 0.0470) / 0.0940
    c = mix(col(P, hexc('a3561c')), hexc('d2802c'), step(-0.25, 0.65, N[:, 1]))
    c = mix(c, hexc('6a3012'), 0.80 * step(-0.05, -0.65, N[:, 1]))
    c = mix(c, hexc('8c5a34'), 0.80 * step(0.26, 0.08, t))
    c = mix(c, hexc('5a2a12'), 0.80 * step(0.88, 0.97, t))
    return c * (1 + 0.08 * noise(P * np.array([30, 160, 160], F32), 1.0, 69)[:, None])


def bag_paint(P, N):
    q = bag_q(P)
    c = col(P, OLIVE) * (1 + 0.09 * fbm(P, 16, 3, 65)[:, None])
    c = mix(c, hexc('454a12'), 0.5 * step(-0.055, -0.110, q[:, 1]))
    face = step(0.012, 0.018, q[:, 2])
    # a leaf stitched on the front
    u, v = q[:, 0] + 0.0050, q[:, 1] - 0.0330
    leaf = np.hypot(u, 0) - 0.036 * np.sqrt(np.clip(1 - (v / 0.034) ** 2, 0, 1)) * (1 - 0.20 * v / 0.034)
    c = mix(c, OLIVE_L, 0.85 * face * step(0.0030, -0.0030, leaf) * step(0.0350, 0.0315, np.abs(v)))
    c = mix(c, hexc('a3a234'), 0.38 * face * step(0.0024, 0.0008, np.abs(u)) * (np.abs(v) < 0.032))
    vein = np.abs(((v - np.abs(u) * 0.8) / 0.016) % 1.0 - 0.5) * 0.016
    c = mix(c, hexc('a3a234'), 0.24 * face * step(0.0020, 0.0006, vein) * step(-0.0015, -0.0030, leaf) * (np.abs(v) < 0.030))
    c = mix(c, hexc('c9c06a'), 0.55 * face * step(0.0018, 0.0008, np.abs(np.abs(u) - 0.0555)) * dash(q[:, 1], 0.0120, 0.55) * step(0.068, 0.064, q[:, 1]))
    c = mix(c, hexc('2e2c0c'), 0.6 * step(0.078, 0.084, q[:, 1]))
    c = mix(c, hexc('241a0a'), 0.75 * step(0.0110, 0.0010, bag_roll(q)))                          # the shade of the handle that lies on the edge
    return np.where(((np.abs(q[:, 0]) < 0.0485) & (np.abs(q[:, 2]) < 0.0165) & (q[:, 1] > 0.082))[:, None], hexc('2a1c0c'), c)


BULBS = [(-0.0420, 0.1300, -0.004, 0.0165, 0), (-0.0150, 0.1330, 0.004, 0.0175, 1), (0.0120, 0.1340, -0.004, 0.0180, 0), (0.0370, 0.1290, 0.004, 0.0165, 1), (0.0590, 0.1260, -0.004, 0.0150, 0)]


def bag_things_f(P):
    """Flower bulbs that look out of the bag, one beside the other, with their stalks in the bag."""
    q = bag_q(P)
    d = None
    for x, y, z, r, k in BULBS:
        e = smin(sphere(q, (x, y, z), r), cone(q, (x, y + r * 0.8, z), (x + 0.004, y + r * 1.18, z + 0.002), r * 0.30, r * 0.20), 0.008)
        e = smin(e, cone(q, (x * 0.80, 0.080, 0.0), (x, y, z), r * 0.75, r * 0.85), 0.006)
        d = e if d is None else np.minimum(d, e)
    return d


def bag_things_paint(P, N):
    q = bag_q(P)
    k = np.argmin(np.stack([np.hypot(q[:, 0] - b[0], (q[:, 1] - b[1]) * 0.35) for b in BULBS]), 0)
    c = np.stack([hexc('4a2010'), hexc('6e4a22')])[np.array([b[4] for b in BULBS])[k]].astype(F32)
    c = c * (1 + 0.16 * noise(np.stack([q[:, 0] * 190, q[:, 1] * 24, q[:, 2] * 190], 1), 1.0, 67)[:, None])
    c = mix(c, hexc('94623a'), 0.45 * step(0.1, 0.9, N[:, 1] - 0.4 * N[:, 0]))
    return mix(c, hexc('2e160a'), 0.75 * step(0.122, 0.104, q[:, 1]))


# ---- pocket with herbs on the other thigh
PQ_A = np.radians(6)
PQ_N = np.array([np.sin(PQ_A), 0, np.cos(PQ_A)])
PQ_Y, PQ_W, PQ_L = 0.5000, 0.0540, 0.0800                                                          # height on the leg, half width, half height
PQ_C = ray(legs, [0.1090, PQ_Y, 0.004], PQ_N, 0.0085, 0.2) + np.array([0.0125, -0.0050, 0.0])
PQ_R = np.stack([np.array([np.cos(PQ_A), 0, -np.sin(PQ_A)]), np.array([0, 1.0, 0]), PQ_N], 1)


def pocket_f(P):
    q = local(P, PQ_C, PQ_R)
    bend = q[:, 2] + 5.0 * q[:, 0] ** 2                                                            # follows the round of the leg
    q = np.stack([q[:, 0], q[:, 1], bend], 1)
    d = box(q, (0, -0.004, 0), (PQ_W, PQ_L, 0.0200), 0.0170)
    d = smax(d, np.hypot(np.maximum(np.abs(q[:, 0]) - (PQ_W - 0.034), 0), np.maximum(-q[:, 1] - 0.004 - (PQ_L - 0.034) + 0.008, 0)) - 0.034, 0.012)
    d = smin(d, box(q, (0, 0.0720, 0.002), (PQ_W + 0.0020, 0.0120, 0.0225), 0.0070), 0.003)
    return smax(d, -box(q, (0, 0.0960, 0.001), (PQ_W - 0.0085, 0.0260, 0.0125), 0.006), 0.003)


def pocket_paint(P, N):
    q = local(P, PQ_C, PQ_R)
    c = col(P, hexc('a84726')) * (1 + 0.06 * fbm(P, 14, 3, 73)[:, None])
    c = mix(c, hexc('cf6a3e'), 0.55 * step(0.047, 0.051, q[:, 1]))
    c = mix(c, CORAL_D, 0.5 * step(0.0020, 0.0008, np.abs(q[:, 1] - 0.0475)))
    e = np.maximum(np.abs(q[:, 0]) - PQ_W + 0.0065, 0.0045 - PQ_L - q[:, 1])
    return mix(c, hexc('d27f4a'), 0.55 * step(0.0018, 0.0008, np.abs(e)) * dash(q[:, 0] + q[:, 1], 0.0115, 0.55) * step(0.045, 0.043, q[:, 1]))


HERB = []                                                                                          # base, frame (across, along, out), length and half width of every leaf
_r = np.random.default_rng(5)
for el, n_, L_, w_, turn in ((4, 8, 0.034, 0.0130, 0.0), (32, 7, 0.036, 0.0135, 0.45), (60, 5, 0.034, 0.0125, 0.1), (84, 2, 0.034, 0.0120, 0.3)):
    for k in range(n_):
        az, e_ = 2 * np.pi * (k + turn) / n_ + _r.normal(0, 0.10), np.radians(el + _r.normal(0, 4))
        o_, r_ = np.array([np.sin(az) * np.cos(e_), np.sin(e_), np.cos(az) * np.cos(e_)]), np.array([0.0300, 0.0440, 0.0190])
        out_ = unit(o_ / r_)
        up = unit(np.array([0.10 * np.sin(5 * k + el), 1.0, 0.0]) - out_ * (out_[1] + 0.10 * np.sin(5 * k + el) * out_[0]))
        b_, n2 = unit(up * 0.86 + out_ * 0.50), unit(out_ * 0.86 - up * 0.50)
        L2 = L_ * (0.90 + 0.28 * _r.random())
        HERB.append((np.array([-0.0020, 0.0900, -0.0010]) + o_ * r_ - b_ * L2 * 0.40 - n2 * 0.002, np.stack([np.cross(b_, n2), b_, n2], 1), L2, w_))
for x_, y_, lean, L_, w_ in ((-0.0200, 0.1240, -56, 0.030, 0.0100), (-0.0250, 0.1380, 24, 0.030, 0.0100), (-0.0290, 0.1460, -22, 0.042, 0.0115)):
    a_ = np.radians(lean)
    b_ = np.array([np.sin(a_), np.cos(a_), 0.12])
    b_, n2 = unit(b_), unit(np.array([0.10, 0.0, 1.0]) - unit(b_) * unit(b_)[2])
    HERB.append((np.array([x_, y_, 0.0]), np.stack([np.cross(b_, n2), b_, n2], 1), L_, w_))


def herb_leaves(q):
    """Distance to every leaf, how far out it lies from the rib and the way along."""
    for c, R, L, w in HERB:
        p = ((q - c.astype(F32)) @ R).astype(F32)
        t = np.clip(p[:, 1] / L, 0, 1)
        h = w * np.maximum(np.sin(np.pi * t ** 0.85), 0) ** 0.62
        lift = p[:, 2] + 0.16 * L * t ** 2 - 0.22 * p[:, 0] ** 2 / w
        d = smax((np.abs(p[:, 0]) - h) * 0.85, np.abs(lift) - 0.0038, 0.0030)
        yield smax(smax(d, -p[:, 1] - 0.002, 0.002), p[:, 1] - L, 0.002).astype(F32), np.abs(p[:, 0]) / np.maximum(h, 1e-4), t


def herbs_f(P):
    q = local(P, PQ_C, PQ_R).astype(F32)
    q = np.stack([q[:, 0], q[:, 1], q[:, 2] + 5.0 * q[:, 0] ** 2], 1)
    d = smin(ellipsoid(q, (-0.0020, 0.0900, -0.0010), (0.0270, 0.0390, 0.0160)), cone(q, (-0.0100, 0.110, -0.001), (-0.0290, 0.150, -0.001), 0.0060, 0.0034), 0.006)
    for e, _, _ in herb_leaves(q):
        d = np.minimum(d, e)
    return d


def herbs_paint(P, N):
    q = local(P, PQ_C, PQ_R)
    q = np.stack([q[:, 0], q[:, 1], q[:, 2] + 5.0 * q[:, 0] ** 2], 1).astype(F32)
    best, c = np.full(len(P), 0.004, F32), col(P, hexc('1c1a08'))
    for i, (e, out_, t) in enumerate(herb_leaves(q)):
        m = e < best
        k = mix(col(P, hexc('2b2d0c')), hexc('5a5a20'), 0.80 * step(0.20, 1.0, t)) * (0.88 + 0.22 * ((i * 0.618) % 1.0))
        k = mix(k, hexc('6f7030'), 0.40 * step(0.16, 0.04, out_) * step(0.95, 0.70, t))
        k = mix(k, hexc('1a1f08'), 0.70 * step(0.45, 0.12, t))
        c[m], best[m] = k[m], e[m]
    return c


def boot_f(P):
    d = boot_q(foot(P)) * float(FS.min())
    return d - 0.0150 * np.exp(-((P[:, 1] - 0.165) / 0.050) ** 2) * step(0.122, 0.080, P[:, 0]) * (P[:, 0] > 0)          # the shaft of the far boot is wider on its inner side, as painted


def boot_paint(P, N):
    q = foot(P)
    c = col(P, BOOT) * (1 + 0.10 * fbm(P, 22, 3, 31)[:, None])
    near = P[:, 0] < 0
    c = mix(c, hexc('7a4c30'), np.where(near, 0.60, 0.30) * step(0.25, 0.95, N[:, 1]) * step(0.07, 0.15, q[:, 2]))
    c = mix(c, hexc('d69670'), 0.80 * near * gauss(q, (0.0560, 0.1085, 0.1480), (0.0190, 0.0150, 0.0170)))
    c = mix(c, hexc('8a4a2c'), 0.55 * ~near * gauss(q, (-0.0700, 0.0800, 0.1150), (0.0240, 0.0200, 0.0260)))
    c = mix(c, hexc('22130a'), 0.60 * step(0.050, 0.022, q[:, 1]))
    c = mix(c, hexc('22130a'), 0.42 * step(0.105, 0.200, q[:, 1]))
    c = mix(c, hexc('2a180d'), 0.45 * np.exp(-((q[:, 1] - 0.128 + 0.25 * q[:, 2]) / 0.0065) ** 2) * step(-0.02, 0.05, q[:, 2]))
    return c


# ================================================================ brows and eyes
def on_head(x, y, lift):
    z = np.linspace(0.02, 0.22, 801).astype(F32)
    d = head_f(np.stack([np.full(801, x, F32), np.full(801, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


BROWS = [smooth_line([on_head(x, y, 0.0002) for x, y in line], 9) for line in (
    [(-0.0370, 1.3000), (-0.0530, 1.3045), (-0.0730, 1.2970), (-0.0900, 1.2790)],
    [(0.0380, 1.2965), (0.0540, 1.3025), (0.0730, 1.3015), (0.0890, 1.2905)])]                       # near and far


def brow_f(P):
    r = np.interp(np.linspace(0, 1, 9), [0, 0.35, 0.7, 1], [0.0024, 0.0062, 0.0062, 0.0022])
    return np.minimum(tube(P, BROWS[0], r, 0.003), tube(P, BROWS[1], r, 0.003))


def eye_f(P):
    return ellipsoid(mirror(P), EYE, EYE_R)


def eye_paint(P, N):
    """Warm white, brown iris, one clear light in each eye towards the sun."""
    s = np.where(P[:, 0] >= 0, 1.0, -1.0)
    q = (P - np.stack([s * EYE[0], np.full(len(P), EYE[1]), np.full(len(P), EYE[2])], 1)) / EYE_R
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    x, y = q[:, 0] + np.where(s < 0, 0.105, 0.045), q[:, 1] + np.where(s < 0, 0.050, 0.090)                                # both look at the viewer of the key picture
    front = step(0.0, 0.1, q[:, 2])
    r = np.hypot(x, y * np.where(s < 0, 0.94, 0.84)) * np.where(s < 0, 1.06, 1.04)
    c = col(P, hexc('ecdac4'))
    c = mix(c, hexc('c9a486'), 0.45 * step(0.35, 0.90, q[:, 1]))
    c = mix(c, hexc('2a150b'), front * step(1.030, 0.980, r))
    c = mix(c, hexc('6b3412'), front * step(0.95, 0.66, r) * step(0.45, -0.55, y))
    c = mix(c, hexc('100703'), front * step(0.700, 0.600, r))
    c = mix(c, hexc('ffffff'), front * step(0.0, np.where(s < 0, 0.045, 0.120), np.where(s < 0, 0.150, 0.320) - np.hypot(x - np.where(s < 0, 0.32, 0.22), (y - np.where(s < 0, 0.46, 0.56)) * 0.85)))
    c = mix(c, hexc('f6d3a4'), front * 0.9 * step(0.130, 0.085, np.hypot(x + 0.28, y + 0.30)))
    return mix(c, hexc('2e160c'), 0.85 * step(0.74, 0.90, q[:, 1]))                                  # shade of the lashes


def flat(h):
    k = hexc(h)
    return lambda P, N: col(P, k)


# ================================================================ parts
def box_of(locks, pad=0.012):
    return tuple(np.min([s.lo for s in locks], 0) - pad), tuple(np.max([s.hi for s in locks], 0) + pad)


flo, fhi = box_of(FRINGE)
tlo, thi = box_of(TAIL, 0.015)
tlo = tuple(np.minimum(tlo, (-0.14, 0.93, -0.50)))
thi = tuple(np.maximum(thi, (0.12, 1.53, -0.105)))
parts = [
    Part('head', lambda P: smin(head_f(P), throat_f(P), 0.022), (-0.200, 0.925, -0.180), (0.200, 1.440, 0.200), 0.0032 * Q, 8800, head_paint, texel=2.0),
    Part('eyes', eye_f, (-0.097, 1.218, 0.075), (0.097, 1.302, 0.155), 0.0032 * Q, 1100, eye_paint, texel=3.0, mat='eye'),
    Part('brows', brow_f, (-0.110, 1.285, 0.05), (0.110, 1.345, 0.175), 0.0030 * Q, 520, flat('74371a'), texel=1.0),
    Part('hair', cap_f, (-0.190, 0.985, -0.205), (0.210, 1.485, 0.150), 0.0046 * Q, 3200, cap_paint, texel=1.3),
    Part('front_hair', front_f, (-0.200, 1.120, -0.140), (0.215, 1.490, 0.200), 0.0033 * Q, 7000, front_paint, texel=1.8, group=lambda P: (P[:, 0] > PART).astype(int)),
    Part('fringe', fringe_f, flo, fhi, 0.0030 * Q, 700, fringe_paint, texel=1.6, loose=True, group=nearest(FRINGE)),
    Part('ponytail', tail_f, tlo, thi, 0.0036 * Q, 7400, tail_paint, texel=1.3, loose=True, group=tail_group),
    Part('shirt', shirt_f, (-0.300, 0.700, -0.135), (0.300, 1.115, 0.135), 0.0052 * Q, 4300, shirt_paint),
    Part('sleeves', under_f, (-0.290, 0.672, -0.085), (0.290, 0.895, 0.070), 0.0044 * Q, 1500, under_paint, loose=True),
    Part('gloves', glove_f, (-0.290, 0.540, -0.075), (0.290, 0.772, 0.115), 0.0038 * Q, 4200, glove_paint, texel=1.1, loose=True),
    Part('dungarees', dung_f, (-0.215, 0.140, -0.135), (0.215, 0.965, 0.150), 0.0055 * Q, 6400, dung_paint, texel=1.15),
    Part('straps', straps_f, (-0.130, 0.840, -0.130), (0.130, 1.110, 0.140), 0.0042 * Q, 1200, straps_paint),
    Part('buckles', buckles_f, (-0.155, 0.770, 0.010), (0.155, 0.970, 0.155), 0.0026 * Q, 620, brass_paint, mat='metal'),
    Part('belt', belt_f, (-0.175, 0.715, -0.145), (0.175, 0.780, 0.145), 0.0042 * Q, 900, belt_paint),
    Part('pouches', pouches_f, (-0.190, 0.680, -0.170), (0.190, 0.792, 0.180), 0.0034 * Q, 1500, pouches_paint, texel=1.1),
    Part('bag', bag_f, (-0.275, 0.470, -0.010), (0.045, 0.760, 0.225), 0.0044 * Q, 1500, bag_paint, texel=1.3),
    Part('roll', roll_f, (-0.290, 0.620, -0.020), (0.045, 0.790, 0.240), 0.0036 * Q, 420, roll_paint, texel=1.2),
    Part('bag_things', bag_things_f, (-0.290, 0.640, -0.030), (0.045, 0.860, 0.240), 0.0036 * Q, 620, bag_things_paint, texel=0.8),
    Part('pocket', pocket_f, (0.030, 0.390, -0.020), (0.250, 0.620, 0.170), 0.0040 * Q, 760, pocket_paint, texel=1.1),
    Part('herbs', herbs_f, (0.010, 0.520, -0.040), (0.290, 0.760, 0.200), 0.0034 * Q, 1900, herbs_paint, texel=0.8),
    Part('boots', boot_f, (-0.270, 0.010, -0.120), (0.270, 0.284, 0.245), 0.0046 * Q, 2700, boot_paint),
    Part('soles', sole_f, (-0.270, -0.010, -0.120), (0.270, 0.042, 0.245), 0.0042 * Q, 900, flat('24150b'), texel=0.6),
]
NAMES = {p.name: p for p in parts}
if '--parts' in sys.argv:                                                                         # look at single parts only
    keep = sys.argv[sys.argv.index('--parts') + 1].split(',')
    parts = [p for p in parts if p.name in keep]
build(parts, log=lambda s: print(f'{time.time() - t0:5.1f}s', s), clean=True)
for p in parts:
    bad = ~np.isfinite(p.N).all(1)
    if bad.any():
        print('no normal:', p.name, int(bad.sum()), np.round(p.V[bad][:3], 4).tolist())
        p.N[bad] = [0, 1, 0]
F = union(parts)
shade(parts, F, reach=0.15, n=14 if QUICK else 26, steps=5, ground=0.0, fine=0.022 if QUICK else 0.010)
for p in parts:
    if p.name == 'eyes':
        p.ao = 0.55 + 0.45 * p.ao
    p.strength = 0.55 if p.name in ('head', 'eyes', 'brows', 'hair', 'front_hair', 'fringe') else 0.70 if p.name == 'ponytail' else 1.0                                  # cloth and hair take the deep warm shade of the painting, skin a light one
print(f'{time.time() - t0:5.1f}s occlusion', {p.name: int((~np.isfinite(p.ao)).sum()) for p in parts if not np.isfinite(p.ao).all()})


# ---------------------------------------------------------------- lids with a blink shape
def spot(name, p):
    """Atlas place of the painted point nearest to p."""
    q = NAMES[name]
    t = np.argmin(np.linalg.norm(q.V[q.T].mean(1) - np.asarray(p), axis=1))
    return q.UV.reshape(-1, 3, 2)[t].mean(0)


def lids():
    V0, V1, T, C = [], [], [], []
    na, steps = 15, (0, 0.2, 0.4, 0.6, 0.76, 0.85, 0.905, 1.0)
    still = (0, 0.2, 0.4, 0.6, 0.76, 0.90, 0.90, 1.0)           # open: the strip of the lash line is folded away
    ns = len(steps)
    for s in (1, -1):
        base = len(V0)
        for i in range(ns + 1):
            for k in range(na + 1):
                az = np.radians(-82 + 164 * k / na)
                edge0 = 63 - 45 * (abs(az) / np.radians(82)) ** 2.4
                edge1 = -60 + 30 * (abs(az) / np.radians(82)) ** 2.0
                sc = 1.075 if i < ns else 1.0
                for edge, dst, st in ((edge0, V0, still), (edge1, V1, steps)):
                    el = np.radians(86 + (edge - 86) * st[min(i, ns - 1)])
                    p = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)]) * EYE_R * sc
                    if i == ns - 1:                               # lashes: the edge swings out at the outer corner
                        k_ = max(0.0, np.degrees(az) * s - 38) / 44
                        p = p + np.array([s * 0.0050, 0.0036 if dst is V0 else -0.0020, 0.0026]) * k_ ** 1.5 + np.array([0, 0, 0.0012])
                    dst.append(EYE * [s, 1, 1] + p)
                C.append(i)
        for i in range(ns):
            for k in range(na):
                a = base + i * (na + 1) + k
                b = a + na + 1
                T += [[a, b, a + 1], [a + 1, b, b + 1]]
    V0, V1, T, C = np.array(V0), np.array(V1), np.array(T), np.array(C)
    n, n1 = np.zeros_like(V0), np.zeros_like(V0)
    fn = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
    ctr = np.where(V0[T[:, 0], 0] > 0, 1, -1)[:, None] * [1, 0, 0] * EYE + [0, 1, 1] * EYE
    rim = C[T].min(1) >= ns - 1
    flip = np.where(rim, fn @ [0, -0.7, 0.3], ((V0[T].mean(1) - ctr) * fn).sum(1)) < 0
    T[flip] = T[flip][:, ::-1]
    fn[flip] *= -1
    f1 = np.cross(V1[T[:, 1]] - V1[T[:, 0]], V1[T[:, 2]] - V1[T[:, 0]])
    for c in range(3):
        np.add.at(n, T[:, c], fn)
        np.add.at(n1, T[:, c], f1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-9)
    row = C[T].min(1)
    lash = (row >= ns - 2) | (row == ns - 3)                      # the edge itself and the line that shows when the eye is shut
    skin = {}
    for s in (1, -1):                                             # the lid goes on in the colour of the skin beside and above the eye, column by column
        for k in range(na):
            a = np.radians(-82 + 164 * (k + 0.5) / na)
            skin[s, k] = spot('head', EYE * [s, 1, 1] + EYE_R * [1.32 * np.sin(a), 1.32 * np.cos(a), 0.45])
    own = np.array([skin[1 if t < len(T) // 2 else -1, (t % (len(T) // 2)) // 2 % na] for t in range(len(T))])
    uv = np.where(np.repeat(lash, 3)[:, None], LASH, np.repeat(own, 3, axis=0)).astype(F32)
    return V0.astype(F32), V1.astype(F32), n.astype(F32), n1.astype(F32), T, uv


# ---------------------------------------------------------------- weights
j, binr = read_glb(src)
J = {j['nodes'][k]['name']: i for i, k in enumerate(j['skins'][0]['joints'])}


def blend(*pairs):
    """pairs of (joint, weight arrays) to JOINTS and WEIGHTS"""
    n = len(pairs[0][1])
    W = np.zeros((n, len(J)))
    for name, w in pairs:
        W[:, J[name]] += w
    W = np.maximum(W, 0)
    W /= W.sum(1, keepdims=True)
    o = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, o, 1)
    w[w < 0.004] = 0
    w /= w.sum(1, keepdims=True)
    o = np.where(w > 0, o, 0)
    return o.astype(np.uint8), w.astype(F32)


def settled(V, N):
    """The face as it rests: the lips close to a fine line, the far eye sits a little higher as in the painting."""
    def go(P):
        P = P.copy()
        ym, full = smile(P[:, 0])
        a = gape(P[:, 0])[0]
        v, rest = P[:, 1] - ym, np.minimum(a, GAPE[2])
        w = np.abs(v)
        near = step(0.05, 0.08, P[:, 2])
        to = np.where(w < a, w * rest / np.maximum(a, 1e-6), w - (a - rest) * (1 - step(0, 0.024, w - a)))
        P[:, 1] = P[:, 1] + (np.sign(v) * to - v) * near
        P[:, 1] = P[:, 1] + (0.0073 + 0.16 * (P[:, 1] - EYE[1])) * np.exp(-((P[:, 0] - EYE[0]) / 0.040) ** 2 - ((P[:, 1] - EYE[1]) / 0.050) ** 2) * near
        return P
    V = np.asarray(V, float)
    e = 2e-5
    grow = (go(V + [0, e, 0]) - go(V - [0, e, 0]))[:, 1] / (2 * e)
    M = np.asarray(N, float) / np.stack([np.ones(len(V)), np.clip(grow, 0.15, 5), np.ones(len(V))], 1)
    return go(V).astype(F32), (M / np.linalg.norm(M, axis=1, keepdims=True)).astype(F32)


def spinal(y):
    a = step(SPINE - 0.07, SPINE + 0.07, y)
    b = step(CHEST - 0.09, CHEST + 0.06, y)
    return ('hips', 1 - a), ('spine', a * (1 - b)), ('chest', a * b)


def leg_weights(x, y, hip=True):
    th = step(HIPS + 0.040, HIPS - 0.085, y)
    sh = step(KNEE[1] + 0.055, KNEE[1] - 0.055, y)
    r = step(-0.028, 0.028, x)
    o = [(k, v * (1 - th)) for k, v in spinal(y)]
    for s, k in (('_r', r), ('_l', 1 - r)):
        o += [('thigh' + s, th * (1 - sh) * k), ('shin' + s, th * sh * k)]
    return o


def weights(p):
    V = p.V
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    one = np.ones(len(V))
    n = p.name
    if n == 'head':
        neck = step(1.040, 1.092, y + 0.9 * np.maximum(z - 0.045, 0) * step(1.045, 1.080, y))
        ym = smile(x)[0]
        jw = step(1.139, 1.104, y) * step(0.020, 0.090, z) * step(0.105, 0.060, np.abs(x)) * step(1.065, 1.090, y)
        a = gape(x)[0]
        k = step(0.0010, 0.0036, a)
        low = step(lerp(0.0085, -0.0006, k), lerp(-0.0085, -0.0046, k), y - ym) * step(0.08, 0.10, z)              # between the lips the step lies inside the mouth; at its corners it is wider than the mesh is fine
        jw = np.maximum(jw, low * step(1.065, 1.090, y) * step(0.073, 0.048, np.abs(x)))
        return blend(('chest', 1 - neck), ('head', neck * (1 - jw)), ('jaw', neck * jw))
    if n in ('eyes', 'brows', 'hair', 'front_hair', 'fringe'):
        return blend(('head', one))
    if n == 'ponytail':
        t = step(PTIP[1] + 0.075, PTIP[1] - 0.075, y)
        return blend(('pony_base', 1 - t), ('pony_tip', t))
    side = x > 0
    if n in ('sleeves', 'wrists', 'gloves'):
        hand = one if n == 'gloves' else (step(WRIST[1] + 0.022, WRIST[1] - 0.022, y) if n == 'wrists' else 0 * one)
        return blend(('forearm_r', (1 - hand) * side), ('hand_r', hand * side), ('forearm_l', (1 - hand) * ~side), ('hand_l', hand * ~side))
    if n == 'shirt':
        ax = np.abs(x)
        along = (np.stack([ax, y, z], 1) - SL_A) @ SL_D
        arm = step(0.000, 0.090, along) * step(0.084, 0.140, ax)
        fore = 0.42 * step(ELBOW[1] + 0.045, ELBOW[1] - 0.010, y) * arm
        w = [(k, v * (1 - arm)) for k, v in spinal(y)]
        return blend(*w, ('upper_arm_l', (arm - fore) * ~side), ('upper_arm_r', (arm - fore) * side), ('forearm_l', fore * ~side), ('forearm_r', fore * side))
    if n == 'dungarees':
        return blend(*leg_weights(x, y))
    if n in ('pocket', 'herbs'):
        return blend(('thigh_r', one))
    if n in ('boots', 'soles'):
        ft = step(ANKLE[1] + 0.012, ANKLE[1] - 0.048, y)
        o = []
        for s, k in (('_r', side), ('_l', ~side)):
            o += [('shin' + s, (1 - ft) * k), ('foot' + s, ft * k)]
        return blend(*o)
    if n in ('belt', 'pouches'):
        return blend(*spinal(np.full(len(V), BY)))
    if n in ('bag', 'bag_things', 'roll'):
        t = 0.30 * step(0.66, 0.52, y)
        return blend(('hips', 0.62 * (1 - t)), ('spine', 0.38 * (1 - t)), ('thigh_l', t))
    return blend(*spinal(y))                                       # straps, buckles


# ---------------------------------------------------------------- file: rig and actions copied, mesh replaced
size = 1024 if QUICK else 2048
TOUCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_leina.json')               # broad touches of colour, measured with touch.py
if os.path.exists(TOUCH) and '--plain' not in sys.argv:
    for n, q in json.load(open(TOUCH)).items():
        for p in parts:
            if p.name == n:
                p.light = touches(q['at'], q['r'], q.get('lines', ()))                      # a layer of its own: the texture of the model holds no light
if '--shape' in sys.argv:
    save_shape(out.replace('.glb', '_shape.npz'), parts, weights, [j['nodes'][k]['name'] for k in j['skins'][0]['joints']])
tex, key = bake(parts, size, tint=(0.46, 0.30, 0.25), strength=1.0, fill=tuple(HAIR_D), layer=True)
open(out.replace('.glb', '_key.png'), 'wb').write(png_bytes(key))                                    # the light of the key picture, only for that stance and that hour
# a free corner of the atlas becomes the colour of the lashes
used = np.zeros((size, size), bool)
for p in parts:
    u = np.clip((p.UV.reshape(-1, 2) * size).astype(int), 0, size - 1)
    used[u[:, 1], u[:, 0]] = True
free = None
for k in (size // 64, size // 100, size // 170, size // 256):
    free = free or next(((a, b, k) for a in range(size - 2 * k, k, -k) for b in range(size - 2 * k, k, -k) if not used[a - k:a + 2 * k, b - k:b + 2 * k].any()), None)
assert free, 'no room in the atlas for the colour of the lashes'
a, b, k = free
tex[a:a + k, b:b + k] = hexc('3b1a0c')
LASH = np.array([(b + k / 2) / size, (a + k / 2) / size])
print(f'{time.time() - t0:5.1f}s paint', 'lash corner', free)
g = Glb('clay.py (own model), rig and actions from the project file')
keep_acc = [j['skins'][0]['inverseBindMatrices']]
for a in j['animations']:
    for s in a['samplers']:
        keep_acc += [s['input'], s['output']]
remap = {}
for a in keep_acc:
    if a in remap:
        continue
    acc = dict(j['accessors'][a])
    bv = j['bufferViews'][acc['bufferView']]
    o = bv.get('byteOffset', 0) + acc.pop('byteOffset', 0)
    n = acc['count'] * {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[acc['type']] * 4
    assert acc['componentType'] == 5126 and not bv.get('byteStride')
    acc['bufferView'] = g.view(binr[o:o + n])
    g.j['accessors'].append(acc)
    remap[a] = len(g.j['accessors']) - 1
g.j['nodes'] = json.loads(json.dumps(j['nodes']))
g.j['scenes'] = json.loads(json.dumps(j['scenes']))
g.j['skins'] = json.loads(json.dumps(j['skins']))
g.j['skins'][0]['inverseBindMatrices'] = remap[j['skins'][0]['inverseBindMatrices']]
g.j['animations'] = json.loads(json.dumps(j['animations']))
for a in g.j['animations']:
    for s in a['samplers']:
        s['input'], s['output'] = remap[s['input']], remap[s['output']]
ti = g.image(png_bytes(tex), 'leina_basecolor')
mats = dict(main=g.material('Leina_painted', tex=ti, rough=0.86), eye=g.material('Leina_eyes', tex=ti, rough=0.55), metal=g.material('Leina_metal', tex=ti, rough=0.45))
prims, counts = [], {}
WEIGHTS = {p.name: weights(p) for p in parts}
for p in parts:
    if p.name in ('head', 'eyes', 'brows'):
        p.V, p.N = settled(p.V, p.N)
for m in ('main', 'eye', 'metal'):
    group = [p for p in parts if p.mat == m]
    if not group:
        continue
    V = np.concatenate([p.V for p in group])
    N = np.concatenate([p.N for p in group])
    off = np.cumsum([0] + [len(p.V) for p in group])
    T = np.concatenate([p.T + o for p, o in zip(group, off)])
    UV = np.concatenate([p.UV.reshape(-1, 2) for p in group])
    w = [WEIGHTS[p.name] for p in group]
    prims.append(g.prim(V, N, T, mats[m], uv=UV, joints=np.concatenate([a for a, _ in w]), weights=np.concatenate([b for _, b in w])))
for p in parts:
    counts[p.name] = len(p.T)
mesh_node = next(i for i, n in enumerate(g.j['nodes']) if 'mesh' in n)
g.j['nodes'][mesh_node]['mesh'] = g.mesh('Leina_body', prims)
if 'head' in [p.name for p in parts]:
    V0, V1, Nl, Nl1, Tl, Ul = lids()
    (V0, Nl), (V1, Nl1) = settled(V0, Nl), settled(V1, Nl1)
    lm = g.material('Leina_lids', tex=ti, rough=0.86, two_sided=True)
    jj = np.zeros((len(V0), 4), np.uint8)
    jj[:, 0] = J['head']
    ww = np.zeros((len(V0), 4), F32)
    ww[:, 0] = 1
    lid = g.mesh('Leina_lids', [g.prim(V0, Nl, Tl, lm, uv=Ul, joints=jj, weights=ww, morphs=[(V1 - V0, Nl1 - Nl)])], targets=['blink'])
    parent = next(i for i, n in enumerate(g.j['nodes']) if mesh_node in n.get('children', []))
    g.j['nodes'].append(dict(name='leina_lids', mesh=lid, skin=0))
    g.j['nodes'][parent]['children'].append(len(g.j['nodes']) - 1)
    counts['lids'] = len(Tl)
g.save(out)
json.dump(dict(parts=counts, triangles=sum(counts.values()), texture=size), open(out.replace('.glb', '_parts.json'), 'w'), indent=1)
print(f'{time.time() - t0:5.1f}s', sum(counts.values()), 'triangles', counts)
