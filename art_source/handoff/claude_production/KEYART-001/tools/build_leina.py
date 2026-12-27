"""Leina, sculpted in code after the approved painting and bound to the original 20-bone rig.

Run: python3 build_leina.py <leina_original_rig.glb> <out.glb> [--quick]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
import json
import os
import sys
import time
import numpy as np
import eyes
from clay import *

src, out = sys.argv[1], sys.argv[2]
QUICK = '--quick' in sys.argv
Q = 1.35 if QUICK else 1.0
CONTACT = 1.0            # soft dark painted where one thing lies on another: the stem in the raised glove, under the flaps of the small bags, under the roll on the olive bag. 0 leaves it out; Part.strength does the same for the baked occlusion
t0 = time.time()

# rig points in rest pose (metres)
HIPS, SPINE, CHEST, HEAD = 0.5991, 0.7298, 0.9150, 1.0675
SHOULDER, ELBOW, WRIST = np.array([0.182, 1.0185, 0.0]), np.array([0.2248, 0.8388, 0.0]), np.array([0.2248, 0.7081, 0.015])
KNEE, ANKLE = np.array([0.1065, 0.3704, 0.010]), np.array([0.1092, 0.1743, 0.0])
PONY, PTIP = np.array([0.0, 1.4161, -0.145]), np.array([0.0, 1.2854, -0.190])

SKIN = hexc('d08a70')
HAIR, HAIR_D, HAIR_L = hexc('68321c'), hexc('34150a'), hexc('90492a')
SHIRT = hexc('cc7626')
CREAM = hexc('dcc09a')
CORAL, CORAL_D, CORAL_L = hexc('b04228'), hexc('6e2214'), hexc('c95a38')
OLIVE, OLIVE_L = hexc('35370e'), hexc('727a1e')
GLOVE, CUFF = hexc('d29450'), hexc('a39a5e')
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
EYE_AT, EYE_HALF = (0.0565, 1.2510), (0.0225, 0.0275)                  # middle and half size of the visible eye
MW, MOUTH_Y = 0.0525, 1.1610                                           # half width of the smile
JAW = np.array([1.2235, 0.0200, 0.1200, 0.0867, 0.1243])               # lower face: y, z, half width, half height, half depth
CHIN = np.array([1.1343, 0.0787, 0.0663, 0.0373, 0.0631])


def smile(x):
    u = np.abs(x) / MW
    return MOUTH_Y + 0.0190 * np.minimum(u, 1.2) ** 2.0, np.sqrt(np.clip(1 - u ** 2, 0, 1))


GAPE = [0.0050, 0.0105, 0.0004]                                        # the mouth is modelled open and closed afterwards: half height and depth as modelled, half height at rest


def gape(x):
    """Half height and depth of the open mouth, by the place across."""
    full = smile(x)[1]
    return GAPE[0] * full ** 0.9, GAPE[1] * full ** 0.8


def shut(v, a, rest):
    """Distance from the line between the lips once the mouth, modelled open by a, is closed to rest."""
    w = np.abs(v)
    return np.where(w < a, w * rest / np.maximum(a, 1e-6), w - (a - rest) * (1 - step(0, 0.024, w - a)))


def lips(P):
    """The lips and the edge of the mouth, where every vertex counts."""
    ym, full = smile(P[:, 0])
    return (np.abs(P[:, 1] - ym) < 0.0090) & (np.abs(P[:, 0]) < MW + 0.004) & (P[:, 2] > 0.06) & (-face_f(P, True) < 0.0065)


def mouth(P):
    """Region numbers for the unwrap: the inside of the mouth lies apart from the face."""
    return ((np.abs(P[:, 0]) < MW + 0.01) & (np.abs(P[:, 1] - MOUTH_Y) < 0.040) & (P[:, 2] > 0.05) & (-face_f(P, True) > 0.0046)).astype(int)


def inside(P):
    """1 inside the open mouth, 0 on the skin."""
    box = (np.abs(P[:, 0]) < MW + 0.012) & (np.abs(P[:, 1] - MOUTH_Y) < 0.045) & (P[:, 2] > 0.05)
    return step(0.0004, 0.0020, -face_f(P, True)) * box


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


def face_only(P):
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, (0.0640, 1.1900, 0.0930), (0.0460, 0.0400, 0.0380)), 0.050)           # round cheeks
    d = smax(d, -ellipsoid(M, (0.0570, 1.2560, 0.1830), (0.0400, 0.0450, 0.0420)), 0.040)          # shallow, wide sockets
    d = smin(d, cone(M, (0, 1.2280, 0.1310), (0, 1.2080, 0.1390), 0.0030, 0.0060), 0.026)         # bridge
    d = smin(d, ellipsoid(M, (0, 1.1970, 0.1470), (0.0165, 0.0135, 0.0145)), 0.012)               # a small round nose
    return smin(d, ellipsoid(M, (0, 1.1190, 0.1130), (0.0270, 0.0170, 0.0170)), 0.030)            # chin


def face_f(P, whole=False):
    d = face_only(P)
    ym, full = smile(P[:, 0])
    s, front = d, P[:, 2] > 0.05
    a, deep = gape(P[:, 0])
    u = np.abs(P[:, 0]) / MW
    low = np.hypot((P[:, 1] - ym + a + 0.0085) * 0.60, s + 0.004) - 0.0062 + 0.022 * step(0.10, 1.00, u)
    d = smin(d, np.where(front, low, 1), 0.013)                                                    # a small lower lip
    ye = smile(np.array([MW]))[0][0]
    d = d + 0.0018 * gauss(mirror(P), (MW + 0.0010, ye, 0.1250), (0.0090, 0.0090, 0.0400))         # where the smile ends
    if whole:
        return d
    slot = smax(np.abs(P[:, 1] - ym) * 0.92 - a, -s - deep, 0.003) + 0.030 * step(0.96, 1.06, u)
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
STRAP_X = ([0.0675, 0.0680, 0.0692, 0.0739, 0.0805, 0.0880, 0.0920, 0.0930], [0.0800, 0.0800, 0.0795, 0.0770, 0.0760, 0.0800, 0.0860, 0.0880])      # near and far side
STRAP_W = 0.0180


def strap_x(P):
    """Distance of the straps from the middle, in front and behind."""
    y, z, near = P[:, 1], P[:, 2], P[:, 0] < 0
    f = np.where(near, np.interp(y, STRAP_Y, STRAP_X[0]), np.interp(y, STRAP_Y, STRAP_X[1])).astype(F32)
    b = np.where(near, 0.0930, 0.0890) - np.where(near, 0.071, 0.067) * step(1.02, 0.86, y)
    return lerp(b, f, step(-0.034, 0.018, z)).astype(F32)


def collar(P):
    """Positive above the round neckline of the shirt, which hangs a little lower in front."""
    return (P[:, 1] - np.interp(P[:, 2], [-0.080, -0.020, 0.050], [1.066, 1.052, 1.020]).astype(F32)) * 0.85


def cloth(P):
    """What the shirt covers: the body and the start of the neck."""
    return smin(torso(P), cone(mirror(P), (0, 0.9950, -0.010), (0, 1.0750, -0.012), 0.0680, 0.0600), 0.018)


NECK = [0.0540, 0.0500]


def throat_f(P):
    d = smin(cone(P, (0, 0.995, -0.012), (0, 1.135, -0.002), NECK[0], NECK[1]), torso(P) + 0.0130, 0.036)
    return smax(d, np.maximum(0.905 - P[:, 1], np.abs(P[:, 0]) - 0.104), 0.010)


SL_A, SL_M, SL_B = np.array([0.0980, 0.9800, -0.002]), np.array([0.1416, 0.9461, 0.0005]), np.array([0.2127, 0.8409, 0.0])      # sleeve: at the neck, on the shoulder, at the hem
SL_R = [0.0459, 0.0515, 0.0440]
SL_D = unit([0.1130, -0.1150, 0.0020])


def shirt_f(P):
    M = mirror(P)
    d = cloth(P)
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    d = smin(d, smin(cone(M, SL_A, SL_M, SL_R[0], SL_R[1]), cone(M, SL_M, SL_B + SL_D * 0.03, SL_R[1], SL_R[2]), 0.020), 0.036) + folds(P) * step(1.050, 1.000, P[:, 1])
    d = smax(d, np.where(M[:, 0] > 0.15, along, -1), 0.006)
    d = smax(d, -cone(M, SL_B + SL_D * 0.018, SL_B + SL_D * 0.08, 0.0415, 0.0460), 0.005)           # hollow only as deep as one can look in
    d = smin(d, ring(M, SL_B - SL_D * 0.007, SL_D, 0.0500, 0.0066, 1.7), 0.005)                    # hem of the sleeve
    up = collar(P)
    s = d
    d = smax(d, up, 0.005)
    d = smin(d, smax(np.hypot(up + 0.002, s + 0.0005) - 0.0068, np.abs(M[:, 0]) - 0.100, 0.012), 0.005)
    return smax(d, 0.715 - P[:, 1], 0.01)


FRECKLES = [(0.0430, 1.2080, 0.0024), (0.0540, 1.2030, 0.0020), (0.0640, 1.2085, 0.0025), (0.0500, 1.1945, 0.0019), (0.0610, 1.1950, 0.0021), (0.0730, 1.2020, 0.0019)]


def head_paint(P, N):
    """One even peach skin tone, soft red on both cheeks, on the nose and in the ears, freckles, a warm line for the smile. No light and no shade."""
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.012 * fbm(P, 24, 2, 3)[:, None])
    c = mix(c, hexc('c5583f'), 0.70 * gauss(M, (0.0780, 1.1910, 0.110), (0.027, 0.021, 0.060)))      # cheeks
    c = mix(c, hexc('c75c44'), 0.46 * gauss(M, (0.0, 1.1930, 0.164), (0.019, 0.015, 0.022)))         # nose
    e = ear_f(M)
    c = mix(c, hexc('bd5638'), 0.62 * step(0.006, -0.002, e) * step(0.128, 0.146, M[:, 0]))
    ym, full = smile(P[:, 0])
    v, front, u = P[:, 1] - ym, step(0.06, 0.09, P[:, 2]), np.abs(P[:, 0]) / MW
    a = gape(P[:, 0])[0]
    lip = np.abs(v) - a
    c = mix(c, hexc('9c4425'), 0.80 * front * np.exp(-(np.maximum(lip - 0.0014, 0) / (0.0040 + 0.0046 * full)) ** 2) * step(1.12, 0.84, u))                      # rosy lips with a soft edge
    c = mix(c, hexc('b65138'), 0.30 * front * step(-0.0010, 0.0016, -(v + a)) * step(0.0120, 0.0045, -(v + a)) * step(0.85, 0.40, u))      # lower lip
    c = mix(c, hexc('913c29'), 0.40 * front * np.exp(-(np.maximum(lip, 0) / 0.0022) ** 2) * step(MW + 0.003, MW - 0.008, np.abs(P[:, 0])))
    deep = -face_f(P, True)
    c = mix(c, hexc('521a14'), front * step(0.0026, 0.0050, deep) * step(0.0004, -0.0010, lip) * step(0.99, 0.80, u))
    c = mix(c, hexc('c0594a'), 0.85 * front * step(0.0045, 0.0070, deep) * step(-0.0024, -0.0036, v) * step(0.62, 0.40, u))      # tongue
    line, w = shut(P[:, 1] - ym, a, np.minimum(a, GAPE[2])), 0.0011 * full ** 0.6 + 0.0009
    c = mix(c, hexc('6e2a18'), 0.86 * front * step(w + 0.0014, w - 0.0008, line) * step(1.03, 0.97, u) * step(0.0055, 0.0040, deep))      # the smile, drawn where the lips meet
    ends = np.hypot(np.abs(P[:, 0]) - MW + 0.0008, P[:, 1] - smile(np.array([MW]))[0][0])
    c = mix(c, hexc('6e2a18'), 0.86 * front * step(0.0036, 0.0016, ends) * step(0.0055, 0.0040, deep))                             # round ends
    fr = np.zeros(len(P), F32)
    for k, (fx, fy, r) in enumerate(FRECKLES):
        for s in (-1, 1):
            x, y = s * (fx + 0.0015 * s), fy + 0.0012 * s * (-1) ** k
            fr = np.maximum(fr, step(r + 0.0007, r - 0.0007, np.hypot(P[:, 0] - x, P[:, 1] - y)) * (P[:, 2] > 0.05))
    return mix(c, hexc('9f4c2c'), 0.55 * fr)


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


# where the hair that is drawn back ends over the face, by height; and where the swept hair of the front ends towards the back
HY = [1.02, 1.08, 1.12, 1.16, 1.20, 1.235, 1.28, 1.33, 1.37, 1.40, 1.44]
HZ = [-0.110, -0.092, -0.074, -0.056, -0.034, 0.000, 0.030, 0.055, 0.070, 0.080, 0.090]
FY, FZ = [1.16, 1.235, 1.28, 1.33, 1.37, 1.41, 1.45, 1.48], [-0.075, -0.026, -0.006, 0.000, -0.010, -0.030, -0.055, -0.070]


def turn_about(P, axis, start):
    """Angle from the axis and the way round it, from the direction start."""
    q = P - HC.astype(F32)
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    a = unit(axis)
    x = unit(np.asarray(start) - a * np.dot(start, a))
    y = np.cross(a, x)
    return np.arccos(np.clip(q @ a.astype(F32), -1, 1)), np.arctan2(q @ y.astype(F32), q @ x.astype(F32))


# The hair in front is swept from a parting above the far eye. The hairline runs in circles round a point on the cheek, traced from the painting.
PART = 0.036
SWEEP = ((np.array([0.466, -0.441, 0.767]), 1, 74.0, [(-0.4, 5.0), (0.05, 0.5), (0.28, -2.5), (0.55, -5.5), (0.72, -5.0), (0.88, -1.5), (1.04, 2.0), (1.23, 4.0), (1.45, 3.5), (1.60, 2.0), (2.2, 5.0)]),
         (np.array([-0.680, -0.391, 0.619]), -1, 95.5, [(-0.4, 1.0), (0.05, 0.3), (0.19, 1.4), (0.34, 0.8), (0.53, -0.4), (0.70, -2.0), (0.90, -3.0), (1.20, 0.0), (1.8, 6.0)]))
TOP_ = np.array([PART, 1.391, 0.101]) - HC
CAM_H = unit([-0.463, 0.269, 0.845])                                                                 # on the head: towards the camera of the key picture


def fat(C, W, seed, N=None, flat=0.62, n=26, tone=None, sink=0.0):
    """One big smooth lock with half widths W along the points C, round on top and pointed at its end. sink: its root lies that deep below the first point."""
    C, W = np.array(C, float), np.asarray(W, float)
    C[0] = C[0] - outward(C[0]) * sink
    return Lock(C, W, np.maximum(W * flat, 0.0022), N or outward, n, seed, tone)


NEAR = [fat(c, w, 40 + i, sink=0.0090) for i, (c, w) in enumerate([                                    # from the parting over the near brow to the ear, each lies over the next one
    ([[0.0448, 1.4120, 0.0792], [0.0225, 1.3939, 0.1223], [-0.0020, 1.3715, 0.1420], [-0.0250, 1.3480, 0.1500], [-0.0400, 1.3210, 0.1525]], [0.0070, 0.0170, 0.0205, 0.0160, 0.0028]),
    ([[0.0330, 1.4230, 0.0640], [-0.0100, 1.4080, 0.1120], [-0.0420, 1.3830, 0.1310], [-0.0690, 1.3490, 0.1390], [-0.0850, 1.3070, 0.1410]], [0.0080, 0.0200, 0.0245, 0.0195, 0.0028]),
    ([[0.0060, 1.4290, 0.0560], [-0.0450, 1.4130, 0.0950], [-0.0800, 1.3840, 0.1110], [-0.1050, 1.3420, 0.1160], [-0.1170, 1.2900, 0.1170]], [0.0080, 0.0220, 0.0275, 0.0215, 0.0028]),
    ([[-0.0325, 1.4270, 0.0430], [-0.0870, 1.4040, 0.0790], [-0.1180, 1.3660, 0.0900], [-0.1340, 1.3130, 0.0880], [-0.1330, 1.2520, 0.0830]], [0.0080, 0.0240, 0.0305, 0.0245, 0.0030]),
    ([[-0.0783, 1.4073, 0.0350], [-0.1241, 1.3632, 0.0580], [-0.1450, 1.3058, 0.0560], [-0.1460, 1.2554, 0.0480], [-0.1370, 1.2130, 0.0420], [-0.1290, 1.1800, 0.0480]], [0.0080, 0.0240, 0.0300, 0.0270, 0.0170, 0.0030]),
])]
FARL = [fat(c, w, 50 + i, sink=0.0090) for i, (c, w) in enumerate([                                    # from the parting down the far side: beside the brow, a round curl that turns in below the ear, back over the ear
    ([[0.0402, 1.4165, 0.0813], [0.0655, 1.3931, 0.1128], [0.0918, 1.3581, 0.1223], [0.1144, 1.3145, 0.1159], [0.1306, 1.2702, 0.1023]], [0.0070, 0.0165, 0.0225, 0.0190, 0.0030]),
    ([[0.0558, 1.4401, 0.0547], [0.0812, 1.4317, 0.0674], [0.1086, 1.4091, 0.0824], [0.1376, 1.3559, 0.0855], [0.1519, 1.3082, 0.0758], [0.1646, 1.2769, 0.0694], [0.1655, 1.2469, 0.0613], [0.1532, 1.2218, 0.0526]], [0.0095, 0.0190, 0.0240, 0.0285, 0.0262, 0.0232, 0.0165, 0.0030]),
    ([[0.0670, 1.4436, 0.0224], [0.0945, 1.4330, 0.0305], [0.1242, 1.4097, 0.0405], [0.1574, 1.3498, 0.0365], [0.1701, 1.2934, 0.0205], [0.1657, 1.2492, -0.0004], [0.1522, 1.2186, -0.0202]], [0.0095, 0.0195, 0.0245, 0.0290, 0.0270, 0.0180, 0.0040]),
])]
FILL = [fat(c, w, 60 + i, sink=0.0080) for i, (c, w) in enumerate([                                    # thinner ones that lie in the gaps, a little deeper
    ([[0.0440, 1.4115, 0.0830], [0.0325, 1.3900, 0.1255], [0.0170, 1.3710, 0.1430], [0.0045, 1.3560, 0.1500], [-0.0045, 1.3410, 0.1530]], [0.0060, 0.0125, 0.0140, 0.0105, 0.0025]),
    ([[0.0330, 1.4170, 0.0700], [0.0045, 1.3985, 0.1150], [-0.0258, 1.3725, 0.1360], [-0.0480, 1.3480, 0.1420], [-0.0595, 1.3245, 0.1435]], [0.0060, 0.0130, 0.0150, 0.0115, 0.0025]),
    ([[0.0150, 1.4250, 0.0600], [-0.0305, 1.4080, 0.1015], [-0.0660, 1.3780, 0.1190], [-0.0870, 1.3480, 0.1230], [-0.0980, 1.3150, 0.1245]], [0.0060, 0.0145, 0.0170, 0.0130, 0.0025]),
    ([[-0.0150, 1.4270, 0.0500], [-0.0670, 1.4060, 0.0855], [-0.1000, 1.3710, 0.0985], [-0.1190, 1.3330, 0.0980], [-0.1270, 1.2880, 0.0960]], [0.0060, 0.0155, 0.0185, 0.0140, 0.0025]),
])]
FRONT = NEAR + FARL + FILL


def hairline(P, k):
    """Distance from the smooth hairline on one side of the parting, positive in the hair."""
    axis, side, r0, table = SWEEP[k]
    th, al = turn_about(P, axis, TOP_)
    base = np.radians(r0 + np.interp(al * side, [a for a, _ in table], [b for _, b in table])).astype(F32)
    return ((th - base) * np.linalg.norm(P - HC.astype(F32), axis=1)).astype(F32)


def far_full(P):
    """The hair stands higher on the far side of the parting, as in the painting."""
    return 0.0165 * step(0.005, 0.085, P[:, 0]) * step(1.23, 1.31, P[:, 1])


def ground_f(P):
    """The closed hair below the locks of the front: thin, with an even edge. Behind it the hair is drawn to the tail."""
    s = skull(P)
    d = None
    back = P[:, 2] - np.interp(P[:, 1], FY, FZ).astype(F32) + 0.040 * step(0.030, 0.100, P[:, 0])
    low = np.interp(P[:, 2], [-0.10, -0.04, 0.045, 0.075, 0.095, 0.110, 0.13], [1.300, 1.258, 1.250, 1.247, 1.232, 1.216, 1.200]).astype(F32)          # above the near ear it goes back
    low = np.where(P[:, 0] > 0, np.interp(P[:, 2], [-0.10, -0.04, 0.02, 0.05, 0.08, 0.12], [1.300, 1.262, 1.246, 1.250, 1.264, 1.292]).astype(F32), low)
    for k in (0, 1):
        edge = hairline(P, k) - 0.007
        e = (s - 0.0105 * (0.45 + 0.55 * step(0.0, 0.034, edge)) - 0.70 * far_full(P) * step(0.0, 0.030, edge)) * 0.85
        e = smax(e, -edge * 0.85, 0.007)
        e = smax(e, (P[:, 0] - PART) * (1 if k == 0 else -1) - 0.040 * step(1.392, 1.428, P[:, 1]), 0.0045)
        d = e if d is None else smin(d, e, 0.0060)
    d = smax(d, (low - P[:, 1]) * 0.8, 0.012)
    return smax(d, -back * 0.8, 0.004)


def front_f(P, sheet=False):
    d = ground_f(P)
    if sheet:
        return d
    for q in FRONT:
        e, x, y = q.at(P, True)
        d = smin(d, e, lerp(0.0200, 0.0065, step(0.05, 0.50, y)))                                      # grown together at the root, a crisp crease further down
    return d


def front_group(P):
    """Regions for the unwrap: the ground on both sides of the parting, then every lock."""
    g = np.argmin(np.stack([ground_f(P)] + [q.at(P) for q in FRONT]), 0)
    return np.where(g == 0, (P[:, 0] > PART).astype(int), 1 + g)


def pillow(s, seed, soft=0.08):
    """Broad round locks side by side along the number s, with a soft valley between them: height 0..1 and the lock's own number 0..1."""
    i = np.floor(s)
    h = np.modf(np.abs(np.sin(i * 12.9898 + seed * 78.233) * 43758.5453))[0].astype(F32)
    x = np.sqrt((0.5 - np.abs(s - i - 0.5)) ** 2 + soft ** 2) - soft
    return 1 - np.clip(1 - x / (np.sqrt(0.25 + soft ** 2) - soft), 0, 1) ** 2.4, h


