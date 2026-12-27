"""Tones of the wood of the oaks after the painting (the table TONES in build_oak.py), without a new model for every step. S is the workshop's root, the painting lies in S/ref/painting.png.
trunkfit.py learn tree scene.png ids.png     : how the scene lights the wood that build_oak.py describes now. scene.png: the finished look, 2048 x 1270 (shot.sh with --set=hud:0),
                                               ids.png: the same view with --plain --set=ids:1, 1024 x 635. Written to ../cache/light_<tree>.npz
trunkfit.py fit tree [rounds] [--places=gap,reach] : sets the tones of the tree with that light. --places lays the spots anew, needed after a change of the shape: left and smith 12,7, front 14,8.5, low 12,7.5
trunkfit.py show tree out.png [x0,y0,x1,y1]  : the expected picture beside the painting, and the outline of the wood row by row
tree: left, smith, front, low. Then build the oak again."""
import os, re, sys, time
S = os.environ['S']; K = os.path.dirname(os.path.abspath(__file__))
PATHS = [os.path.abspath(a) if a.endswith('.png') else a for a in sys.argv]; os.chdir(K)
import numpy as np
from PIL import Image, ImageFilter
BOX = {'left': (96, 440, 372, 700), 'smith': (1340, 172, 1640, 396), 'front': (0, 930, 290, 1236), 'low': (670, 80, 850, 262)}
lin = lambda v: np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)
rgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)


def load(path, which):
    src = open(path).read()
    part = src[:src.index('# the painted balls')] + 'def unit(v):\n    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)\n\n' + src[src.index('UP = np.array('):src.index('FLAT = 0.98')] + src[src.index('# wood: limbs'):src.index('def make_wood():')] + src[src.index('# paint of the wood\n'):src.index('# leaves\n')]
    old = sys.argv; sys.argv = ['x', '/dev/null', '1', which]
    g = {'__name__': 'x', '__file__': 'build_oak.py'}
    exec(compile(part, 'wood', 'exec'), g); sys.argv = old
    return g


def cast(g, B, st):
    px, py = np.meshgrid(np.arange(B[0], B[2], st) + 0.5 * st, np.arange(B[1], B[3], st) + 0.5 * st)
    E, d0 = g['EYE_AT'], g['EYE'].F + (px.ravel()[:, None] - 1024) / g['EYE'].s * g['EYE'].R - (py.ravel()[:, None] - 635) / g['EYE'].s * g['EYE'].U
    D = d0 @ g['TILT']; D /= np.linalg.norm(D, axis=1, keepdims=True)
    f = g['trunk_f']; t = np.full(len(D), np.linalg.norm(E) - 2.4); live = np.arange(len(D)); hit = np.zeros(len(D), bool)
    for _ in range(110):
        P = (E + t[live, None] * D[live]).astype(np.float32)
        low = g['soil'](P) < 0
        v = np.where(low, 9.0, f(P))
        t[live] += np.clip(0.8 * np.where(low, 0, v), -0.01, 0.12)
        done = (np.abs(v) < 0.0012) & ~low
        hit[live[done]] = True
        live = live[~done & ~low & (t[live] < np.linalg.norm(E) + 3.0)]
        if not len(live): break
    P = (E + t[hit, None] * D[hit]).astype(np.float32)
    N = g['normals'](f, P, 0.004)
    ao = g['occlusion'](lambda Q: np.minimum(f(Q), g['soil'](Q)), P, N, reach=0.34, n=14, steps=4)
    return px.shape, hit, P, N, ao, np.stack([px.ravel(), py.ravel()], 1)[hit]


def feats(g, P, N, ao):
    h, o = P[:, 1], P - g['FOOT']
    return np.stack([np.ones(len(P)), N[:, 0], N[:, 1], N[:, 2], N[:, 0] ** 2, N[:, 1] ** 2, N[:, 0] * N[:, 1], np.log(ao + 0.1), h, h * h, o[:, 0], o[:, 2], np.maximum(0.2 - h, 0)], 1)


def blur(M, W, r):
    """Mean of M over a soft disc, where W counts (own version, floats)."""
    k = int(3 * r + 1); q = np.exp(-0.5 * (np.arange(-k, k + 1) / r) ** 2)
    def b(a):
        for ax in (0, 1):
            a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, k), q, 'valid'), ax, a)
        return a
    w = b(W.astype(float))
    return np.stack([b(M[..., i] * W) for i in range(M.shape[2])], 2) / np.maximum(w, 1e-6)[..., None], w / (q.sum() ** 2)


def texel(g, P, N, ao):
    return lin(np.clip(g['trunk_paint'](P, N), 0, 1) * (1 - 0.9 * (1 - ao[:, None]) * (1 - np.array([[0.55, 0.42, 0.34]]))))


