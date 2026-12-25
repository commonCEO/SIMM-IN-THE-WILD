"""Twin birch after the painting: two white trunks from one foot, forked branches, and drooping cascades of small round leaves.
Trunks, branches and cascades sit where the painting shows them; a second set behind makes the tree full from every side.
Run: python3 build_birch.py <out.glb> [seed]"""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 8
t0 = time.time()
rng = np.random.default_rng(seed)


def pic(X, Y, z=0.0):
    """Point of the enlarged painting (384 px per metre, foot at 510, 1130) to metres on the tree."""
    return np.array([(X - 510) / 384, (1130 - Y) / 363, z])


# wood: (points, radii), first the two trunks
A = [pic(468, 1130, 0.03), pic(438, 930, 0.04), pic(404, 740, 0.03), pic(418, 580, 0.02), pic(412, 440, 0.0), pic(396, 330, -0.02)]
C = [pic(560, 1130, -0.02), pic(588, 930, -0.03), pic(625, 720, -0.02), pic(628, 560, 0.0), pic(612, 440, 0.0), pic(612, 270, 0.02)]
limbs = [(A, [0.112, 0.090, 0.075, 0.060, 0.042, 0.022]), (C, [0.128, 0.108, 0.092, 0.078, 0.052, 0.024])]


def limb(*pts, r=0.045):
    limbs.append(([np.asarray(p, float) for p in pts], [r, r * 0.72, r * 0.36]))


limb(pic(400, 760, 0.03), pic(330, 660, 0.10), pic(215, 590, 0.16))
limb(pic(438, 740, 0.03), pic(490, 640, 0.10), pic(520, 590, 0.14))
limb(pic(418, 570, 0.02), pic(370, 520, 0.10), pic(270, 430, 0.18))
limb(pic(414, 520, 0.0), pic(460, 440, 0.06), pic(490, 380, 0.10), r=0.034)
limb(pic(414, 480, 0.0), pic(360, 380, -0.16), pic(300, 320, -0.34), r=0.038)
limb(pic(420, 640, 0.02), pic(390, 560, -0.22), pic(330, 500, -0.46))
limb(pic(420, 600, 0.02), pic(470, 520, -0.22), pic(520, 450, -0.42), r=0.038)
limb(pic(645, 690, 0.0), pic(730, 590, 0.12), pic(845, 540, 0.18), r=0.052)
limb(pic(735, 585, 0.12), pic(775, 510, 0.16), pic(800, 440, 0.20), r=0.032)
limb(pic(630, 500, 0.0), pic(690, 410, 0.04), pic(760, 350, 0.08), r=0.044)
limb(pic(622, 480, 0.0), pic(660, 330, 0.06), pic(700, 230, 0.10), r=0.040)
limb(pic(612, 480, 0.0), pic(570, 400, 0.08), pic(560, 300, 0.12), r=0.036)
limb(pic(632, 620, 0.0), pic(690, 520, -0.24), pic(780, 430, -0.46), r=0.044)
limb(pic(620, 480, 0.0), pic(640, 340, -0.22), pic(660, 220, -0.40), r=0.038)
limb(pic(628, 700, 0.0), pic(600, 610, 0.24), pic(600, 530, 0.42), r=0.036)


def wood_f(P):
    d = np.full(len(P), 9.0, F32)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.02), 0.030)
    for k in range(7):
        a = k * 0.9 + 0.2
        c, s = np.cos(a), np.sin(a)
        d = smin(d, tube(P, [(0.11 * c, 0.09, 0.07 * s), (0.18 * c, 0.02, 0.14 * s), (0.25 * c, -0.04, 0.21 * s)], [0.050, 0.040, 0.020], 0.01), 0.05)
    return d + 0.004 * noise(P * np.array([10, 4, 10], F32), 1.0, 3)


