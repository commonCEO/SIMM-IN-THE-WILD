"""Leina L002 from L001. The rest pose, inverse binds, idle, talk and sockets are those of the original rig, byte for byte.
Changes to the mesh: the fused plant and watering can are cut off (both are separate props now), the holes are closed, the trouser leg behind
the can gets a new window of cloth, the hip pocket follows the hip and no longer the hand, the gloves get the painting's golden leather, the
pouch its green and the boots their brown, and two eyes with a blink are added.
Run: python3 build_leina_l002.py <leina_l001_game.glb> <out.glb> <leina_original_rig.glb>"""
import sys
from clay import *
from PIL import Image
import io
import eyes
import leina_parts as lp
from meshio import *

GLOVE = np.array([0.835, 0.590, 0.215])
POUCH = np.array([0.355, 0.375, 0.075])
BOOT = np.array([0.310, 0.205, 0.105])

j, b, node, prim, g0 = lp.load(sys.argv[1])
w, V, N, C, T = lp.welded(g0)
lab, names = lp.walk(V, N, C, T, lp.seeds_of(V, N, C))
L = {n: i for i, n in enumerate(names)}
# the roots under the fist belong to the plant
lab[(lab == L['arm_r']) & (V[:, 1] < 0.556) & (C[:, 0] > 1.18 * C[:, 1])] = L['roots']

# finger tips that the walk gave to the can, and pouch cloth that it gave to the glove
lab[(lab == L['can']) & (C[:, 1] > 1.02 * C[:, 0]) & (C[:, 1] > 1.25 * C[:, 2]) & (V[:, 0] < -0.2) & (V[:, 1] > 0.53)] = L['arm_l']
pq = V[:, [0, 2]] - [-0.150, 0.070]
lab[(lab == L['arm_l']) & (np.hypot(pq[:, 0], pq[:, 1]) < 0.064) & (V[:, 1] > 0.58) & (V[:, 1] < 0.70)] = L['body']

f = lab[T]
ctr = V[T].mean(1)
gone = np.isin(f, [L['plant'], L['roots'], L['can']]).any(1)
for a, c, lo, hi in (('arm_r', 'body', 0.0, 0.80), ('arm_l', 'body', 0.0, 0.80)):
    gone |= (f == L[a]).any(1) & (f == L[c]).any(1) & (ctr[:, 1] > lo) & (ctr[:, 1] < hi) & (np.abs(ctr[:, 0]) < 0.262)
# the leg where the can was fused: the damaged cloth goes in one clean window, unrolled round the middle of the leg
MID = np.array([-0.100, 0.010])                        # x and z of the middle of the leg
SPAN = 0.066                                           # metres per radian in the unrolled window


def unroll(P):
    d = P[:, [0, 2]] - MID
    return np.stack([np.arctan2(d[:, 1], -d[:, 0]) * SPAN, P[:, 1]], 1), np.hypot(d[:, 0], d[:, 1])


def rolled(q, r):
    a = q[:, 0] / SPAN
    return np.stack([MID[0] - r * np.cos(a), q[:, 1], MID[1] + r * np.sin(a)], 1)


LQ, LR = unroll(V)
cloth = (C[:, 0] > 0.45) & (C[:, 0] > 2.0 * C[:, 1]) & (C[:, 0] > 2.0 * C[:, 2])
leg = (lab == L['body']) & (V[:, 0] < -0.045) & (LR < 0.10)
box = lambda q, a: (q[:, 0] > (-46 - a) * np.pi / 180 * SPAN) & (q[:, 0] < (38 + a) * np.pi / 180 * SPAN) & (q[:, 1] > 0.286 - a * 0.0007) & (q[:, 1] < 0.522 + a * 0.0005)
win = leg & box(LQ, 0)
gone |= win[T].any(1)
rim = np.flatnonzero(leg & box(LQ, 24) & ~win & cloth)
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
LL = [lab[w]]                                          # which part every vertex belongs to
rep = np.zeros(len(V), int)
rep[w[FT.reshape(-1)]] = FT.reshape(-1)                # one file vertex for every welded place
nv, caps = len(g0['V']), []
rep_all = np.zeros(len(V), int)
rep_all[w] = np.arange(len(w))
rim = rim[rep[rim] > 0]
# a thin plate through the cloth round the window gives the missing shape
RQ, RR = LQ[rim], LR[rim]


def plate(a, b):
    d2 = ((a[:, None] - b[None]) ** 2).sum(2)
    return 0.5 * d2 * np.log(np.maximum(d2, 1e-12))