def grid(p, B, st, shape):
    return lin(np.asarray(Image.open(p).convert('RGB').crop(B).resize((shape[1], shape[0]), Image.BOX)).astype(float) / 255)


def brown(p, B, st, shape):
    A = Image.open(p).convert('RGB')
    R, G, Bl = np.asarray(A).astype(float).transpose(2, 0, 1)
    m = ((R > 1.17 * G) | (R > 1.03 * G) & (R < 125) | (R > 0.99 * G) & (G > 1.9 * Bl) & (R < 105)) & (G > 1.12 * Bl)
    m = Image.fromarray((m * 255).astype(np.uint8))
    e = [np.asarray(m.filter(ImageFilter.MinFilter(k)).crop(B).resize((shape[1], shape[0]), Image.BOX)) > 200 for k in (3, 9)]
    return 0.06 * e[0] + 0.94 * e[1]                                          # the rim of the wood is mixed with what lies behind: it counts only where there is nothing else


sys.argv = PATHS
mode, which = sys.argv[1], sys.argv[2]
B, st = BOX[which], 1.5
if mode == 'learn':
    t0 = time.time()
    g = load('build_oak.py', which)
    shape, hit, P, N, ao, q = cast(g, B, st)
    c = np.zeros((*shape, 3)); c.reshape(-1, 3)[hit] = texel(g, P, N, ao)
    H = hit.reshape(shape)
    scene = grid(sys.argv[3], B, st, shape)
    ids = np.asarray(Image.open(sys.argv[4]).convert('RGB').resize((2048, 1270), Image.NEAREST).crop(B).resize((shape[1], shape[0]), Image.NEAREST)).astype(float)
    m = H & (np.abs(ids[..., 2] - 48) < 4)
    one = np.round(ids[..., 0]) * 256 + np.round(ids[..., 1]); v, n = np.unique(one[m], return_counts=True); m = m & (one == v[n.argmax()])                    # this tree and no other wood
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): m = m & np.roll(m, s, ax)
    a, w1 = blur(scene, m, 1.4); b, w2 = blur(c, m, 1.4)
    L = np.log((a + 0.0015) / (b + 0.0015))
    F = np.zeros((*shape, 13)); F.reshape(-1, 13)[hit] = feats(g, P, N, ao)
    X, Y = F[m], L[m]
    co = np.linalg.solve(X.T @ X + 1e-2 * np.eye(13) * len(X) * 1e-2, X.T @ Y)
    left_ = np.zeros((*shape, 3)); left_[m] = Y - X @ co
    r, w = blur(left_, m, 5.0)
    np.savez(f'../cache/light_{which}.npz', co=co, rest=np.where(w[..., None] > 0.02, r, 0) * np.clip(w / 0.25, 0, 1)[..., None], st=st, seen=m)
    print(which, 'light learnt', m.sum(), 'pixels, spread', np.std(Y, 0).round(2), 'left', np.std(left_[m], 0).round(2), 'after the map', np.std((left_ - r)[m], 0).round(2), round(time.time() - t0, 1), 's')
    sys.exit()

g = load('build_oak.py', which)
Q = np.load(f'../cache/light_{which}.npz')
shape, hit, P, N, ao, q = cast(g, B, st)
H = hit.reshape(shape)
light = np.exp(np.clip(feats(g, P, N, ao) @ Q['co'] + Q['rest'].reshape(-1, 3)[hit], -3, 2.5))


def picture():
    c = np.zeros((*shape, 3)); c.reshape(-1, 3)[hit] = texel(g, P, N, ao) * light
    return c


