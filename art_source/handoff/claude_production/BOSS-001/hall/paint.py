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
    """Half width of the glow in the seams near a line c = (start, end, half width, number); nothing on the round place or under the walls."""
    a, b = np.array(c[0]), np.array(c[1])
    v = b - a
    t = np.clip(((x - a[0]) * v[0] + (z - a[1]) * v[1]) / (v @ v), 0, 1)
    d = np.hypot(x - a[0] - v[0] * t, z - a[1] - v[1] * t) + .06 * n2(x, z, 2.0, 80 + c[3])
    w = c[2] * np.clip(1.25 - (d / .52) ** 2, 0, 1) * (1 + .25 * n2(x, z, 4.0, 90 + c[3]))
    r = np.hypot(x - plan.ARENA[0], z - plan.ARENA[1])
    return w * step(3.72, 3.95, r) * step(.02, .30, plan.wall_distance(x, z))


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
    c = mix(srgb('5d5452')[None], srgb('6f625b')[None], np.clip(.5 + .9 * big, 0, 1))
    c = c * (1 + (k - .5) * .17)[:, None]
    seam = step(.055, .012, e)
    show = step(-.35, .45, fb(x, z, .55, 23, 2)) * .8 + .2                                # in some places the ground has worn smooth
    c = mix(c, c * srgb('8f8078') * .92, seam * .66 * show)
    rel = np.clip((step(0, .13, e2) - step(0, .13, e)) * 2.6, -1, 1)
    c = c * (1 - rel * .11 * show)[:, None]
    # the round place in the last hall: large light slabs
    s = mix(srgb('786d67')[None], srgb('887b6f')[None], np.clip(.5 + .9 * big, 0, 1)) * (1 + (ka - .5) * .15)[:, None]
    s = mix(s, s * .56, step(.045, .012, ea))
    rel = np.clip((step(0, .10, ea2) - step(0, .10, ea)) * 2.6, -1, 1)
    s = s * (1 - rel * .10)[:, None]
    c = mix(c, s, ar)
    c = c * (1 - .22 * np.where(hall, step(R + .28, R + .02, r) * (1 - ar), 0))[:, None]
    c = c * (1 + fb(x, z, 2.2, 31) * .06 + fb(x, z, 9, 33, 2) * .045)[:, None]
    # round pebbles pressed into the ground
    pe, pk, pd = cells(wx, wz, .62, 41, .3)
    pr = .035 + pk * .055
    on = (pk > .74) & (ar < .5) & (n2(x, z, .7, 45) > .15)
    peb = step(pr, pr - .02, pd) * on
    sh = step(pr + .05, pr - .02, np.hypot(pd, 0)) * on
    c = c * (1 - .16 * sh * (1 - peb))[:, None]
    c = mix(c, c * 1.16 + .015, peb)
    # moss and daylight where Simm comes in
    ex, ez = plan.DOOR
    dd = np.hypot((x - ex) * .9, z - ez)
    wd = plan.wall_distance(x, z)
    st = step(30.8, 29.4, x) * step(21.0, 22.0, x) * step(13.8, 15, z) * step(26.6, 26.5, z)
    m = fb(x, z, 1.1, 51)
    moss = st * step(.02, .30, m + .75 * step(1.3, 0, wd) - .32 + .55 * step(3.6, .8, dd))
    moss = moss * (1 - .92 * step(1.05, .45, np.abs(x - ex) + .10 * m) * step(6.5, 3.5, dd))
    g = mix(srgb('3d4a2a')[None], srgb('616b36')[None], np.clip(.5 + fb(x, z, 3.5, 55) * 1.1, 0, 1))
    c = mix(c, g, moss * .88)
    c = mix(c, c * srgb('ffeccd') * 1.28 + .02, st * step(3.4, .3, dd) * .8)
    out = step(24.7, 25.3, z) * (np.abs(x - ex) < 1.4) * (z < 27)
    c = mix(c, srgb('cdb988')[None], out * .8)
    # shade along the walls, softer on the low south side
    c = c * (.60 + .40 * np.maximum(step(-.05, .75, wd), step(1.0, .6, np.abs(x - ex)) * (z > 24) * (z < 27)))[:, None]
    # a burnt edge and a warm breath beside the glowing seams
    for q in plan.CRACKS:
        (x0, z0), (x1, z1) = q[0], q[1]
        near = (x > min(x0, x1) - .9) & (x < max(x0, x1) + .9) & (z > min(z0, z1) - .9) & (z < max(z0, z1) + .9)
        if not near.any():
            continue
        g = crack_width(x[near], z[near], q) / q[2]
        b, v = e[near], c[near]
        v = mix(v, np.minimum(v * srgb('ffb070') * 1.15, 1), step(.26, .02, b) * np.clip(g, 0, 1) * .55)
        v = mix(v, v * .45, step(.075, .03, b) * np.clip(g * 1.6, 0, 1))
        c[near] = v
    for tx, tz in plan.POOLS:
        d = np.hypot(x - tx * .8, z - tz * .8)
        c = c * (1 - .30 * step(1.25, .75, d))[:, None]
    return np.clip(mix(c, srgb('030202')[None], step(.30, 1.0, np.hypot(np.maximum(z - 24.95, 0) / 1.05, np.maximum(z - 24.95, 0) / .6 * np.abs(x - ex) ** 2) + .05 * m) * (np.abs(x - ex) < 1.4) * (z > 24.9) * (z < 27)), 0, 1)


