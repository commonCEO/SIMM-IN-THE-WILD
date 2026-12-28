"""Plants the clearing of the old tree: python3 build_grove.py [--stones]
Writes out/grove/ (ground_mask.png, turf_hue.png, sand_tone.png, grove.json, shaders; with --stones also stones.glb), out/free.json and out/files.txt.
Metres: x = tile x * 0.8, z = tile y * 0.8. Fixed seeds, the same files in every run."""
import json
import os
import shutil
import struct
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from clay import noise, step
import stones

SRC = os.environ.get('GAME8', os.path.normpath(os.path.join(HERE, '../../../../../gameplay/GAME-008')))      # trees, bushes and ground pictures
OUT = os.path.join(HERE, 'out')
DATA = os.path.join(OUT, 'grove')
os.makedirs(DATA, exist_ok=True)
F32 = np.float32
T = .8
CENTER, SPAN = (29.0, 37.0), 32.0                              # the pictures of the ground cover this square
ROOM = (27.2, 36.8, 39.2, 44.8)                                # the clearing
WAY = [(24.5, 18.0), (24.7, 27.0), (24.8, 32.8), (24.95, 36.4), (25.2, 38.8), (25.35, 40.35), (27.2, 40.4), (28.6, 40.5)]      # middle of the trodden path
HALF = .96
FREE = [[29.6, 38.0, 2.6, 5.5], [29.8, 42.0, 2.6, 4.5], [30.1, 45.0, 2.6, 4.5], [30.4, 48.2, 2.4, 3.5], [30.4, 49.3, 4.0, 2.4], [34.0, 46.0, 15.0, 10.0]]      # tiles
MID = stones.MID


def fb(x, z, s, seed, o=3):
    r, w, tot = 0, 1.0, 0
    P = np.stack([x, np.full(len(x), seed * 3.7), z], 1).astype(F32)
    for n in range(o):
        r = r + w * noise(P, s * 2 ** n, seed + n * 7)
        tot += w
        w *= .5
    return r / tot


def way(x, z):
    """Metres to the middle of the path, and how far along it."""
    d, a, l = np.full(len(x), 99., F32), np.zeros(len(x), F32), 0.0
    for p, q in zip(WAY[:-1], WAY[1:]):
        p, q = np.array(p), np.array(q)
        n = np.linalg.norm(q - p)
        t = np.clip(((x - p[0]) * (q - p)[0] + (z - p[1]) * (q - p)[1]) / n ** 2, 0, 1)
        e = np.hypot(x - p[0] - t * (q - p)[0], z - p[1] - t * (q - p)[1])
        a = np.where(e < d, l + t * n, a)
        d = np.minimum(d, e)
        l += n
    return d.astype(F32), a.astype(F32)


def room(x, z, r=1.2):
    """Metres to the border of the clearing, inside negative, corners round."""
    x0, z0, x1, z1 = ROOM
    qx, qz = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r


# ------------------------------------------------------------------ what stands where
TREES = ('oak', 'oak_low', 'birch', 'pine_back', 'pine_left')
# preset: (asset in layout.json of GAME-008, which of its places there gave the light)
PRESETS = dict(oak=('oak', 0), low=('oak_low', 0), birch=('birch', 0), pine=('pine_back', 0), fir=('pine_left', 0), ma=('mound_a', 0), mb=('mound_b', 1), md=('mound_dark', 1), lime=('mound_lime', 0), left=('bush_left', 0),
               soft=('bush_soft', 0), foot=('bush_foot', 0), buds=('bush_buds', 0), glade=('edge_glade', 0), pad=('edge_mound', 0), stone=('stone_b', 0), stone_a=('stone_a', 0), pebble=('stone_c', 0))
TONE = dict(low=.73, oak=.90, md=1.75, lime=.88, left=.85, glade=.9)      # against the light of its place in GAME-008
R = dict(oak=1.55, low=1.25, birch=1.15, pine=1.0, fir=1.0)      # crown, metres at scale 1

