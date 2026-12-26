"""Leina, sculpted in code after the approved painting and bound to the original 20-bone rig.

Run: python3 build_leina.py <leina_original_rig.glb> <out.glb> [--quick]
The joints, skin, inverse bind matrices, idle, talk and sockets are copied byte for byte from the original file.
"""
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

SKIN = hexc('ef9a6a')
BLUSH = hexc('dd5a3c')
HAIR, HAIR_D, HAIR_L = hexc('a1481b'), hexc('4a1604'), hexc('e39a50')
SHIRT = hexc('df9a22')
CREAM = hexc('dcc09a')
CORAL, CORAL_D, CORAL_L = hexc('b8472a'), hexc('822c1a'), hexc('d96f45')
OLIVE, OLIVE_L = hexc('4a4c15'), hexc('7f8b28')
GLOVE, CUFF = hexc('bb7844'), hexc('616128')
BOOT = hexc('4b2f1a')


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
    """A flat strand along a curve: half widths W, half thicknesses H and at every point the direction N of its thin side."""

    def __init__(self, C, W, H, N, n=14, seed=0):
        m = len(C)
        self.C = smooth_line(C, n)
        t = np.linspace(0, 1, n)
        s = np.linspace(0, 1, m)
        self.W = np.interp(t, s, W) if len(W) == m else np.interp(t, np.linspace(0, 1, len(W)), W)
        self.H = np.interp(t, np.linspace(0, 1, len(H)), H)
        T = np.gradient(self.C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = np.array([N(c) for c in self.C]) if callable(N) else np.repeat(np.asarray(N, float)[None], n, 0)
        N = N - T * (N * T).sum(1, keepdims=True)
        self.N = N / np.linalg.norm(N, axis=1, keepdims=True)
        self.S = np.cross(T, self.N)
        self.T = T
        r = np.maximum(self.W, self.H)[:, None]
        self.lo, self.hi = (self.C - r).min(0) - 0.002, (self.C + r).max(0) + 0.002
        self.seed = seed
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


def strands_f(locks, P, k):
    d = None
    for s in locks:
        e = s.at(P)
        d = e if d is None else smin(d, e, k)
    return d


def nearest(locks, extra=()):
    """Region numbers for the unwrap: which lock (or extra shape) a point belongs to."""
    return lambda P: np.argmin(np.stack([s.at(P) for s in locks] + [f(P) for f in extra]), 0)


def strands_paint(locks, P, N, shade=1.0, soft=0.0011):
    """Every strand in its own tone, softly blended where two meet: streaks along it, a light crest, dark sides where the next one covers it."""
    D = [s.at(P, True) for s in locks]
    low = np.min([d for d, _, _ in D], 0)
    c, w = np.zeros((len(P), 3), F32), np.zeros(len(P), F32)
    for s, (d, x, y) in zip(locks, D):
        i = np.flatnonzero(d - low < 6 * soft)
        if len(i):
            k = np.exp(-(d[i] - low[i]) / soft)
            c[i] += k[:, None] * streaks(x[i], y[i], np.full(len(i), s.seed + 1, F32), shade)
            w[i] += k
    return c / w[:, None]


def streaks(X, Y, I, shade=1.0):
    q = np.stack([X * 1.5 + I * 7.31, Y * 1.3 + I * 1.7, I * 3.1], 1)
    a = noise(q, 1.0, 5) * 0.6 + noise(q * np.array([2.6, 1.6, 1.0], F32), 1.0, 9) * 0.4
    c = col(X, HAIR) * (1 + 0.10 * noise(np.stack([I * 5.7, I * 0, I * 0], 1), 1.0, 3)[:, None])
    c = mix(c, HAIR_L, 0.66 * step(-0.30, 0.60, a) * step(1.0, 0.35, np.abs(X)))
    c = mix(c, HAIR_D, 0.42 * step(-0.10, -0.70, a))
    c = mix(c, HAIR_D, 0.62 * shade * step(0.55, 1.0, np.abs(X)))
    return mix(c, hexc('f0ae66'), 0.40 * step(0.60, 1.0, Y) * step(1.0, 0.5, np.abs(X)))


# ================================================================ head
HC = np.array([0.0, 1.262, -0.005])
EYE = np.array([0.0590, 1.2560, 0.1190])
EYE_R = np.array([0.0268, 0.0352, 0.0292])
MW = 0.0560                                                            # half width of the smile


def smile(x):
    u = np.abs(x) / MW
    return 1.1690 + 0.0225 * np.minimum(u, 1.25) ** 2.0, np.sqrt(np.clip(1 - u ** 2, 0, 1))


def skull(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 1.283, -0.012), (0.150, 0.148, 0.156))
    d = smin(d, ellipsoid(M, (0, 1.194, 0.016), (0.133, 0.090, 0.124)), 0.06)
    return smin(d, ellipsoid(M, (0, 1.126, 0.062), (0.052, 0.038, 0.052)), 0.055)


def ear_f(M):
    """The plane of the ear leaves the head towards the back, its bowl looks forward and outward."""
    Re = rot(0, -44, -8)
    e = ellipsoid(M, (0.1640, 1.1940, -0.0120), (0.0165, 0.0500, 0.0400), Re)
    e = smin(e, ellipsoid(M, (0.1500, 1.1570, -0.0020), (0.0125, 0.0170, 0.0165), Re), 0.012)
    e = smax(e, -ellipsoid(M, (0.1755, 1.1985, 0.0000), (0.0105, 0.0300, 0.0210), Re), 0.010)
    return smin(e, ellipsoid(M, (0.1430, 1.1830, 0.0120), (0.0090, 0.0100, 0.0080)), 0.008)


def head_f(P):
    M = mirror(P)
    d = skull(P)
    d = smin(d, ellipsoid(M, (0.080, 1.1900, 0.0930), (0.0480, 0.0410, 0.0430)), 0.040)          # cheeks
    d = smax(d, -ellipsoid(M, EYE + [0.0, 0.001, 0.0430], (0.0440, 0.0490, 0.0290)), 0.024)      # soft eye sockets
    d = smin(d, ellipsoid(M, (0.058, 1.2150, 0.1310), (0.0340, 0.0100, 0.0130)), 0.020)          # smiling lower lid
    d = smin(d, cone(M, (0, 1.236, 0.143), (0, 1.226, 0.150), 0.004, 0.007), 0.022)              # nose
    d = smin(d, ellipsoid(M, (0, 1.2170, 0.1575), (0.0172, 0.0150, 0.0168)), 0.014)
    ym, full = smile(P[:, 0])
    s, front = d, P[:, 2] > 0.05
    end = 0.020 * step(0.95, 0.20, full)
    low = np.hypot((P[:, 1] - ym + 0.0080) * 0.62, s + 0.002) - 0.0066 * full + end
    d = smin(d, np.where(front, low, 1), 0.014)                                                  # a soft lower lip; the line of the mouth is paint
    return smin(d, ear_f(M), 0.012)


def torso(P):
    M = mirror(P)
    S = M / np.array([1.22, 1.0, 1.0], F32)
    d = cone(S, (0, 0.945, -0.004), (0, 0.735, 0.004), 0.092, 0.087)
    return smin(d, cone(M, (0.030, 1.000, -0.008), (0.122, 0.968, -0.002), 0.040, 0.044), 0.055)


def neckline(P):
    """Height at which the shirt ends: a round scoop in front, close to the neck behind."""
    v = 0.972 + 0.066 * np.minimum(np.abs(P[:, 0]) / 0.072, 1.15) ** 2
    return lerp(1.036, v, step(-0.030, 0.045, P[:, 2]))


