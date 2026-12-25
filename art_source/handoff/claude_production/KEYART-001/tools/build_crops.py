"""What grows in the raised bed, and the stump of a felled tree. Run: python3 build_crops.py <out folder> [names...]
bed_empty is the raised bed without plants. sprout is the young plant of every crop, <crop>_2 is half grown, <crop>_3 is ripe.
A plant stands with its foot at the origin, which is the surface of the soil (0.145 m above the ground in the bed)."""
from itemkit import *
from build_items import sprig, tater
from build_pieces import boards, DARK

NAMES = ['bed_empty', 'sprout', 'carrot_2', 'carrot_3', 'potato_2', 'potato_3', 'berries_2', 'berries_3', 'herbs_2', 'herbs_3', 'magicFlower_2', 'magicFlower_3', 'stump']
GREEN = ('76a838', '46701f', 'a8cc5a')


def dirt(r=0.050, h=0.020):
    """A small heap at the foot, so that a plant does not look pinned on."""
    return S('heap', lambda P: ellipsoid(P, (0, -0.004, 0), (r, h, r)) + 0.004 * noise(P, 34.0, 5), soft('6b4327', '3c2415', '94623a', speck=0.25, scale=34), 0.006, 160, 0.10, texel=0.5)


def stems(pts, r=0.008, tris=300, col=GREEN):
    f = lambda P: np.min([tube(P, p, [r, r * 0.6][:1] * (len(p) - 1) + [r * 0.6]) for p in pts], 0)
    return S('stems', f, soft(*col), 0.0045, tris, 0.2, at=(0, 0.08, 0), texel=0.6)


def fan(B, L, rng, n, height, spread, leaves, size, shade, wide=0.62, base=0.0):
    """n stems that lean outwards, leaves along each; returns the stems"""
    out = []
    for i in range(n):
        a = i * 2.39996
        q = spread * (0.35 + 0.65 * i / max(n - 1, 1))
        d = A3(q * np.cos(a), 1.0, q * np.sin(a))
        d = d / np.linalg.norm(d)
        h = height * (1.0 - 0.22 * i / max(n - 1, 1))
        out.append([(0, -0.01, 0), tuple(d * h)])
        sprig(B, L, d * h * (0.22 + base), d, leaves, size, shade, rng, wide, h * (0.80 - base))
    return out


@item
def bed_empty(out):
    rows = [((0, 0.090, s * 0.30), None, (0.42, 0.090, 0.034)) for s in (-1, 1)] + [((s * 0.40, 0.092, 0), None, (0.034, 0.092, 0.31)) for s in (-1, 1)]
    posts = [((x, 0.110, z), None, (0.045, 0.110, 0.045)) for x in (-0.405, 0.405) for z in (-0.305, 0.305)]
    soil = lambda P: box(P, (0, 0.075, 0), (0.385, 0.075, 0.285), 0.03) - 0.022 * np.cos(P[:, 2] * 33) * step(0.10, 0.16, P[:, 1]) + 0.010 * noise(P, 22.0, 5)
    save('bed_empty', [boards('box', rows, None, 0, seed=4, size=0.5, at=(0, 0.09, 0), tris=700), boards('posts', posts, None, 1, col=DARK, seed=5, size=0.5, at=(0, 0.1, 0), tris=400),
                       S('soil', soil, soft('6b4327', '3c2415', '94623a', speck=0.25, scale=34), 0.0115, 900, 0.45, at=(0, 0.08, 0))], out, 512, reach=0.08)


@item
def sprout(out):
    B, rng, L = Bunch(), np.random.default_rng(3), petal(na=5, m=2, dome=0.35, bend=0.55, tip=0.30, belly=0.52)
    for k in range(4):
        a = k * 1.5708 + 0.3
        B.leaf(L, A3(0, 0.040 + 0.006 * k, 0), frame(np.array([np.cos(a), 0.75, np.sin(a)]), (0, 1, 0)), (0.095, 0.060, 0.060), 0.62 + 0.05 * k)
    save('sprout', [dirt(0.040, 0.014), stems([[(0, -0.01, 0), (0.002, 0.045, 0)]], 0.009, 90)], out, 128, ground=None, leaves=B)


def carrot(out, name, height, root):
    B, rng, L = Bunch(), np.random.default_rng(3), petal(na=5, m=2, dome=0.35, bend=0.50, tip=0.35, belly=0.50)
    st = fan(B, L, rng, 6, height, 0.55, 8, 0.082, 0.42, 0.60)
    parts = [stems(st, 0.0085, 360)]
    if root:                                    # the orange shoulder looks out of the soil: ripe
        parts.append(S('root', lambda P: ellipsoid(P, (0, 0.012, 0), (0.052, 0.046, 0.052)) + 0.0028 * np.sin(P[:, 1] * 145), soft('f28a2e', 'b9531a', 'ffb866', speck=0.06), 0.006, 340, 0.12, at=(0, 0.02, 0)))
    else:
        parts.append(dirt())
    save(name, parts, out, 192, ground=None, leaves=B)


