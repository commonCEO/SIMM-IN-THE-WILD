"""Leina L002 from L001. The rest pose, inverse binds, idle, talk and sockets are those of the original rig, byte for byte.
Changes to the mesh: the fused plant and watering can are cut off (both are separate props now), the holes are closed, the hip pocket follows
the hip and no longer the hand, the gloves get the painting's golden leather, and two eyes with a blink are added.
Run: python3 build_leina_l002.py <leina_l001_game.glb> <out.glb> <leina_original_rig.glb>"""
import sys
from clay import *
from PIL import Image
import io
import eyes
import leina_parts as lp
from meshio import *

GLOVE = np.array([0.835, 0.590, 0.215])

j, b, node, prim, g0 = lp.load(sys.argv[1])
w, V, N, C, T = lp.welded(g0)
lab, names = lp.walk(V, N, C, T, lp.seeds_of(V, N, C))
L = {n: i for i, n in enumerate(names)}
# the roots under the fist belong to the plant
lab[(lab == L['arm_r']) & (V[:, 1] < 0.556) & (C[:, 0] > 1.18 * C[:, 1])] = L['roots']

f = lab[T]
ctr = V[T].mean(1)
gone = np.isin(f, [L['plant'], L['roots'], L['can']]).any(1)
for a, c, lo, hi in (('arm_r', 'body', 0.0, 0.80), ('arm_l', 'body', 0.0, 0.80)):
    gone |= (f == L[a]).any(1) & (f == L[c]).any(1) & (ctr[:, 1] > lo) & (ctr[:, 1] < hi) & (np.abs(ctr[:, 0]) < 0.262)
keep = ~gone
# drop crumbs
comp = components(T[keep], len(V))
size = np.bincount(comp[T[keep][:, 0]], minlength=len(V))
ok = np.zeros(len(T), bool)
ok[np.flatnonzero(keep)[size[comp[T[keep][:, 0]]] >= 200]] = True
keep = ok
print('triangles', len(T), '-> kept', keep.sum(), '; pieces', sorted(size[size > 0].tolist())[::-1][:8])

FT = g0['T'][keep]                                     # file triangles
WT = T[keep]
VV, NN, UU, JJ, WW = [g0['V']], [g0['N']], [g0['UV']], [g0['J']], [g0['W']]
rep = np.zeros(len(V), int)
rep[w[FT.reshape(-1)]] = FT.reshape(-1)                # one file vertex for every welded place
nv, caps, dirty = len(g0['V']), [], []
rep_all = np.zeros(len(V), int)
rep_all[w] = np.arange(len(w))
for ring in loops(WT):
    P = V[ring]
    c = P.mean(0)
    r = np.linalg.norm(P - c, axis=1).mean()
    nrm = np.zeros(3)
    for i in range(len(ring)):
        nrm += np.cross(P[i] - c, P[(i + 1) % len(ring)] - c)
    nrm /= max(np.linalg.norm(nrm), 1e-9)
    n = len(ring)
    src = rep[ring]
    # rings shrink towards a soft dome so the cap reads as leather or cloth, not as a flat plug
    # paint for the cap: the most usual colour of the same part close by
    part = np.bincount(lab[ring]).argmax()
    dome_ = 0.05 if part == L['body'] else 0.34        # cloth stays flat, a fist is round
    pool = np.flatnonzero((lab == part) & (np.linalg.norm(V - c, axis=1) < r + 0.07) & (C @ [1, 1, 1] > 0.45))
    if part == L['body'] and c[1] < 0.56:
        pool = pool[(C[pool, 0] > 0.55) & (C[pool, 0] > 2.0 * C[pool, 1]) & (C[pool, 0] > 2.6 * C[pool, 2])]
    pick = pool[np.argmin(np.abs(C[pool] - np.median(C[pool], 0)).sum(1))]
    flat_uv = g0['UV'][rep_all[pick]]
    if part == L['body'] and c[1] < 0.56:
        dirty.append((np.array(ring), flat_uv))
    k = 3 if n > 12 else 1
    ids = [src]
    base = nv
    for s in range(1, k + 1):
        t = s / (k + 1)
        Q = P * (1 - t) + c * t + nrm * r * dome_ * np.sin(t * np.pi / 2)
        q = np.array([eyes.unit(nrm * (0.3 + t) + eyes.unit(p - c) * (1 - t)) for p in P])
        VV.append(Q); NN.append(q); UU.append(np.repeat(flat_uv[None], n, 0)); JJ.append(g0['J'][src]); WW.append(g0['W'][src])
        ids.append(np.arange(nv, nv + n)); nv += n
    # the outer ring again with the flat colour, so no texture is dragged across the cap
    VV.append(P); NN.append(g0['N'][src]); UU.append(np.repeat(flat_uv[None], n, 0)); JJ.append(g0['J'][src]); WW.append(g0['W'][src])
    ids[0] = np.arange(nv, nv + n); nv += n
    VV.append((c + nrm * r * dome_)[None]); NN.append(nrm[None]); UU.append(flat_uv[None]); JJ.append(g0['J'][src[:1]]); WW.append(g0['W'][src[:1]])
    tip = nv; nv += 1
    F = []
    for a, d in zip(ids[:-1], ids[1:]):
        for i in range(n):
            i1 = (i + 1) % n
            F += [[a[i], a[i1], d[i]], [a[i1], d[i1], d[i]]]
    F += [[ids[-1][i], ids[-1][(i + 1) % n], tip] for i in range(n)]
    caps.append(np.array(F))
    print(f'  hole of {n:3d} edges, radius {r * 1000:4.0f} mm at', c.round(3), 'closed')