# [preset, x, z, turn, size, light]
KEY = [
    # behind the clearing
    ['low', 28.0, 36.0, 40, .80, .95, 11], ['pine', 29.9, 35.55, 20, .86, 1.0, 14], ['oak', 31.9, 35.95, 0, .78, 1.0, 11], ['fir', 34.15, 35.5, 60, .88, .95, 14], ['oak', 36.45, 35.95, 200, .80, 1.0, 11], ['low', 38.95, 35.95, 300, .82, .9, 11],
    # east
    ['birch', 40.55, 38.75, 0, .86, 1.0], ['low', 41.9, 41.2, 120, .95, .85], ['pine', 41.7, 43.9, 200, .95, .85], ['oak', 42.6, 37.0, 80, .95, .8],
    # the lower corners
    ['low', 25.3, 48.3, 0, .92, 1.0], ['fir', 41.0, 48.1, 30, .85, 1.0], ['pine', 23.1, 47.2, 100, .85, 1.0],
    # beside the path
    ['oak', 28.0, 32.9, 100, .88, .95], ['pine', 27.35, 30.5, 140, .9, .95], ['low', 28.0, 28.4, 10, .95, .9], ['fir', 27.1, 26.6, 80, .95, .9],
    ['low', 22.35, 34.6, 0, .92, 1.0], ['pine', 22.6, 37.0, 0, .92, 1.0], ['oak', 21.9, 40.4, 30, .90, 1.0], ['fir', 22.7, 31.6, 200, .95, 1.0], ['oak', 21.8, 29.6, 0, .9, 1.0], ['birch', 22.5, 27.2, 0, .9, .95], ['fir', 22.3, 43.6, 240, .9, 1.0],
]


# shades of trees that nobody sees, on the path and in one corner of the clearing: x, z of the tree, size
SHADE = [[22.6, 29.4, .9], [22.9, 34.9, .8], [22.9, 37.9, .8]]


def clouds():
    """The points of every plant at scale 1 (at most 3000 each): what they hide from the camera is counted with them."""
    out = {}
    rg = np.random.default_rng(1)
    for a in sorted({v[0] for v in PRESETS.values()} | {'posies'}):              # sorted: a set has another order in every run
        raw = open('%s/assets/%s.glb' % (SRC, a), 'rb').read()
        n = struct.unpack('<I', raw[12:16])[0]
        j = json.loads(raw[20:20 + n])
        body = raw[28 + n:]
        for node in j['nodes']:
            if 'mesh' not in node:
                continue
            V = []
            for q in j['meshes'][node['mesh']]['primitives']:
                c = j['accessors'][q['attributes']['POSITION']]
                w = j['bufferViews'][c['bufferView']]
                step_ = w.get('byteStride', 12) // 4
                f = np.frombuffer(body, np.float32, (c['count'] - 1) * step_ + 3, w.get('byteOffset', 0) + c.get('byteOffset', 0))
                V.append(np.stack([f[i::step_][:c['count']] for i in range(3)], 1))
            V = np.concatenate(V) * node.get('scale', [1, 1, 1])
            x, y, z, w = node.get('rotation', [0, 0, 0, 1])
            M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            V = V @ M.T
            if a != 'posies':
                V = V + node.get('translation', [0, 0, 0])
            V = V[rg.permutation(len(V))[:3000]]
            k = node['name'] if a == 'posies' else a
            out[k] = V if k not in out else np.concatenate([out[k], V])
    return out


CLOUD = clouds()
H = {k: (v[:, 1].max(), np.abs(v[:, 0]).max(), v[:, 2].max()) for k, v in CLOUD.items()}      # height, half width, depth
COT = 1 / np.tan(np.radians(39.8))                             # a point one metre high hides the floor so far behind it


def hides(x, z, name, size, lean, yaw=0.0):
    """How many metres of the clearing and of the path does this plant hide from the camera of the game? Both numbers, the worst place counts."""
    V = CLOUD[name] * size
    a, b = np.radians(yaw), np.radians(-lean)
    px, pz = V[:, 0] * np.cos(a) + V[:, 2] * np.sin(a), -V[:, 0] * np.sin(a) + V[:, 2] * np.cos(a)
    py, pz = V[:, 1] * np.cos(b) - pz * np.sin(b), V[:, 1] * np.sin(b) + pz * np.cos(b)
    px, pz = px + x, pz + z - np.maximum(py, 0) * COT            # where the ray through this point meets the floor
    deep = [0.0, 0.0]
    for i, (a, b, w, h) in enumerate(FREE):
        x0, z0, x1, z1 = a * T, b * T, (a + w) * T, (b + h) * T
        d = np.minimum(np.minimum(px - x0, x1 - px), np.minimum(pz - z0, z1 - pz)).max()
        k = int(i == len(FREE) - 1)
        deep[k] = max(deep[k], float(d))
    return deep


