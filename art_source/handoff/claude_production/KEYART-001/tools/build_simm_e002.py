"""Simm E002: the eyes and the blink of E001, and the colours of the painting. Only the colour picture of G002 changes: every texel is
multiplied by a factor that depends on its material (told apart by colour and by its place on the body at rest) and on whether it lies on
a ridge or in a groove. No direction of light is painted in, because Simm walks and turns. Mesh, rig, weights and actions stay byte for byte.
Run: python3 build_simm_e002.py <simm_g002_game.glb> <out.glb>"""
import sys
import io
from PIL import Image
from clay import *
import eyes
import grade
from meshio import accessor, image, repack, weld

j, b = read_glb(sys.argv[1])
g = Glb()
g.j, g.b = json.loads(json.dumps(j)), bytearray(b)
mesh_node = next(i for i, n in enumerate(j['nodes']) if 'mesh' in n)
parent = next(i for i, n in enumerate(j['nodes']) if mesh_node in n.get('children', []))
joints = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]
prim = j['meshes'][j['nodes'][mesh_node]['mesh']]['primitives'][0]
tex = j['textures'][j['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
im = np.asarray(Image.open(io.BytesIO(image(j, b, tex))).convert('RGB')).astype(F32) / 255
V, N, U = (accessor(j, b, prim['attributes'][k]).astype(F32) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0'))
T = accessor(j, b, prim['indices']).reshape(-1, 3).astype(np.int64)


def ridges(V, N, T, turns=22, size=0.0045):
    """-1 in a groove, +1 on a ridge: how far a vertex stands out of the smoothed body."""
    w = weld(V)
    n = w.max() + 1
    p, q, k = np.zeros((n, 3)), np.zeros((n, 3)), np.bincount(w, minlength=n)[:, None]
    np.add.at(p, w, V)
    np.add.at(q, w, N)
    p, q = p / k, q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    e = w[np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])]
    e = np.unique(np.sort(e, 1), axis=0)
    e = np.concatenate([e, e[:, ::-1]])
    deg = np.maximum(np.bincount(e[:, 0], minlength=n), 1)[:, None]

    def mean(a):
        s = np.zeros_like(a)
        np.add.at(s, e[:, 0], a[e[:, 1]])
        return s / deg
    s = p.copy()
    for _ in range(turns):
        s = 0.4 * s + 0.6 * mean(s)
    h = ((p - s) * q).sum(1, keepdims=True)
    h = 0.5 * h + 0.5 * mean(h)
    return np.tanh(h[:, 0] / size)[w].astype(F32)


tid, bar = raster(U[T], T, im.shape[0])
on = tid >= 0
tri = T[np.maximum(tid, 0)]
P, M, R = ((a[tri] * bar[..., None]).sum(2) for a in (V, N, ridges(V, N, T)[:, None]))
R = R[..., 0]
x, y, z = P[..., 0], P[..., 1], P[..., 2]
hue, sat, val = grade.hsv(im)

cheek = step(0.50, 0.62, val) * step(0.090, 0.110, z) * step(0.90, 0.92, y) * step(1.06, 1.04, y) * step(0.19, 0.17, np.abs(x)) * step(0.060, 0.075, np.abs(x))
skin = np.maximum(grade.skin_mask(im), cheek)                                                     # the reddest texels of the cheeks are skin too
coat = grade.yellow_cloth(im) * (1 - skin)
rest = (1 - skin) * (1 - coat)
hair = rest * step(0.86, 0.90, y) * step(26, 22, hue)
boot = rest * step(0.200, 0.180, y)
cuff = rest * step(0.150, 0.165, y) * step(0.262, 0.248, y) * step(0.300, 0.340, val) * step(0.74, 0.66, sat)
boot = boot * (1 - cuff)
legs = rest * (1 - boot) * (1 - cuff) * step(0.445, 0.425, y) * step(0.66, 0.58, sat)
pack = rest * step(0.40, 0.44, y) * step(0.90, 0.86, y) * step(0.02, -0.03, z)
vest = rest * step(0.40, 0.44, y) * step(0.90, 0.86, y) * step(-0.03, 0.02, z) * (1 - pack)
strap = vest * step(0.070, 0.085, np.abs(x))
vest = vest - strap
hand = skin * step(0.60, 0.55, y)
face = skin * (1 - hand)
flush = face * step(0.050, 0.075, z) * step(0.86, 0.90, y) * step(0.19, 0.16, np.abs(x)) * step(0.42, 0.49, sat)
flush = flush * (1 - step(0.060, 0.045, np.abs(x)) * step(0.985, 0.970, y) * step(0.915, 0.930, y))  # the red of the cheeks, not ears and lips

# what each material is multiplied by, in linear light, and how much ridges and grooves show
TONE = dict(face=(face, (1.12, 0.80, 0.62), 0.06), hand=(hand, (0.82, 0.39, 0.29), 0.10), coat=(coat, (0.71, 0.395, 0.02), 0.20),
            hair=(hair, (0.44, 0.50, 0.62), 0.34), legs=(legs, (0.38, 0.41, 0.33), 0.22), cuff=(cuff, (0.33, 0.29, 0.25), 0.22),
            strap=(strap, (0.42, 0.38, 0.24), 0.22), boot=(boot, (0.33, 0.39, 0.40), 0.24), vest=(vest, (0.78, 1.04, 1.10), 0.16), pack=(pack, (0.30, 0.41, 0.38), 0.22))
even = np.median(im[on & (face > 0.9) & (sat < 0.46) & (z > 0.10)], axis=0)
lin = srgb_to_linear(grade.warm(im, 0.58 * flush, 0) + 0.58 * flush[..., None] * even)             # softer red cheeks than in G002
out, left = np.zeros_like(lin), np.ones(im.shape[:2], F32)
for name, (m, k, r) in TONE.items():
    out += lin * (m * np.exp(r * R))[..., None] * np.asarray(k, F32)
    left = left - m
    print(f'{name:5s} {int((on & (m > 0.5)).sum()):7d} texels')
out += lin * np.maximum(left, 0)[..., None]
cap = boot * step(0.30, 0.75, M[..., 1]) * step(0.02, 0.10, z) * step(0.045, 0.060, y)               # worn, lighter leather on top of the toes
out *= 1 + 1.6 * cap[..., None]
pic = dilate(linear_to_srgb(np.clip(out, 0, 1)).astype(F32), on.copy(), 12)
g.j['images'][tex]['bufferView'], g.j['images'][tex]['mimeType'] = g.view(png_bytes(pic, 94)), 'image/jpeg'

specs = [dict(c=(-0.0785, 1.0415, 0.1712), n=(-0.31, 0.05, 0.95), shift=0.004, a=0.0300, b=0.0385, h=0.0200, sink=0.0125, rest=0.965),
         dict(c=(0.0765, 1.0420, 0.1718), n=(0.28, 0.06, 0.95), shift=0.004, a=0.0300, b=0.0385, h=0.0200, sink=0.0125, rest=0.965)]


def ring(Q, lo, hi):
    """Points of the skin in a ring round one of the eyes, in sizes of the eye."""
    r = [np.hypot((Q[..., 0] - s['c'][0]) / s['a'], (Q[..., 1] - s['c'][1]) / s['b']) for s in specs]
    r = np.minimum(*r)
    return (r > lo) & (r < hi) & (Q[..., 2] > 0.10)


def around(Q):
    """Normals of the skin next to these points: the mean over 12 mm, without the painted eye itself."""
    k = np.flatnonzero(ring(V, 1.10, 1.75))
    w = np.exp(-(((np.asarray(Q, F32)[:, None] - V[k][None]) ** 2).sum(2)) / 0.012 ** 2) + 1e-12
    m = w @ N[k]
    return m / np.linalg.norm(m, axis=1, keepdims=True)


LID = np.median(pic[on & (face > 0.9) & ring(P, 1.12, 1.45)], axis=0)                               # the lids wear the skin that lies round the eyes
n = eyes.add(g, specs, joints.index('head'), 0, parent, 'simm', eyes.picture(wide=0.95, pupil=0.58, skin=tuple(LID)), around=around)
print('lids', np.round(LID, 3).tolist())
repack(g)                                                                                             # leaves out the old colour picture
g.save(sys.argv[2])

# the body mesh, the skin and every action must be the same bytes as in G002
j2, b2 = read_glb(sys.argv[2])
m2 = next(m for m in j2['meshes'] if m['name'] == j['meshes'][j['nodes'][mesh_node]['mesh']]['name'])['primitives'][0]
same = [(prim['indices'], m2['indices'])] + [(i, m2['attributes'][k]) for k, i in prim['attributes'].items()]
same += [(j['skins'][0]['inverseBindMatrices'], j2['skins'][0]['inverseBindMatrices'])]
for a0, a1 in zip(j['animations'], j2['animations']):
    assert a0['name'] == a1['name'] and a0['channels'] == a1['channels'], 'an action changed'
    same += [(s0[k], s1_[k]) for s0, s1_ in zip(a0['samplers'], a1['samplers']) for k in ('input', 'output')]
for i, k in same:
    assert accessor(j, b, i).tobytes() == accessor(j2, b2, k).tobytes(), ('changed', i)
assert [{k: v for k, v in n0.items() if k != 'children'} for n0 in j['nodes']] == [{k: v for k, v in n1.items() if k != 'children'} for n1 in j2['nodes'][:len(j['nodes'])]], 'a node changed'
print('simm e002:', n, 'triangles added,', len(same), 'arrays of G002 compared and equal,', len(b2), 'bytes')