@item
def carrot_2(out): carrot(out, 'carrot_2', 0.165, False)


@item
def carrot_3(out): carrot(out, 'carrot_3', 0.250, True)


def potato(out, name, height, ripe):
    B, rng, L = Bunch(), np.random.default_rng(5), petal(na=6, m=2, dome=0.40, bend=0.35, tip=0.45, belly=0.46)
    st = fan(B, L, rng, 5 if ripe else 4, height, 0.70, 6, 0.105, 0.30, 0.78)
    parts = [stems(st, 0.010, 300)]
    if ripe:
        parts.append(S('tubers', lambda P: np.minimum(tater(P, (-0.052, 0.012, 0.062), (0.052, 0.036, 0.040), 3), tater(P, (0.058, 0.010, 0.058), (0.044, 0.032, 0.038), 6)), soft('d6ab70', '8f6636', 'f0d3a0', speck=0.12), 0.006, 420, 0.16, at=(0, 0.02, 0.05)))
        tops = [np.array(s[1]) for s in st[:3]]
        fl = lambda P: np.min([sphere(P, t + A3(0.020 * np.cos(k * 1.2566), 0.012, 0.020 * np.sin(k * 1.2566)), 0.0165) for t in tops for k in range(5)], 0)
        heart = lambda P: np.min([sphere(P, t + A3(0, 0.022, 0), 0.0125) for t in tops], 0)
        parts += [S('blossom', fl, soft('f3ecff', 'b9a4d8', 'ffffff'), 0.005, 420, 0.2, at=(0, 0.2, 0)), S('eye', heart, soft('f6c33c', 'c98a1c', 'ffe07a'), 0.005, 90, 0.2, at=(0, 0.2, 0), texel=0.5)]
    else:
        parts.append(dirt())
    save(name, parts, out, 192, ground=None, leaves=B)


@item
def potato_2(out): potato(out, 'potato_2', 0.135, False)


@item
def potato_3(out): potato(out, 'potato_3', 0.205, True)


def berries(out, name, height, ripe):
    B, rng, L = Bunch(), np.random.default_rng(2), petal(na=6, m=2, dome=0.35, bend=0.45, tip=0.45, belly=0.48)
    st = fan(B, L, rng, 6 if ripe else 4, height, 0.62, 8, 0.088, 0.24, 0.62)
    parts = [stems(st, 0.010, 300, ('7d5a34', '4c331c', 'a67e4e')), dirt()]
    if ripe:
        at = [np.array(s[1]) * k + A3(0.020 * np.cos(i * 2.1 + k * 9), -0.012, 0.034 + 0.020 * np.sin(i * 1.7)) for i, s in enumerate(st) for k in (0.62, 0.98)][:10]
        parts.append(S('fruit', lambda P: np.min([sphere(P, a, 0.0265) for a in at], 0), soft('3f62c0', '24357c', '8fb0f0'), 0.0055, 1100, 0.3, at=(0, 0.14, 0)))
    save(name, parts, out, 192, ground=None, leaves=B)


@item
def berries_2(out): berries(out, 'berries_2', 0.150, False)


@item
def berries_3(out): berries(out, 'berries_3', 0.235, True)


def herbs(out, name, height, ripe):
    B, rng, L = Bunch(), np.random.default_rng(4), petal(na=5, m=2, dome=0.40, bend=0.45, tip=0.35, belly=0.50)
    st = fan(B, L, rng, 5 if ripe else 4, height, 0.55, 7, 0.088, 0.40, 0.60)
    parts = [stems(st, 0.0085, 300), dirt()]
    if ripe:
        tops = [np.array(s[1]) for s in st]
        parts.append(S('flowers', lambda P: np.min([sphere(P, t + A3(0.024 * np.cos(k * 2.4 + j), 0.013 * (k % 3), 0.024 * np.sin(k * 2.4 + j)), 0.0185) for j, t in enumerate(tops) for k in range(6)], 0), soft('c79be0', '8a5cae', 'eed8f8'), 0.005, 900, 0.3, at=(0, 0.2, 0)))
    save(name, parts, out, 192, ground=None, leaves=B)


@item
def herbs_2(out): herbs(out, 'herbs_2', 0.150, False)


@item
def herbs_3(out): herbs(out, 'herbs_3', 0.245, True)


