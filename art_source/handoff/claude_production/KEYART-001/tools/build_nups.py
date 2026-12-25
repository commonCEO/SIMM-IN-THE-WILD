"""Nups N001: the small green friend from the game's own picture sheet (assets/art/diorama-people.png), modelled for the camp.
Run: python3 build_nups.py <out.glb>. Feet at the origin, facing +Z, 0.70 m to the tips of the antennae.
No skeleton: head, arms and antennae are separate nodes that turn about their own joints; the lids have a `blink` shape."""
import sys, time
from itemkit import *
from clay import Glb, Part, png_bytes, hexc
import eyes

T1 = time.time()
HC, HR = A3(0, 0.405, 0.004), A3(0.212, 0.150, 0.172)                 # head
NECK, SHO, ANT = A3(0, 0.262, 0), A3(0.074, 0.226, 0.004), A3(0.052, 0.535, 0.006)
SKIN, DARK, LIGHT = 'a7bf80', '6e9058', 'cddca2'


def skin(P, N, seed=5):
    c = soft(SKIN, DARK, LIGHT, speck=0.10, scale=34)(P, N)
    c = mix(c, 'd9cf8e', 0.55 * step(0.1, 0.9, -N[:, 0]) * step(0.35, 0.75, fbm(P * 9, 1.0, 3, seed) * 0.5 + 0.5))      # warm bloom on one side
    m = fbm(P * 26, 1.0, 3, seed + 4)
    return mix(c, '7d9440', 0.55 * step(0.16, 0.52, m) * step(-0.05, 0.5, N[:, 1] * 0.7 - N[:, 0] * 0.8))              # moss flecks


def torso(P):
    x, y, z = P.T
    Q = np.stack([np.abs(x), y, z], 1)
    d = smin(ellipsoid(P, (0, 0.168, 0.0), (0.098, 0.106, 0.086)), ellipsoid(P, (0, 0.236, -0.002), (0.074, 0.060, 0.064)), 0.030)
    leg = smin(cone(Q, (0.052, 0.120, 0.0), (0.060, 0.050, 0.002), 0.056, 0.046), ellipsoid(Q, (0.064, 0.026, 0.020), (0.050, 0.028, 0.060)), 0.020)
    for a, b in ((0.040, 0.066), (0.064, 0.074), (0.088, 0.064)):
        leg = smin(leg, sphere(Q, (a, 0.018, b), 0.0165), 0.006)
    d = smin(d, leg, 0.022)
    d = smin(d, sphere(P, (0, 0.110, -0.092), 0.022), 0.03)
    return smax(d, -y, 0.004)


def torso_paint(P, N):
    c = skin(P, N)
    x, y, z = P.T
    e = np.hypot(x / 0.062, (y - 0.166) / 0.082)
    b = step(1.06, 0.94, e) * step(0.02, 0.05, z)
    c = mix(c, '7b9a5c', 0.6 * step(1.20, 1.05, e) * step(0.02, 0.05, z))
    c = mix(c, 'd8bf8e', b)
    c = mix(c, 'c0a26c', b * 0.35 * step(-0.05, 0.45, fbm(P * 34, 1.0, 3, 9)))
    return mix(c, 'd7d9a0', 0.6 * step(0.056, 0.072, z) * step(0.034, 0.014, y))


def arm(P):
    x, y, z = P.T
    a, h = SHO, A3(0.156, 0.140, 0.020)
    d = tube(P, [a, (0.120, 0.186, 0.010), h], [0.040, 0.034, 0.033], 0.010)
    for f in ((0.182, 0.128, 0.030), (0.166, 0.110, 0.036), (0.146, 0.110, 0.036)):
        d = smin(d, sphere(P, f, 0.0165), 0.012)
    return d


def mouth(P):
    x, y, z = P.T
    top = 0.383 + 6.0 * x * x
    d2 = smax((np.hypot(x / 0.043, (y - 0.386) / 0.046) - 1) * 0.043, (y - top), 0.004)
    return smax(d2, 0.120 - z, 0.006)


def head0(P):
    x, y, z = P.T
    Q = np.stack([np.abs(x), y, z], 1)
    d = smin(ellipsoid(P, HC, HR), ellipsoid(P, (0, 0.372, 0.010), (0.176, 0.100, 0.150)), 0.045)
    d = smax(d, -ellipsoid(Q, (0.122, 0.418, 0.155), (0.064, 0.060, 0.050)) - 0.004, 0.018)          # sockets, so that the eyes have a rim
    d = smin(d, ring(Q, (0.119, 0.419, 0.127), EYEN, 0.060, 0.0075), 0.012)
    d = smin(d, ellipsoid(P, (0, 0.413, 0.170), (0.017, 0.007, 0.008)), 0.010)
    for c, r in (((-0.176, 0.470, 0.040), 0.013), ((-0.205, 0.410, 0.030), 0.016), ((-0.186, 0.360, 0.060), 0.011), ((0.150, 0.500, -0.040), 0.012)):
        d = smin(d, sphere(P, c, r), 0.012)
    return d