if mode == 'fit':
    goal, ok = grid(S + '/ref/painting.png', B, st, shape), brown(S + '/ref/painting.png', B, st, shape)
    if which == 'left':                                                            # here the painting has leaves with their shade, and the scene bare wood
        yy, xx = np.mgrid[:shape[0], :shape[1]] * st; w = np.exp(-(((xx + B[0] - 174) / 15) ** 2 + ((yy + B[1] - 484) / 18) ** 2) ** 2)[..., None]
        goal = np.maximum(goal, w * lin(np.array([0.205, 0.135, 0.050])))
    goal = np.maximum(goal, lin(np.array([0.150, 0.095, 0.040])))                             # the darkest places stay a warm brown, or they look like soot
    m = H * ok * (Q['seen'] if which == 'low' else 1)                                  # a figure stands before the low oak
    pl = next((a for a in sys.argv if a.startswith('--places')), None)
    r = g['WIDE'] / st * 0.42
    if pl:
        gap, wide = [float(v) for v in pl.split('=')[1].split(',')]
        r = wide / st * 0.55
        G2, w = blur(goal, m, r)
        M2, _ = blur(picture(), m, r)
        base, new = lin(np.clip(g['tones'](P, N), 0, 1)), []
        C = np.zeros((*shape, 3)); C.reshape(-1, 3)[hit] = base
        yy, xx = np.nonzero(m)
        w = blur(goal, m > 0, r)[1]
        for j, y in enumerate(np.arange(yy.min(), yy.max() + 1, gap * 0.87 / st)):
            for x in np.arange(xx.min() + (j % 2) * gap / 2 / st, xx.max() + 1, gap / st):
                a, b = min(int(round(y)), shape[0] - 1), min(int(round(x)), shape[1] - 1)
                if w[a, b] > 0.36 and (ok[a, b] > 0.5 or not (ok[max(a - 4, 0):a + 5, max(b - 4, 0):b + 5] > 0.5).any()): new.append((B[0] + (b + 0.5) * st, B[1] + (a + 0.5) * st, *rgb(np.clip(C[a, b], 1e-4, 1))))
        # the spots outside the box (limbs up in the crown) stay
        keep = [s for s in g['SPOTS'] if not (B[0] <= s[0] < B[2] and B[1] <= s[1] < B[3])]
        g['SPOTS'], g['WIDE'] = np.array(new + [list(s) for s in keep]), wide; g['SHEET'].clear()
    goal_, _ = blur(goal, m, r); w = blur(goal, m > 0, r)[1]
    for k in range(int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 5):
        g['SHEET'].clear(); mine_, _ = blur(picture(), m, r)
        A = g['SPOTS']; err = []
        for s in A:
            a, b = int((s[1] - B[1]) / st), int((s[0] - B[0]) / st)
            if 0 <= a < shape[0] and 0 <= b < shape[1] and w[a, b] > 0.15:
                err.append(255 * (rgb(mine_[a, b]) - rgb(goal_[a, b])))
                c = np.maximum(lin(s[2:]) * np.exp(np.clip(0.9 * np.log((goal_[a, b] + 0.0015) / (mine_[a, b] + 0.0015)), -1.6, 1.2)), lin(np.array([0.09, 0.055, 0.025])))
                s[2:] = rgb(c * min(1, lin(0.93) / c.max()))                                 # where the scene cannot be as light as the painting, the hue stays
        d = ((A[:, None, :2] - A[None, :, :2]) ** 2).sum(2) / (1.6 * g['WIDE']) ** 2
        n = np.exp(-0.5 * d); np.fill_diagonal(n, 0)
        A[:, 2:] = 0.93 * A[:, 2:] + 0.07 * n @ A[:, 2:] / n.sum(1)[:, None]                 # neighbours stay alike
        A[:, 3] = np.minimum(A[:, 3], 0.98 * A[:, 2]); A[:, 4] = np.minimum(A[:, 4], 0.90 * A[:, 3])                 # brown, or olive where moss grows
        err = np.array(err)
        print(which, 'round', k, len(A), 'spots, mean', err.mean(0).round(1), 'size', np.abs(err).mean(0).round(1), 'worst', np.abs(err).max(0).round(0))
    t = open('build_oak.py').read()
    t = re.sub("'%s': '[^']*'" % which, "'%s': '%s'" % (which, ' '.join('%d,%d,%02x%02x%02x' % (s[0], s[1], *(int(round(255 * v)) for v in s[2:])) for s in g['SPOTS'])), t)
    i = t.index('WIDE = {'); j = t.index('}', i)
    t = t[:i] + re.sub("'%s': [0-9.]+" % which, "'%s': %.1f" % (which, g['WIDE']), t[i:j]) + t[j:]
    open('build_oak.py', 'w').write(t)
if mode == 'show':
    b = [int(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else B
    c = picture(); back = grid(S + '/ref/painting.png', B, st, shape)
    c = np.where(H[..., None], c, back * 0.35)
    c, _ = blur(c, np.ones(shape), 1.1)
    im = Image.fromarray((np.clip(rgb(c), 0, 1) * 255).astype(np.uint8)).resize((B[2] - B[0], B[3] - B[1]), Image.BICUBIC).crop((b[0] - B[0], b[1] - B[1], b[2] - B[0], b[3] - B[1]))
    A = Image.open(S + '/ref/painting.png').convert('RGB').crop(b); z = 900 / (b[3] - b[1]); w, h = round((b[2] - b[0]) * z), 900
    o = Image.new('RGB', (2 * w + 8, h), (255, 0, 255)); o.paste(A.resize((w, h), 3), (0, 0)); o.paste(im.resize((w, h), 3), (w + 8, 0)); o.save(sys.argv[3])
    for y0 in np.arange(B[1] + 10, B[3], 20):
        e = np.flatnonzero(np.diff(np.concatenate([[0], H[int((y0 - B[1]) / st)].astype(int), [0]])))
        print(int(y0), [(int(B[0] + a * st), int(B[0] + b * st)) for a, b in zip(e[::2], e[1::2])], end='  ')
    print()