PT = np.linspace(0, len(rim) - 1, min(len(rim), 420)).astype(int)
PA = np.concatenate([np.ones((len(PT), 1)), RQ[PT]], 1)
PM = np.block([[plate(RQ[PT], RQ[PT]) + 2e-5 * np.eye(len(PT)), PA], [PA.T, np.zeros((3, 3))]])
SOL = np.linalg.solve(PM, np.concatenate([RR[PT], np.zeros(3)]))
radius = lambda q: plate(q, RQ[PT]) @ SOL[:-3] + SOL[-3] + q @ SOL[-2:]


def near_rim(q, values, power=3.0):
    k = 1.0 / np.maximum(np.linalg.norm(q[:, None] - RQ[None], axis=2), 1e-4) ** power
    return (k @ values) / k.sum(1, keepdims=True)


FW0 = np.zeros((len(rim), len(g0['names'])))
np.add.at(FW0, (np.repeat(np.arange(len(rim)), 4), g0['J'][rep[rim]].reshape(-1).astype(int)), g0['W'][rep[rim]].reshape(-1))
patch_ids = None


def new_cloth(ring):
    """Fills the window: rings that shrink towards its middle, shaped by the plate, tied to the bones like the cloth round it."""
    global nv, patch_ids
    P = V[ring]
    q0, _ = unroll(P)
    mid, n, k = np.array([-4 * np.pi / 180 * SPAN, 0.404]), len(ring), 9
    Q = [q0] + [q0 * (1 - s / (k + 1)) + mid * s / (k + 1) for s in range(1, k + 1)] + [mid[None]]
    q = np.concatenate(Q)
    r = radius(q)
    e = 1e-3
    a, dr, dy = q[:, 0] / SPAN, (radius(q + [e, 0]) - radius(q - [e, 0])) / (2 * e) * SPAN, (radius(q + [0, e]) - radius(q - [0, e])) / (2 * e)
    N_ = np.stack([-np.cos(a) - np.sin(a) * dr / r, -dy, np.sin(a) - np.cos(a) * dr / r], 1)
    N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
    X = rolled(q, r)
    X[:n] = P
    N_[:n] = N[ring]
    F_ = near_rim(q, FW0)
    o = np.argsort(-F_, axis=1)[:, :4]
    wt = np.take_along_axis(F_, o, 1)
    VV.append(X); NN.append(N_); UU.append(q); JJ.append(o.astype(g0['J'].dtype)); WW.append(wt / wt.sum(1, keepdims=True)); LL.append(np.full(len(q), L['body']))
    patch_ids = np.arange(nv, nv + len(q))
    F = []
    for s in range(k):
        for i in range(n):
            i1 = (i + 1) % n
            a_, b_, c_, d_ = nv + s * n + i, nv + s * n + i1, nv + (s + 1) * n + i, nv + (s + 1) * n + i1
            F += [[a_, b_, c_], [b_, d_, c_]]
    F += [[nv + k * n + i, nv + k * n + (i + 1) % n, nv + (k + 1) * n] for i in range(n)]
    nv += len(q)
    caps.append(np.array(F))
    print(f'  new cloth on the leg: border of {n} edges, {len(F)} triangles')


for ring in loops(WT):
    P = V[ring]
    if len(ring) > 30 and patch_ids is None and np.linalg.norm(unroll(P)[0].mean(0) - [-0.005, 0.404]) < 0.03 and P[:, 0].max() < 0:
        new_cloth(ring)
        continue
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
    if part == L['body'] and np.linalg.norm(c - [-0.185, 0.63, 0.06]) < 0.06:      # the pouch
        olive = pool[(C[pool, 0] < 1.5 * C[pool, 1]) & (C[pool, 2] < 0.55 * C[pool, 1])]
        pool = olive if len(olive) else pool
    pick = pool[np.argmin(np.abs(C[pool] - np.median(C[pool], 0)).sum(1))]
    flat_uv = g0['UV'][rep_all[pick]]
    k = 3 if n > 12 else 1
    ids = [src]
    base = nv
    for s in range(1, k + 1):
        t = s / (k + 1)
        Q = P * (1 - t) + c * t + nrm * r * dome_ * np.sin(t * np.pi / 2)
        q = np.array([eyes.unit(nrm * (0.3 + t) + eyes.unit(p - c) * (1 - t)) for p in P])
        VV.append(Q); NN.append(q); UU.append(np.repeat(flat_uv[None], n, 0)); JJ.append(g0['J'][src]); WW.append(g0['W'][src]); LL.append(np.full(n, part))
        ids.append(np.arange(nv, nv + n)); nv += n
    # the outer ring again with the flat colour, so no texture is dragged across the cap
    VV.append(P); NN.append(g0['N'][src]); UU.append(np.repeat(flat_uv[None], n, 0)); JJ.append(g0['J'][src]); WW.append(g0['W'][src]); LL.append(np.full(n, part))
    ids[0] = np.arange(nv, nv + n); nv += n
    VV.append((c + nrm * r * dome_)[None]); NN.append(nrm[None]); UU.append(flat_uv[None]); JJ.append(g0['J'][src[:1]]); WW.append(g0['W'][src[:1]]); LL.append(np.full(1, part))
    tip = nv; nv += 1
    F = []
    for a, d in zip(ids[:-1], ids[1:]):
        for i in range(n):
            i1 = (i + 1) % n
            F += [[a[i], a[i1], d[i]], [a[i1], d[i1], d[i]]]
    F += [[ids[-1][i], ids[-1][(i + 1) % n], tip] for i in range(n)]
    caps.append(np.array(F))
    print(f'  hole of {n:3d} edges, radius {r * 1000:4.0f} mm at', c.round(3), 'closed')