def flower(out, name, height, ripe):
    B, rng, L = Bunch(), np.random.default_rng(3), petal(na=6, m=2, dome=0.35, bend=0.55, tip=0.45, belly=0.48)
    for k in range(5):
        a = k * 2.39996
        B.leaf(L, A3(0, 0.020 + 0.012 * k, 0), frame(np.array([np.cos(a), 0.62, np.sin(a)]), (0, 1, 0)), (0.120, 0.066, 0.066), 0.34 + 0.06 * k)
    c = A3(0, height, 0.010)
    parts = [stems([[(0, -0.01, 0), (0.010, height * 0.5, 0), (0, height, 0.006)]], 0.0105, 160), dirt()]
    if ripe:
        A = rot(40, 0, 0).astype(F32)

        def f(P):
            q = local(P, c, A)
            d = np.full(len(P), 9.0, F32)
            for k in range(6):
                a = k * np.pi / 3 + 0.2
                o = A3(np.cos(a), 0.22, np.sin(a))
                R = np.stack([o / np.linalg.norm(o), A3(-0.215 * np.cos(a), 0.976, -0.215 * np.sin(a)), A3(-np.sin(a), 0, np.cos(a))], 1)
                d = np.minimum(d, ellipsoid(q, o * 0.058, A3(0.062, 0.012, 0.035), R))
            return d

        def paint(P, N):
            q = local(P, c, A)
            r = np.hypot(q[:, 0], q[:, 2])
            k = mix(flat(P, 'b06be6'), 'f6d3ff', 0.8 * step(0.052, 0.018, r))
            return mix(k, '7436b8', 0.55 * step(0.080, 0.118, r))
        core = lambda P: ellipsoid(local(P, c, A), (0, 0.016, 0), (0.026, 0.020, 0.026))
        parts += [S('petals', f, paint, 0.005, 900, 0.3, at=tuple(c)), S('core', core, soft('ffd45a', 'c98a1c', 'fff0a8'), 0.005, 160, 0.1, at=tuple(c), texel=0.5)]
    else:
        parts.append(S('bud', lambda P: smin(ellipsoid(P, c, (0.026, 0.040, 0.026)), sphere(P, c - A3(0, 0.026, 0), 0.017), 0.01), soft('a765dc', '6d8f3a', 'd9a8f4'), 0.005, 260, 0.1, at=tuple(c), texel=0.6))
    save(name, parts, out, 192, ground=None, leaves=B)


@item
def magicFlower_2(out): flower(out, 'magicFlower_2', 0.165, False)


@item
def magicFlower_3(out): flower(out, 'magicFlower_3', 0.235, True)


@item
def stump(out):
    """The rest of a felled tree: bark at the side, three roots, light wood with rings on top."""
    bark = soft('6f4a2b', '3b2615', '9a7046', speck=0.2, scale=26)

    def f(P):
        a = np.arctan2(P[:, 2], P[:, 0])
        q = np.hypot(P[:, 0], P[:, 2])
        r = 0.135 + 0.040 * np.exp(-np.maximum(P[:, 1], 0) * 16) * (1 + 0.6 * np.cos(3 * a + 0.6)) + 0.006 * np.sin(17 * a + 9 * P[:, 1])
        body = smax((q - r) * 0.8, P[:, 1] - 0.205 - 0.05 * P[:, 0], 0.012)
        roots = np.min([tube(P, [(0.10 * np.cos(t), 0.060, 0.10 * np.sin(t)), (0.21 * np.cos(t), 0.012, 0.21 * np.sin(t)), (0.29 * np.cos(t + 0.2), -0.02, 0.29 * np.sin(t + 0.2))], [0.050, 0.034, 0.016]) for t in (0.35, 2.3, 4.4)], 0)
        return smax(smin(body, roots, 0.04), -P[:, 1] - 0.02, 0.01) + 0.004 * noise(P * A3(30, 9, 30), 1.0, 4)

    def paint(P, N):
        q = np.hypot(P[:, 0] - 0.008, P[:, 2] + 0.006)
        ring = 0.5 + 0.5 * np.sin(q * 330 + 2.0 * noise(P, 18.0, 7))
        top = mix(mix(flat(P, 'e0b878'), 'b98244', 0.55 * ring), 'f3d9a2', 0.35 * step(0.03, 0.0, q))
        edge = mix(top, '5a3b22', step(0.118, 0.134, q))
        return mix(bark(P, N), edge, step(0.62, 0.86, N[:, 1]) * step(0.150, 0.175, P[:, 1]))
    save('stump', [S('stump', f, paint, 0.0085, 1500, 0.55, at=(0, 0.08, 0))], out, 256, reach=0.08)


if __name__ == '__main__':
    run([sys.argv[0], sys.argv[1]] + (sys.argv[2:] or NAMES))