def combed(P):
    """Locks of the hair that is drawn back to the tail: height, own number, fine strands, way along."""
    a, r = comb(P)
    a = a + 0.13 * np.sin(2 * a + 0.6) + 0.06 * np.sin(3 * a - 1.1)                                       # broad and narrow ones in turn
    s = np.mod(a / (2 * np.pi) * 13 + 0.16 * np.sin(r * 3.0), 13)
    big, own = pillow(s, 11)
    return big, own, s * 8.0, r


NAPE = [([[-0.1130, 1.2820, -0.0760], [-0.1450, 1.2330, -0.0830], [-0.1480, 1.1660, -0.0800], [-0.1330, 1.1030, -0.0760], [-0.1170, 1.0500, -0.0740], [-0.1200, 1.0060, -0.0730]], [0.0120, 0.0190, 0.0215, 0.0205, 0.0155, 0.0030]),
        ([[-0.0950, 1.2760, -0.0950], [-0.1200, 1.2200, -0.0960], [-0.1170, 1.1640, -0.0900], [-0.1040, 1.1070, -0.0840], [-0.0900, 1.0600, -0.0800], [-0.0880, 1.0230, -0.0750]], [0.0120, 0.0190, 0.0205, 0.0190, 0.0140, 0.0030]),
        ([[-0.0700, 1.2640, -0.1080], [-0.0850, 1.1990, -0.1040], [-0.0770, 1.1500, -0.0960], [-0.0660, 1.1070, -0.0890], [-0.0570, 1.0700, -0.0810], [-0.0560, 1.0400, -0.0740]], [0.0120, 0.0170, 0.0180, 0.0165, 0.0125, 0.0030])]