def plant(L):
    rg = np.random.default_rng(41)
    items = [list(k) for k in KEY]
    feet = [(k[1], k[2], R[k[0]] * k[4]) for k in KEY]      # a seventh number: how far it leans back, instead of the 21 degrees of the painting

    def lean(p):
        return L[p]['lean']
    # the wood behind: trees at even distances, thinner here and there
    for _ in range(6000):
        x, z = rg.uniform(14.5, 44.0), rg.uniform(23.0, 50.5)
        p = ['low', 'pine', 'fir', 'oak', 'low', 'fir'][rg.integers(6)]
        s = rg.uniform(.88, 1.04)
        r = R[p] * s
        d, _a = way(np.array([x]), np.array([z]))
        if d[0] < r + .95 or room(x, z) < .9:
            continue
        yaw = int(rg.integers(360))
        k = hides(x, z, PRESETS[p][0], s, 21, yaw)
        if k[0] > .08 or k[1] > .02:
            continue
        if min(np.hypot(x - a, (z - b) * 1.05) - .62 * (r + c) for a, b, c in feet) < .55:
            continue
        near = min(d[0] - 1.0, room(x, z))
        items.append([p, round(x, 2), round(z, 2), yaw, round(s, 3), round(float(np.clip(1.0 - .07 * (near - 1.0), .62, 1.0)), 2)])
        feet.append((x, z, r))
    # bushes along the path and round the clearing
    bush = []
    size = dict(ma=(.75, 1.05), mb=(.75, 1.05), md=(.75, 1.1), lime=(.55, .72), left=(.55, .85), soft=(.7, .95), foot=(.5, .75), buds=(.45, .65), glade=(.7, .95), pad=(.9, 1.4))
    names = ['ma', 'mb', 'md', 'left', 'soft', 'foot', 'buds', 'glade', 'pad', 'md', 'ma', 'lime']

    def try_bush(x, z, p, s, gap=.70, light=1.0):
        r = H[PRESETS[p][0]][1] * s * .85
        d, _a = way(np.array([x]), np.array([z]))
        if d[0] < r + .88 or room(x, z, .5) < r * .6:
            return False
        if any(np.hypot(x - q[1], z - q[2]) < gap * (r + q[6]) for q in bush):
            return False
        if any(np.hypot(x - a, z - b) < .42 + r * .5 for a, b, c in feet):
            return False
        x, z, s, yaw = round(x, 2), round(z, 2), round(s, 3), int(rg.integers(360))
        k = hides(x, z, PRESETS[p][0], s, lean(p), yaw)
        if k[0] > .30 or k[1] > .06:
            return False
        bush.append([p, x, z, yaw, s, round(light, 2), r])
        return True
    for _ in range(7000):                                      # a hedge on both sides
        x, z = rg.uniform(20, 42), rg.uniform(23, 48)
        d, _a = way(np.array([x]), np.array([z]))
        e = min(d[0] - 1.0, room(x, z, .5))
        south = 27 < x < 40 and z > ROOM[3]
        if e > (2.4 if south else 1.0 + .5 * rg.random()):
            continue
        p = names[rg.integers(len(names))]
        try_bush(x, z, p, rg.uniform(*size[p]) * (.70 + .22 * e if south else 1.0), .70)
    for _ in range(2600):                                      # single ones in the wood
        x, z = rg.uniform(14.5, 44), rg.uniform(23, 50)
        p = names[rg.integers(len(names))]
        d, _a = way(np.array([x]), np.array([z]))
        e = min(d[0] - 1.0, room(x, z, .5))
        if e < 1.0:
            continue
        try_bush(x, z, p, rg.uniform(*size[p]) * 1.1, 1.7, float(np.clip(1.0 - .07 * e, .6, 1)))
    items += [b[:6] for b in bush]
    # flowers: small groups at the foot of the hedge, a few in the grass of the wood
    kinds = ['POSY_Pink', 'POSY_Gold', 'POSY_White', 'POSY_Sun', 'POSY_Bell', 'POSY_White', 'POSY_MeadowOne', 'POSY_FrontRose', 'POSY_FrontYellow', 'POSY_MeadowTop']
    fl = []
    for _ in range(4000):
        x, z = rg.uniform(16, 43), rg.uniform(24, 48)
        d, _a = way(np.array([x]), np.array([z]))
        e = min(d[0] - HALF, room(x, z, .5))
        if e < .10 or rg.random() > (1.0 if e < .7 else .16):
            continue
        if any(np.hypot(x - q[1], z - q[2]) < q[6] * .85 for q in bush) or any(np.hypot(x - a, z - b) < .55 for a, b, c in feet):
            continue
        if any(np.hypot(x - q[1], z - q[2]) < (.62 if e < .7 else 1.2) for q in fl):
            continue
        k = kinds[rg.integers(len(kinds))]
        f = ['f:' + k, round(x, 2), round(z, 2), int(rg.integers(360)), round(rg.uniform(1.25, 1.75), 2), 1.0]
        q = hides(f[1], f[2], k, f[4], 0, f[3])
        if q[0] > .20 or q[1] > .08:
            continue
        fl.append(f)
    items += fl
    # a few loose stones beside the path
    for x, z, p, s in ((23.55, 34.1, 'stone', 1.3), (26.35, 36.6, 'stone_a', 1.2), (23.9, 41.9, 'stone', 1.4), (26.2, 30.9, 'pebble', 1.3), (23.6, 29.7, 'stone_a', 1.3), (39.75, 45.6, 'stone', 1.3), (28.6, 36.25, 'stone_a', 1.2)):
        items.append([p, x, z, int(rg.integers(360)), s, 1.0])
    for i in items:                                            # the ones set by hand are only reported
        n = i[0][2:] if i[0].startswith('f:') else PRESETS[i[0]][0]
        k = hides(i[1], i[2], n, i[4], i[6] if len(i) > 6 else (0 if i[0].startswith('f:') else L[i[0]]['lean']), i[3])
        if k[0] > .31 or k[1] > .09:
            print('hides too much', i[:5], 'path %.2f clearing %.2f' % tuple(k))
    return items, feet, bush