def rock_sheet(size=1024):
    """u: 8 m round trip, v 0..0.85: 0..3.4 m the face of a wall, 3.4..6 m its top fading into the dark. Rows below 0.875..1: tone ramps."""
    v, u = np.meshgrid((np.arange(size) + .5) / size, (np.arange(size) + .5) / size, indexing='ij')
    t = v.ravel() / .85 * 6.0
    a = u.ravel() * 2 * np.pi
    q = np.stack([np.cos(a) * 8 / (2 * np.pi), t, np.sin(a) * 8 / (2 * np.pi)], 1).astype(F32)

    def f(s, seed, o=3, sy=1.0):
        r, w, tot = 0, 1.0, 0
        for i in range(o):
            r = r + w * noise(q * [1, sy, 1], s * 2 ** i, seed + i * 7)
            tot += w
            w *= .5
        return r / tot
    big, fine = f(.6, 1), f(5, 2, 2)
    c = mix(srgb('5b504c')[None], srgb('69594f')[None], np.clip(.5 + big, 0, 1))
    band = np.sin((t + f(.5, 9) * .55) * 2 * np.pi / .78)
    c = c * (1 + band * .035 + fine * .055 + f(1.8, 5) * .07)[:, None]
    c = mix(c, c * srgb('b0a39a') * .86, step(.42, .75, f(1.5, 12, 2, 1.6)) * .5)
    c = c * (.66 + .34 * step(.2, 1.7, t))[:, None]
    c = c * (1 + .12 * step(2.2, 3.35, t))[:, None]
    top = step(3.36, 3.6, t)
    ct = mix(srgb('6a5c53')[None], srgb('2a2220')[None], step(3.45, 4.5, t + f(1.2, 15) * .25)) * (1 + fine * .05 + f(1.8, 16) * .08)[:, None]
    ct = mix(ct, srgb('060404')[None], step(4.5, 5.6, t))
    c = mix(c, ct, top)
    img = np.clip(c, 0, 1).reshape(size, size, 3)
    # Tone ramps, each in a field of its own (256 x 128 px): small copies of the sheet never mix two ramps.
    ramps = [('40352f', '5d514b', '8a786a'), ('54443a', '8a786b', 'd9c6ab'), ('26361c', '536632', '8c964a'), ('0f5a5c', '2fb3a6', 'a8f2dc')]
    y0 = size - 128
    s = np.clip((np.arange(256) - 32 + .5) / 192, 0, 1)
    for i, (lo, md, hi) in enumerate(ramps):
        l, m, h = srgb(lo), srgb(md), srgb(hi)
        img[y0:, i * 256:(i + 1) * 256] = np.where(s[:, None] < .5, l + (m - l) * (s[:, None] * 2), m + (h - m) * (s[:, None] * 2 - 1))
    return img


def ramp_uv(tone, row):
    return np.stack([(row * 256 + 32 + 192 * np.clip(tone, .004, .996)) / 1024, np.full(len(tone), 1 - 64 / 1024)], 1).astype(F32)


def outside_paint(x, z):
    """Ground before the mouth: trodden path, grass at the foot of the slope, ash and small stones between."""
    ash = mix(srgb('6f6057')[None], srgb('84705f')[None], np.clip(.5 + .9 * fb(x, z, .5, 61), 0, 1))
    g = mix(srgb('394c26')[None], srgb('5b6b2e')[None], np.clip(.5 + 1.2 * fb(x, z, .9, 63), 0, 1))
    path = mix(srgb('917759')[None], srgb('a68a68')[None], np.clip(.5 + fb(x, z, 1.2, 65), 0, 1))
    n = fb(x, z, .9, 67)
    way = step(1.55, .95, np.abs(x - .25 * np.sin(z * .7)) + n * .45) * step(-1, 0, z + 1.2)
    green = step(-.12, .16, n * .9 + .28 * step(2.2, 4.5, np.abs(x)) + .32 - .6 * step(1.5, .2, z))
    c = mix(ash, g * (1 + fb(x * 1.0, z * .55, 6.5, 69, 2) * .26)[:, None], green)
    c = mix(c, path, way)
    pe, pk, pd = cells(x, z, .5, 71, .35)
    pr = .03 + pk * .05
    on = (pk > .80) & (n2(x, z, .8, 77) > .12)
    c = c * (1 - .15 * step(pr + .05, pr - .02, pd) * on)[:, None]
    c = mix(c, srgb('9d8f84')[None], step(pr, pr - .02, pd) * on * .8)
    c = c * (1 + fb(x, z, 7, 73, 2) * .06)[:, None]
    c = c * (.62 + .38 * step(-.5, .9, z))[:, None]
    c = mix(c, srgb('33251f')[None], step(-.25, -1.15, z) * .94)                                   # it gets dark and warm inside the mouth
    c = mix(c, srgb('b8683a')[None], step(-1.55, -2.9, z) * step(1.3, .7, np.abs(x)) * .85)              # and far back lies a soft glow on the floor
    edge = np.maximum(step(6.6, 9.4, np.abs(x)), step(7.4, 9.6, z))
    return np.clip(c * (1 - .55 * edge)[:, None], 0, 1)