FAR_ = np.array([-1.0, 1.0, 1.0])
BEHIND = [fat(c, w, 80 + k, lambda q: unit([-0.60, 0.10, -0.55]), 0.70) for k, (c, w) in enumerate(NAPE)]
BEHIND += [fat(np.asarray(c) * FAR_ + [0, 0.012 - 0.010 * k, 0], w, 84 + k, lambda q: unit([0.60, 0.10, -0.55]), 0.70) for k, (c, w) in enumerate(NAPE)]          # the same on the far side, where the key picture does not look


def nape_f(P):
    """The loose hair behind the ears, down to the shoulders: it grows out of the hair on the head."""
    return strands_f(BEHIND, P, 0.0060)


GATHER = (np.array([0.0, 1.3700, -0.0960]), np.array([0.0, 1.4210, -0.1540]))


def scalp_f(P):
    """The hair that is drawn back to the tail, in broad flat locks; at the back it rises to a short neck that ends in the tie."""
    big, own, fine, r = combed(P)
    d = smin(skull(P) - 0.0180 - far_full(P), cone(P, *GATHER, 0.0680, 0.0265), 0.0340) - 0.0042 * big * (0.45 + 0.55 * own) * step(0.04, 0.30, r)
    edge = P[:, 2] - np.interp(P[:, 1], HY, HZ).astype(F32)
    return smax(smax(d * 0.9, edge * 0.85, 0.018), 1.075 - P[:, 1], 0.020)


def cap_f(P):
    return smin(scalp_f(P), nape_f(P), 0.0120)


def cap_group(P):
    return np.argmin(np.stack([scalp_f(P)] + [q.at(P) for q in BEHIND]), 0)


def hair_colours(P, N, big, fine, own, along, much=0.36):
    """Auburn hair, combed and soft: strands only a little lighter or darker than the rest, the creases darker."""
    n = noise(np.stack([fine * 0.55 + own * 37, along * 1.5, own * 11], 1).astype(F32), 1.0, 31)
    m = noise(np.stack([fine * 1.5, along * 2.4, own * 5 + 3], 1).astype(F32), 1.0, 32)
    c = col(P, HAIR) * (1 + 0.05 * fbm(P, 9, 2, 24)[:, None])
    c = mix(c, HAIR_L, much * 0.50 * step(0.45, 1.0, big + 0.22 * n))
    c = mix(c, HAIR_D, much * 0.62 * step(0.42, 0.0, big))
    c = mix(c, HAIR_L, much * 0.40 * step(0.20, 0.70, n) * step(0.10, 0.5, big))
    c = mix(c, HAIR_D, much * 0.35 * step(-0.20, -0.70, n))
    return c * (1 + 0.06 * m)[:, None] * (0.96 + 0.08 * own)[:, None]


def front_paint(P, N):
    k = step(-0.0010, 0.0050, front_f(P, True) - np.stack([q.at(P) for q in FRONT]).min(0))
    return mix(col(P, HAIR), HAIR_D, np.full(len(P), 0.55, F32)) * (1 - k[:, None]) + strands_paint(FRONT, P, N) * k[:, None]


def cap_paint(P, N):
    big, own, fine, r = combed(P)
    c = hair_colours(P, N, big, fine, own, r)
    c = mix(c, strands_paint(BEHIND, P, N), 0.96 * step(-0.002, 0.006, scalp_f(P) - nape_f(P)))
    return mix(c, HAIR_D, 0.40 * step(0.075, 0.035, np.linalg.norm(P - PONY.astype(F32), axis=1)))


STRAND = [[-0.1330, 1.2420, 0.0640], [-0.1330, 1.2080, 0.0600], [-0.1310, 1.1740, 0.0560], [-0.1400, 1.1380, 0.0600], [-0.1520, 1.1020, 0.0640], [-0.1500, 1.0680, 0.0720], [-0.1400, 1.0480, 0.0800]]     # loose before the near ear
CURL_F = [[0.1390, 1.3060, 0.0560], [0.1370, 1.2680, 0.0520], [0.1320, 1.2340, 0.0490], [0.1270, 1.2040, 0.0490], [0.1250, 1.1810, 0.0500], [0.1230, 1.1640, 0.0525]]                            # a short one before the far ear, out of the lock above it
FRINGE = [fat(STRAND, [0.0050, 0.0088, 0.0098, 0.0100, 0.0092, 0.0068, 0.0025], 24, lambda q: CAM_H, 0.75), fat(CURL_F, [0.0110, 0.0115, 0.0108, 0.0098, 0.0076, 0.0025], 9, lambda q: CAM_H * FAR_, 0.75)]