def bloom():
    """The flowers of the friend: a loose wreath round the ring and small groups up to the hedge."""
    rg = np.random.default_rng(8)
    kinds = ['POSY_Pink', 'POSY_White', 'POSY_Gold', 'POSY_Pink', 'POSY_White', 'POSY_Sun']
    out = []
    n = 34
    for i in range(n):
        a = i / n * 2 * np.pi + rg.uniform(-.06, .06)
        r = 3.42 + rg.uniform(-.10, .16)
        out.append([kinds[i % 6], round(MID[0] + r * np.cos(a), 3), round(MID[1] + r * np.sin(a), 3), int(rg.integers(360)), round(rg.uniform(1.5, 2.0), 2)])
    for _ in range(4000):
        x, z = rg.uniform(ROOM[0] + .3, ROOM[2] - .3), rg.uniform(ROOM[1] + .15, ROOM[3] - .15)
        d, _a = way(np.array([x]), np.array([z]))
        if np.hypot(x - MID[0], z - MID[1]) < 3.7 or d[0] < 1.1 or any(np.hypot(x - q[1], z - q[2]) < .72 for q in out):
            continue
        out.append([kinds[rg.integers(6)], round(x, 3), round(z, 3), int(rg.integers(360)), round(rg.uniform(1.2, 1.8), 2)])
    return out