# trousers that were painted with the can's shadow and metal: the faces near the cut take the plain cloth colour
for ring, uv0 in dirty:
    near = np.zeros(len(V), bool)
    near[ring] = True
    for _ in range(7):
        q = near[WT].any(1)
        near[WT[q].reshape(-1)] = True
    q = near[WT].all(1) & (lab[WT] == L['body']).all(1)
    odd = ~((C[WT].mean(1)[:, 0] > 0.50) & (C[WT].mean(1)[:, 0] > 2.0 * C[WT].mean(1)[:, 1]) & (C[WT].mean(1)[:, 0] > 2.3 * C[WT].mean(1)[:, 2]))
    q &= odd
    ids = FT[q].reshape(-1)
    VV.append(g0['V'][ids]); NN.append(g0['N'][ids]); UU.append(np.repeat(uv0[None], len(ids), 0)); JJ.append(g0['J'][ids]); WW.append(g0['W'][ids])
    FT[q] = np.arange(nv, nv + len(ids)).reshape(-1, 3)
    nv += len(ids)
    print('  repainted', int(q.sum()), 'cloth faces round the cut')
FV, FN, FU, FJ, FW = [np.concatenate(x) for x in (VV, NN, UU, JJ, WW)]
FT = np.concatenate([FT] + caps)
used = np.unique(FT)
m = np.full(len(FV), -1)
m[used] = np.arange(len(used))
old = used[used < len(w)]
FV, FN, FU, FJ, FW, FT = FV[used].astype(F32), FN[used].astype(F32), FU[used].astype(F32), FJ[used], FW[used].astype(F32), m[FT]
flab = np.full(len(used), -1)
flab[used < len(w)] = lab[w[old]]

# pocket, trousers and shirt never follow the hands: move those weights to the leg or hip that is nearest
ix = {n: i for i, n in enumerate(g0['names'])}
full = np.zeros((len(FV), len(ix)))
np.add.at(full, (np.repeat(np.arange(len(FV)), 4), FJ.reshape(-1).astype(int)), FW.reshape(-1))
near_arm = lab == L['arm_r']
moved = 0
for side, hand in (('r', L['arm_r']), ('l', L['arm_l'])):
    s = (flab == L['body']) | (flab == -1)
    s &= (FV[:, 0] * (1 if side == 'r' else -1) > 0.05) & (FV[:, 1] < 0.72) & (np.abs(FV[:, 0]) < 0.242)
    wrong = full[:, [ix['hand_' + side], ix['forearm_' + side], ix['upper_arm_' + side]]].sum(1) * s
    t = step(0.66, 0.54, FV[:, 1])                     # up at the belt the hips lead, further down the thigh
    full[:, ix['thigh_' + side]] += wrong * t
    full[:, ix['hips']] += wrong * (1 - t)
    for q in ('hand_', 'forearm_', 'upper_arm_'):
        full[s, ix[q + side]] = 0
    moved += (wrong > 0.02).sum()
print('vertices whose hand weight went to the hip or leg:', int(moved))
o = np.argsort(-full, axis=1)[:, :4]
FW = np.take_along_axis(full, o, 1).astype(F32)
FW /= FW.sum(1, keepdims=True)
FJ = o.astype(np.uint8)