def fringe_f(P):
    return strands_f(FRINGE, P, 0.0026)


def fringe_paint(P, N):
    return strands_paint(FRINGE, P, N)


# ---- ponytail: big round locks that rise out of the tie, fall over and wind round each other; some leave it with a curl
TC = np.array([[0.0000, 1.4200, -0.1560], [0.0120, 1.4620, -0.1740], [0.0129, 1.4745, -0.2220], [0.0097, 1.4540, -0.2756], [0.0107, 1.4131, -0.3113], [0.0189, 1.3683, -0.3348], [0.025, 1.3133, -0.3367], [0.03, 1.2554, -0.3247],
               [0.0289, 1.2018, -0.3181], [0.0271, 1.1524, -0.3098], [0.0257, 1.1036, -0.299], [0.0285, 1.0605, -0.2861], [0.0318, 1.0236, -0.2693], [0.0326, 0.9912, -0.2554], [0.0289, 0.9596, -0.2482]])
TR = np.array([0.0180, 0.0420, 0.0460, 0.0500, 0.0540, 0.0605, 0.0625, 0.0605, 0.0630, 0.0706, 0.0756, 0.0736, 0.0600, 0.0420, 0.0200])
CURL = [                                                               # centre lines and half widths of the ends that leave the mass; the outline in the key view is traced from the painting
    ([[0.0164, 1.4794, -0.2306], [0.0115, 1.4710, -0.2757], [0.0089, 1.4471, -0.3161], [0.0035, 1.4243, -0.3570], [0.0064, 1.3948, -0.3918], [-0.0014, 1.3709, -0.4073], [-0.0011, 1.3479, -0.4160], [0.0045, 1.3299, -0.4162]],
     [0.0161, 0.0197, 0.0197, 0.0187, 0.0151, 0.0116, 0.0076, 0.0025]),                                            # crest
    ([[0.0286, 1.3476, -0.3154], [0.0195, 1.3076, -0.3504], [0.0060, 1.2709, -0.3803], [-0.0013, 1.2457, -0.4065], [-0.0016, 1.2190, -0.4264], [-0.0051, 1.1969, -0.4337], [-0.0055, 1.1784, -0.4332], [-0.0036, 1.1659, -0.4262]],
     [0.0171, 0.0222, 0.0200, 0.0170, 0.0148, 0.0118, 0.0080, 0.0025]),                                            # upper
    ([[0.0269, 1.2491, -0.3357], [0.0216, 1.2102, -0.3470], [0.0145, 1.1735, -0.3612], [0.0063, 1.1403, -0.3758], [0.0003, 1.1108, -0.3868], [-0.0038, 1.0869, -0.3905], [-0.0025, 1.0668, -0.3880], [-0.0002, 1.0542, -0.3812]],
     [0.0171, 0.0217, 0.0197, 0.0168, 0.0142, 0.0114, 0.0078, 0.0025]),                                            # middle
    ([[0.0384, 1.0982, -0.2649], [0.0336, 1.0430, -0.2742], [0.0266, 1.0015, -0.2849], [0.0189, 0.9688, -0.2977], [0.0099, 0.9433, -0.3106], [-0.0000, 0.9230, -0.3170], [-0.0083, 0.9083, -0.3149], [-0.0110, 0.9003, -0.3070]],
     [0.0180, 0.0250, 0.0250, 0.0215, 0.0175, 0.0135, 0.0088, 0.0025]),                                            # low
    ([[0.0412, 1.0698, -0.2496], [0.0377, 1.0121, -0.2548], [0.0322, 0.9731, -0.2567], [0.0265, 0.9420, -0.2531], [0.0244, 0.9193, -0.2455], [0.0278, 0.9038, -0.2339], [0.0339, 0.8995, -0.2231]],
     [0.0190, 0.0250, 0.0230, 0.0190, 0.0145, 0.0090, 0.0025]),                                            # end
    ([[0.0499, 1.0861, -0.2294], [0.0490, 1.0400, -0.2230], [0.0450, 1.0000, -0.2200], [0.0400, 0.9680, -0.2180], [0.0330, 0.9440, -0.2100], [0.0250, 0.9330, -0.1990]],
     [0.0171, 0.0220, 0.0200, 0.0160, 0.0100, 0.0025]),                                            # inner
    ([[0.0600, 1.1500, -0.2900], [0.0760, 1.0900, -0.2870], [0.0820, 1.0400, -0.2800], [0.0780, 0.9980, -0.2740], [0.0680, 0.9680, -0.2760], [0.0600, 0.9560, -0.2860]],
     [0.0171, 0.0230, 0.0215, 0.0175, 0.0110, 0.0025]),                                            # far side, for the view from behind
]
CAM_T = unit([-0.937, 0.233, 0.260])                                                                 # at the tail: towards the camera of the key picture
WIDE_T = 1.55                                                            # the key picture shows the tail from one side only: across that line of sight it is this much thicker


def slim_t(P):
    """Space pressed together along the line of sight of the key picture: a round tail measured in it is an oval one."""
    c = CAM_T.astype(F32)
    return (P - (P @ c)[:, None] * c * F32(1 - 1 / WIDE_T)).astype(F32)


def drift(C, side):
    """Moves the points of a lock along that line of sight (positive: to the near side), which the key picture does not show."""
    C = np.array(C, float)
    return C + np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(side)), side)[:, None] * CAM_T


SIDE = [(0, 0.004, 0.020, 0.040, 0.050), (0, -0.012, -0.040, -0.062, -0.070), (0, 0.015, 0.050, 0.075, 0.082), (0, -0.012, -0.035, -0.055, -0.062), (0, 0.010, 0.026, 0.040, 0.044), (0, -0.010, -0.024, -0.036, -0.040),
        (0, -0.010, -0.024, -0.034, -0.040)]                             # how far each of them drifts to the near (+) or the far side (-)
SPRAY = [                                                                # locks that fall on both sides of the head and turn out at their ends
    ([[-0.0060, 1.4500, -0.2060], [-0.0520, 1.4560, -0.2230], [-0.0990, 1.4040, -0.2510], [-0.1270, 1.3240, -0.2610], [-0.1450, 1.2420, -0.2350], [-0.1570, 1.1640, -0.2310], [-0.1770, 1.1020, -0.2060], [-0.2010, 1.0640, -0.1890]],
     [0.0060, 0.0190, 0.0250, 0.0250, 0.0215, 0.0165, 0.0105, 0.0025], 1),
    ([[0.0120, 1.4480, -0.2120], [0.0620, 1.4440, -0.2380], [0.1100, 1.3860, -0.2640], [0.1390, 1.3060, -0.2690], [0.1540, 1.2220, -0.2570], [0.1650, 1.1420, -0.2360], [0.1810, 1.0780, -0.2180], [0.2050, 1.0400, -0.2080]],
     [0.0060, 0.0190, 0.0250, 0.0250, 0.0215, 0.0165, 0.0105, 0.0025], -1),
    ([[-0.0040, 1.4640, -0.2260], [-0.0420, 1.4700, -0.2640], [-0.0820, 1.4240, -0.3110], [-0.1050, 1.3500, -0.3400], [-0.1080, 1.2740, -0.3170], [-0.1150, 1.2020, -0.3250], [-0.1350, 1.1500, -0.3060], [-0.1580, 1.1300, -0.2940]],
     [0.0060, 0.0200, 0.0255, 0.0250, 0.0215, 0.0165, 0.0105, 0.0025], 1),
    ([[0.0180, 1.4600, -0.2300], [0.0600, 1.4560, -0.2720], [0.1000, 1.4060, -0.3130], [0.1220, 1.3300, -0.3300], [0.1240, 1.2540, -0.3260], [0.1300, 1.1820, -0.3150], [0.1470, 1.1260, -0.3060], [0.1700, 1.1060, -0.3020]],
     [0.0060, 0.0200, 0.0255, 0.0250, 0.0215, 0.0165, 0.0105, 0.0025], -1),
]
TAIL_N, TAIL_TW = 7, 0.40                                               # locks round the tail and how far they wind along it
def rooted(C, W, n=30):
    """A lock that leaves the tail: it starts thin inside the mass, so that no blunt end lies on top."""
    C, W = np.array(C, float), np.array(W, float)
    m = smooth_line(TC, 60)
    C[0] = C[0] + 0.55 * (m[np.argmin(((m - C[0]) ** 2).sum(1))] - C[0])
    W[0] = 0.0060
    return C, W


TAIL = [fat(drift(rooted(c, w)[0], SIDE[k]), rooted(c, w)[1] * 1.15, 20 + 3 * k, lambda q: CAM_T, 0.95, 30) for k, (c, w) in enumerate(CURL)]
TAIL += [fat(c, w, 120 + 5 * k, lambda q, e=e: CAM_T * e, 0.85, 34) for k, (c, w, e) in enumerate(SPRAY)]