def tufts():
    """Short grass by hand: between the slabs and along the hedge. [x, z, turn, size, light]"""
    rg = np.random.default_rng(23)
    out = []
    P = rg.uniform((ROOM[0] - .3, ROOM[1] - .3), (ROOM[2] + .3, ROOM[3] + .3), (60000, 2)).astype(F32)
    x, z = P.T
    ring = np.full(len(x), -9, F32)
    k = np.hypot(x - MID[0], z - MID[1]) < 3.5
    ring[k] = stones.ring_field(x[k] - MID[0], z[k] - MID[1])[0]
    d, _a = way(x, z)
    c = room(x, z)
    q = fb(x, z, 1.3, 71)
    lone = fb(x, z, .8, 73)
    want = np.where((ring > -.12) & (ring < .015), .55 + 1.2 * q, np.where(c > -.75, .30 + 1.3 * q + .3 * step(-.75, -.1, c), np.where((lone > .16) & (ring < -.1), .10, 0)))
    want = np.where((d < .85) | (ring > .015), 0, want)
    taken = {}
    for i in np.flatnonzero(rg.random(len(x)) < want):
        cell = (int(x[i] / .085), int(z[i] / .085))
        if cell in taken:
            continue
        taken[cell] = 1
        out.append([round(float(x[i]), 3), round(float(z[i]), 3), int(rg.integers(360)), round(float(rg.uniform(.65, 1.05) * (1.0 if ring[i] < -.2 else .8)), 2), round(float(rg.uniform(.88, 1.24)), 2)])
    return out


# ------------------------------------------------------------------ the ground
def ground(feet, bush, size=1536):
    j, i = np.meshgrid(np.arange(size), np.arange(size), indexing='ij')
    x = ((i.ravel() + .5) / size - .5) * SPAN + CENTER[0]
    z = ((j.ravel() + .5) / size - .5) * SPAN + CENTER[1]
    x, z = x.astype(F32), z.astype(F32)
    d, a = way(x, z)
    c = room(x, z) + .30 * fb(x, z, .7, 13) + .12 * fb(x, z, 2.6, 15)
    wob = .13 * fb(x, z, 1.1, 3) + .07 * fb(x, z, 4.5, 5)
    end = step(sum(np.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(WAY[:-1], WAY[1:])), 20.9, a)      # the path runs out in the grass of the clearing
    e = HALF - (1 - end) * .75 - d + wob
    earth = step(-.10, .10, e) * (1 - .75 * (1 - end) * step(-.1, .25, fb(x, z, 3.0, 9)))
    soft = np.clip(step(-.45, .35, e) * (.35 + .65 * end), 0, 1)
    # how light the grass is: the clearing lies in the sun, the wood in the shade, with a few light places
    near = np.minimum(d - HALF, c)
    b = .20 + .22 * step(1.6, -.2, near) + .10 * step(.3, -1.0, c)
    b = b + .16 * step(.10, .42, fb(x, z, .33, 21)) * step(.5, 2.0, near)
    sx, sz = .79, .49                                          # a point one metre high throws its shade here
    dark = np.zeros(len(x), F32)
    foot = np.zeros(len(x), F32)
    rough = fb(x, z, 1.3, 31)

    def window(px, pz, r):
        """The part of the picture round a place: the rest does not change."""
        k = size / SPAN
        a, b = int((px - r - CENTER[0] + SPAN / 2) * k), int((px + r - CENTER[0] + SPAN / 2) * k) + 1
        e, g = int((pz - r - CENTER[1] + SPAN / 2) * k), int((pz + r - CENTER[1] + SPAN / 2) * k) + 1
        return slice(max(e, 0), max(g, 0)), slice(max(a, 0), max(b, 0))
    X, Z, RO, D, F = (v.reshape(size, size) for v in (x, z, rough, dark, foot))      # views: writing here writes into the long rows
    for (fx, fz, r) in feet:
        w = window(fx + .6, fz + .4, r * 1.6 + 1.6)
        q = np.hypot((X[w] - fx - 1.35 * sx) / (r * 1.15 + .35), (Z[w] - fz - 1.35 * sz) / (r * .95 + .25))
        D[w] = np.maximum(D[w], step(1.25, .25, q + .22 * RO[w]))
        F[w] = np.maximum(F[w], step(1.05, .30, np.hypot((X[w] - fx - .10) / .95, (Z[w] - fz - .05) / .72)))
    for q in bush:
        r = q[6]
        w = window(q[1], q[2], r * 1.5 + 1.0)
        k = np.hypot((X[w] - q[1] - .16) / (r + .22), (Z[w] - q[2] - .10) / (r * .75 + .20))
        D[w] = np.maximum(D[w], .75 * step(1.35, .6, k))
        F[w] = np.maximum(F[w], .75 * step(1.10, .55, k))
    b = b * (1 - dark * np.clip(.42 + .12 * step(-.3, 1.0, c), 0, 1))
    b = b * (1 + .16 * fb(x, z, .9, 41) + .09 * fb(x, z, 3.5, 43))
    ring = np.full(len(x), -9, F32)
    k = np.hypot(x - MID[0], z - MID[1]) < 3.5
    ring[k] = stones.ring_field(x[k] - MID[0], z[k] - MID[1])[0]
    foot = np.maximum(foot, .42 * step(-.16, -.02, ring) * (1 - step(.0, .05, ring)))
    for px, pz, r in ((26.66, 39.0, .52), (26.78, 42.15, .42)):
        k = np.hypot((x - px - .10) / (r + .15), (z - pz - .06) / (r * .8 + .12))
        foot = np.maximum(foot, step(1.2, .6, k))
        b = b * (1 - .3 * step(1.8, .8, k))
    earth = np.maximum(earth, step(.02, .07, ring))            # no blade grows out of the middle of a slab
    A = 1 - .72 * foot * (1 - .55 * earth)
    m = np.stack([earth, np.maximum(soft, 0), np.clip(b, .03, .95), A], 1)
    img = np.round(np.clip(m, 0, 1) * 255)
    img[:, 1] = np.minimum(np.round(img[:, 1] / 4) * 4, 255)                    # fewer steps, a smaller file
    img[:, 3] = np.round(img[:, 3] / 3) * 3
    Image.fromarray(img.astype(np.uint8).reshape(size, size, 4), 'RGBA').save(DATA + '/ground_mask.png', optimize=True)
    # hue and calm, and the tone of the earth, need less
    n = 512
    k = lambda v: v.reshape(size, size)[1::3, 1::3].ravel()
    x, z, dark, c, near, e = map(k, (x, z, dark, c, near, e))
    sun = np.clip(1 - dark, 0, 1)
    h = np.stack([.385 + .06 * sun + .07 * fb(x, z, .6, 51), np.clip(.16 + .14 * step(.2, -.8, c) + .30 * dark + .2 * fb(x, z, .8, 53), 0, 1), .53 - .04 * sun + .06 * fb(x, z, .7, 55)], 1)
    Image.fromarray((np.clip(h, 0, 1) * 255 + .5).astype(np.uint8).reshape(n, n, 3), 'RGB').save(DATA + '/turf_hue.png', optimize=True)
    s = .585 * (1 - .30 * dark) + .06 * fb(x, z, 1.0, 61) + .03 * fb(x, z, 4, 63) - .07 * step(.45, .0, e)
    Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8).reshape(n, n), 'L').save(DATA + '/sand_tone.png', optimize=True)


