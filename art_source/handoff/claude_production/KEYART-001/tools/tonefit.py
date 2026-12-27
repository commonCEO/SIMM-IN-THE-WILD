"""How light the ground has to be so that the picture gets the brightness of the painting, on a coarse table of 40 by 26 fields.
usage: tonefit.py scene.png mask.png painting.png table.json [--sand|--hue] [--calm=calm.png[,shaded.png]] [--game] [--within=lowest,highest] [--yard=yard.json] [--show]
table.json is tone.json for the turf, with --sand sand.json for the bare earth, and with --hue hue.json: the hue of the turf (red and blue against green, in logarithm) and how calm
it is, because the painting shows its blades in some places and a smooth meadow in others. calm.png is the same scene without cast shadows (shadow:0):
where the two pictures differ, a person or a thing throws its shade, and the place does not count. shaded.png stands in for scene.png in that comparison.
--game fits the table of the playable scene, whose layout and ground mask lie in game/; --within keeps a table gentle.
yard.json is the border of the ground a player can walk on, in metres: from 0.3 to 1.2 m outside it the table gets its full range again.
scene.png and mask.png come from shot.sh (--plain --set=hud:0 and --set=hud:0,mask:1). Only places count where the mask shows ground and the ground
mask shows turf. The tables hold one number per field, no picture. Run layout.py afterwards, render again, repeat two or three times."""
import json
import math
import sys
import numpy as np
from PIL import Image, ImageFilter

scene, mask, painting, table = sys.argv[1:5]
SAND = '--sand' in sys.argv
HUE = '--hue' in sys.argv
CALM = [a[7:].split(',') for a in sys.argv if a.startswith('--calm=')]
WITHIN = [[float(v) for v in a[9:].split(',')] for a in sys.argv if a.startswith('--within=')]
YARD = [np.array(json.load(open(a[7:]))) for a in sys.argv if a.startswith('--yard=')]
BASE = '../game/' if '--game' in sys.argv else '../'
W, H = 2048, 1270
SOFT = 9                                                                 # pixels over which both pictures are smoothed
HUD = [(600, 1070, 1475, 1245), (0, 0, 520, 145), (1875, 15, 2048, 160)]     # tool bar, hearts and sun of the painting: no ground there


def load(path, blur=0):
    im = Image.open(path).convert('RGB').resize((W, H), Image.BOX)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im, float) / 255


def light(c):
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ [0.2126, 0.7152, 0.0722]