def tail_place(P):
    """Nearest place on the tail's axis: distance, thickness there, lock number and the way along (blended over neighbouring pieces, so that the locks run smoothly round a bend)."""
    m = 49
    P, C, R = slim_t(P), slim_t(smooth_line(TC, m).astype(F32)), smooth_line(TR[:, None], m)[:, 0].astype(F32)
    e = np.empty((m - 1, len(P)), F32)
    f = np.empty((m - 1, len(P)), F32)
    for k in range(m - 1):
        D = C[k + 1] - C[k]
        f[k] = np.clip(((P - C[k]) @ D) / (D @ D), 0, 1)
        e[k] = np.sqrt(((P - C[k] - f[k][:, None] * D) ** 2).sum(1))
        f[k] = (k + f[k]) / (m - 1)
    best = e.min(0)
    w = np.exp(-(e - best) / 0.0030)
    t = (w * f).sum(0) / w.sum(0)
    g = np.linspace(0, 1, m)
    c = np.stack([np.interp(t, g, C[:, i]) for i in range(3)], 1).astype(F32)
    T = np.gradient(C, axis=0)
    T = np.stack([np.interp(t, g, T[:, i]) for i in range(3)], 1)
    T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    X = np.array([1.0, 0, 0]) - T * T[:, :1]
    X = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9)
    Y = np.cross(T, X)
    o = P - c
    a = np.arctan2((o * Y).sum(1), (o * X).sum(1)) / (2 * np.pi)
    a = a + 0.030 * np.sin(2 * np.pi * (a + 1.7 * t)) + 0.018 * np.sin(2 * np.pi * (2 * a - 2.3 * t + 0.3))                                 # broader and narrower ones
    s = a * TAIL_N + TAIL_TW * TAIL_N * t + 0.50 * np.sin(2 * np.pi * 1.25 * t + 0.6)
    return best, np.interp(t, g, R).astype(F32), np.mod(s, TAIL_N).astype(F32), t


ROOT = np.array([[0.0040, 1.4520, -0.1860], [-0.0060, 1.4310, -0.2010], [-0.0030, 1.4040, -0.2170], [0.0030, 1.3550, -0.2420], [-0.0040, 1.3020, -0.2540], [-0.0020, 1.2420, -0.2590], [-0.0140, 1.1900, -0.2440], [-0.0230, 1.1560, -0.2220], [-0.0200, 1.1400, -0.2050]])        # lies at the inner side of the tail
ROOT_R = np.array([0.0100, 0.0200, 0.0260, 0.0290, 0.0275, 0.0250, 0.0200, 0.0125, 0.0025])
INNER = [                                                                # behind that lock the tail lies closed against the head: no light falls through between them
    ([[0.0020, 1.4300, -0.1720], [0.0020, 1.3980, -0.1860], [0.0020, 1.3520, -0.2040], [0.0020, 1.3000, -0.2110], [0.0020, 1.2440, -0.2070], [0.0000, 1.1920, -0.1900], [-0.0020, 1.1480, -0.1680], [-0.0030, 1.1200, -0.1520]],
     [0.0140, 0.0240, 0.0300, 0.0315, 0.0300, 0.0255, 0.0165, 0.0030]),
    ([[0.0060, 1.4400, -0.2150], [0.0080, 1.4050, -0.2440], [0.0100, 1.3600, -0.2650], [0.0120, 1.3000, -0.2720], [0.0120, 1.2400, -0.2670], [0.0100, 1.1800, -0.2520], [0.0080, 1.1300, -0.2350]],
     [0.0140, 0.0260, 0.0290, 0.0290, 0.0270, 0.0200, 0.0030]),
]
ROOTS = [fat(ROOT, ROOT_R * 1.05, 70, lambda q: CAM_T, 0.85)] + [fat(c, w, 72 + k, lambda q: CAM_T, 1.30) for k, (c, w) in enumerate(INNER)]


def root_f(P):
    """The lock between the tail and the head, as painted: it hangs from the tie behind the near ear; and the closed hair behind it."""
    return strands_f(ROOTS, P, 0.0040)


def tail_mass(P):
    r, R, s, t = tail_place(P)
    return (r - R * (0.80 + 0.22 * lerp(1.0, pillow(s, 5)[0], step(0.02, 0.10, t)))) * 0.80


TIE_C, TIE_A = np.array([0.0, 1.4260, -0.1600]), unit([0, 0.62, -0.78])


def tie_f(P):
    return ring(P, TIE_C, TIE_A, 0.0290, 0.0075, 1.5)


def tail_f(P):
    d = smin(smin(tail_mass(P), root_f(P), 0.0060), strands_f(TAIL, P, 0.0050), 0.0070)
    return smin(d, tie_f(P), 0.003)


def tail_group(P):
    """Regions for the unwrap: the locks of the mass, then every curl."""
    r, R, s, t = tail_place(P)
    A = np.stack([tail_mass(P)] + [q.at(P) for q in TAIL] + [tie_f(P), root_f(P)])
    g = np.argmin(A, 0)
    return np.where(g == 0, np.floor(s / 2).astype(int) + 4 * (t * 3).astype(int), 20 + g)


def tail_paint(P, N):
    r, R, s, t = tail_place(P)
    big, own = pillow(s, 5)
    c = hair_colours(P, N, lerp(1.0, big, step(0.02, 0.10, t)), s * 9.0, own, t * 5.0, 0.40)
    k = step(-0.001, 0.004, tail_mass(P) - np.stack([q.at(P) for q in TAIL]).min(0))[:, None]
    c = c * (1 - k) + strands_paint(TAIL, P, N) * k
    c = mix(c, strands_paint(ROOTS, P, N), 0.95 * step(-0.004, 0.006, tail_mass(P) - root_f(P)))
    return mix(c, hexc('4e1c0e'), step(0.0025, 0.0005, tie_f(P)))


# ================================================================ clothes
def folds(P, a=0.0040, b=0.0022):
    q = P * np.array([11.0, 25.0, 11.0], F32)
    return a * noise(q, 1.0, 5) + b * noise(q, 2.1, 9)


def shirt_paint(P, N):
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 18, 3, 11)[:, None])
    c = mix(c, hexc('9a560d'), 0.16 * step(0.30, 0.95, fbm(P * np.array([10, 7, 10], F32), 1.0, 2, 12)))
    M = mirror(P)
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    out_ = step(0.165, 0.185, M[:, 0])
    c = mix(c, hexc('e0a040'), 0.45 * step(-0.022, -0.016, along) * out_)
    c = mix(c, hexc('b87a1c'), 0.55 * step(0.0022, 0.0008, np.abs(along + 0.0185)) * out_)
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
    return c


def wrist_f(P):
    M = mirror(P)
    return cone(M, (0.2248, 0.7950, 0.0050), (0.2248, 0.6620, 0.0190), 0.0205, 0.0170)


GS = 0.86
GZ, GO, GR = 0.93, 0.0005, 0.0190                                                                  # near hand: length along the bar, shift along it, radius of the wrist
HT, HV, HK = np.array([0, 0, 1.0]), np.array([0, 1.0, 0]), np.array([1.0, 0, 0])                    # thumb forward, forearm up, back of the hand away from the body
# the raised hand in the frame of the flower stem: right of it, along it, towards the viewer. Knuckle and tip of each finger (right, along) and its radius; the thumb
FARQ = np.array([[0.5, 0.0, -0.8660254], [-0.8660254, 0.0, -0.5], [0.0, 1.0, 0.0]])
FINGERS = [(0.0342, 0.0134, 0.0000), (0.0110, 0.0143, -0.0032), (-0.0126, 0.0140, -0.0022), (-0.0352, 0.0126, 0.0030)]      # near hand, along the bar from the thumb: place, radius, how much higher it ends
FAR_FINGERS = [((0.0290, 0.0278), (0.0205, 0.0318), 0.0124), ((0.0330, 0.0046), (0.0150, 0.0090), 0.0133), ((0.0292, -0.0186), (0.0078, -0.0142), 0.0128), ((0.0176, -0.0404), (0.0022, -0.0360), 0.0113)]
FAR_THUMB = [(-0.0285, 0.0330, 0.002), (-0.0262, 0.0500, 0.004), (-0.0155, 0.0702, 0.012), (0.0030, 0.0766, 0.020), (0.0165, 0.0713, 0.019)]


def hand_q(P):
    """The near glove's own frame: the bar it holds runs along z."""
    M = mirror(P)
    q = (FIST + (M - FIST) / GS).astype(F32)
    return np.stack([q[:, 0], q[:, 1], (FIST[2] + (q[:, 2] - FIST[2] - GO) / GZ).astype(F32)], 1)


def near_tubes(q):
    """The four fingers of the near hand, closed round the bar: knuckle, back, under the bar, tip in the palm."""
    def at(a, b, d):
        return FIST + HT * a + HV * b + HK * d
    return [tube(q, [at(o * 0.94, 0.0200, 0.0135), at(o, -0.0080 + up, 0.0205), at(o, -0.0265 + up, 0.0075), at(o, -0.0235 + up, -0.0125), at(o, -0.0060, -0.0205)], [r * 1.04, r * 1.05, r, r * 0.97, r * 0.90], 0.008) for o, r, up in FINGERS]


def near_fingers(q):
    """Fingers of the near hand in one, and the thumb across them."""
    def at(a, b, d):
        return FIST + HT * a + HV * b + HK * d
    fi = None
    for f in near_tubes(q): fi = f if fi is None else smin(fi, f, 0.0052)
    return fi, tube(q, [at(0.0200, 0.0420, -0.0040), at(0.0400, 0.0225, -0.0135), at(0.0390, -0.0020, -0.0270), at(0.0225, -0.0165, -0.0330)], [0.0150, 0.0146, 0.0136, 0.0118], 0.008)


def creases(tubes):
    """1 in the valley between two fingers, 0 on their backs and away from them."""
    e = np.sort(np.stack(tubes), 0)
    return step(0.0052, 0.0008, e[1] - e[0]) * step(0.0060, 0.0020, e[0])


