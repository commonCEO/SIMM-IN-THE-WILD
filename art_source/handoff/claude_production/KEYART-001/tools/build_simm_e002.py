"""Simm E002: the eyes and the blink of E001, and the colours of the painting. Only the colour picture of G002 changes: every texel is
multiplied by a factor that depends on its material (told apart by colour and by its place on the body at rest) and on whether it lies on
a ridge or in a groove. No direction of light is painted in, because Simm walks and turns. Mesh, rig, weights and actions stay byte for byte.
Run: python3 build_simm_e002.py <simm_g002_game.glb> <out.glb> [--shape]
Beside the GLB it writes <out>_key.png, the light of the key picture as a layer of its own, if touch_simm.json is there. --shape: the mesh as arrays for touch.py."""
import os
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
pic = linear_to_srgb(np.clip(out, 0, 1)).astype(F32)


# The face is cleaned in a picture of it from the front, 0.5 mm a cell: the colour noise of the generator goes, and brows, forehead lock and
# mouth get clean edges. Only colours change, the shape is that of G002.
def cells(Q):
    return np.clip(((1.160 - Q[..., 1]) / 0.0005).astype(int), 0, 599), np.clip(((Q[..., 0] + 0.170) / 0.0005).astype(int), 0, 679)


def front(sel, val, s):
    """The values of the chosen texels, smoothed over s metres in the picture from the front, read back for every texel, and how many there are."""
    A, r = np.zeros((600, 680, val.shape[-1] + 1)), int(3 * s / 0.0005)
    np.add.at(A, cells(P[sel]), np.concatenate([val[sel], np.ones((int(sel.sum()), 1), F32)], 1))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) * 0.0005 / s) ** 2)
    for ax in (0, 1):
        A = sum(w * np.roll(A, o, ax) for o, w in zip(range(-r, r + 1), k))
    return (A[..., :-1] / np.maximum(A[..., -1:], 1e-9))[cells(P)].astype(F32), A[..., -1][cells(P)]


ahead = on & (z > 0.10) & (M[..., 2] > 0.05) & (y > 0.885) & (y < 1.145) & (np.abs(x) < 0.160)
light = pic.max(-1)
groove = 0.9377 + 8.0 * x * x                                                                        # the deepest line of the mouth; the ridge of the lower lip lies 5.5 mm below
mouth = ahead & (np.abs(x) < 0.047) & (np.abs(y - groove + 0.002) < 0.0085)
clean = ahead & (light > 0.66) & (face > 0.9) & ~mouth
C = np.stack([x ** p * (y - 1.09) ** q for p in range(5) for q in range(5 - p)], -1)                    # the forehead without brows and hair
k = clean & (y > 1.052) & (z < 0.206)
for _ in range(4):
    high = z - C @ np.linalg.lstsq(C[k][::7], z[k][::7], rcond=None)[0]
    k &= np.abs(high) < 0.0016