EYEN = np.array([0.60, 0.03, 0.80]) / np.linalg.norm([0.60, 0.03, 0.80])


def head(P):
    return smax(head0(P), -mouth(P), 0.005)


def head_paint(P, N):
    c = skin(P, N, 11)
    x, y, z = P.T
    ax = np.abs(x)
    c = mix(c, 'c8d4a2', 0.55 * step(0.075, 0.03, np.hypot(x, y - 0.46)) * step(0.05, 0.12, z))
    c = mix(c, 'e0936c', 0.72 * step(0.044, 0.012, np.sqrt((ax - 0.152) ** 2 + (y - 0.352) ** 2 + (z - 0.106) ** 2)))
    c = mix(c, '6d5a38', 0.85 * step(0.0052, 0.0030, np.hypot(ax - 0.0095, y - 0.4125)) * step(0.14, 0.16, z))
    ins = step(-0.0030, -0.0060, head0(P)) * step(0.012, 0.004, mouth(P))
    c = mix(c, '8c5a3a', 0.6 * step(0.007, 0.001, mouth(P)) * step(0.10, 0.14, z))
    return mix(c, '3a1512', ins)


def tongue(P):
    return smax(ellipsoid(P, (0, 0.347, 0.128), (0.028, 0.014, 0.026)), mouth(P) + 0.0005, 0.003)


def antenna(P):
    b = ANT
    return smin(tube(P, bezier(b - A3(0, 0.02, 0), A3(0.066, 0.612, 0.010), A3(0.120, 0.646, 0.014), 8), [0.0225] + list(np.linspace(0.019, 0.0125, 7)), 0.004), sphere(P, (0.137, 0.655, 0.016), 0.016), 0.010)


def flip(f):
    return lambda P: f(P * A3(-1, 1, 1))


def flipp(p):
    return lambda P, N: p(P * A3(-1, 1, 1), N * A3(-1, 1, 1))