def near_glove(P):
    """A closed hand round a bar along z: a soft back, four fingers, the thumb across them, a narrow wrist and a short cuff."""
    q = hand_q(P)

    def at(a, b, d):
        return FIST + HT * a + HV * b + HK * d
    d = box(q, at(-0.0010, 0.0230, 0.0030), (0.0185, 0.0210, 0.0410), 0.0165)
    d = smin(d, cone(q, at(-0.006, 0.100, -0.002), at(-0.004, 0.044, 0.002), 0.0180, 0.0215), 0.018)
    fi, th = near_fingers(q)
    d = smin(smin(d, fi, 0.0060), th, 0.0040)
    u, v = q - at(-0.006, 0, -0.003).astype(F32), q[:, 1] - FIST[1]
    cu = np.hypot(u[:, 0], u[:, 2]) - GR - 0.0045 * step(0.090, 0.112, v)                         # the cuff, a little wider at its edge
    cu = smax(smax(cu, v - 0.152, 0.004), 0.058 - v, 0.004)
    return smin(d, cu, 0.004) * GS


def far_tubes(q):
    return [tube(q, [(a - 0.0300, h + 0.002, -0.0260), (a - 0.0060, h + 0.001, -0.0220), (a, h, -0.0030), ((a + b) / 2 + 0.003, (h + g) / 2, 0.0140), (b, g, 0.0175)], [r * 1.05, r, r, r * 0.97, r * 0.90], 0.009) for (a, h), (b, g), r in FAR_FINGERS]


def far_outer(q):
    """Thumb and fingers of the raised hand, traced from the painting: the thumb arches over the stem, four fingers close round it."""
    fi = None
    for f in far_tubes(q): fi = f if fi is None else smin(fi, f, 0.0052)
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
    """One pair: golden gloves with sage cuffs. The dark fold of the raised hand is the stem's shade between thumb and fingers."""
    far = P[:, 0] > 0
    n = (1 + 0.05 * fbm(P, 34, 3, 17)[:, None])
    g = col(P, GLOVE) * n
    qn, qf = hand_q(P), local(P, FIST, FARQ).astype(F32)
    v = np.where(far, 0.0, qn[:, 1] - FIST[1]).astype(F32)
    a = mix(g, hexc('7e3f16'), 0.55 * creases(near_tubes(qn)) * step(0.0120, -0.0020, qn[:, 1] - FIST[1]))
    a = mix(a, CUFF * n, step(0.0535, 0.0565, v))
    a = mix(a, hexc('7a5a2a'), 0.45 * step(0.0020, 0.0006, np.abs(v - 0.0520)))
    b = mix(g, hexc('7e3f16'), 0.55 * creases(far_tubes(qf)))
    b = mix(b, hexc('8a3f1a'), 0.55 * CONTACT * step(0.0010, 0.0060, far_outer(qf)) * step(-0.0300, -0.0180, qf[:, 2]) * step(-0.004, 0.016, qf[:, 1]))
    e = qf[:, 0] + 0.42 * qf[:, 1] + 0.0300
    k = step(0.0020, -0.0020, e) * step(0.0020, 0.0050, far_outer(qf))                             # the cuff ends at the hand, never on a finger
    b = mix(b, CUFF * n, k)
    b = mix(b, hexc('7a5a2a'), 0.45 * step(0.0024, 0.0008, np.abs(e)) * step(0.0020, 0.0050, far_outer(qf)))
    return np.where(far[:, None], b, a)


# ---- dungarees
HEM = [0.1985, 0.0820]                                                                             # height of the trouser hem and how round it is
LEG = [0.0816, 0.0710, 0.0840, 0.0043, -0.0053]                                                    # radii at hip, knee, hem; extra for the near and for the far leg


CREASE = np.array([(0.590, 0.0150), (0.550, 0.0092), (0.525, 0.0042), (0.500, 0.0010), (0.475, 0.0002), (0.450, 0.0016), (0.400, 0.0030)])       # height and place of the near leg's edge


def crease_x(y):
    return np.interp(y, CREASE[::-1, 0], CREASE[::-1, 1])


def hollow(P):
    """0 to 1: the soft shade between the legs as painted: a quick edge along the near leg, a long one towards the far leg, round at the top."""
    y = P[:, 1]
    t = P[:, 0] - crease_x(y)
    k = step(0.566, 0.510, y)
    return step(-0.0060, 0.0050, t) * np.exp(-(np.maximum(t - 0.0015 - 0.0055 * k, 0) / (0.0060 + 0.0130 * k)) ** 2) * step(0.566, 0.528, y)


def both_legs(V, ao):
    """Occlusion of the trousers for their colour: beside the gap between the legs the far leg takes that of the near leg at the same height and distance, where its own is deeper."""
    t, y = V[:, 0] - crease_x(V[:, 1]), V[:, 1]
    w = step(0.0, 0.004, t) * step(0.062, 0.046, t) * step(0.40, 0.43, y) * step(0.600, 0.570, y) * step(-0.01, 0.02, V[:, 2])
    far, near = np.flatnonzero(w > 0), np.flatnonzero((t <= 0) & (t > -0.080) & (y > 0.38) & (y < 0.62) & (V[:, 2] > 0))
    k = np.exp(-((t[far, None] + t[near]) ** 2 + (y[far, None] - y[near]) ** 2) / (2 * 0.004 ** 2)) + 1e-9
    out = ao.copy()
    out[far] = lerp(ao[far], np.maximum(ao[far], k @ ao[near] / k.sum(1)), w[far])
    return out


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
    up = smax(s - 0.0125 - 0.0040 * step(-0.0165, -0.0065, rg), rg, 0.007)
    pk = frame_d(P, *PK, 0.012)
    up = up - np.where(P[:, 2] > 0, 0.0022 * step(0.0020, -0.0020, pk), 0)
    d = smin(d, up, 0.018)
    pt = patch_d(P)
    return d - np.where(P[:, 2] > 0.02, 0.0030 * step(0.0015, -0.0015, pt), 0)


def dung_scene(P, N):
    """The trousers as the key picture has them: with the soft shade that falls on one leg only. That is light, so it goes into the light layer and not into the colour."""
    return mix(dung_paint(P, N), hexc('6e2410'), 0.75 * hollow(P) * step(0.40, 0.43, P[:, 1]) * step(-0.05, 0.0, P[:, 2]))


def dung_paint(P, N):
    x, y, z = P.T
    front = z > 0
    c = col(P, CORAL) * (1 + 0.055 * fbm(P, 12, 3, 41)[:, None])
    c = mix(c, CORAL_L, 0.30 * step(0.1, 0.7, fbm(P, 7, 2, 43)))
    c = mix(c, hexc('8a3a1e'), 0.80 * step(0.765, 0.800, y))                                      # the bib is a little browner, as painted
    rg = bib_region(P)
    s = np.where(front, np.where(np.abs(N[:, 0]) > 0.8, z, x) + y, 1.25 * y - 0.75 * np.abs(x))                # at the back the edges run aslant
    c = mix(c, CORAL_D, 0.55 * step(0.0022, 0.0008, np.abs(rg + 0.0135)) * step(0.72, 0.74, y))
    c = mix(c, hexc('d27f4a'), 0.38 * step(0.0020, 0.0008, np.abs(rg + 0.0185)) * dash(s, 0.0115, 0.55) * step(0.775, 0.785, y))
    pk = frame_d(P, *PK, 0.012)
    c = np.where(front[:, None], mix(c, CORAL_D, 0.30 * step(0.0026, 0.0010, np.abs(pk))), c)
    M = mirror(P)
    ax = np.interp(y, [0.2, 0.372, 0.60, 0.72], [0.1095, 0.1060, 0.066, 0.0])
    seam = np.abs(np.arctan2(z - 0.004, M[:, 0] - ax))                                             # seam down the outside of the leg
    c = mix(c, CORAL_D, 0.55 * step(0.030, 0.012, seam) * step(0.70, 0.66, y))
    c = mix(c, CORAL_D, 0.35 * step(0.0030, 0.0010, np.abs(x - 0.010)) * step(0.60, 0.62, y) * step(0.70, 0.68, y) * front)
    c = mix(c, CORAL_D, 0.18 * step(0.420, 0.210, y))                                                # dusty towards the hem
    q = local(P, PQ_C, PQ_R)
    pt = patch_d(P)
    f = (z > 0.02)
    g = mix(col(P, hexc('2f3d1e')) * (1 + 0.08 * fbm(P, 40, 2, 45)[:, None]), hexc('6f8f5c'), 0.8 * step(-0.0080, -0.0260, pt))
    c = np.where((f & (pt < 0.0008))[:, None], g, c)
    ang = np.arctan2(y - PATCH[1], x - PATCH[0]) * 0.030
    return mix(c, hexc('d8a878'), 0.30 * f * step(0.0042, 0.0032, np.abs(pt)) * dash(ang, 0.0125, 0.42))


def straps_f(P):
    s = cloth(P)
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    r = smax(smax(x - STRAP_W, np.where(P[:, 2] > 0, 0.905, 0.850) - P[:, 1], 0.008), P[:, 1] - 1.0720, 0.006)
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
    return np.minimum(np.minimum(d, ellipsoid(mirror(P), b, (0.0085, 0.0085, 0.0085))), belt_buckle_f(P))


def brass_paint(P, N):
    c = col(P, hexc('b98a58')) * (1 + 0.06 * fbm(P, 50, 2, 71)[:, None])
    return mix(c, hexc('8f6433'), step(0.036, 0.030, np.abs(local(P, *BUCK)[:, :2]).max(1)))                 # the buckle of the belt is darker brass


BY = 0.7470


def belt_f(P):
    e = env(P)
    return smax(smax(e - 0.0095, -0.012 - e, 0.004), np.abs(P[:, 1] - BY) - 0.0165, 0.005)


def stand(az, y, lift):
    """Frame on the body at an angle from the front: place, and axes right, up, out."""
    a = np.radians(az)
    n = np.array([np.sin(a), 0, np.cos(a)])
    return ray(env, [0, y, 0], n, lift, 0.35), np.stack([np.array([np.cos(a), 0, -np.sin(a)]), np.array([0, 1.0, 0]), n], 1)