def wood_paint(P, N):
    c = np.repeat(hexc('f1e0ca')[None], len(P), 0) * (1 + 0.035 * fbm(P * np.array([6, 9, 6], F32), 2.0, 2, 5)[:, None])
    q = P * np.array([8.0, 24.0, 8.0], F32)
    lent = step(0.40, 0.50, noise(q, 1.0, 21)) * step(0.0, 0.10, P[:, 1])
    big = step(0.50, 0.60, noise(P * np.array([5.0, 13.0, 5.0], F32), 1.0, 33))
    foot = step(0.20, 0.02, P[:, 1] + 0.05 * noise(P, 9.0, 2))
    k = np.clip(np.maximum(lent * 0.70, big * 0.95), 0, 1)[:, None]
    c = c * (1 - k) + hexc('3a2820') * k
    c = c * (1 - 0.70 * foot[:, None]) + hexc('75644c') * 0.70 * foot[:, None]
    g = (0.30 * step(0.1, -0.7, N[:, 1]))[:, None]
    return c * (1 - g) + hexc('b9a78c') * g


wood = [Part('wood', wood_f, (-1.05, -0.06, -0.85), (1.15, 3.05, 0.85), 0.0145, 5200, wood_paint, keep=lambda V: V[:, 1] > -0.03)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    shade(wood, union(wood), reach=0.20, n=16, steps=4, ground=0.0)


cached(section(__file__, '# wood', '# leaves'), wood, make_wood)

# leaves: (X, Y of the top middle, half width, length of the hanging bunch, depth)
FRONT = [(385, 135, 96, 210, 0.02), (300, 160, 70, 170, 0.10), (470, 190, 70, 190, 0.04), (230, 245, 84, 200, 0.16), (330, 260, 84, 200, 0.14), (440, 280, 78, 220, 0.10), (520, 300, 62, 230, 0.12),
         (130, 405, 72, 250, 0.18), (215, 400, 78, 230, 0.22), (300, 400, 70, 190, 0.20), (95, 460, 46, 170, 0.16), (165, 560, 44, 170, 0.22), (290, 640, 46, 200, 0.20), (330, 600, 48, 150, 0.16), (515, 565, 66, 210, 0.16),
         (460, 590, 40, 120, 0.16), (640, 70, 78, 180, 0.08), (730, 45, 86, 190, 0.10), (810, 70, 78, 220, 0.04), (570, 125, 66, 200, 0.12), (640, 165, 74, 170, 0.16), (745, 150, 84, 200, 0.18), (860, 160, 64, 230, 0.08),
         (700, 280, 52, 150, 0.12), (820, 320, 74, 240, 0.20), (900, 330, 76, 250, 0.14), (970, 340, 56, 200, 0.08), (930, 440, 66, 200, 0.18), (740, 440, 60, 170, 0.20), (790, 560, 48, 250, 0.22), (700, 520, 44, 130, 0.18), (890, 520, 46, 150, 0.16)]
BACK = [(330, 300, 92, 230, -0.42), (420, 200, 92, 220, -0.26), (250, 440, 80, 230, -0.40), (360, 460, 76, 220, -0.56), (520, 400, 84, 230, -0.46), (460, 330, 80, 210, -0.60), (640, 170, 90, 220, -0.42), (740, 130, 92, 230, -0.26),
        (700, 260, 84, 220, -0.54), (820, 260, 84, 240, -0.30), (780, 400, 84, 230, -0.52), (880, 420, 76, 230, -0.34), (720, 420, 56, 180, 0.40), (350, 470, 52, 170, 0.38), (310, 560, 56, 170, -0.44)]
B = Bunch()
LV = oval(3, 0.18, 0.10)


def cascade(c, w, h, tone, soft, s=0.086):
    """One hanging bunch: small round leaves overlapping like shingles on a drop that is broad on top and runs out in strands."""
    al, sd, up, T = LV
    core(B, c - [0, h * 0.30, 0], 1.0, max(0.08, tone - 0.20), squash=(w * 0.60, h * 0.28, w * 0.60))
    rows = max(3, int(round(h / (s * 0.60))))
    lob = rng.random(4) * 6.28
    for i in range(rows):
        t = (i + 0.35) / rows
        r = w * min(1.0, (t / 0.20) ** 0.5) * (1.0 if t < 0.42 else max(0.16, 1 - 1.30 * (t - 0.42) ** 1.05))
        n = max(2, int(round(2 * np.pi * r / (s * 0.80))))
        a0 = rng.random() * 6.28
        lump = lambda a: 1 + 0.20 * np.sin(2 * a + lob[1] + 1.5 * t) + 0.17 * np.sin(3 * a + lob[2] - 3.0 * t) + 0.10 * np.sin(5 * a + lob[3])
        for k in range(n):
            a = a0 + 2 * np.pi * (k + 0.16 * rng.normal()) / n
            deep = 1 + 0.30 * np.sin(3 * a + lob[0]) * max(0, t - 0.35)                                  # strands end at different heights
            if t > 0.62 and np.sin(3 * a + lob[0]) < -0.15 and rng.random() < 0.8:
                continue
            o = np.array([np.cos(a), 0, np.sin(a)])
            d = np.array([0, -1.0, 0]) + o * (1.05 - 1.35 * min(t * 1.6, 1.0)) + 0.24 * rng.normal(size=3)
            d /= np.linalg.norm(d)
            m = o * (0.35 + 0.75 * min(t * 2.2, 1)) + np.array([0, 1.0 - 0.75 * min(t * 2.2, 1), 0])
            F = frame(d, m)
            l = s * (1 + 0.14 * rng.normal())
            p = c + o * r * lump(a) * (0.80 + 0.22 * rng.random()) + np.array([0, -h * t * deep + 0.10 * h * np.sin(2 * a + lob[3]) * (t < 0.3), 0])
            P = p + np.outer(sd * l * 0.38, F[:, 0]) + np.outer(al * l, F[:, 1]) + np.outer(up * l, F[:, 2])
            fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            q = T if (fn * F[:, 2]).sum() > 0 else T[:, ::-1]
            fn = fn if q is T else -fn
            N = np.zeros_like(P)
            for j in range(3):
                np.add.at(N, q[:, j], fn)
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            v_ = P - (c - [0, h * 0.30, 0])
            v_ /= np.maximum(np.linalg.norm(v_, axis=1, keepdims=True), 1e-9)
            N = 0.55 * N + 0.45 * v_
            N /= np.linalg.norm(N, axis=1, keepdims=True)
            v = tone + 0.17 * (1 - t) ** 1.5 - 0.14 * t + 0.06 * rng.normal() - 0.10 * np.abs(sd) - 0.12 * np.clip(0.3 - al, 0, 1) / 0.3
            B.add(P, N, q, np.stack([np.clip(0.06 + 0.90 * al, 0, 1), np.clip(v, 0.02, 0.98)], 1))


for rows_, back in ((FRONT, 0), (BACK, 1)):
    for X, Y, w, h, z in rows_:
        c = pic(X, Y, z)
        hi = np.clip((c[1] - 1.1) / 1.9, 0, 1)
        cascade(c + [0, 0, -0.12 if back else (-0.10 if abs(X - 520) > 270 else -0.24)], w / 384 * 0.96, h / 363, 0.48 + 0.22 * hi + 0.06 * rng.normal() - 0.14 * back, None, 0.112 if back else 0.086)
pal = palette([(0.0, '2f3a0e', '3d4811', '4c5614'), (0.25, '55601a', '6f7a1e', '888e24'), (0.50, '8a8f22', 'aeaa2a', 'c8bf34'), (0.72, 'b8b02e', 'dccb3c', 'eedb4e'), (0.88, 'd9c93e', 'f0df58', 'f9eb74'), (1.0, 'ecdc60', 'f8ec7e', 'fdf4a2')])
nt, V = save_plant(out, 'birch', B, pal, wood, wood_size=1024)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