def main(out):
    bulb = lambda P: sphere(P, (0.142, 0.660, 0.016), 0.0385)
    bp = lambda P, N: mix(mix(flat(P, 'c9cf3c'), '8fa53a', 0.8 * step(0.1, -0.8, N[:, 1])), 'f6f58c', 0.8 * step(0.2, 0.9, N[:, 1] * 0.8 + N[:, 2] * 0.5))
    ap = lambda P, N: mix(skin(P, N, 3), 'b9c463', 0.6 * step(0.60, 0.65, P[:, 1]))
    P_ = [S('body', torso, torso_paint, 0.0055, 2600, 0.26, at=(0, 0.15, 0)),
          S('head', head, head_paint, 0.0050, 5200, 0.30, at=(0, 0.41, 0), texel=1.35),
          S('tongue', tongue, lambda P, N: mix(flat(P, 'd8705c'), 'f0a48c', 0.6 * step(0.2, 0.9, N[:, 1])), 0.0040, 260, 0.06, at=(0, 0.347, 0.128)),
          S('tooth', lambda P: box(P, (0.004, 0.3815, 0.1605), (0.0075, 0.0060, 0.0040), 0.0025), lambda P, N: flat(P, 'fff3dc'), 0.0030, 90, 0.03, at=(0.004, 0.3815, 0.1605))]
    for s, nm in ((1, 'r'), (-1, 'l')):
        w = (lambda f: f) if s > 0 else flip
        wp = (lambda f: f) if s > 0 else flipp
        P_ += [S('arm_' + nm, w(arm), wp(lambda P, N: skin(P, N, 21)), 0.0050, 700, 0.16, at=(s * 0.12, 0.18, 0)),
               S('antenna_' + nm, w(antenna), wp(ap), 0.0050, 420, 0.16, at=(s * 0.09, 0.58, 0)),
               S('bulb_' + nm, w(bulb), wp(bp), 0.0070, 420, 0.07, at=(s * 0.142, 0.660, 0.016))]
    build(P_, hide_depth=None, log=lambda s: None)
    shade(P_, union(P_), workers=4, reach=0.07, n=20, steps=4, ground=0.0)
    tex = bake(P_, 512, tint=(0.42, 0.44, 0.30), strength=0.75)
    g = Glb('build_nups.py')
    img = g.image(png_bytes(tex), 'nups_paint')
    skinm = g.material('nups_skin', tex=img, rough=0.62)
    glow = g.material('nups_bulb', tex=img, rough=0.30, extra=dict(emissiveFactor=[1.0, 1.0, 1.0], emissiveTexture=dict(index=img), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=0.45))))
    g.j['extensionsUsed'] = ['KHR_materials_emissive_strength']
    by = {p.name: p for p in P_}
    tris = [0]

    def mesh(name, names, pivot, mats):
        pr = []
        for n, m in zip(names, mats):
            p = by[n]
            pr.append(g.prim(p.V - np.asarray(pivot, F32), p.N, p.T, m, uv=p.UV.reshape(-1, 2)))
            tris[0] += len(p.T)
        return g.mesh(name, pr)
    root = g.node('nups')
    body = g.node('body', root, mesh=mesh('body', ['body'], (0, 0, 0), [skinm]))
    hd = g.node('head', body, mesh=mesh('head', ['head', 'tongue', 'tooth'], NECK, [skinm] * 3), translation=[float(v) for v in NECK])
    for s, nm in ((1, 'r'), (-1, 'l')):
        q = SHO * A3(s, 1, 1)
        g.node('arm_' + nm, body, mesh=mesh('arm_' + nm, ['arm_' + nm], q, [skinm]), translation=[float(v) for v in q])
        q = ANT * A3(s, 1, 1)
        g.node('antenna_' + nm, hd, mesh=mesh('antenna_' + nm, ['antenna_' + nm, 'bulb_' + nm], q, [skinm, glow]), translation=[float(v) for v in q - NECK])
    # eyes: dark glossy domes with a green light from below, lids in the colour of the skin
    pic = eyes.picture(256, iris='1b120f', glow='7c8a24', white='3a2417', skin=hexc('a9c184'), lash='46572c', wide=0.93, pupil=0.50)
    spec = []
    for s in (1, -1):
        n = EYEN * A3(s, 1, 1)
        spec.append(dict(c=A3(s * 0.1180, 0.4185, 0.1235) - NECK, n=n, a=0.0560, b=0.0540, h=0.0330, sink=0.0060))
    L = [eyes.dome(s['c'], s['n'], s['a'], s['b'], s['h'], s['sink'], 26, 8) for s in spec]
    E = eyes.join(L)
    Kd = eyes.join([eyes.lid(s['c'], s['n'], s['a'], s['b'], s['h'], s['sink'], 74.0, -52.0, fat=1.09, na=16) for s in spec])
    yy, xx = np.mgrid[0:256, 0:512]
    X, Y = (xx + 0.5) / 128 - 1, 1 - (yy + 0.5) / 128                # the sparkle shines by itself, so both eyes stay lively in shade
    sp = np.maximum(step(0.215, 0.175, np.hypot(X + 0.27, (Y - 0.33) * 0.95)), 0.55 * step(0.115, 0.075, np.hypot(X - 0.26, Y + 0.33))) * (xx < 256)
    green = 0.30 * step(0.80, 0.45, np.hypot(X, Y)) * step(0.0, -0.7, Y) * (xx < 256)
    shine = sp[..., None] * np.array([1.0, 0.98, 0.92]) + green[..., None] * hexc('9aa83a')
    ti, tl = g.image(png_bytes(pic), 'nups_eyes'), g.image(png_bytes(np.clip(shine, 0, 1)), 'nups_sparkle')
    me = g.material('nups_eyes', tex=ti, rough=0.12, extra=dict(emissiveFactor=[1.0, 1.0, 1.0], emissiveTexture=dict(index=tl)))
    ml = g.material('nups_lids', tex=ti, rough=0.70, two_sided=True)
    g.node('eyes', hd, mesh=g.mesh('eyes', [g.prim(E[0], E[1], E[2], me, uv=E[3])]))
    g.node('lids', hd, mesh=g.mesh('lids', [g.prim(Kd[0], Kd[2], Kd[4], ml, uv=Kd[5], morphs=[(Kd[1] - Kd[0], Kd[3] - Kd[2])])], targets=['blink']))
    tris[0] += len(E[2]) + len(Kd[4])
    g.save(out)
    V = np.concatenate([p.V for p in P_])
    print('%.1f s, %d triangles, size %s, low %.3f' % (time.time() - T1, tris[0], np.round(V.max(0) - V.min(0), 3), V[:, 1].min()))


main(sys.argv[1])