def throat_f(P):
    d = smin(cone(P, (0, 0.995, -0.012), (0, 1.135, -0.002), 0.0520, 0.0470), torso(P) + 0.0060, 0.030)
    return smax(d, np.maximum(0.935 - P[:, 1], np.abs(P[:, 0]) - 0.100), 0.010)


FRECKLES = [(-0.0420, 1.2070, 0.0017), (-0.0525, 1.2015, 0.0014), (-0.0590, 1.2095, 0.0018), (-0.0700, 1.2040, 0.0013),
            (0.0400, 1.2055, 0.0014), (0.0500, 1.2090, 0.0018), (0.0575, 1.2010, 0.0014), (0.0685, 1.2070, 0.0016)]


def head_paint(P, N):
    M = mirror(P)
    c = col(P, SKIN) * (1 + 0.016 * fbm(P, 24, 2, 3)[:, None])
    c = mix(c, hexc('d98f62'), 0.60 * step(1.30, 1.37, P[:, 1]))
    c = mix(c, hexc('e88e55'), 0.45 * step(1.165, 1.09, P[:, 1]))
    c = mix(c, BLUSH, 0.62 * gauss(M, (0.088, 1.1880, 0.110), (0.040, 0.029, 0.055)))
    c = mix(c, BLUSH, 0.34 * gauss(M, (0.0, 1.2140, 0.180), (0.028, 0.022, 0.030)))
    c = mix(c, hexc('e27a50'), 0.45 * step(0.006, -0.002, ear_f(M)) * step(0.140, 0.155, M[:, 0]))
    c = mix(c, hexc('b9602f'), 0.62 * step(1.095, 1.050, P[:, 1]))
    c = mix(c, hexc('cc7c50'), 0.28 * gauss(M, (0.060, 1.292, 0.135), (0.042, 0.014, 0.05)))
    ym, full = smile(P[:, 0])
    v, front = P[:, 1] - ym, step(0.08, 0.10, P[:, 2])
    r = v / np.maximum(full, 0.05)
    c = mix(c, hexc('d9654c'), 0.78 * front * step(-0.0138, -0.0100, r) * step(0.001, -0.001, v) * step(0.0, 0.30, full))
    c = mix(c, hexc('c95a45'), 0.50 * front * step(0.0085, 0.0060, r) * step(-0.001, 0.001, v) * step(0.0, 0.30, full))
    c = mix(c, hexc('f4ad90'), 0.50 * front * np.exp(-((v + 0.0068) / 0.0026) ** 2 - (P[:, 0] / 0.020) ** 2))
    line = np.exp(-(v / (0.0012 + 0.0011 * full)) ** 2) * step(MW + 0.005, MW - 0.006, M[:, 0])
    c = mix(c, hexc('8a3320'), 0.86 * front * line)
    c = mix(c, hexc('b4532f'), 0.40 * gauss(M, (MW + 0.003, 1.1920, 0.120), (0.006, 0.008, 0.03)))
    fr = np.zeros(len(P), F32)
    for fx, fy, r in FRECKLES:
        fr = np.maximum(fr, step(r + 0.0007, r - 0.0007, np.hypot(P[:, 0] - fx, P[:, 1] - fy)) * (P[:, 2] > 0.05))
    return mix(c, hexc('bd6236'), 0.36 * fr)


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
HZ = [-0.110, -0.092, -0.074, -0.056, -0.034, 0.014, 0.050, 0.078, 0.092, 0.098, 0.105]


def cap_f(P):
    s = skull(P)
    g = 0.0030 * comb_noise(P, 7.0, 21) + 0.0012 * comb_noise(P, 17.0, 22)
    d = s - 0.0230 - g
    edge = P[:, 2] - np.interp(P[:, 1], HY, HZ).astype(F32) - 0.010 * noise(P * np.array([16, 26, 16], F32), 1.0, 25)
    d = smax(d, edge * 0.85, 0.018)
    return smax(d, 1.075 - P[:, 1], 0.020)


def cap_paint(P, N):
    a = comb_noise(P, 7.0, 21) * 0.55 + comb_noise(P, 17.0, 22) * 0.45
    b = comb_noise(P, 34.0, 23, 1.6)
    c = col(P, HAIR) * (1 + 0.06 * fbm(P, 9, 2, 24)[:, None])
    c = mix(c, HAIR_L, 0.72 * step(0.0, 0.50, a) + 0.16 * step(0.1, 0.8, b))
    lit = np.exp(-((P[:, 1] - 1.385) / 0.052) ** 2) * step(0.10, -0.06, P[:, 0]) * step(-0.12, 0.02, P[:, 2] - 0.4 * P[:, 0])
    c = mix(c, hexc('f2b670'), 0.62 * lit * step(-0.45, 0.45, a + 0.5 * b))
    c = mix(c, HAIR_D, 0.55 * step(-0.12, -0.62, a) + 0.14 * step(-0.1, -0.8, b))
    c = mix(c, HAIR_D, 0.45 * step(1.17, 1.09, P[:, 1]))
    c = mix(c, HAIR_D, 0.45 * step(0.075, 0.035, np.linalg.norm(P - PONY.astype(F32), axis=1)))
    return hair_tone(P, c, (0.80, 0.66, 0.62), 1.180, 1.375, 0.22 * step(1.360, 1.420, P[:, 1]) * step(0.3, 0.9, N[:, 1] - 0.35 * N[:, 0]))


def on(*pts):
    return [hp(*p) if len(p) == 3 else np.asarray(p[0], float) for p in pts]


T_ = [0.0070, 0.0125, 0.0125, 0.0050]                                                             # thickness of a strand on the head
FRINGE = [
    Lock(on((20, 86, .021), (-30, 72, .028), (-66, 52, .029), (-95, 27, .025), (-118, 4, .013)), [.022, .040, .042, .032, .010], T_, outward, 18, 1),
    Lock(on((10, 72, .021), (-24, 61, .028), (-55, 42, .028), (-82, 18, .024), (-103, -6, .013)), [.020, .034, .036, .026, .008], T_, outward, 18, 2),
    Lock(on((8, 60, .019), (-14, 51, .025), (-38, 35, .025), (-60, 15, .021), (-77, -5, .014)), [.016, .026, .027, .020, .006], T_, outward, 16, 3),
    Lock(on((7, 51, .015), (-5, 43, .020), (-20, 32, .021), (-37, 19, .017), (-47, 8, .012)), [.010, .017, .017, .012, .003], T_, outward, 14, 4),
    Lock(on((20, 86, .021), (60, 70, .027), (84, 48, .028), (104, 22, .024), (122, 0, .013)), [.022, .036, .038, .028, .009], T_, outward, 18, 5),
    Lock(on((11, 70, .021), (40, 58, .027), (66, 38, .027), (86, 14, .023), (100, -8, .013)), [.018, .031, .033, .024, .008], T_, outward, 18, 6),
    Lock(on((10, 58, .019), (30, 47, .025), (50, 30, .025), (67, 10, .021), (78, -8, .015)), [.014, .025, .026, .020, .007], T_, outward, 16, 7),
    Lock(on((10, 50, .015), (22, 41, .020), (36, 28, .020), (48, 14, .014)), [.010, .017, .016, .004], T_, outward, 14, 10),
    # thin loose strands in front of the ears
    Lock(on((-66, 8, .014), ([-0.1430, 1.215, 0.0680],), ([-0.1500, 1.155, 0.0640],), ([-0.1340, 1.100, 0.0600],), ([-0.1470, 1.052, 0.0620],), ([-0.1420, 1.030, 0.0640],)), [.009, .012, .010, .009, .006, .002], [.006, .008, .007, .003], outward, 16, 8),
    Lock(on((70, 12, .016), ([0.1470, 1.255, 0.0680],), ([0.1535, 1.215, 0.0680],), ([0.1480, 1.176, 0.0660],), ([0.1570, 1.146, 0.0680],)), [.011, .013, .011, .008, .003], [.007, .009, .007, .004], outward, 14, 9),
]