# soft little bags with a flap: angle round the body, height, size, width, tilt, colour, with a button
POUCH = [stand(az, y, 0.0140) + (s_, w_, rot(0, 0, t_), hexc(h_), k_) for az, y, s_, w_, t_, h_, k_ in (
    (-21, 0.7325, 1.00, 1.16, 6, '4c3a17', 1), (23, 0.7335, 0.94, 1.10, -7, '5a3518', 1), (45, 0.7290, 1.16, 1.18, 4, '3a3c14', 1), (72, 0.7330, 0.98, 1.12, -5, '573719', 1))]


def pouch_q(P, o, R, s_, w_, T):
    q = local(P, o, R) / s_
    return np.stack([(q @ T.astype(F32))[:, 0] / w_, (q @ T.astype(F32))[:, 1], q[:, 2]], 1)


STUD_AT = np.array([0.0015, 0.0050, 0.0178])


def pouch(q, k):
    if k:                                                                          # a small bag with a flap
        e = smin(box(q, (0, -0.002, 0.0030), (0.0200, 0.0275, 0.0120), 0.0118), ellipsoid(q, (0, -0.0090, 0.0060), (0.0195, 0.0185, 0.0165)), 0.008)
        return smin(e, box(q, (0, 0.0155, 0.0080), (0.0208, 0.0125, 0.0092), 0.0088), 0.0022)
    return smin(ellipsoid(q, (0, -0.0060, 0.0030), (0.0200, 0.0215, 0.0175)), ellipsoid(q, (0.002, 0.0120, 0.0010), (0.0125, 0.0165, 0.0115)), 0.014)      # a bulb or a root, thicker below


def pouches_f(P):
    d = None
    for o, R, s_, w_, T, _, k in POUCH:
        e = pouch(pouch_q(P, o, R, s_, w_, T), k) * s_ * w_
        d = e if d is None else smin(d, e, 0.0024)
    return d


def pouch_studs_f(P):
    """The round buttons of the small bags."""
    d = None
    for o, R, s_, w_, T, _, k in POUCH:
        if k:
            e = ellipsoid(pouch_q(P, o, R, s_, w_, T), STUD_AT, (0.0056 / w_, 0.0056, 0.0036)) * s_
            d = e if d is None else np.minimum(d, e)
    return d


def pouches_paint(P, N):
    """Olive bags and brown bulbs. Colours meet in the valleys; the flap throws a soft dark line."""
    E = np.stack([pouch(pouch_q(P, o, R, s_, w_, T), k) * s_ * w_ for o, R, s_, w_, T, _, k in POUCH])
    i = np.argmin(E, 0); two = np.partition(E, 1, 0); c = np.zeros((len(P), 3), F32)
    for j, (o, R, s_, w_, T, k, st) in enumerate(POUCH):
        m = i == j
        if not m.any(): continue
        q = pouch_q(P[m], o, R, s_, w_, T)
        h = mix(col(P[m], k), np.minimum(k * 1.45, 1), 0.32 * step(0.0060, 0.0170, q[:, 1]))
        h = mix(h, k * 0.50, 0.35 * step(-0.012, -0.027, q[:, 1]))
        if st: h = mix(h, k * 0.42, 0.60 * CONTACT * step(0.0036, 0.0006, np.abs(q[:, 1] - 0.0032)) * step(0.0225, 0.0170, np.abs(q[:, 0])))
        c[m] = h
    c = mix(c, hexc('1c1408'), 0.55 * step(0.0040, 0.0004, two[1] - two[0]))
    return c * (1 + 0.07 * fbm(P, 60, 2, 61)[:, None])


def belt_paint(P, N):
    """Worn brown leather, lighter along both edges, with a stitched line."""
    v = np.abs(P[:, 1] - BY)
    c = col(P, hexc('5c3216')) * (1 + 0.10 * fbm(P, 18, 3, 51)[:, None])
    c = mix(c, hexc('8a5228'), 0.60 * step(0.0118, 0.0150, v))
    return mix(c, hexc('3a1d0c'), 0.40 * step(0.0014, 0.0005, np.abs(v - 0.0105)))


BUCK = stand(2, BY, 0.0135)


def belt_buckle_f(P):
    """A square frame with a pin."""
    q = local(P, *BUCK)
    d = smax(box(q, (0, 0, 0), (0.0215, 0.0208, 0.0046), 0.0040), -box(q, (0, 0, 0), (0.0128, 0.0120, 0.0200), 0.0035), 0.0020)
    return np.minimum(d, box(q, (0.0045, 0, 0.0030), (0.0150, 0.0030, 0.0026), 0.0024))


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
    """A flat wooden handle on the edge of the bag, with a dull end on the left."""
    t = (bag_q(P)[:, 0] + 0.0470) / 0.0940
    c = col(P, hexc('b96a24'))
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
    c = mix(c, hexc('241a0a'), 0.75 * CONTACT * step(0.0110, 0.0010, bag_roll(q)))                # the shade of the handle that lies on the edge
    return np.where(((np.abs(q[:, 0]) < 0.0485) & (np.abs(q[:, 2]) < 0.0165) & (q[:, 1] > 0.082))[:, None], hexc('2a1c0c'), c)


BULBS = [(-0.0430, 0.1290, -0.004, 0.0185, 0), (-0.0070, 0.1350, 0.003, 0.0215, 1), (0.0290, 0.1300, -0.004, 0.0190, 0), (0.0580, 0.1235, 0.003, 0.0160, 1)]


def bulb(q, k):
    """One round flower bulb with a short neck, and its foot in the bag."""
    x, y, z, r, _ = BULBS[k]
    e = smin(ellipsoid(q, (x, y, z), (r * 1.05, r * 0.95, r)), cone(q, (x, y + r * 0.60, z), (x + 0.0020, y + r * 1.25, z + 0.001), r * 0.42, r * 0.24), 0.009)
    return smin(e, cone(q, (x * 0.80, 0.080, 0.0), (x, y, z), r * 0.75, r * 0.85), 0.008)


def sprout(q, k):
    """Two small leaves out of the neck of a bulb."""
    x, y, z, r, _ = BULBS[k]
    t, d = np.array([x + 0.0020, y + r * 1.05, z + 0.001]), None
    for a, h in ((-0.36 + 0.10 * k, 1.35), (0.30 + 0.06 * k, 1.05)):
        u = np.array([np.sin(a), np.cos(a), 0.25])
        m = t + u * r * h * 0.55
        e = smin(cone(q, t, m, 0.0040, 0.0058), cone(q, m, t + u * r * h + np.array([np.sign(a) * 0.003, 0, 0]), 0.0058, 0.0016), 0.002)
        d = e if d is None else smin(d, e, 0.002)
    return d


def bag_things_f(P):
    """Flower bulbs that look out of the bag, one beside the other, already with green sprouts."""
    q = bag_q(P)
    d = None
    for k in range(len(BULBS)):
        e = smin(bulb(q, k), sprout(q, k), 0.0024)
        d = e if d is None else smin(d, e, 0.0036)
    return d


def bag_things_group(P):
    q = bag_q(P)
    return np.argmin(np.stack([bulb(q, k) for k in range(len(BULBS))] + [np.min([sprout(q, k) for k in range(len(BULBS))], 0)]), 0)


def bag_things_paint(P, N):
    """Red-brown and straw-coloured bulbs in turn; the colours meet in the dark valley between two of them."""
    q = bag_q(P)
    E = np.stack([bulb(q, k) for k in range(len(BULBS))])
    e, k = np.sort(E, 0), np.argmin(E, 0)
    g = np.min([sprout(q, k_) for k_ in range(len(BULBS))], 0)
    C = np.stack([hexc('6b3018'), hexc('84592c')]).astype(F32)
    c = C[np.array([b[4] for b in BULBS])[k]]
    B = np.array([b[:4] for b in BULBS], F32)[k]
    a = (q[:, 0] - B[:, 0]) / B[:, 3]
    c = c * (1 + 0.05 * np.sin(a * 9.0 + k * 1.3) * step(1.0, 0.5, np.abs(a)))[:, None]             # the fine skins of a bulb, along it
    c = mix(c, hexc('a8804a'), 0.40 * step(B[:, 1] + B[:, 3] * 0.60, B[:, 1] + B[:, 3] * 1.10, q[:, 1]))
    c = mix(c, hexc('2a130a'), 0.55 * step(0.0046, 0.0004, e[1] - e[0]))
    c = mix(c, hexc('2e160a'), 0.35 * step(0.120, 0.102, q[:, 1]))
    leaf = mix(col(P, hexc('4d6a1c')), hexc('86a03a'), 0.55 * step(B[:, 1] + B[:, 3] * 1.3, B[:, 1] + B[:, 3] * 2.2, q[:, 1]))
    return mix(c, leaf, step(0.0006, -0.0006, g - e[0]))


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
    c = mix(c, hexc('7a4c30'), 0.34 * step(0.030, 0.070, q[:, 1]) * step(0.07, 0.15, q[:, 2]))               # worn toe caps
    c = mix(c, hexc('22130a'), 0.60 * step(0.050, 0.022, q[:, 1]))
    c = mix(c, hexc('22130a'), 0.18 * step(0.105, 0.200, q[:, 1]))
    c = mix(c, hexc('2a180d'), 0.45 * np.exp(-((q[:, 1] - 0.128 + 0.25 * q[:, 2]) / 0.0065) ** 2) * step(-0.02, 0.05, q[:, 2]))
    return c