FV, FN, FU, FJ, FW, FL = [np.concatenate(x) for x in (VV, NN, UU, JJ, WW, LL)]
FT = np.concatenate([FT] + caps)
used = np.unique(FT)
m = np.full(len(FV), -1)
m[used] = np.arange(len(used))
patch = m[patch_ids]
FV, FN, FU, FJ, FW, FT = FV[used].astype(F32), FN[used].astype(F32), FU[used].astype(F32), FJ[used], FW[used].astype(F32), m[FT]
flab = FL[used]
# the window gets its own free place in the texture
def free_place(uvs, tris, want, n=1024, gap=5):
    used_ = np.zeros((n, n), bool)
    for q in uvs[tris] * n:
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, n)
        if (x1 - x0) * (y1 - y0) < 12:
            used_[y0:y1, x0:x1] = True
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (Y - q[0, 1]) * (q[2, 0] - q[0, 0])) / d
        v = ((Y - q[0, 1]) * (q[1, 0] - q[0, 0]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
        used_[y0:y1, x0:x1] |= (u > -0.2) & (v > -0.2) & (u + v < 1.2)
    I = np.pad(used_.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    for h in range(300, 20, -4):
        ww = int(np.ceil(h * want)) + 2 * gap
        hh = h + 2 * gap
        s = I[hh:, ww:] - I[:-hh, ww:] - I[hh:, :-ww] + I[:-hh, :-ww]
        at = np.argwhere(s == 0)
        if len(at):
            return (at[0][1] + gap) / n, (at[0][0] + gap) / n, h / n
    raise SystemExit('no free place in the texture')


lo, hi = FU[patch].min(0) - 0.004, FU[patch].max(0) + 0.004          # still in unrolled metres
own = np.zeros(len(FU), bool)
own[patch] = True
px, py, ph = free_place(FU, FT[~own[FT].any(1)], (hi[0] - lo[0]) / (hi[1] - lo[1]))
per = ph / (hi[1] - lo[1])
FU[patch] = np.stack([px + (FU[patch][:, 0] - lo[0]) * per, py + (hi[1] - FU[patch][:, 1]) * per], 1)
print(f'window painted at {px:.3f}, {py:.3f}, {(hi[0] - lo[0]) * per:.3f} x {ph:.3f} of the texture')

# pocket, trousers and shirt never follow the hands: move those weights to the leg or hip that is nearest
ix = {n: i for i, n in enumerate(g0['names'])}
full = np.zeros((len(FV), len(ix)))
np.add.at(full, (np.repeat(np.arange(len(FV)), 4), FJ.reshape(-1).astype(int)), FW.reshape(-1))
near_arm = lab == L['arm_r']
moved = 0
for side, hand in (('r', L['arm_r']), ('l', L['arm_l'])):
    s = flab == L['body']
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


def cover(tri, pad=0.08):
    """Texels that belong to these triangles."""
    out = np.zeros((H, W_), bool)
    for q in g0['UV'][tri] * [W_, H]:
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0)
        x1, y1 = np.ceil(q.max(0)).astype(int) + 2
        X, Y = np.meshgrid(np.arange(x0, min(x1, W_)) + 0.5, np.arange(y0, min(y1, H)) + 0.5)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-9:
            continue
        u = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (Y - q[0, 1]) * (q[2, 0] - q[0, 0])) / d
        v = ((Y - q[0, 1]) * (q[1, 0] - q[0, 0]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
        out[y0:min(y1, H), x0:min(x1, W_)] |= (u > -pad) & (v > -pad) & (u + v < 1 + pad)
    return out


skinlike = (C[:, 0] > 0.60) & (C[:, 2] > 0.36)
isglove = np.isin(lab, [L['arm_r'], L['arm_l']]) & (V[:, 1] < 0.80) & ~skinlike
mask = cover(g0['T'][isglove[T].all(1)])
lum = im @ [0.2126, 0.7152, 0.0722]
green = step(0.98, 1.06, im[..., 1] / np.maximum(im[..., 0], 1e-3)) * step(1.15, 1.45, im[..., 1] / np.maximum(im[..., 2], 1e-3))
notskin = 1 - step(0.50, 0.62, im[..., 0]) * step(0.30, 0.38, im[..., 2])
t = (mask * notskin)[..., None]
ref = np.median(lum[(mask * green) > 0.8])
new = np.clip(GLOVE * ((lum / ref) ** 0.80)[..., None] * (1 + 0.10 * (lum / ref - 1)[..., None] * [0, 1, 2]), 0, 1)
im = im * (1 - t) + new * t
print('glove texels', int((t > 0.5).sum()), 'of', H * W_)


# the pouch in the painting's green, its button stays; the boots in dark brown
def tint(im, mask, colour, power=0.85):
    lum = im @ [0.2126, 0.7152, 0.0722]
    ref = np.median(lum[mask > 0.8])
    new = np.clip(np.asarray(colour) * ((lum / ref) ** power)[..., None], 0, 1)
    return im * (1 - mask[..., None]) + new * mask[..., None]


tan = (C[:, 0] < 1.75 * C[:, 1]) & (C[:, 2] < 0.62 * C[:, 1]) & (C[:, 0] < 0.62)
bag = (lab == L['body']) & (np.hypot(pq[:, 0], pq[:, 1]) < 0.115) & (V[:, 1] > 0.53) & (V[:, 1] < 0.722) & (V[:, 0] < -0.075) & tan
q = im[..., 0] / np.maximum(im[..., 1], 1e-3)
im = tint(im, cover(g0['T'][bag[T].all(1)]) * step(1.85, 1.65, q), POUCH)
shoe = (lab == L['body']) & (V[:, 1] < 0.26) & (C[:, 0] < 0.62) & (C[:, 0] < 1.75 * C[:, 1])
im = tint(im, cover(g0['T'][shoe[T].all(1)]) * step(2.1, 1.8, q), BOOT)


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


def window(im, how):
    """The window's place in a picture. how: cloth = from the colours round it, mean = their middle, or a fixed colour."""
    h, w_ = im.shape[:2]
    g_ = 3 / 1024
    y0, y1, x0, x1 = int((py - g_) * h), int(np.ceil((py + ph + g_) * h)), int((px - g_) * w_), int(np.ceil((px + (hi[0] - lo[0]) * per + g_) * w_))
    uv = g0['UV'][rep[rim]] % 1.0
    near = im[np.minimum((uv[:, 1] * h).astype(int), h - 1), np.minimum((uv[:, 0] * w_).astype(int), w_ - 1)]
    out = im.copy()
    if isinstance(how, tuple):
        out[y0:y1, x0:x1] = how
    elif how == 'mean':
        out[y0:y1, x0:x1] = np.median(near, 0)
    else:
        st = max(1, (y1 - y0) // 160)
        X, Y = np.meshgrid(np.arange(x0, x1, st) + 0.5, np.arange(y0, y1, st) + 0.5)
        q = np.stack([lo[0] + (X / w_ - px) / per, hi[1] - (Y / h - py) / per], 2).reshape(-1, 2)
        k = near_rim(q, near, 3.0).reshape(X.shape + (3,))
        out[y0:y1, x0:x1] = np.asarray(Image.fromarray((np.clip(k, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.BICUBIC)) / 255.0
    return out


im = window(im, 'cloth')


def shrink(a, n=2048):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((n, n), Image.LANCZOS)) / 255.0


g = Glb()
g.j, g.b = json.loads(json.dumps(j)), bytearray(b)
mat = g.j['materials'][prim['material']]
base = mat['pbrMetallicRoughness']['baseColorTexture']['index']
for t_i, tex in enumerate(g.j['textures']):
    img = g.j['images'][tex['source']]
    a = im if t_i == base else np.asarray(Image.open(io.BytesIO(image(j, b, tex['source']))).convert('RGB')) / 255.0
    if t_i == mat.get('normalTexture', {}).get('index'):
        a = window(a, (0.5, 0.5, 1.0))
    elif t_i != base:
        a = window(a, 'mean')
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