def hair_tone(P, c, dark, lo, hi, pale):
    k = step(lo, hi, P[:, 1])[:, None]
    c = c * (np.asarray(dark, F32) * (1 - k) + k)
    return mix(c, hexc('efc090'), pale)


def fringe_f(P):
    return strands_f(FRINGE, P, 0.0045)


def fringe_paint(P, N):
    return hair_tone(P, strands_paint(FRINGE, P, N), (0.84, 0.70, 0.66), 1.235, 1.375, 0.26 * step(1.365, 1.430, P[:, 1]) * step(0.3, 0.9, N[:, 1] - 0.35 * N[:, 0]))


# ---- ponytail: a core and strands round it, some leave it with a curl
TC = np.array([[0, 1.400, -0.128], [0, 1.442, -0.184], [-0.002, 1.448, -0.250], [-0.010, 1.385, -0.302], [0.004, 1.292, -0.334], [0.014, 1.192, -0.294], [-0.004, 1.085, -0.322], [0.000, 0.948, -0.300]])
TR = np.array([0.026, 0.046, 0.070, 0.090, 0.094, 0.080, 0.078, 0.042])


def tail_at(t):
    n = 201
    C, R = smooth_line(TC, n), smooth_line(TR[:, None], n)[:, 0]
    s = np.linspace(0, 1, n)
    return np.array([np.interp(t, s, C[:, k]) for k in range(3)]), np.interp(t, s, R)


def tail_axis(c):
    C = smooth_line(TC, 81)
    return C[np.argmin(np.linalg.norm(C - c, axis=1))]


def tail_locks():
    """a: place round the tail (0 is +x, 4.7 is straight back), t1: where the strand ends, curl: how far its end swings out."""
    L, rng = [], np.random.default_rng(12)

    def add(a, t1, w, curl, rho=0.64, t0_=0.02, wave=0.016, h=0.0225, n=24, lift=0.0, twist=0.7):
        pts, W, H = [], [], []
        ph = rng.uniform(0, 2 * np.pi)
        for u in np.linspace(0, 1, 11):
            t = t0_ + (t1 - t0_) * u
            c, R = tail_at(min(t, 1.0))
            T = unit(tail_at(min(min(t, 1.0) + 0.01, 1.0))[0] - tail_at(max(min(t, 1.0) - 0.01, 0))[0])
            X = unit(np.array([1.0, 0, 0]) - T * T[0])
            Y = np.cross(T, X)
            if t > 1.0:
                c = c + T * (t - 1.0) * 1.05
            b = a + twist * u + 0.26 * np.sin(2 * np.pi * u * 1.15 + ph) * min(1, 3 * u)
            o = np.cos(b) * X + np.sin(b) * Y
            e = max(0.0, (u - 0.62) / 0.38)
            pts.append(c + o * (R * rho + curl * e ** 1.7 + wave * np.sin(2 * np.pi * 1.45 * u + ph) * min(1, 3 * u)) + np.array([0, lift, 0]) * e ** 2.6)
            W.append(w * np.interp(u, [0, 0.15, 0.45, 0.75, 0.93, 1], [0.55, 0.85, 1.0, 0.88, 0.46, 0.10]))
            H.append(h * np.interp(u, [0, 0.15, 0.5, 0.8, 1], [0.6, 0.9, 1.0, 0.75, 0.14]))
        L.append(Lock(np.array(pts), W, H, lambda c: c - tail_axis(c) + 1e-5, n, 20 + len(L)))
    for i in range(9):
        add(i * 2 * np.pi / 9 + 0.2, [0.99, 0.88, 1.04, 0.94, 1.07, 0.90, 1.01, 0.86, 1.05][i], [0.038, 0.032, 0.039, 0.034, 0.038, 0.033, 0.037, 0.034, 0.039][i], [0.014, 0.022, 0.012, 0.024, 0.010, 0.022, 0.014, 0.022, 0.012][i], wave=0.022)

    def flick(t0, a, out, down, w, h=0.0125, hook=0.0):
        """A lock that leaves the tail at t0 in direction a, swings out and hooks down."""
        o, dn = np.array([np.cos(a), 0, np.sin(a)]), np.array([0, -1.0, 0])
        c, R = tail_at(t0)
        c2, R2 = tail_at(t0 + 0.10)
        q = c2 + o * R2 * 0.82
        pts = np.array([c + o * R * 0.45, q, q + o * out * 0.34 + dn * down * 0.24, q + o * out * 0.74 + dn * down * 0.46, q + o * out + dn * down * 0.74, q + o * out * (0.98 + hook) + dn * down])
        n = 18
        C = smooth_line(pts, n)
        T = np.gradient(C, axis=0)
        side = np.cross(dn, o)
        N = {tuple(np.round(p, 6)): np.cross(side, v) for p, v in zip(C, T)}
        L.append(Lock(pts, [w * 0.75, w, w, w * 0.92, w * 0.70, w * 0.20], [h * 0.8, h, h, h * 0.92, h * 0.70, h * 0.22], lambda p: N[tuple(np.round(p, 6))], n, 20 + len(L)))
    flick(0.20, 4.25, 0.030, 0.110, 0.034, 0.0210)
    flick(0.32, 4.05, 0.074, 0.100, 0.026, 0.0185)
    flick(0.50, 4.35, 0.060, 0.125, 0.026, 0.0180)
    flick(0.72, 4.10, 0.046, 0.105, 0.024, 0.0170)
    flick(0.44, 5.10, 0.044, 0.105, 0.024, 0.0170)
    flick(0.62, 3.30, 0.040, 0.110, 0.023, 0.0160)
    flick(0.56, 0.20, 0.038, 0.105, 0.022, 0.0160)
    flick(0.76, 5.60, 0.038, 0.095, 0.022, 0.0160)
    return L


TAIL = tail_locks()
TIE_C, TIE_A = np.array([0.0, 1.4260, -0.1600]), unit([0, 0.62, -0.78])


def tie_f(P):
    return ring(P, TIE_C, TIE_A, 0.0330, 0.0110, 1.35)


def core_f(P):
    return tube(P, smooth_line(TC, 15), np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, 8), TR * np.array([0.95, 0.78, 0.70, 0.66, 0.66, 0.66, 0.58, 0.35])), 0.01)


def tail_f(P):
    d = smin(core_f(P), strands_f(TAIL, P, 0.0060), 0.006)
    return smin(d, tie_f(P), 0.003)


def tail_paint(P, N):
    c = strands_paint(TAIL, P, N, shade=1.05)
    c = mix(c, HAIR_D, 0.35 * step(0.080, 0.030, np.linalg.norm(P - PONY.astype(F32), axis=1)))
    c = hair_tone(P, c, (0.78, 0.68, 0.62), 1.060, 1.330, 0.24 * step(0.2, 0.9, N[:, 1]) * step(1.36, 1.46, P[:, 1]))
    return mix(c, hexc('7a2a18'), step(0.0025, 0.0005, tie_f(P)))


