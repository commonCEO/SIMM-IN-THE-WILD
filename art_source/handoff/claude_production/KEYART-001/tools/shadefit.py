"""Fits soft shade patches (soles in layout.py) to the shade that the painting shows at the feet of a person.

    python3 shadefit.py scene.png painting.png x0,y0,x1,y1 "x,y x,y ...;x,y x,y ..." "px,py,w,h,turn,dark;..." [r,g,b]

scene.png: the part x0,y0,x1,y1 of the scene without any shade of this person. Second list: outlines of things that are left out. Third list: patches to
start with. It compares painting and scene on the ground and prints the patches and the colour of the full shade. r,g,b: how
strongly the grade of the picture shows a shade in each colour, measured with one drawn patch (1 = as on the ground)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from campose import Cam

cam = Cam(pitch=38.0, fov=22.0, ppm=192.0)
scene, painting, box, out, start = sys.argv[1:6]
gamma = np.array([float(q) for q in sys.argv[6].split(',')]) if len(sys.argv) > 6 else np.ones(3)
x0, y0, x1, y1 = map(int, box.split(','))
size = (x1 - x0, y1 - y0)
soft = lambda im: (np.asarray(im.filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255) ** 2.2
a = soft(Image.open(painting).convert('RGB').crop((x0, y0, x1, y1)))
b = soft(Image.open(scene).convert('RGB').resize(size, Image.LANCZOS))
m = Image.new('L', size, 255)
for p in out.split(';'):
    ImageDraw.Draw(m).polygon([(float(q.split(',')[0]) - x0, float(q.split(',')[1]) - y0) for q in p.split()], fill=0)
ys, xs = np.nonzero(np.asarray(m) > 0)
keep = (xs % 2 == 0) & (ys % 2 == 0)
ys, xs = ys[keep], xs[keep]
aim = np.log((a / b)[ys, xs])
# each pixel's place on the ground
r = np.stack([cam.F + (x + x0 + 0.5 - 1024) / cam.s * cam.R - (y + y0 + 0.5 - 635) / cam.s * cam.U for x, y in zip(xs, ys)])
G = (cam.C + r * (-cam.C[1] / r[:, 1])[:, None])[:, [0, 2]]
mpp = lambda px, py: float(np.linalg.norm(cam.ground(px + 1, py) - cam.ground(px, py)))
v = np.array([[float(q) for q in p.split(',')] for p in start.split(';')])
n = len(v)
scale = np.array([4, 4, 4, 4, 6, 0.1])                              # size of a step for each kind of number


def shade(v, tint, bright):
    k = np.ones((len(G), 3))
    for px, py, w, h, turn, dark in v:
        g = cam.ground(px, py)
        t = np.radians(turn)
        d = G - g[[0, 2]]
        u = d[:, 0] * np.cos(t) - d[:, 1] * np.sin(t)
        z = d[:, 0] * np.sin(t) + d[:, 1] * np.cos(t)
        s = mpp(px, py)
        q = np.clip((np.hypot(u / (w * s), z / (h * s / np.sin(np.radians(38)))) - 0.35) / 0.65, 0, 1)
        k *= 1 - (dark * (1 - q * q * (3 - 2 * q)))[:, None] * (1 - tint)
    return np.log(k) * gamma + bright


def unpack(p):
    w = v0 + p[:6 * n].reshape(n, 6) * scale
    w[:, 2:4] = np.maximum(w[:, 2:4], 3)
    w[:, 5] = np.clip(w[:, 5], 0.05, 0.95)
    return w, np.clip(np.array([0.13, 0.17, 0.22]) + p[6 * n:6 * n + 3] * 0.1, 0.02, 0.6), p[6 * n + 3:] * 0.05


def res(p):
    e = (shade(*unpack(p)) - aim)
    e = np.sign(e) * np.minimum(np.abs(e), 0.25)                    # joints and stains count little
    return np.concatenate([e.ravel(), p * 0.6])


v0 = v.copy()
p = np.zeros(6 * n + 6)
r0 = res(p)
lam = 1.0
print('before', round(float(np.abs(r0[:len(G) * 3]).mean()), 4), 'without shade', round(float(np.abs(aim).mean()), 4), 'places', len(G))
for _ in range(40):
    J = np.stack([(res(p + 1e-3 * e) - r0) / 1e-3 for e in np.eye(len(p))], 1)
    d = np.linalg.solve(J.T @ J + lam * np.eye(len(p)), -J.T @ r0)
    r1 = res(p + d)
    if r1 @ r1 < r0 @ r0:
        done = r0 @ r0 - r1 @ r1 < 1e-4
        p, r0, lam = p + d, r1, lam / 3
        if done:
            break
    else:
        lam *= 4
w, tint, bright = unpack(p)
print('after', round(float(np.abs(r0[:len(G) * 3]).mean()), 4), 'ground brighter by', np.exp(bright).round(3).tolist())
t = [round(float(q), 2) for q in tint]
print('soles(' + ', '.join('(%g, %g, %g, %g, %g, %.2f, %s)' % (*[round(float(q), 1) for q in k[:5]], k[5], t) for k in w) + ')')