def presets():
    L = json.load(open(SRC + '/layout.json'))['items']
    out = {}
    for name, (asset, k) in PRESETS.items():
        it = [i for i in L if i['asset'] == asset and i['part'] is None][k]
        q = {a: it[a] for a in ('asset', 'scale', 'lean', 'tilt', 'tone', 'bark', 'light', 'wood', 'squash') if a in it}
        f = TONE.get(name, 1.0)
        q['tone'] = [round(v * f, 4) for v in q.get('tone', [1.0, 1.0, 1.0])]
        out[name] = q
    return out


def shaders():
    for f in ('plant.gdshader', 'plant.gdshaderinc'):
        shutil.copyfile(SRC + '/' + f, DATA + '/' + f)
    t = open(SRC + '/turf.gdshaderinc').read()
    open(DATA + '/turf.gdshaderinc', 'w').write(t)
    g = open(SRC + '/grass.gdshader').read().replace('res://turf.gdshaderinc', 'res://grove/turf.gdshaderinc')
    g = g.replace('varying vec3 tone;', '''uniform vec4 flat_room = vec4(0.0);                          // middle and half size of the clearing (x, z). Blades that stand in it are drawn as if they lay on the floor:
uniform float flat_high = 0.016;                             // above the ground and the slabs (0.012), below the marks of the game (0.02), so they never hide a mark or a foot
varying vec3 at;
varying float inside;
varying vec3 tone;''', 1)
    a = '	still = calm;'
    assert a in g
    g = g.replace(a, '	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;\n	vec2 far = abs(foot - flat_room.xy) - flat_room.zw;\n	inside = step(max(far.x, far.y), 0.25);\n' + a, 1)
    a = '	ROUGHNESS = 1.0;'
    assert a in g
    g = g.replace(a, a + '''
	DEPTH = FRAGCOORD.z;
	if (inside > 0.5) {
		vec3 way = PROJECTION_MATRIX[3][3] > 0.5 ? -INV_VIEW_MATRIX[2].xyz : normalize(at - CAMERA_POSITION_WORLD);      // the line of sight, also for a camera without perspective
		vec4 c = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + way * ((flat_high - at.y) / min(way.y, -0.05)), 1.0);
		DEPTH = c.z / c.w;
	}''', 1)
    open(DATA + '/grass.gdshader', 'w').write(g)
    s = open(SRC + '/ground.gdshader').read().replace('res://turf.gdshaderinc', 'res://grove/turf.gdshaderinc')
    # no slabs in this path: the lines about seams and slabs go out
    a, b = s.index('	vec2 w2 = wp.xz + 0.008'), s.index('	s *= 1.0 + 0.10 * (vn(wp.xz * 1.7')
    s = s[:a] + s[b:]
    a, b = s.index('// measured in the painting'), s.index('float stone(vec2 p)')
    s = s[:a] + s[b:]
    s = '\n'.join(l for l in s.split('\n') if not any(k in l for k in ('uniform vec2 tile ', 'seam_x[7]', 'seam_z[7]', 'seam_mid', 'tile_line', 'tile_tone', 'sign(sd)')))
    s = s.replace('worn slabs in the earth. No light is painted in: slabs, seams and the rough face of the stone bend the normal.', 'as in GAME-008 but without its slabs.')
    open(DATA + '/ground.gdshader', 'w').write(s)