# ================================================================ clothes
SL_A, SL_B = np.array([0.136, 0.968, 0.0]), np.array([0.2215, 0.8380, 0.0])
SL_D = unit(SL_B - SL_A)


def folds(P, a=0.0040, b=0.0022):
    q = P * np.array([11.0, 25.0, 11.0], F32)
    return a * noise(q, 1.0, 5) + b * noise(q, 2.1, 9)


def shirt_f(P):
    M = mirror(P)
    d = torso(P)
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    d = smin(d, cone(M, SL_A, SL_B + SL_D * 0.03, 0.0470, 0.0565), 0.045) + folds(P) * step(1.035, 0.985, P[:, 1])
    d = smax(d, np.where(M[:, 0] > 0.15, along, -1), 0.006)
    d = smax(d, -cone(M, SL_B + SL_D * 0.020, SL_B + SL_D * 0.08, 0.0430, 0.0475), 0.005)           # hollow only as deep as one can look in
    d = smin(d, ring(M, SL_B - SL_D * 0.007, SL_D, 0.0515, 0.0068, 1.7), 0.005)                    # hem of the sleeve
    d = smin(d, cone(M, (0, 0.990, -0.010), (0, 1.048, -0.010), 0.0730, 0.0600), 0.030)
    up = (P[:, 1] - neckline(P)) * 0.75
    s = d
    d = smax(d, up, 0.005)
    d = smin(d, smax(np.hypot(up + 0.002, s - 0.0005) - 0.0072, np.abs(M[:, 0]) - 0.074, 0.012), 0.005)
    return smax(d, 0.715 - P[:, 1], 0.01)


def shirt_paint(P, N):
    c = col(P, SHIRT) * (1 + 0.030 * fbm(P, 18, 3, 11)[:, None])
    c = mix(c, hexc('c07f1a'), 0.45 * step(0.15, -0.6, N[:, 1]))
    M = mirror(P)
    along = (M - SL_B.astype(F32)) @ SL_D.astype(F32)
    out_ = step(0.165, 0.185, M[:, 0])
    c = mix(c, hexc('f0b43a'), 0.45 * step(-0.022, -0.016, along) * out_)
    c = mix(c, hexc('b87a1c'), 0.55 * step(0.0022, 0.0008, np.abs(along + 0.0185)) * out_)
    band = step(0.013, 0.007, np.abs(P[:, 1] - neckline(P)) * 0.75) * step(0.12, 0.10, M[:, 0]) * step(0.94, 0.955, P[:, 1])
    return mix(c, hexc('f0b43a'), 0.45 * band)


# ---- arms: a wide cream sleeve that turns in the yellow one, a thin wrist, a glove
FIST = np.array([0.2248, 0.6060, 0.0230])


def under_f(P):
    M = mirror(P)
    a, b, e = ELBOW, np.array([0.2248, 0.7560, 0.0095]), np.array([0.2248, 0.7060, 0.0150])
    d = smin(cone(M, a, b, 0.0405, 0.0395), cone(M, b, e, 0.0395, 0.0270), 0.012) + folds(P, 0.0028, 0.0016) * step(0.700, 0.740, P[:, 1])
    d = smin(d, ring(M, e + [0, 0.007, -0.001], (0, -1, 0.11), 0.0265, 0.0060, 1.5), 0.005)
    return smax(d, e[1] - 0.002 - M[:, 1], 0.006)


def under_paint(P, N):
    c = col(P, CREAM) * (1 + 0.025 * fbm(P, 22, 2, 15)[:, None])
    return mix(c, hexc('b28a60'), 0.45 * step(0.2, -0.7, N[:, 1]))


def wrist_f(P):
    M = mirror(P)
    return cone(M, (0.2248, 0.7950, 0.0050), (0.2248, 0.6620, 0.0190), 0.0245, 0.0205)


GS = 0.86
HT, HV, HK = np.array([0, 0, 1.0]), np.array([0, 1.0, 0]), np.array([1.0, 0, 0])                    # thumb forward, forearm up, back of the hand away from the body


def glove_f(P):
    """A closed hand round a bar along z, with a short cuff. The same for both hands, mirrored."""
    M = mirror(P)
    q = (FIST + (M - FIST) / GS).astype(F32)

    def at(a, b, d):
        return FIST + HT * a + HV * b + HK * d
    d = box(q, at(0.0, 0.034, 0.014), (0.025, 0.031, 0.046), 0.021)
    d = smin(d, cone(q, at(-0.004, 0.092, -0.002), at(0.0, 0.050, 0.004), 0.0270, 0.0320), 0.022)
    for o, rr in [(0.0395, 0.0152), (0.0135, 0.0165), (-0.0130, 0.0162), (-0.0385, 0.0146)]:
        f = tube(q, [at(o, 0.024, 0.030), at(o, -0.014, 0.031), at(o, -0.030, 0.006), at(o, -0.014, -0.021)], [rr * 1.05, rr, rr * 0.96, rr * 0.90], 0.009)
        d = smin(d, f, 0.0060)
    th = tube(q, [at(0.034, 0.046, -0.010), at(0.051, 0.018, -0.025), at(0.036, -0.012, -0.033)], [0.0185, 0.0170, 0.0150], 0.010)
    d = smin(d, th, 0.009)
    cu = cone(q, at(-0.004, 0.120, -0.004), at(-0.003, 0.082, -0.002), 0.0345, 0.0300)
    cu = smax(smax(cu, (q - at(0, 0.112, 0).astype(F32)) @ HV.astype(F32), 0.004), -(q - at(0, 0.080, 0).astype(F32)) @ HV.astype(F32), 0.004)
    return smin(d, cu, 0.004) * GS


def glove_paint(P, N):
    M = mirror(P)
    q = (FIST + (M - FIST) / GS).astype(F32) - FIST.astype(F32)
    c = col(P, GLOVE) * (1 + 0.05 * fbm(P, 34, 3, 17)[:, None])
    c = mix(c, hexc('8f5222'), 0.45 * step(0.1, -0.8, N[:, 1]))
    c = mix(c, CUFF, step(0.0775, 0.0805, q[:, 1]))
    c = mix(c, hexc('8a8a40'), 0.6 * step(0.1035, 0.1065, q[:, 1]))
    return mix(c, hexc('9a5c2a'), 0.55 * step(0.0018, 0.0006, np.abs(q[:, 1] - 0.0745)))


# ---- dungarees
def legs(P):
    M = mirror(P)
    d = ellipsoid(M, (0, 0.655, 0.0), (0.124, 0.108, 0.100))
    d = smin(d, cone(M, (0.066, 0.600, 0.0), (0.1060, 0.372, 0.008), 0.0810, 0.0735), 0.03)
    return smin(d, cone(M, (0.1060, 0.372, 0.008), (0.1095, 0.212, 0.0020), 0.0735, 0.0760), 0.02)


def env(P):
    """The body the belt, bags and pockets lie on."""
    return smin(torso(P) - 0.0125 * step(0.84, 0.76, P[:, 1]), legs(P), 0.022)


def bib_region(P):
    x, y = np.abs(P[:, 0]), P[:, 1]
    f = smax((x - lerp(0.0760, 0.0930, step(0.93, 0.80, y))) * 0.9, y - 0.9400, 0.014)
    b = smax((x - lerp(0.115, 0.030, np.clip((y - 0.765) / 0.13, 0, 1))) * 0.8, y - 0.885, 0.014)
    return smin(y - 0.768, lerp(b, f, step(-0.030, 0.030, P[:, 2])), 0.035)


PK = (0.0, 0.862, 0.046, 0.040)                                                                   # pocket on the bib: x, y, half width, half height


