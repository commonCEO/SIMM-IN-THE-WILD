"""propfit.py scene.png painting.png [strength] [tent | boulder] : how light the painting shows cloth, poles, doorway and leaves of the tent, or stone, moss and blades of the boulder.

scene.png: the finished look without instruments (2048 x 1270). build_props.py leaves in cache/tent_seen.npz (boulder_seen.npz) which part lies at which pixel. For every part the mean colour of the scene is compared
with the mean colour of the painting on the same pixels: cloth and floor on a net of 10 or 12 pixels, a pole every 10 pixels along it, a leaf as a whole. The factors go into ivy_tent.json (moss_boulder.json). No pixel is copied."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
WHO = sys.argv[4] if len(sys.argv) > 4 else 'tent'
FILE = os.path.join(HERE, dict(tent='ivy_tent.json', boulder='moss_boulder.json')[WHO])
W = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
X0, Y0, X1, Y1 = dict(tent=(400, 360, 780, 680), boulder=(1180, 570, 1430, 760))[WHO]


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


scene, paint = (lin(Image.open(p).convert('RGB').crop((X0, Y0, X1, Y1))) for p in sys.argv[1:3])
D = np.load(os.path.join(HERE, '..', 'cache', WHO + '_seen.npz'))
see, T, what = D['see'], D['T'], D['what']
own, deep = np.full((Y1 - Y0, X1 - X0), -1), np.full((Y1 - Y0, X1 - X0), 1e9)
p = see[T]
for q, w in zip(p, what):
    a, b, c = q[:, :2] - [X0 + 0.5, Y0 + 0.5]
    n = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if abs(n) < 1e-9:
        continue
    lo, hi = np.maximum(np.ceil(np.min([a, b, c], 0)), 0).astype(int), np.minimum(np.floor(np.max([a, b, c], 0)), [X1 - X0 - 1, Y1 - Y0 - 1]).astype(int)
    if (hi < lo).any():
        continue
    x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
    u = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / n
    v = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / n
    m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
    z = q[0, 2] + u * (q[1, 2] - q[0, 2]) + v * (q[2, 2] - q[0, 2])
    m &= z < deep[y, x]
    deep[y[m], x[m]], own[y[m], x[m]] = z[m], w
names, leaves = [str(k) for k in D['names']], [str(k) for k in D['leaves']]
yy, xx = np.mgrid[Y0:Y1, X0:X1] + 0.5
J = json.load(open(FILE))


def inner(m):
    """The mask without its outermost pixel, if enough is left."""
    e = m.copy()
    for a in (0, 1):
        for s in (-1, 1):
            e &= np.roll(m, s, a)
    return e if e.sum() > 0.35 * m.sum() else m


def ratio(w, low=0.004):
    """painting to scene under the weights w, in linear light."""
    s, q = ((k * w[..., None]).sum((0, 1)) / w.sum() for k in (scene, paint))
    return (q + low) / (s + low), s, q


def net(key, m, step, grid=None, size=None):
    m = inner(m)
    if key in J and isinstance(J[key], str):
        x0, y0, s, nx, ny = J['grid']
        old = J[key]
    else:
        ys, xs = np.nonzero(m)
        k = J.get(key)
        if k:
            (x0, y0, s, nx, ny), old = k['grid'], k['v']
        else:
            x0, y0, s = int(xs.min() + X0), int(ys.min() + Y0), step
            nx, ny, old = int(np.ceil((xs.max() + X0 - x0) / s)) + 1, int(np.ceil((ys.max() + Y0 - y0) / s)) + 1, None
    g = (np.frombuffer(bytes.fromhex(old), np.uint8).reshape(ny, nx, 3).astype(float) - 128) / 48 if old else np.zeros((ny, nx, 3))
    add, sure = np.zeros_like(g), np.zeros((ny, nx))
    for i in range(ny):
        for j in range(nx):
            w = m * np.exp(-((xx - x0 - j * s) ** 2 + (yy - y0 - i * s) ** 2) / (0.55 * s) ** 2)
            sure[i, j] = w.sum()
            if w.sum() > 3:
                add[i, j] = np.log2(ratio(w)[0])
    for i, j in zip(*np.nonzero(sure <= 3)):                                          # outside the mask: as the nearest places inside
        d = np.exp(-((np.arange(ny)[:, None] - i) ** 2 + (np.arange(nx)[None] - j) ** 2) / 1.5) * (sure > 3) + 1e-9 * (sure > 3)
        add[i, j] = (add * d[..., None]).sum((0, 1)) / d.sum()
        g[i, j] = (g * d[..., None]).sum((0, 1)) / d.sum()
    v = np.clip(np.rint((g + W * np.clip(add, -1.5, 1.5)) * 48 + 128), 0, 255).astype(np.uint8).tobytes().hex()
    J[key] = v if isinstance(J.get(key), str) else dict(grid=[x0, y0, s, nx, ny], v=v)
    e = np.abs(add[sure > 3]).mean()
    print(f'{key:6s} {m.sum():6d} pixels, mean difference {e:.2f} stops')


if WHO == 'tent':
    net('flap', own == 100, 10)
    net('roof', own == 101, 10)
    net('skirt', own == 104, 12)
    net('floor', (own == names.index('floor')) & (yy < 634), 12)
    J.setdefault('poles', {})
    for k, (nm, part) in enumerate((('FR', 'front_right'), ('FL', 'front_left'), ('BR', 'back_right'), ('RI', 'ridge'), ('RA', 'rail'))):
        a = D['poles'][k]
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(a[1:] - a[:-1], axis=1))])
        n = max(3, int(round(run[-1] / 10)) + 1)
        m = own == names.index(part)
        e = inner(m)
        d = np.linalg.norm(np.stack([xx, yy], -1)[:, :, None] - a[None, None], axis=3)
        s = run[d.argmin(2)] / run[-1] * (n - 1)
        old = J['poles'].get(nm)
        g = (np.frombuffer(bytes.fromhex(old), np.uint8).reshape(n, 3).astype(float) - 128) / 48 if old else np.zeros((n, 3))
        add, sure = np.zeros((n, 3)), np.zeros(n)
        for i in range(n):
            w = e * np.exp(-((s - i) / 0.6) ** 2)
            sure[i] = w.sum()
            if w.sum() > 4:
                add[i] = np.log2(ratio(w)[0])
        ok = np.flatnonzero(sure > 4)
        for c in range(3):
            add[:, c] = np.interp(np.arange(n), ok, add[ok, c])
            g[:, c] = np.interp(np.arange(n), ok, g[ok, c])
        J['poles'][nm] = np.clip(np.rint((g + W * np.clip(add, -1.5, 1.5)) * 48 + 128), 0, 255).astype(np.uint8).tobytes().hex()
        print(nm, n, 'places, mean difference %.2f stops' % np.abs(add[ok]).mean())
else:
    net('rock', own == names.index('rock'), 7)
    net('moss', own == names.index('moss'), 7)
J.setdefault('gain', {})
far = []
for i, nm in enumerate(leaves):
    m = own == 200 + i
    if m.sum() < 12:
        continue
    r = ratio(inner(m).astype(float))[0]
    far.append(np.abs(np.log2(r)).mean())
    J['gain'][nm] = [round(float(v), 3) for v in np.clip(np.array(J['gain'].get(nm, [1, 1, 1])) * np.clip(r, 0.35, 2.8) ** W, 0.05, 8)]
print('leaves', len(far), 'mean difference %.2f stops' % np.mean(far))
if '--dry' not in sys.argv:
    json.dump(J, open(FILE, 'w'), separators=(',', ':'))
np.save(os.path.join(HERE, '..', 'cache', WHO + '_own.npy'), own)