def main():
    if '--stones' in sys.argv or not os.path.exists(DATA + '/stones.glb'):
        stones.build(DATA + '/stones.glb')
    L = presets()
    items, feet, bush = plant(L)
    ground(feet, bush)
    shaders()
    used = {i[0] for i in items}
    L = {k: v for k, v in L.items() if k in used}
    flowers = bloom()
    d = dict(mask=dict(center=CENTER, span=SPAN), room=[33.2, 40.8, 6.0, 4.0], presets=L, items=items, tufts=tufts(), shade=SHADE, bloom=flowers,
             stones=[['post_north', 26.66, 0, 39.0, 1.0, -8], ['post_south', 26.78, 0, 42.15, .76, 6], ['ring', MID[0], 0, MID[1], 1.0, 0]])
    with open(DATA + '/grove.json', 'w') as f:
        f.write(json.dumps(d, separators=(',', ':')))
    with open(OUT + '/free.json', 'w') as f:
        json.dump(FREE, f)
    assets = sorted({v['asset'] + '.glb' for v in L.values()} | {'posies.glb', 'grass_tuft.glb', 'grass_tall.glb'}) + ['gs001_basecolor.png', 'turf_basecolor.png', 'turf_normal.png']
    with open(OUT + '/files.txt', 'w') as f:
        for a in assets:
            f.write('gameplay/GAME-008/assets/%s -> res://assets/%s\n' % (a, a))
    size = sum(os.path.getsize('%s/assets/%s' % (SRC, a)) for a in assets)
    own = sum(os.path.getsize(os.path.join(DATA, a)) for a in os.listdir(DATA) if not a.endswith(('.import', '.uid')))
    print('copied %.2f MB, own %.2f MB, together %.2f MB' % (size / 1e6, own / 1e6, (size + own) / 1e6))
    count = {}
    for i in items:
        count[i[0]] = count.get(i[0], 0) + 1
    print(count, 'bloom', len(flowers), 'tufts', len(d['tufts']))
    print({a: os.path.getsize(os.path.join(DATA, a)) for a in sorted(os.listdir(DATA))})


if __name__ == '__main__':
    main()
