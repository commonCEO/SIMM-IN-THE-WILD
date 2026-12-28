"""Painted textures: floors in world space, the rock sheet and the ground outside. All numbers fixed."""
import numpy as np
from clay import noise, step, hexc
import plan

F32 = np.float32


def srgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F32)


def h2(i, j, seed):
    n = (i * 374761393 + j * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF).astype(F32) / 0xFFFFFF


def cells(x, z, size, seed, jit=0.38):
    """Nearest and second nearest scattered point: distance to the seam between the cells and a number per cell."""
    qx, qz = x / size, z / size
    ix, iz = np.floor(qx).astype(np.int64), np.floor(qz).astype(np.int64)
    f1, f2, k = np.full(len(x), 9, F32), np.full(len(x), 9, F32), np.zeros(len(x), F32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = ix + a, iz + b
            px, pz = i + .5 + (h2(i, j, seed) - .5) * 2 * jit, j + .5 + (h2(i, j, seed + 7) - .5) * 2 * jit
            d = np.hypot(px - qx, pz - qz).astype(F32)
            m = d < f1
            f2 = np.where(m, f1, np.minimum(f2, d))
            k = np.where(m, h2(i, j, seed + 13), k)
            f1 = np.where(m, d, f1)
    return (f2 - f1) * 0.5 * size, k, f1 * size


def n2(x, z, s, seed):
    return noise(np.stack([x, np.full(len(x), seed * 3.7), z], 1), s, seed)


def fb(x, z, s, seed, o=3):
    v, a, t = 0, 1.0, 0
    for i in range(o):
        v = v + a * n2(x, z, s * 2 ** i, seed + i * 5)
        t += a
        a *= .5
    return v / t


def mix(a, b, t):
    return a + (b - a) * t[:, None]


def arena_seam(x, z):
    ax, az, R = plan.ARENA
    r, a = np.hypot(x - ax, z - az), np.arctan2(z - az, x - ax)
    e, k = np.full(len(x), 9, F32), np.zeros(len(x), F32)
    lo = 0.0
    for q, (hi, n, turn) in enumerate(((1.15, 1, 0), (2.3, 8, .2), (3.42, 13, .05), (3.66, 1, 0))):
        m = (r >= lo) & (r < hi)
        d = np.minimum(r - lo if lo else 9, hi - r)
        if n > 1:
            s = (a + turn) / (2 * np.pi / n)
            i = np.floor(s)
            fr = s - i
            d = np.minimum(d, np.minimum(fr, 1 - fr) * 2 * np.pi / n * r)
            kk = h2(np.mod(i, n).astype(np.int64), np.full(len(x), q), 5)
        else:
            kk = np.full(len(x), .62 if q == 0 else .30, F32)
        e, k = np.where(m, d, e), np.where(m, kk, k)
        lo = hi
    return e, k, r


def slab_seam(x, z, sx=0.0, sz=0.0):
    """Way to the nearest seam between the natural slabs, and a number per slab. sx, sz look a little to the side, for the painted relief."""
    wx, wz = x + n2(x, z, 1.6, 3) * .10 + n2(x, z, 5, 4) * .02, z + n2(x, z, 1.6, 5) * .10 + n2(x, z, 5, 6) * .02
    e, k, _ = cells(wx - sx, wz - sz, 1.25, 11)
    return e, k


def crack_width(x, z, c):
    """Half width of a light vein in the seams near a line c = (start, end, half width, number); nothing on the round place or under the walls."""
    a, b = np.array(c[0]), np.array(c[1])
    v = b - a
    t = np.clip(((x - a[0]) * v[0] + (z - a[1]) * v[1]) / (v @ v), 0, 1)
    d = np.hypot(x - a[0] - v[0] * t, z - a[1] - v[1] * t) + .06 * n2(x, z, 2.0, 80 + c[3])
    w = c[2] * np.clip(1.25 - (d / .52) ** 2, 0, 1) * (1 + .25 * n2(x, z, 4.0, 90 + c[3]))
    r = np.hypot(x - plan.ARENA[0], z - plan.ARENA[1])
    return w * step(3.72, 3.95, r) * step(.02, .30, plan.wall_distance(x, z))


def near_way_in(x, z, k):
    """1 in the first room, fading softly to 0 in both corridors, a little by slabs (k: number of the slab): there the ground is warm brown earth."""
    d = np.maximum(np.maximum(21.6 - x, x - 30.4), 0)
    return step(4.8, 1.0, d + 1.0 * fb(x, z, .6, 57) + (k - .5) * .7) * (z > 13.4) * (z < 27)


def inlays(x, z):
    """Small lilac stones let into the rim of the round place: way to the outline of the nearest one (negative inside)."""
    ax, az, _ = plan.ARENA
    r, a = np.hypot(x - ax, z - az), np.arctan2(z - az, x - ax)
    n = 26
    s = (np.mod((a + .05) / (2 * np.pi / n), 1) - .5) * 2 * np.pi / n * 3.54
    u, v = np.abs(s) / .115, np.abs(r - 3.54) / .068
    return ((u ** 2.6 + v ** 2.6) ** (1 / 2.6) - 1) * .07


def floor_paint(x, z):
    """Colour of the floor at a place in the hall. The light of the painting comes from the upper left."""
    wx, wz = x + n2(x, z, 1.6, 3) * .10 + n2(x, z, 5, 4) * .02, z + n2(x, z, 1.6, 5) * .10 + n2(x, z, 5, 6) * .02
    e, k = slab_seam(x, z)
    e2, _ = slab_seam(x, z, .03, .035)
    ea, ka, r = arena_seam(x + n2(x, z, 2.5, 8) * .018, z + n2(x, z, 2.5, 9) * .018)
    ea2, _, _ = arena_seam(x - .022 + n2(x, z, 2.5, 8) * .018, z - .026 + n2(x, z, 2.5, 9) * .018)
    R = 3.66
    ar = step(R + .02, R - .02, r)
    hall = (x > 38.7) & (x < 51.7) & (z < 14.9)
    ar = np.where(hall, ar, 0)
    big = fb(x, z, .35, 21)
    warm = near_way_in(x, z, k)
    cold = mix(srgb('595862')[None], srgb('6e6c77')[None], np.clip(.5 + .9 * big, 0, 1))
    earth = mix(srgb('6a5340')[None], srgb('846a50')[None], np.clip(.5 + .9 * big, 0, 1))
    c = mix(cold, earth, warm)
    c = c * (1 + (k - .5) * .15)[:, None]
    seam = step(.055, .012, e)
    show = (step(-.35, .45, fb(x, z, .55, 23, 2)) * .8 + .2) * (1 - .45 * warm)                   # in some places the ground has worn smooth, most where the earth lies on it
    c = mix(c, c * mix(srgb('837f96')[None], srgb('8f7a66')[None], warm) * .92, seam * .62 * show)
    rel = np.clip((step(0, .13, e2) - step(0, .13, e)) * 2.6, -1, 1)
    c = c * (1 - rel * .10 * show)[:, None]
    # the round place in the last hall: large light slabs, a ring of small lilac stones in its rim
    s = mix(srgb('807e8a')[None], srgb('908d99')[None], np.clip(.5 + .9 * big, 0, 1)) * (1 + (ka - .5) * .13)[:, None]
    s = mix(s, s * srgb('a09cb4') * .78, step(.045, .012, ea) * .9)
    rel = np.clip((step(0, .10, ea2) - step(0, .10, ea)) * 2.6, -1, 1)
    s = s * (1 - rel * .09)[:, None]
    m = np.abs(r - 3.54) < .16
    if m.any():
        i = inlays(x[m], z[m])
        q = mix(srgb('8d74bd')[None], srgb('b49be0')[None], np.clip(.5 + i * -9 - (x[m] - plan.ARENA[0]) * 0 + .5 * n2(x[m], z[m], 9, 12), 0, 1))
        v = mix(s[m], s[m] * .74, step(.030, .004, i))
        s[m] = mix(v, q, step(.004, -.010, i))
    c = mix(c, s, ar)
    c = c * (1 - .20 * np.where(hall, step(R + .28, R + .02, r) * (1 - ar), 0))[:, None]
    c = c * (1 + fb(x, z, 2.2, 31) * .05 + fb(x, z, 9, 33, 2) * .035)[:, None]
    # small stones pressed into the earth, only near the way in
    pe, pk, pd = cells(wx, wz, .62, 41, .3)
    pr = .035 + pk * .055
    on = (pk > .70) & (n2(x, z, .7, 45) > .10) & (warm > .6)
    peb = step(pr, pr - .02, pd) * on
    sh = step(pr + .05, pr - .02, pd) * on
    c = c * (1 - .14 * sh * (1 - peb))[:, None]
    c = mix(c, srgb('8d7c6c')[None], peb * .6)
    # moss and daylight where Simm comes in
    ex, ez = plan.DOOR
    dd = np.hypot((x - ex) * .9, z - ez)
    wd = plan.wall_distance(x, z)
    st = step(33.4, 30.6, x) * step(18.4, 21.4, x) * step(13.8, 15, z) * step(26.6, 26.5, z)
    m = fb(x, z, 1.1, 51)
    moss = st * step(.02, .30, m + .85 * step(1.4, 0, wd) - .32 + .60 * step(4.2, .8, dd))
    moss = moss * (1 - .92 * step(1.05, .45, np.abs(x - ex) + .10 * m) * step(6.5, 3.5, dd))
    g = mix(srgb('3f5230')[None], srgb('63753a')[None], np.clip(.5 + fb(x, z, 3.5, 55) * 1.1, 0, 1))
    c = mix(c, g, moss * .88)
    c = mix(c, c * srgb('ffeccd') * 1.28 + .02, st * step(3.4, .3, dd) * .8)
    out = step(24.7, 25.3, z) * (np.abs(x - ex) < 1.4) * (z < 27)
    c = mix(c, srgb('cdb988')[None], out * .8)
    # shade along the walls, softer on the low south side
    c = c * (.62 + .38 * np.maximum(step(-.05, .75, wd), step(1.0, .6, np.abs(x - ex)) * (z > 24) * (z < 27)))[:, None]
    # thin light veins in some seams, with a breath of blue beside them
    for q in plan.CRACKS:
        (x0, z0), (x1, z1) = q[0], q[1]
        near = (x > min(x0, x1) - .9) & (x < max(x0, x1) + .9) & (z > min(z0, z1) - .9) & (z < max(z0, z1) + .9)
        if not near.any():
            continue
        g = np.clip(crack_width(x[near], z[near], q) / q[2], 0, 1)
        b, v = e[near], c[near]
        v = mix(v, v * .72 + srgb('7fb4d8') * .30, step(.20, .02, b) * g * .55)
        v = mix(v, srgb('a5d6ee')[None], step(q[2] + .012, q[2] - .012, b) * g * .85)
        c[near] = v
    for tx, tz in plan.POOLS:
        d = np.hypot(x - tx * .8, z - tz * .8)
        c = c * (1 - .28 * step(1.10, .72, d))[:, None]
    return np.clip(mix(c, srgb('030303')[None], step(.30, 1.0, np.hypot(np.maximum(z - 24.95, 0) / 1.05, np.maximum(z - 24.95, 0) / .6 * np.abs(x - ex) ** 2) + .05 * m) * (np.abs(x - ex) < 1.4) * (z > 24.9) * (z < 27)), 0, 1)


BAND = 384                                                                    # rows of one band of rock; two bands lie above the ramps
LONG = dict(cold=8.0, near=12.0)                                              # metres in one width of the sheet
WARM = .42                                                                    # the near band is warm brown up to here and turns cold towards its right end


def band_v(t, near=False):
    """t: 0..3.4 the face of a wall upwards, 3.4..6 its top fading into the dark. The top needs less room."""
    t = np.clip(t, .05, 5.95)
    y = np.where(t < 3.4, t / 3.4 * 296, 296 + (t - 3.4) / 2.6 * 84) + 2
    return (y + (BAND if near else 0)) / 1024


def rock_uv(u, t, near=False):
    """u in metres. In the near band the metres run back and forth in the warm part."""
    if near == 'forest':                                            # grey brown, from the middle of the near band
        return np.stack([.585 + .06 * np.abs(np.mod(u, 2.4) - 1.2) / 1.2, band_v(t, True)], 1).astype(F32)
    if near:
        w = LONG['near'] * WARM - .5
        u = .25 + np.abs(np.mod(u, 2 * w) - w)
        return np.stack([u / LONG['near'], band_v(t, True)], 1).astype(F32)
    return np.stack([u / LONG['cold'], band_v(t)], 1).astype(F32)


RAMPS = [('3a3742', '605c6b', '918c9e'), ('565163', '918c9f', 'dcd6e4'), ('2b3f22', '587038', '96a450'), ('2f6d9c', '78bfe4', 'e0f5ff'),
         ('6b4c9e', 'ab8cdc', 'efe3ff'), ('3a281e', '745338', 'b08c62'), ('12342e', '27604c', '62985a'), ('8a5a24', 'ffc56a', 'fff3cc')]
ROCK, STONE, MOSS, BLUE, LILAC, WOOD, PINE, LAMP = range(8)


def rock_sheet(size=1024):
    """Two bands of rock (cold violet grey, and near the way in warm brown earth that turns cold to the right), below them eight tone ramps in fields of their own."""
    img = np.zeros((size, size, 3), F32)
    for band in (0, 1):
        j, i = np.meshgrid(np.arange(BAND), np.arange(size), indexing='ij')
        y, u = j.ravel() + .5 - 2, (i.ravel() + .5) / size
        t = np.clip(np.where(y < 296, y / 296 * 3.4, 3.4 + (y - 296) / 84 * 2.6), 0, 6)
        if band:
            q = np.stack([u * LONG['near'], t, np.full(len(t), 5.0)], 1).astype(F32)
        else:
            a = u * 2 * np.pi
            q = np.stack([np.cos(a) * 8 / (2 * np.pi), t, np.sin(a) * 8 / (2 * np.pi)], 1).astype(F32)

        def f(s, seed, o=3, sy=1.0):
            r, w, tot = 0, 1.0, 0
            for n in range(o):
                r = r + w * noise(q * [1, sy, 1], s * 2 ** n, seed + n * 7)
                tot += w
                w *= .5
            return r / tot
        big, fine, mid = f(.6, 1), f(5, 2, 2), f(1.8, 5)
        warm = step(.88, WARM + .02, u + .10 * f(.9, 21, 2) * step(WARM, .55, u) * step(1, .9, u)) if band else np.zeros(len(u), F32)
        c = mix(mix(srgb('56535f')[None], srgb('6d6977')[None], np.clip(.5 + big, 0, 1)), mix(srgb('66503d')[None], srgb('7d6349')[None], np.clip(.5 + big, 0, 1)), warm)
        layer = np.sin((t + f(.5, 9) * .55) * 2 * np.pi / .78)
        c = c * (1 + layer * .028 + fine * .040 + mid * .06)[:, None]
        c = c * (.68 + .32 * step(.2, 1.7, t))[:, None]
        c = c * (1 + .12 * step(2.2, 3.35, t))[:, None]
        ct = mix(mix(srgb('686473')[None], srgb('766049')[None], warm), mix(srgb('262433')[None], srgb('2b231f')[None], warm), step(3.45, 4.5, t + f(1.2, 15) * .25)) * (1 + fine * .04 + f(1.8, 16) * .07)[:, None]
        ct = mix(ct, srgb('050507')[None], step(4.5, 5.6, t))
        img[band * BAND:(band + 1) * BAND] = np.clip(mix(c, ct, step(3.36, 3.6, t)), 0, 1).reshape(BAND, size, 3)
    s = np.clip((np.arange(256) - 32 + .5) / 192, 0, 1)[:, None]
    for i, (lo, md, hi) in enumerate(RAMPS):
        l, m, h = srgb(lo), srgb(md), srgb(hi)
        y0 = size - 256 + 128 * (i // 4)
        img[y0:y0 + 128, i % 4 * 256:(i % 4 + 1) * 256] = np.where(s < .5, l + (m - l) * (s * 2), m + (h - m) * (s * 2 - 1))
    return img


def ramp_uv(tone, row):
    return np.stack([(row % 4 * 256 + 32 + 192 * np.clip(tone, .004, .996)) / 1024, np.full(len(tone), 1 - (192 - 128 * (row // 4)) / 1024)], 1).astype(F32)


def outside_paint(x, z):
    """Ground before the mine in the forest: trodden path, meadow, bare earth at the foot of the hill."""
    ash = mix(srgb('6d5640')[None], srgb('866c50')[None], np.clip(.5 + .9 * fb(x, z, .5, 61), 0, 1))
    g = mix(srgb('3a5227')[None], srgb('62772f')[None], np.clip(.5 + 1.2 * fb(x, z, .9, 63), 0, 1))
    path = mix(srgb('977b57')[None], srgb('ad906a')[None], np.clip(.5 + fb(x, z, 1.2, 65), 0, 1))
    n = fb(x, z, .9, 67)
    way = step(1.55, .95, np.abs(x - .25 * np.sin(z * .7)) + n * .45) * step(-1, 0, z + 1.2)
    green = step(-.12, .16, n * .7 + .28 * step(2.0, 4.0, np.abs(x)) + .40 - .5 * step(1.0, .1, z))
    c = mix(ash, g * (1 + fb(x * 1.0, z * .55, 6.5, 69, 2) * .26)[:, None], green)
    c = mix(c, path, way)
    pe, pk, pd = cells(x, z, .5, 71, .35)
    pr = .03 + pk * .05
    on = (pk > .84) & (n2(x, z, .8, 77) > .12) & (way > .5)
    c = c * (1 - .13 * step(pr + .05, pr - .02, pd) * on)[:, None]
    c = mix(c, srgb('a3927c')[None], step(pr, pr - .02, pd) * on * .7)
    c = c * (1 + fb(x, z, 7, 73, 2) * .06)[:, None]
    c = c * (.66 + .34 * step(-.5, .9, z))[:, None]
    c = mix(c, srgb('1f2233')[None], step(-.25, -1.10, z) * .94)                                  # it gets dark inside the mouth
    c = mix(c, srgb('6f9fd0')[None], step(-1.20, -2.7, z) * step(1.3, .5, np.abs(x)) * .85)             # and further back a soft blue glow lies on the floor
    edge = np.maximum(step(6.6, 9.4, np.abs(x)), step(7.4, 9.6, z))
    return np.clip(c * (1 - .45 * edge)[:, None], 0, 1)


def hill_paint(x, y, up, deep, full):
    """Colour of the hill over the mine at width x and height y: brown grey stone, moss and grass where the ground looks up. deep: 1 inside the mouth. full: 0 in the creases of the clay, 1 on its cushions."""
    q = lambda s, seed, o=3: fb(x, y, s, seed, o)
    c = mix(srgb('6b5c50')[None], srgb('83735f')[None], np.clip(.5 + q(.6, 101), 0, 1))
    c = c * (1 + q(1.8, 103) * .09 + q(6, 105, 2) * .10)[:, None]
    g = mix(srgb('41572b')[None], srgb('6d8236')[None], np.clip(.5 + 1.1 * q(1.6, 107), 0, 1)) * (1 + q(7, 109, 2) * .24)[:, None]
    m = step(.30, .50, up + .30 * q(1.1, 111) + .16 * step(3.0, 5.2, y))
    c = mix(c, g, m * .94)
    c = c * ((.72 + .28 * step(.0, 1.1, y)) * (.66 + .42 * step(.15, .85, full)))[:, None]
    c = mix(c, srgb('20243a')[None], deep * .92)
    return np.clip(c, 0, 1)