box = on & (z > 0.10) & (M[..., 2] > -0.75) & (y > 1.066) & (y < 1.132) & (np.abs(x) > 0.034) & (np.abs(x) < 0.150)
brow = box & (light < 0.36) & (high > 0.002) & (high < 0.010)
even, some = front(clean, pic, 0.0022)
rim = box & ~brow & (front(brow, pic, 0.0020)[1] > 0.10) & (y < 1.108 + 1.85 * (x + 0.125))              # round the brows, not at the edge of the hair at the temple:
stands = np.where(some > 0.10, step(0.0002, 0.0016, high), high > 0.0009)[rim][:, None]                # brown where it stands out of the forehead, skin where it does not
tip = ahead & (high > 0.004) & (y > 1.095) & (x > 0.010) & (x < 0.036) & (light > 0.36)                 # the tip of the lock had the colour of the skin
calm = 0.75 * step(0.66, 0.74, light) * clean * step(0.10, 0.12, z) * step(0.05, 0.35, M[..., 2]) * step(0.885, 0.90, y) * step(0.160, 0.150, np.abs(x))
pic = lerp(pic, even, calm[..., None])
pic[rim] = lerp(even[rim], np.median(pic[brow], axis=0), stands)
pic[tip] = np.median(pic[ahead & (high > 0.012) & (y > 1.095) & (np.abs(x) < 0.04) & (light < 0.36)], axis=0)
pic[mouth] = front(clean, pic, 0.0050)[0][mouth]
thin = 0.45 + 0.55 * np.clip(1 - (x / 0.0385) ** 2, 0, 1) ** 0.6                                        # the smile: the groove and the upper side of the lower lip, round ends
line = np.hypot(np.maximum(np.abs(x) - 0.0365, 0), y - groove + 0.0021 * thin) - 0.0029 * thin
ends = np.hypot(np.abs(x) - 0.0372, y - 0.9490) - 0.0021
pic = lerp(pic, np.asarray(hexc('461608'), F32), (0.92 * ahead * step(0.0011, -0.0009, np.minimum(line, ends)))[..., None])
print('face cleaned:', *(f'{n} {int(m.sum())}' for n, m in dict(forehead=k, brow=brow, rim=rim, tip=tip).items()), 'texels')
pic = dilate(pic, on.copy(), 12)
g.j['images'][tex]['bufferView'], g.j['images'][tex]['mimeType'] = g.view(png_bytes(pic, 94)), 'image/jpeg'

specs = [dict(c=(-0.0785, 1.0415, 0.1712), n=(-0.31, 0.05, 0.95), shift=0.004, a=0.0300, b=0.0385, h=0.0200, sink=0.0125, rest=0.965),
         dict(c=(0.0765, 1.0420, 0.1718), n=(0.28, 0.06, 0.95), shift=0.004, a=0.0300, b=0.0385, h=0.0200, sink=0.0125, rest=0.965)]


def ring(Q, lo, hi):
    """Points of the skin in a ring round one of the eyes, in sizes of the eye."""
    r = [np.hypot((Q[..., 0] - s['c'][0]) / s['a'], (Q[..., 1] - s['c'][1]) / s['b']) for s in specs]
    r = np.minimum(*r)
    return (r > lo) & (r < hi) & (Q[..., 2] > 0.10)


def around(Q):
    """Normals for the points of the shut lids: where a lid leaves the skin that of the skin beside it, further in the mean of all sides. So no rim shows, wherever the light comes from."""
    k = np.flatnonzero((on & (face > 0.9) & ring(P, 0.95, 1.50)).ravel())[::7]
    p, m = P.reshape(-1, 3)[k], M.reshape(-1, 3)[k]
    w = 1 / (((np.asarray(Q, F32)[:, None] - p[None]) ** 2).sum(2) + 0.002 ** 2) ** 2
    m = w @ (m / np.linalg.norm(m, axis=1, keepdims=True))
    return m / np.linalg.norm(m, axis=1, keepdims=True)


LID = np.median(pic[on & (face > 0.9) & ring(P, 1.12, 1.45)], axis=0)                               # the lids wear the skin that lies round the eyes
n = eyes.add(g, specs, joints.index('head'), 0, parent, 'simm', eyes.picture(wide=1.04, pupil=0.58, skin=tuple(LID)), around=around, bulge=0.0)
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

# The light of the key picture, for the still stance of that picture only, as Leina and Bronkings have it: touch.py measures it in the painting for each
# material. It is a picture beside the model. Neither the GLB nor its textures know it.
PART = dict(head=face, hands=hand, jacket=coat, hair=hair, trousers=legs, cuffs=cuff, straps=strap, boots=boot, shirt=vest, pack=pack, hood=np.zeros_like(coat))


def give(where, to, *of):
    """For this light only: what the colours of G002 mistook for another material (folds of the sleeves, neck, gaps between the fingers) belongs to the part it lies on."""
    for n_ in of or [n_ for n_ in PART if n_ != to]:
        q_ = PART[n_] * where
        PART[n_], PART[to] = PART[n_] - q_, PART[to] + q_