def frame_d(P, x0, y0, hw, hh, r):
    dx, dy = np.abs(P[:, 0] - x0) - (hw - r), np.abs(P[:, 1] - y0) - (hh - r)
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


PATCH = np.array([-0.1180, 0.3170, 0.0800])


def patch_d(P):
    return np.hypot(P[:, 0] - PATCH[0], (P[:, 1] - PATCH[1]) * 0.95) - 0.0330 - 0.003 * np.sin(np.arctan2(P[:, 1] - PATCH[1], P[:, 0] - PATCH[0]) * 4 + 0.6)


TOE = rot(0, 14, 0)
FS = np.array([0.860, 0.850, 0.850], F32)


def foot(P):
    return local(mirror(P), (0.1105, 0, -0.004), TOE) / FS


def shaft_q(q):
    return cone(q, (0, 0.262, -0.012), (0, 0.105, -0.008), 0.0720, 0.0700)


def dung_f(P):
    y = P[:, 1]
    low = step(0.360, 0.235, y)
    d = legs(P) + folds(P, 0.0048, 0.0026) * step(0.66, 0.52, y)
    d = d - 0.0040 * low * np.sin((y - 0.17) * 2 * np.pi / 0.040 + 2.2 * noise(P * np.array([9, 4, 9], F32), 1.0, 33))
    d = smin(d, np.where(y < 0.42, shaft_q(foot(P)) * float(FS.min()) - 0.0110, 1.0), 0.020)      # room for the boot all around
    d = smax(d, 0.203 - y, 0.030)                                                                 # the trousers bulge over the boots
    rg = bib_region(P)
    s = torso(P)
    up = smax(s - 0.0125 - 0.0030 * step(-0.0130, -0.0110, rg) * 0 - 0.0040 * step(-0.012, -0.008, rg), rg, 0.007)
    pk = frame_d(P, *PK, 0.012)
    up = up - np.where(P[:, 2] > 0, 0.0040 * step(0.0015, -0.0015, pk) + 0.0022 * step(0.0015, -0.0015, pk) * step(0.027, 0.029, y - PK[1]), 0)
    d = smin(d, up, 0.018)
    pt = patch_d(P)
    return d - np.where(P[:, 2] > 0.02, 0.0030 * step(0.0015, -0.0015, pt), 0)


def dung_paint(P, N):
    x, y, z = P.T
    front = z > 0
    c = col(P, CORAL) * (1 + 0.055 * fbm(P, 12, 3, 41)[:, None])
    c = mix(c, CORAL_L, 0.30 * step(0.1, 0.7, fbm(P, 7, 2, 43)))
    c = mix(c, hexc('9c4a2a'), 0.70 * step(0.765, 0.800, y))                                      # the bib is a little browner, as painted
    rg = bib_region(P)
    s = np.where(np.abs(N[:, 0]) > 0.8, z, x) + y
    c = mix(c, CORAL_D, 0.55 * step(0.0022, 0.0008, np.abs(rg + 0.0135)) * step(0.72, 0.74, y))
    c = mix(c, hexc('e79a62'), 0.55 * step(0.0020, 0.0008, np.abs(rg + 0.0185)) * dash(s, 0.0115, 0.55) * step(0.775, 0.785, y))
    pk = frame_d(P, *PK, 0.012)
    c = np.where(front[:, None], mix(c, CORAL_D, 0.60 * step(0.0026, 0.0010, np.abs(pk))), c)
    c = np.where(front[:, None], mix(c, hexc('e79a62'), 0.60 * step(0.0020, 0.0008, np.abs(pk + 0.0055)) * dash(s, 0.0115, 0.55)), c)
    M = mirror(P)
    ax = np.interp(y, [0.2, 0.372, 0.60, 0.72], [0.1095, 0.1060, 0.066, 0.0])
    seam = np.abs(np.arctan2(z - 0.004, M[:, 0] - ax))                                             # seam down the outside of the leg
    c = mix(c, CORAL_D, 0.55 * step(0.030, 0.012, seam) * step(0.70, 0.66, y))
    c = mix(c, CORAL_D, 0.55 * step(0.0030, 0.0010, np.abs(x)) * step(0.52, 0.55, y) * step(0.70, 0.68, y) * front)
    c = mix(c, CORAL_D, 0.30 * step(0.250, 0.205, y))
    pt = patch_d(P)
    f = (z > 0.02)
    g = mix(col(P, hexc('56713c')) * (1 + 0.08 * fbm(P, 40, 2, 45)[:, None]), hexc('8aa060'), 0.6 * step(0.0045, 0.0030, np.abs(pt + 0.0170)))
    c = np.where((f & (pt < 0.0008))[:, None], g, c)
    ang = np.arctan2(y - PATCH[1], x - PATCH[0]) * 0.030
    return mix(c, hexc('e8c79a'), 0.75 * f * step(0.0042, 0.0032, np.abs(pt)) * dash(ang, 0.0125, 0.42))


def strap_x(P):
    y, z = P[:, 1], P[:, 2]
    f = lerp(0.0650, 0.0760, step(0.93, 1.02, y))
    b = 0.076 - 0.056 * step(1.02, 0.86, y)
    return np.where(z > -0.004, f, b)


def straps_f(P):
    s = torso(P)
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    r = smax(x - 0.0195, np.where(P[:, 2] > 0, 0.905, 0.850) - P[:, 1], 0.008)
    return smax(np.abs(s - (0.0085 + 0.0110 * step(0.965, 0.925, P[:, 1]))) - 0.0062, r * 0.85, 0.006)


def straps_paint(P, N):
    x = np.abs(np.abs(P[:, 0]) - strap_x(P))
    c = col(P, hexc('a5452a')) * (1 + 0.06 * fbm(P, 14, 3, 57)[:, None])
    c = mix(c, CORAL_D, 0.45 * step(0.0145, 0.0185, x))
    return mix(c, hexc('e79a62'), 0.50 * step(0.0018, 0.0008, np.abs(x - 0.0135)) * dash(P[:, 1] + P[:, 2], 0.0115, 0.55))


def front_at(x, y, lift):
    return ray(lambda q: torso(q), [x, y, 0], [0, 0, 1.0], lift, 0.3)


BK = front_at(0.0665, 0.9280, 0.0265)


def buckles_f(P):
    M = mirror(P)
    R = rot(-6, 12, 0)
    q = local(M, BK, R)
    e = np.maximum(np.abs(q[:, 0]) - 0.0150, np.abs(q[:, 1]) - 0.0120)
    d = np.hypot(np.hypot(np.maximum(np.abs(q[:, 0]) - 0.0115, 0), np.maximum(np.abs(q[:, 1]) - 0.0085, 0)) - 0.0040 + 0 * e, q[:, 2]) - 0.0038
    d = np.minimum(d, ellipsoid(q, (0, -0.0175, 0.0005), (0.0085, 0.0085, 0.0055)))
    b = ray(lambda q: dung_f(q), [0, 0.7580, 0], [np.sin(np.radians(58)), 0, np.cos(np.radians(58))], 0.0020, 0.3)
    return np.minimum(d, ellipsoid(M, b, (0.0085, 0.0085, 0.0085)))


def brass_paint(P, N):
    c = col(P, hexc('b9a98a')) * (1 + 0.06 * fbm(P, 50, 2, 71)[:, None])
    c = mix(c, hexc('efe3c6'), 0.5 * step(0.2, 0.9, N[:, 1]))
    return mix(c, hexc('6d5a3e'), 0.6 * step(0.1, -0.7, N[:, 1]))