# ================================================================ brows and eyes
def on_head(x, y, lift):
    z = np.linspace(0.02, 0.22, 801).astype(F32)
    d = head_f(np.stack([np.full(801, x, F32), np.full(801, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


BROWS = [smooth_line([on_head(x, y, 0.0002) for x, y in line], 9) for line in (
    [(-0.0370, 1.3050), (-0.0530, 1.3080), (-0.0700, 1.3000), (-0.0840, 1.2850)],
    [(0.0370, 1.3050), (0.0530, 1.3080), (0.0700, 1.3005), (0.0840, 1.2860)])]


def brow_f(P):
    r = np.interp(np.linspace(0, 1, 9), [0, 0.30, 0.7, 1], [0.0056, 0.0084, 0.0074, 0.0034])
    return np.minimum(tube(P, BROWS[0], r, 0.003), tube(P, BROWS[1], r, 0.003))


class Eyes:
    """Two domes on the face, made like Simm's: the iris fills the whole eye, the same lights in both, both look straight ahead."""
    name = 'eyes'
    specs = [eyes.seat(face_only, k * EYE_AT[0], EYE_AT[1], *EYE_HALF, rest=0.965, na=44, nr=9) for k in (-1, 1)]
    picture = eyes.picture(wide=1.04, pupil=0.54, iris='2c140b', glow='7a4222', spark=0.62, dim=0.70)
    V, N, T, UV = eyes.domes(specs)


def flat(h):
    k = hexc(h)
    return lambda P, N: col(P, k)


# ================================================================ parts
def box_of(locks, pad=0.012):
    return tuple(np.min([s.lo for s in locks], 0) - pad), tuple(np.max([s.hi for s in locks], 0) + pad)


flo, fhi = box_of(FRINGE)
tlo, thi = box_of(TAIL + ROOTS, 0.015)
tlo = tuple(np.minimum(tlo, (-0.14, 0.93, -0.50)))
thi = tuple(np.maximum(thi, (0.12, 1.53, -0.105)))
parts = [
    Part('head', lambda P: smin(head_f(P), throat_f(P), 0.022), (-0.200, 0.925, -0.180), (0.200, 1.440, 0.200), 0.0032 * Q, 8800, head_paint, texel=2.0, care=lips, group=mouth),
    Part('brows', brow_f, (-0.110, 1.265, 0.05), (0.110, 1.345, 0.175), 0.0022 * Q, 900, flat('5e2c17'), texel=1.0),
    Part('hair', cap_f, (-0.190, 0.985, -0.215), (0.210, 1.485, 0.150), 0.0044 * Q, 4900, cap_paint, texel=1.3, group=cap_group),
    Part('front_hair', front_f, (-0.200, 1.120, -0.140), (0.215, 1.490, 0.200), 0.0033 * Q, 7600, front_paint, texel=1.8, group=front_group),
    Part('fringe', fringe_f, flo, fhi, 0.0030 * Q, 700, fringe_paint, texel=1.6, loose=True, group=nearest(FRINGE)),
    Part('ponytail', tail_f, tlo, thi, 0.0038 * Q, 9400, tail_paint, texel=1.3, loose=True, group=tail_group),
    Part('shirt', shirt_f, (-0.300, 0.700, -0.135), (0.300, 1.115, 0.135), 0.0052 * Q, 4300, shirt_paint),
    Part('sleeves', under_f, (-0.290, 0.672, -0.085), (0.290, 0.895, 0.070), 0.0044 * Q, 1500, under_paint, loose=True),
    Part('gloves', glove_f, (-0.290, 0.540, -0.075), (0.290, 0.772, 0.115), 0.0030 * Q, 5800, glove_paint, texel=1.1, loose=True),
    Part('dungarees', dung_f, (-0.215, 0.140, -0.135), (0.215, 0.965, 0.150), 0.0055 * Q, 6400, dung_paint, texel=1.15),
    Part('straps', straps_f, (-0.130, 0.840, -0.130), (0.130, 1.110, 0.140), 0.0042 * Q, 1200, straps_paint),
    Part('buckles', buckles_f, (-0.155, 0.715, 0.010), (0.155, 0.970, 0.185), 0.0026 * Q, 900, brass_paint, mat='metal'),
    Part('belt', belt_f, (-0.175, 0.715, -0.145), (0.175, 0.782, 0.145), 0.0042 * Q, 900, belt_paint),
    Part('pouches', pouches_f, (-0.190, 0.680, -0.170), (0.190, 0.792, 0.180), 0.0028 * Q, 2700, pouches_paint, texel=1.1),
    Part('pouch_studs', pouch_studs_f, (-0.190, 0.700, -0.170), (0.190, 0.780, 0.180), 0.0016 * Q, 420, flat('a8874c'), texel=1.0),                 # the buttons of the small bags
    Part('bag', bag_f, (-0.275, 0.470, -0.010), (0.045, 0.760, 0.225), 0.0044 * Q, 1500, bag_paint, texel=1.3),
    Part('roll', roll_f, (-0.290, 0.620, -0.020), (0.045, 0.790, 0.240), 0.0036 * Q, 420, roll_paint, texel=1.2),
    Part('bag_things', bag_things_f, (-0.290, 0.640, -0.030), (0.045, 0.860, 0.240), 0.0026 * Q, 1500, bag_things_paint, texel=1.0, group=bag_things_group),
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
    if p.name == 'head':
        p.ao = p.ao * (1 - inside(p.fine.V))                                                    # the paint of the mouth already says how deep it is
    if p.name == 'dungarees':
        p.deep, p.ao = p.ao, both_legs(p.fine.V, p.ao)                                          # the model turns, so its colour has no darker leg; the scene of the key picture keeps it
    p.strength = 0.55 if p.name in ('head', 'brows', 'hair', 'front_hair', 'fringe') else 0.70 if p.name == 'ponytail' else 1.0                                  # cloth and hair take the deep warm shade of the painting, skin a light one
print(f'{time.time() - t0:5.1f}s occlusion', {p.name: int((~np.isfinite(p.ao)).sum()) for p in parts if not np.isfinite(p.ao).all()})


# ---------------------------------------------------------------- lids with a blink shape
def spot(name, p):
    """Atlas place of the painted point nearest to p."""
    q = NAMES[name]
    t = np.argmin(np.linalg.norm(q.V[q.T].mean(1) - np.asarray(p), axis=1))
    return q.UV.reshape(-1, 3, 2)[t].mean(0)


def beside_eye(i, turn):
    """Atlas place of the skin beside an eye, so that its lid goes on in that colour."""
    e, c = Eyes.specs[i]['edge'], Eyes.specs[i]['c']
    return spot('head', c + (e[int(round((90 - np.degrees(turn)) / 5)) % 72] - c) * 1.22)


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
    """The face as it rests: the lips close to a fine line."""
    def go(P):
        P = P.copy()
        ym, full = smile(P[:, 0])
        a = gape(P[:, 0])[0]
        v, rest = P[:, 1] - ym, np.minimum(a, GAPE[2])
        P[:, 1] = P[:, 1] + (np.sign(v) * shut(v, a, rest) - v) * step(0.05, 0.08, P[:, 2])
        return P
    V = np.asarray(V, float)
    e = 2e-5
    grow = (go(V + [0, e, 0]) - go(V - [0, e, 0]))[:, 1] / (2 * e)
    M = np.asarray(N, float) / np.stack([np.ones(len(V)), np.clip(grow, 0.15, 5), np.ones(len(V))], 1)
    return go(V).astype(F32), (M / np.linalg.norm(M, axis=1, keepdims=True)).astype(F32)


def skin_light(V):
    """Normals of the face as if it had no mouth, and where they hold: lips and mouth take the light of the skin around them."""
    return normals(lambda P: face_f(P, True), V, 0.0020), inside(V)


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
        jw = np.maximum(jw, low * step(1.065, 1.090, y) * step(MW + 0.013, MW - 0.012, np.abs(x)))
        return blend(('chest', 1 - neck), ('head', neck * (1 - jw)), ('jaw', neck * jw))
    if n in ('brows', 'hair', 'front_hair', 'fringe'):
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
    if n in ('belt', 'pouches', 'pouch_studs'):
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
    for p in parts:
        if p.name == 'dungarees':
            p.scene = dung_scene, p.deep
if '--shape' in sys.argv:
    save_shape(out.replace('.glb', '_shape.npz'), parts + [Eyes], weights, [j['nodes'][k]['name'] for k in j['skins'][0]['joints']])
tex, key = bake(parts, size, tint=(0.46, 0.30, 0.25), strength=1.0, fill=tuple(HAIR_D), layer=True)
open(out.replace('.glb', '_key.png'), 'wb').write(png_bytes(key))                                    # the light of the key picture, only for that stance and that hour
print(f'{time.time() - t0:5.1f}s paint')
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
mats = dict(main=g.material('Leina_painted', tex=ti, rough=0.86), metal=g.material('Leina_metal', tex=ti, rough=0.45))
prims, counts = [], {}
WEIGHTS = {p.name: weights(p) for p in parts}
for p in parts:
    if p.name == 'head':
        relax(p, *settled(p.V, p.N), own=skin_light(p.V))
for m in ('main', 'metal'):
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
par = next(i for i, n in enumerate(g.j['nodes']) if mesh_node in n.get('children', []))
lm = g.material('Leina_lids', tex=ti, rough=0.86, two_sided=True)
counts['eyes'], counts['lids'] = eyes.put(g, Eyes.specs, J['head'], 0, par, 'leina', Eyes.picture, lids=(lm, beside_eye, spot('brows', BROWS[1][5])),
                                          around=lambda V: normals(face_only, V, 0.004))
g.save(out)
json.dump(dict(parts=counts, triangles=sum(counts.values()), texture=size), open(out.replace('.glb', '_parts.json'), 'w'), indent=1)
print(f'{time.time() - t0:5.1f}s', sum(counts.values()), 'triangles', counts)