SIDE, UP, FRONT = np.abs(P[..., 0]), P[..., 1], P[..., 2]                                            # metres at rest
give((SIDE > 0.19) & (UP > 0.515) & (UP < 0.80), 'jacket')
give((SIDE > 0.165) & (UP > 0.34) & (UP < 0.515), 'hands', 'head', 'straps', 'pack', 'boots', 'shirt', 'cuffs', 'hair')
give((SIDE < 0.085) & (UP > 0.785) & (UP < 0.885) & (FRONT > -0.02), 'head', 'shirt')
give((SIDE < 0.16) & (UP > 0.83) & (UP < 0.93), 'jacket', 'pack', 'straps')
give((UP > 0.84) & (UP < 0.93) & (np.hypot(P[..., 0], FRONT + 0.04) < 0.12), 'hood', 'jacket', 'pack', 'straps')           # the inside of the hood lies in the shade of the head
give(UP > 0.87, 'head', 'hands')
give((UP > 0.232) & (UP < 0.40), 'trousers', 'cuffs')
give((SIDE < 0.10) & (UP > 0.40) & (UP < 0.80) & (FRONT > 0), 'shirt', 'boots')
give((UP > 0.60) & (UP < 0.85) & (FRONT < -0.10), 'pack', 'boots')
PART['hands'] = PART['hands'] + np.clip(1 - sum(PART.values()), 0, 1) * ((SIDE > 0.185) & (UP > 0.34) & (UP < 0.515))     # the inner sides of the fingers had no part
SUM = sum(PART.values())                                                                             # every place takes the light once, also where two materials meet
PART = {n: m / np.where(SUM > 0.05, SUM, 1) for n, m in PART.items()}
if '--shape' in sys.argv:
    size = im.shape[0]
    at = np.clip((U * size).astype(int), 0, size - 1)
    own = np.argmax(np.stack([m[at[:, 1], at[:, 0]] for m in PART.values()], 1), 1)
    w, sure = weld(V), np.where(on[at[:, 1], at[:, 0]], 1.0, 0.01)                                      # a corner beside its island shows no colour of its own
    for _ in range(4):                                                                               # single specks of another colour belong to what lies round them
        near = np.zeros((w.max() + 1, len(PART)))
        for q in ((0, 1), (1, 2), (2, 0), (0, 0)):
            for r0, r1_ in (q, q[::-1]):
                np.add.at(near, (w[T[:, r0]], own[T[:, r1_]]), sure[T[:, r1_]])
        own, sure = np.argmax(near, 1)[w], np.ones(len(V))
    np.savez(sys.argv[2].replace('.glb', '_shape.npz'), V=V, T=T, part=own, names=np.array(list(PART)), J=accessor(j, b, prim['attributes']['JOINTS_0']),
             W=accessor(j, b, prim['attributes']['WEIGHTS_0']), bones=np.array(joints))
TOUCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'touch_simm.json')
if os.path.exists(TOUCH):
    key = PART['hood'][..., None] * np.full(3, -0.4, F32)                                             # set by hand: the painting shows hair where this model shows the inside of the hood
    for name, q in json.load(open(TOUCH)).items():
        k = on & (PART[name] > 0.01)
        key[k] += PART[name][k][:, None] * touches(q['at'], q['r'], q.get('lines', ()))(P[k], pic[k])
    print('light picture:', int((key[on] > 1.393).any(1).sum()), 'and', int((key[on] < -1.693).any(1).sum()), 'texels of', int(on.sum()), 'at the ends of its range')
    key = dilate((np.clip(key, -1.7, 1.4) + 1.7) / 3.1, on.copy(), 12)
    open(sys.argv[2].replace('.glb', '_key.png'), 'wb').write(png_bytes(key))