# texture: gloves in the painting's golden leather
im = g0['im']
H, W_, _ = im.shape
mask = np.zeros((H, W_), bool)
r_, g_, b_ = C.T
skinlike = (C[:, 0] > 0.60) & (C[:, 2] > 0.36)
isglove = np.isin(lab, [L['arm_r'], L['arm_l']]) & (V[:, 1] < 0.80) & ~skinlike
tri = g0['T'][isglove[T].all(1)]
uv = g0['UV'][tri] * [W_, H]
for q in uv:
    x0, y0 = np.floor(q.min(0)).astype(int) - 1
    x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    x0, y0 = max(x0, 0), max(y0, 0)
    X, Y = np.meshgrid(np.arange(x0, min(x1, W_)) + 0.5, np.arange(y0, min(y1, H)) + 0.5)
    d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
    if abs(d) < 1e-9:
        continue
    u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (Y - q[0, 1]) * (q[2, 0] - q[0, 0])) / d
    v = ((Y - q[0, 1]) * (q[1, 0] - q[0, 0]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
    pad = 0.08
    mask[y0:min(y1, H), x0:min(x1, W_)] |= (u > -pad) & (v > -pad) & (u + v < 1 + pad)
lum = im @ [0.2126, 0.7152, 0.0722]
green = step(0.98, 1.06, im[..., 1] / np.maximum(im[..., 0], 1e-3)) * step(1.15, 1.45, im[..., 1] / np.maximum(im[..., 2], 1e-3))
notskin = 1 - step(0.50, 0.62, im[..., 0]) * step(0.30, 0.38, im[..., 2])
t = (mask * notskin)[..., None]
ref = np.median(lum[(mask * green) > 0.8])
new = np.clip(GLOVE * ((lum / ref) ** 0.80)[..., None] * (1 + 0.10 * (lum / ref - 1)[..., None] * [0, 1, 2]), 0, 1)
im = im * (1 - t) + new * t
print('glove texels', int((t > 0.5).sum()), 'of', H * W_)


# warmer skin everywhere, lighter and more orange hair on the head
import grade
GAIN = np.array([1.12, 1.03, 0.80])
sk = grade.skin_mask(im)
hm = np.zeros((H, W_), bool)
top = np.flatnonzero((FV[FT][:, :, 1].mean(1) > 1.075))
uvp = FU[FT[top]] * [W_, H]
for q in uvp:
    x0, y0 = np.floor(q.min(0)).astype(int)
    x1, y1 = np.ceil(q.max(0)).astype(int) + 1
    hm[max(y0, 0):y1, max(x0, 0):x1] = True
hh, hs_, hv = grade.hsv(im)
hair = hm * (1 - sk) * step(4, 9, hh) * step(34, 28, hh) * step(0.45, 0.58, hs_)
im = grade.warm(im, sk, GAIN)
im = grade.warm(im, hair, (1.14, 1.24, 1.05))
print('skin texels', int((sk > 0.5).sum()), 'hair texels', int((hair > 0.5).sum()))


def shrink(a, n=2048):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((n, n), Image.LANCZOS)) / 255.0


g = Glb()
g.j, g.b = json.loads(json.dumps(j)), bytearray(b)
mat = g.j['materials'][prim['material']]
base = mat['pbrMetallicRoughness']['baseColorTexture']['index']
for t_i, tex in enumerate(g.j['textures']):
    img = g.j['images'][tex['source']]
    a = im if t_i == base else np.asarray(Image.open(io.BytesIO(image(j, b, tex['source']))).convert('RGB')) / 255.0
    n = 2048 if max(a.shape) >= 2048 else max(a.shape)
    img['bufferView'], img['mimeType'] = g.view(png_bytes(shrink(a, n), 93)), 'image/jpeg'
me = g.j['meshes'][node['mesh']]
N1 = FN / np.maximum(np.linalg.norm(FN, axis=1, keepdims=True), 1e-9)
me['primitives'] = [g.prim(FV, N1.astype(F32), FT, prim['material'], uv=FU, joints=FJ, weights=FW)]
me['primitives'][0]['material'] = prim['material']

mi = next(i for i, n in enumerate(g.j['nodes']) if 'mesh' in n)
parent = next(i for i, n in enumerate(g.j['nodes']) if mi in n.get('children', []))
bind = [(ix['jaw'], 0.94), (ix['head'], 0.06)]
S = dict(a=0.0232, b=0.0290, h=0.0165, sink=0.0095)
specs = [dict(c=(-0.0475, 1.2075, 0.1580), n=(-0.24, 0.02, 0.97), shift=0.020, **S), dict(c=(0.0580, 1.2075, 0.1580), n=(0.21, 0.02, 0.97), shift=0.020, **S)]
extra = eyes.add(g, specs, bind, node['skin'], parent, 'leina', eyes.picture(iris='4a2d14', glow='a06a2c', wide=0.90, pupil=0.54, skin=tuple(np.array((0.735, 0.49, 0.42)) * GAIN), lash='4a2413'))
exact_rig(g, *read_glb(sys.argv[3]))                   # L001 went through Blender, which changed the sixth decimal
repack(g)
g.save(sys.argv[2])
print('leina L002:', len(FT) + extra, 'triangles,', round(len(open(sys.argv[2], 'rb').read()) / 1e6, 1), 'MB')