BY = 0.7180


def belt_f(P):
    e = env(P)
    return smax(smax(e - 0.0095, -0.012 - e, 0.004), np.abs(P[:, 1] - BY) - 0.0135, 0.005)


def stand(az, y, lift):
    """Frame on the body at an angle from the front: place, and axes right, up, out."""
    a = np.radians(az)
    n = np.array([np.sin(a), 0, np.cos(a)])
    return ray(env, [0, y, 0], n, lift, 0.35), np.stack([np.array([np.cos(a), 0, -np.sin(a)]), np.array([0, 1.0, 0]), n], 1)


POUCH = [stand(az, 0.7060, 0.0150) + (s,) for az, s in ((4, 1.0), (24, 0.92), (43, 1.04), (64, 0.94), (92, 1.0), (130, 1.0), (-150, 1.0))]
PCOL = [hexc(h) for h in ('7c5426', '5b5a20', '8a5a26', '6a4a20', '6b6a26', '7c5426', '5b5a20')]


def pouches_f(P):
    d = None
    for c, R, s in POUCH:
        q = local(P, c, R) / s
        e = box(q, (0, -0.004, 0.004), (0.0205, 0.0235, 0.0130), 0.0090)
        e = smin(e, box(q, (0, 0.0120, 0.0105), (0.0215, 0.0095, 0.0090), 0.0055), 0.002)
        e = np.minimum(e, sphere(q, (0, 0.0060, 0.0200), 0.0036)) * s
        d = e if d is None else np.minimum(d, e)
    return d


def pouches_paint(P, N):
    best, c = np.full(len(P), 9.0, F32), col(P, OLIVE)
    for (o, R, s), k in zip(POUCH, PCOL):
        q = local(P, o, R) / s
        e = np.linalg.norm(q, axis=1)
        m = e < best
        best[m] = e[m]
        h = mix(col(P, k), k * 1.45, 0.55 * step(0.0040, 0.0015, np.abs(q[:, 1] - 0.0035)))
        h = mix(h, hexc('d8b05a'), step(0.0050, 0.0040, np.linalg.norm(q - np.array([0, 0.0060, 0.0200], F32), axis=1)))
        c[m] = h[m]
    return c * (1 + 0.10 * fbm(P, 30, 2, 61)[:, None])


def belt_paint(P, N):
    v = np.abs(P[:, 1] - BY)
    c = col(P, hexc('4d3a18')) * (1 + 0.10 * fbm(P, 18, 3, 51)[:, None])
    return mix(c, hexc('7a5f2c'), 0.55 * step(0.0085, 0.0120, v))


# ---- olive bag at the hip
BAG_C, BAG_R = stand(-39, 0.5980, 0.0270)
BAG_R = BAG_R @ rot(-5, 0, 0)


def bag_q(P):
    q = local(P, BAG_C, BAG_R)
    w = 1.22 * (1 + 0.12 * step(0.06, -0.09, q[:, 1]))
    return np.stack([q[:, 0] / w, q[:, 1], q[:, 2] / (1 + 0.35 * step(0.08, -0.06, q[:, 1]))], 1)


def bag_f(P):
    q = bag_q(P)
    d = smax(box(q, (0, 0, 0), (0.0640, 0.1160, 0.0270), 0.0260), ellipsoid(q, (0, 0.030, 0), (0.0820, 0.1480, 0.0600)), 0.03) + 0.0022 * noise(P * np.array([24, 14, 24], F32), 1.0, 63)
    d = smax(d, q[:, 1] - 0.1010, 0.004)
    rim = box(q, (0, 0.0880, 0), (0.0690, 0.0170, 0.0310), 0.0100)
    d = smin(d, rim, 0.004)
    return smax(d, -box(q, (0, 0.1100, 0), (0.0550, 0.0260, 0.0170), 0.010), 0.004)


def bag_paint(P, N):
    q = bag_q(P)
    c = col(P, OLIVE) * (1 + 0.09 * fbm(P, 16, 3, 65)[:, None])
    c = mix(c, hexc('454a12'), 0.5 * step(-0.055, -0.110, q[:, 1]))
    face = step(0.012, 0.018, q[:, 2])
    # a leaf stitched on the front
    u, v = q[:, 0], q[:, 1] - 0.012
    leaf = np.hypot(u, 0) - 0.030 * np.sqrt(np.clip(1 - (v / 0.040) ** 2, 0, 1)) * (1 - 0.25 * v / 0.040)
    c = mix(c, OLIVE_L, 0.80 * face * step(0.0020, -0.0010, leaf) * (np.abs(v) < 0.040))
    c = mix(c, hexc('b9bd4c'), 0.70 * face * step(0.0020, 0.0008, np.abs(u)) * (np.abs(v) < 0.040))
    vein = np.abs(((v - np.abs(u) * 0.8) / 0.016) % 1.0 - 0.5) * 0.016
    c = mix(c, hexc('b9bd4c'), 0.50 * face * step(0.0016, 0.0006, vein) * step(-0.0015, -0.0030, leaf) * (np.abs(v) < 0.036))
    c = mix(c, hexc('c9c06a'), 0.55 * face * step(0.0018, 0.0008, np.abs(np.abs(u) - 0.0555)) * dash(q[:, 1], 0.0120, 0.55) * step(0.068, 0.064, q[:, 1]))
    rim = step(0.0690, 0.0715, q[:, 1])
    c = mix(c, hexc('d98a26'), rim)
    c = mix(c, hexc('f2b84a'), 0.6 * rim * step(0.0965, 0.1000, q[:, 1]))
    return np.where(((np.abs(q[:, 0]) < 0.0555) & (np.abs(q[:, 2]) < 0.0175) & (q[:, 1] > 0.082))[:, None], hexc('3a2a10'), c)


def bag_things_f(P):
    q = bag_q(P)
    d = None
    for x, z, a, L, r in ((-0.034, 0.002, -10, 0.062, 0.0085), (-0.012, -0.004, -3, 0.078, 0.0100), (0.012, 0.004, 5, 0.060, 0.0085), (0.034, -0.002, 12, 0.070, 0.0090)):
        t = np.array([np.sin(np.radians(a)), np.cos(np.radians(a)), 0.10])
        b = np.array([x, 0.0650, z])
        e = smin(cone(q, b, b + t * (0.030 + L * 0.55), r * 0.72, r), sphere(q, b + t * (0.030 + L * 0.60), r * 1.12), 0.004)
        d = e if d is None else np.minimum(d, e)
    return d


def bag_things_paint(P, N):
    q = bag_q(P)
    c = col(P, hexc('8c4a22')) * (1 + 0.12 * noise(P * np.array([80, 16, 80], F32), 1.0, 67)[:, None])
    c = mix(c, hexc('b9713a'), 0.6 * step(-0.010, -0.014, q[:, 0]) * step(-0.026, -0.022, q[:, 0]) + 0.5 * step(0.022, 0.026, q[:, 0]))
    return mix(c, hexc('d9a05c'), 0.45 * step(0.3, 0.9, N[:, 1]))


# ---- pocket with herbs on the other thigh
PQ_A = np.radians(27)
PQ_N = np.array([np.sin(PQ_A), 0, np.cos(PQ_A)])
PQ_C = ray(legs, [0.1080, 0.4650, 0.004], PQ_N, 0.0085, 0.2)
PQ_R = np.stack([np.array([np.cos(PQ_A), 0, -np.sin(PQ_A)]), np.array([0, 1.0, 0]), PQ_N], 1)