m = load(mask)
free = ~((m[..., 0] > 0.5) & (m[..., 1] < 0.25) & (m[..., 2] > 0.5))
free = np.asarray(Image.fromarray((free * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 127
L = json.load(open(BASE + 'layout.json'))
c = L['camera']
f = H / 2 / math.tan(math.radians(c['fov']) / 2)
t = math.radians(c['pitch'])
x, y = np.meshgrid(np.arange(W) + 0.5 - W / 2, H / 2 - np.arange(H) - 0.5)
down = f * math.sin(t) - y * math.cos(t)                                  # the ray through a pixel, for a camera that looks down by the pitch
ahead = f * math.cos(t) + y * math.sin(t)
far = c['pos'][1] / np.maximum(down, 1e-6)
gx, gz = c['pos'][0] + x * far, c['pos'][2] - ahead * far
g = np.asarray(Image.open(BASE + 'assets/ground_mask.png')).astype(float) / 255
n, (cx, cz), span = g.shape[0], L['mask']['center'], L['mask']['span']
u, v = ((gx - cx) / span + 0.5) * n, ((gz - cz) / span + 0.5) * n
ok = free & (u >= 0) & (v >= 0) & (u < n) & (v < n) & (down > 0)
g = g[np.clip(v, 0, n - 1).astype(int), np.clip(u, 0, n - 1).astype(int)]
q = load(painting, 3)
near_tree = (g[..., 3] > 0.35) & (q[..., 0] > 0.62 * q[..., 1]) & (q[..., 2] < 0.64 * q[..., 1])           # in the shade at the foot of a plant only where the painting has the colours of grass and earth too
ok &= (g[..., 0] > 0.95) & (g[..., 3] > 0.93) if SAND else (g[..., 0] < 0.05) & ((g[..., 3] > 0.93) | near_tree)
if CALM:
    lit = light(load(CALM[0][1] if len(CALM[0]) > 1 else scene, 2)) > 0.93 * light(load(CALM[0][0], 2))
    ok &= np.asarray(Image.fromarray((lit * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(15))) > 127
for x0, y0, x1, y1 in HUD:
    ok[y0:y1, x0:x1] = False
# where the painted shade holds, shadetable.py corrects the colour: the two may not answer the same fault twice
own = np.zeros(ok.shape, bool)
if '--game' not in sys.argv and '--all' not in sys.argv:
    s = np.asarray(Image.open(BASE + 'assets/ground_shade.png'))[..., 3]
    own = s[np.clip(v / n * s.shape[0], 0, s.shape[0] - 1).astype(int), np.clip(u / n * s.shape[1], 0, s.shape[1] - 1).astype(int)] > 60
    if not HUE:
        ok &= ~own
want = np.log(light(load(painting, SOFT)) + 0.004) - np.log(light(load(scene, SOFT)) + 0.004)
T = json.load(open(table))
T = {k: np.array(v) / 100 for k, v in T.items()} if HUE else np.array(T) / 100
R, C = (T['red'] if HUE else T).shape
yy, xx = np.nonzero(ok)
keep = np.random.default_rng(1).permutation(len(yy))[:60000]
yy, xx = yy[keep], xx[keep]
a, b = np.clip((yy + 0.5) / H * R - 0.5, 0, R - 1.001), np.clip((xx + 0.5) / W * C - 0.5, 0, C - 1.001)
i, j = a.astype(int), b.astype(int)
p, q = a - i, b - j
idx = np.stack([i * C + j, i * C + j + 1, (i + 1) * C + j, (i + 1) * C + j + 1], 1)
wt = np.stack([(1 - p) * (1 - q), (1 - p) * q, p * (1 - q), p * q], 1)
N = R * C
near = np.zeros((N, N))                                                  # neighbouring fields should change alike
for r in range(R):
    for s in range(C):
        for dr, ds in ((0, 1), (1, 0)):
            if r + dr < R and s + ds < C:
                k, l = r * C + s, (r + dr) * C + s + ds
                near[k, k] += 1
                near[l, l] += 1
                near[k, l] -= 1
                near[l, k] -= 1
unit = len(yy) / N


def fit(w, count=None):
    """The table that says at every place what w says there, as far as the neighbouring fields allow."""
    count = np.ones(len(w)) if count is None else count + 1e-3
    k = count
    for _ in range(6):                                                   # flowers, stones and fallen leaves are outliers and count little
        A = np.zeros((N, N))
        y0 = np.zeros(N)
        for e in range(4):
            np.add.at(y0, idx[:, e], k * wt[:, e] * w)
            for d in range(4):
                np.add.at(A, (idx[:, e], idx[:, d]), k * wt[:, e] * wt[:, d])
        z = np.linalg.solve(A + unit * (0.25 * near + 0.02 * np.eye(N)), y0)
        k = count / np.maximum(1, np.abs((z[idx] * wt).sum(1) - w) / 0.15)
    return z.reshape(R, C)


if HUE:
    line = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    d = np.log(line(load(painting, SOFT)) + 0.004) - np.log(line(load(scene, SOFT)) + 0.004)
    out = []
    for name, ch, step in (('red', 0, 1.5), ('blue', 2, 0.9)):           # the grade of the picture passes on about half of a change of red and all of one of blue
        w = np.clip(d[yy, xx, ch] - d[yy, xx, 1], -0.8, 0.8)
        T[name] = np.clip(T[name] + step * fit(w, 1.0 - own[yy, xx]), -0.5, 0.5)
        out.append('%s %+.3f, spread %.3f' % (name, w.mean(), np.sqrt((w ** 2).mean())))
    fine = [np.abs(np.log(load(p, 1.5) @ [0.3, 0.59, 0.11] + 0.03) - np.log(load(p, 3) @ [0.3, 0.59, 0.11] + 0.03))[yy, xx] for p in (painting, scene)]
    fine = [np.minimum(v, 3 * np.median(v)) for v in fine]               # grain of 2 to 3 pixels without flowers
    much = [np.bincount(idx.ravel(), (wt * v[:, None]).ravel(), N).reshape(R, C) for v in (*fine, np.ones(len(yy)))]
    much = [sum(np.roll(np.pad(v, 1), (dy, dx), (0, 1)) * g for dy, dx, g in ((0, 0, 4), (0, 1, 1), (0, -1, 1), (1, 0, 1), (-1, 0, 1)))[1:-1, 1:-1] for v in much]
    ratio = np.where(much[2] > 0.2 * unit, much[0] / np.maximum(much[1], 1e-9), 1)
    T['calm'] = 1 - np.clip((1 - T['calm']) * np.clip(ratio, 0.3, 1.7), 0.02, 1)
    out.append('grain painted %.4f mine %.4f, %d fields calmer than the turf picture' % (fine[0].mean(), fine[1].mean(), (T['calm'] > 0.05).sum()))
    print(f'{len(yy)} places, hue painted over mine:', '; '.join(out))
    if '--show' not in sys.argv:
        json.dump({k: np.round(v * 100, 1).tolist() for k, v in T.items()}, open(table, 'w'), separators=(',', ':'))
    sys.exit()
w = np.clip(want[yy, xx], -1.2, 1.2)
z = fit(w)
if SAND:
    new = np.clip(T * np.exp(1.5 * np.clip(z, -0.25, 0.25)), 0.35, 1.45)      # bright earth is pressed together by the film curve: half of a change arrives
else:
    new = np.clip(T * np.exp(0.8 * np.clip(z, -0.8, 0.8)), 0.06, 2.15)
if WITHIN:
    low = np.full(T.shape, WITHIN[0][0])
    if YARD:                                                             # how far outside the border the middle of each field lies
        r, s = (((np.arange(R) + 0.5) * H / R).astype(int)[:, None], ((np.arange(C) + 0.5) * W / C).astype(int)[None])
        q, a, away, inside = np.stack([gx[r, s], gz[r, s]], -1), YARD[0], np.full(T.shape, 9.0), np.zeros(T.shape, bool)
        for a0, a1 in zip(a, np.roll(a, -1, 0)):
            k = np.clip(((q - a0) @ (a1 - a0)) / ((a1 - a0) @ (a1 - a0)), 0, 1)
            away = np.minimum(away, np.linalg.norm(q - a0 - k[..., None] * (a1 - a0), axis=-1))
            if a0[1] != a1[1]:
                inside ^= ((a0[1] > q[..., 1]) != (a1[1] > q[..., 1])) & (q[..., 0] < (a1[0] - a0[0]) * (q[..., 1] - a0[1]) / (a1[1] - a0[1]) + a0[0])
        low += (0.06 - low) * np.clip((np.where(inside, 0, away) - 0.3) / 0.9, 0, 1)
    new = np.clip(new, low, WITHIN[0][1])
print(f'{len(yy)} places, brightness painted over mine: mean of the logarithm {w.mean():+.3f}, spread {np.sqrt((w ** 2).mean()):.3f}, largest change of the table {np.abs(new - T).max():.2f}')
if '--show' not in sys.argv:
    json.dump(np.round(new * 100, 1).tolist(), open(table, 'w'), separators=(',', ':'))