def pocket_f(P):
    q = local(P, PQ_C, PQ_R)
    bend = q[:, 2] + 5.0 * q[:, 0] ** 2                                                            # follows the round of the leg
    q = np.stack([q[:, 0], q[:, 1], bend], 1)
    d = box(q, (0, -0.004, 0), (0.0430, 0.0780, 0.0200), 0.0170)
    d = smin(d, box(q, (0, 0.0620, 0.002), (0.0455, 0.0130, 0.0225), 0.0070), 0.003)
    return smax(d, -box(q, (0, 0.0860, 0.001), (0.0345, 0.0260, 0.0125), 0.006), 0.003)


def pocket_paint(P, N):
    q = local(P, PQ_C, PQ_R)
    c = col(P, hexc('a84726')) * (1 + 0.06 * fbm(P, 14, 3, 73)[:, None])
    c = mix(c, hexc('cf6a3e'), 0.55 * step(0.047, 0.051, q[:, 1]))
    c = mix(c, CORAL_D, 0.5 * step(0.0020, 0.0008, np.abs(q[:, 1] - 0.0475)))
    e = np.maximum(np.abs(q[:, 0]) - 0.0365, -0.0735 - q[:, 1])
    return mix(c, hexc('e79a62'), 0.55 * step(0.0018, 0.0008, np.abs(e)) * dash(q[:, 0] + q[:, 1], 0.0115, 0.55) * step(0.045, 0.043, q[:, 1]))


HERB = []
for x, z, a, L in ((-0.022, 0.004, -12, 0.070), (0.000, 0.000, 0, 0.092), (0.021, 0.004, 14, 0.076), (0.010, 0.010, 7, 0.050), (-0.011, 0.010, -6, 0.056)):
    HERB.append((np.array([x, 0.058, z]), np.array([np.sin(np.radians(a)), np.cos(np.radians(a)), 0.16]), L))


def herbs_f(P):
    q = local(P, PQ_C, PQ_R).astype(F32)
    q = np.stack([q[:, 0], q[:, 1], q[:, 2] + 5.0 * q[:, 0] ** 2], 1)
    d = None
    for i, (b, t, L) in enumerate(HERB):
        e = cone(q, b, b + t * L * 0.85, 0.0042, 0.0030)
        for k in range(4):
            s = 0.35 + 0.65 * (k + 1) / 4
            side = (1 if (k + i) % 2 else -1) * (0.75 if k < 3 else 0.15)
            o = unit([side, 0.62, 0.45])
            c = b + t * L * s + o * 0.0105
            R = np.stack([np.cross(o, unit([0, 0.3, 1])), o, np.cross(np.cross(o, unit([0, 0.3, 1])), o)], 1)
            e = smin(e, ellipsoid(q, c, (0.0095, 0.0175, 0.0042), R / np.linalg.norm(R, axis=0)), 0.003)
        d = e if d is None else np.minimum(d, e)
    return d


def herbs_paint(P, N):
    q = local(P, PQ_C, PQ_R)
    c = col(P, hexc('566b1e')) * (1 + 0.20 * noise(P * 60, 1.0, 75)[:, None])
    c = mix(c, hexc('93a63a'), 0.65 * step(-0.1, 0.8, N[:, 1] + 0.4 * N[:, 2]))
    return mix(c, hexc('35460f'), 0.5 * step(0.085, 0.060, q[:, 1]))


# ---- boots
def boot_q(q):
    d = smax(shaft_q(q), np.hypot(q[:, 0], q[:, 2] + 0.012) - lerp(0.0760, 0.0500, step(0.222, 0.246, q[:, 1])), 0.004)      # narrow where it is inside the trousers
    d = smin(d, ellipsoid(q, (0.004, 0.082, 0.070), (0.074, 0.066, 0.118)), 0.035)
    d = smin(d, ellipsoid(q, (0.006, 0.079, 0.128), (0.080, 0.062, 0.076)), 0.03)
    d = smin(d, ellipsoid(q, (0, 0.066, -0.036), (0.068, 0.062, 0.064)), 0.03)
    d = smin(d, np.abs(np.maximum(d, np.abs(q[:, 2] - 0.090 - 0.16 * (q[:, 1] - 0.08)) - 0.003)) - 0.0022, 0.004)      # toe seam
    return smax(d, 0.026 - q[:, 1], 0.006)


def boot_f(P):
    return boot_q(foot(P)) * float(FS.min())


def boot_paint(P, N):
    q = foot(P)
    c = col(P, BOOT) * (1 + 0.10 * fbm(P, 22, 3, 31)[:, None])
    c = mix(c, hexc('8a5632'), 0.50 * step(0.3, 0.95, N[:, 1]) * step(0.06, 0.13, q[:, 2]))
    c = mix(c, hexc('26140a'), 0.8 * step(0.006, 0.002, np.abs(q[:, 2] - 0.090 - 0.16 * (q[:, 1] - 0.08))) * step(0.05, 0.06, q[:, 1]))
    return mix(c, hexc('7a5230'), 0.35 * step(0.2, 0.9, fbm(P, 60, 2, 32)))


def sole_f(P):
    q = foot(P)
    f2 = np.stack([q[:, 0], np.zeros(len(q), F32), q[:, 2]], 1)
    w = ellipsoid(f2, (0.006, 0, 0.124), (0.0815, 1.0, 0.0800))
    w = smin(w, ellipsoid(f2, (0.004, 0, 0.060), (0.0715, 1.0, 0.1030)), 0.03)
    w = smin(w, ellipsoid(f2, (0, 0, -0.036), (0.0700, 1.0, 0.0670)), 0.03)
    d = smax(w, np.abs(q[:, 1] - 0.0150) - 0.0150, 0.008)
    return smax(d, -smax(np.abs(q[:, 2] + 0.002) - 0.012, q[:, 1] - 0.008, 0.004), 0.003) * float(FS.min())


# ================================================================ brows and eyes
def on_head(x, y, lift):
    z = np.linspace(0.02, 0.22, 801).astype(F32)
    d = head_f(np.stack([np.full(801, x, F32), np.full(801, y, F32), z], 1)) - lift
    return np.array([x, y, z[np.flatnonzero(d < 0)[-1]]])


BROW_LINE = smooth_line([on_head(0.0300, 1.3130, 0.0015), on_head(0.0480, 1.3165, 0.0015), on_head(0.0700, 1.3105, 0.0015), on_head(0.0890, 1.2930, 0.0010)], 9)


def brow_f(P):
    return tube(mirror(P), BROW_LINE, np.interp(np.linspace(0, 1, 9), [0, 0.35, 0.7, 1], [0.0052, 0.0080, 0.0070, 0.0034]), 0.003)


def eye_f(P):
    return ellipsoid(mirror(P), EYE, EYE_R)


def eye_paint(P, N):
    """Warm white, brown iris, one clear light in each eye towards the sun."""
    s = np.where(P[:, 0] >= 0, 1.0, -1.0)
    q = (P - np.stack([s * EYE[0], np.full(len(P), EYE[1]), np.full(len(P), EYE[2])], 1)) / EYE_R
    q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)
    x, y = q[:, 0] + s * 0.03, q[:, 1] - 0.02
    front = step(0.0, 0.1, q[:, 2])
    r = np.hypot(x, y * 0.94)
    c = col(P, hexc('fdf3e2'))
    c = mix(c, hexc('c9a486'), 0.45 * step(0.35, 0.90, q[:, 1]))
    c = mix(c, hexc('3a1f10'), front * step(0.950, 0.900, r))
    c = mix(c, hexc('a3602a'), front * step(0.84, 0.50, r) * step(0.50, -0.45, y))
    c = mix(c, hexc('140a06'), front * step(0.500, 0.440, r))
    c = mix(c, hexc('ffffff'), front * step(0.250, 0.205, np.hypot(x + 0.26, y - 0.33)))
    return mix(c, hexc('f6d3a4'), front * 0.9 * step(0.135, 0.090, np.hypot(x - 0.25, y + 0.31)))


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
    Part('head', lambda P: smin(head_f(P), throat_f(P), 0.022), (-0.200, 0.925, -0.180), (0.200, 1.440, 0.200), 0.0038 * Q, 7600, head_paint, texel=2.0),
    Part('eyes', eye_f, (-0.095, 1.215, 0.075), (0.095, 1.305, 0.155), 0.0032 * Q, 1100, eye_paint, texel=3.0, mat='eye'),
    Part('brows', brow_f, (-0.110, 1.285, 0.05), (0.110, 1.345, 0.175), 0.0030 * Q, 520, flat('8a3a18'), texel=1.0),
    Part('hair', cap_f, (-0.190, 1.050, -0.205), (0.190, 1.475, 0.150), 0.0046 * Q, 4600, cap_paint, texel=1.5),
    Part('fringe', fringe_f, flo, fhi, 0.0036 * Q, 5000, fringe_paint, texel=1.6, group=nearest(FRINGE)),
    Part('ponytail', tail_f, tlo, thi, 0.0044 * Q, 7400, tail_paint, texel=1.3, loose=True, group=nearest(TAIL, (core_f, tie_f))),
    Part('shirt', shirt_f, (-0.300, 0.700, -0.130), (0.300, 1.075, 0.130), 0.0052 * Q, 4300, shirt_paint),
    Part('sleeves', under_f, (-0.290, 0.690, -0.060), (0.290, 0.895, 0.070), 0.0044 * Q, 1500, under_paint, loose=True),
    Part('wrists', wrist_f, (-0.260, 0.630, -0.030), (0.260, 0.830, 0.050), 0.0042 * Q, 420, lambda P, N: mix(col(P, SKIN * np.array([0.92, 0.84, 0.80], F32)), hexc('c9743f'), 0.3 * step(0.2, -0.6, N[:, 1])), texel=0.8, loose=True),
    Part('gloves', glove_f, (-0.290, 0.545, -0.050), (0.290, 0.720, 0.095), 0.0038 * Q, 4200, glove_paint, texel=1.1, loose=True),
    Part('dungarees', dung_f, (-0.215, 0.140, -0.135), (0.215, 0.965, 0.150), 0.0055 * Q, 6400, dung_paint, texel=1.15),
    Part('straps', straps_f, (-0.115, 0.840, -0.125), (0.115, 1.080, 0.135), 0.0042 * Q, 1200, straps_paint),
    Part('buckles', buckles_f, (-0.150, 0.770, 0.020), (0.150, 0.955, 0.150), 0.0026 * Q, 620, brass_paint, mat='metal'),
    Part('belt', belt_f, (-0.165, 0.695, -0.135), (0.165, 0.742, 0.135), 0.0042 * Q, 900, belt_paint),
    Part('pouches', pouches_f, (-0.180, 0.660, -0.160), (0.180, 0.745, 0.170), 0.0034 * Q, 1500, pouches_paint, texel=1.1),
    Part('bag', bag_f, (-0.260, 0.460, 0.000), (0.040, 0.720, 0.220), 0.0044 * Q, 1500, bag_paint, texel=1.3),
    Part('bag_things', bag_things_f, (-0.260, 0.640, 0.000), (0.040, 0.800, 0.220), 0.0036 * Q, 620, bag_things_paint, texel=0.8),
    Part('pocket', pocket_f, (0.080, 0.360, 0.000), (0.240, 0.560, 0.150), 0.0040 * Q, 760, pocket_paint, texel=1.1),
    Part('herbs', herbs_f, (0.060, 0.500, -0.010), (0.260, 0.660, 0.180), 0.0030 * Q, 1100, herbs_paint, texel=0.8),
    Part('boots', boot_f, (-0.260, 0.010, -0.120), (0.260, 0.262, 0.230), 0.0046 * Q, 2700, boot_paint),
    Part('soles', sole_f, (-0.260, -0.010, -0.120), (0.260, 0.042, 0.230), 0.0042 * Q, 900, flat('3a2414'), texel=0.6),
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
shade(parts, F, reach=0.11, n=14 if QUICK else 26, steps=5, ground=0.0, fine=0.022 if QUICK else 0.010)
for p in parts:
    if p.name == 'eyes':
        p.ao = 0.55 + 0.45 * p.ao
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
                edge0 = 56 - 40 * (abs(az) / np.radians(82)) ** 2.4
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
    uv = np.where(np.repeat(lash, 3)[:, None], LASH, spot('head', (0.060, 1.3000, 0.138))).astype(F32)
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
        neck = step(1.040, 1.100, y + 0.9 * np.maximum(z - 0.045, 0) * step(1.055, 1.090, y))
        ym = smile(x)[0]
        jw = step(1.150, 1.115, y) * step(0.015, 0.085, z) * step(0.105, 0.060, np.abs(x)) * step(1.075, 1.100, y)
        low = step(0.001, -0.004, y - ym) * step(0.08, 0.10, z)
        jw = np.maximum(jw, low * step(1.075, 1.100, y) * step(0.070, 0.046, np.abs(x)))
        return blend(('chest', 1 - neck), ('head', neck * (1 - jw)), ('jaw', neck * jw))
    if n in ('eyes', 'brows', 'hair', 'fringe'):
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
        arm = step(-0.040, 0.055, along + 0.55 * (ax - 0.185)) * step(0.115, 0.190, ax)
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
    if n in ('bag', 'bag_things'):
        t = 0.30 * step(0.66, 0.52, y)
        return blend(('hips', 0.62 * (1 - t)), ('spine', 0.38 * (1 - t)), ('thigh_l', t))
    return blend(*spinal(y))                                       # straps, buckles


# ---------------------------------------------------------------- file: rig and actions copied, mesh replaced
size = 1024 if QUICK else 2048
tex = bake(parts, size, tint=(0.60, 0.40, 0.34), strength=0.80, fill=tuple(HAIR_D))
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
mats = dict(main=g.material('Leina_painted', tex=ti, rough=0.86), eye=g.material('Leina_eyes', tex=ti, rough=0.30), metal=g.material('Leina_metal', tex=ti, rough=0.45))
prims, counts = [], {}
for m in ('main', 'eye', 'metal'):
    group = [p for p in parts if p.mat == m]
    if not group:
        continue
    V = np.concatenate([p.V for p in group])
    N = np.concatenate([p.N for p in group])
    off = np.cumsum([0] + [len(p.V) for p in group])
    T = np.concatenate([p.T + o for p, o in zip(group, off)])
    UV = np.concatenate([p.UV.reshape(-1, 2) for p in group])
    w = [weights(p) for p in group]
    prims.append(g.prim(V, N, T, mats[m], uv=UV, joints=np.concatenate([a for a, _ in w]), weights=np.concatenate([b for _, b in w])))
for p in parts:
    counts[p.name] = len(p.T)
mesh_node = next(i for i, n in enumerate(g.j['nodes']) if 'mesh' in n)
g.j['nodes'][mesh_node]['mesh'] = g.mesh('Leina_body', prims)
if 'head' in [p.name for p in parts]:
    V0, V1, Nl, Nl1, Tl, Ul = lids()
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
