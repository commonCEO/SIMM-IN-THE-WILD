"""edgefit.py start painting.png                     : first tables, read off the painting
edgefit.py scene.png ids.png painting.png [step]    : corrects them. Writes edge_light.json for build_edge.py.

scene.png: the finished look without instruments (2048 x 1270), ids.png: the same view with --plain --set=ids:1 (which model fills a pixel). For every field of a table the mean colour of the plant is compared
with the painting in linear light, the leaves (or the wood) get lighter, darker, yellower or greener by the ratio, and the nearest place in the palette of the plant is written down. Two numbers for every field,
as far out of focus as the painting. Where the instruments or another plant cover the painting the numbers of the fields around are carried on."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from build_edge import GROUPS, KIND, LEAF, ROW, WOOD, TABLE, own_palette, place_of, srgb_to_linear, linear_to_srgb

# box of the table in pixels of the painting, size of a field, and polygons in which the painting shows something else than this plant
LEVEL, HEARTS = [(15, 10), (143, 10), (143, 133), (15, 133)], [(178, 31), (490, 31), (503, 60), (503, 96), (488, 125), (180, 125), (165, 96), (165, 60)]
OAK_UL = [(60, 210), (60, 190), (82, 166), (110, 153), (150, 153), (172, 158), (178, 144), (205, 126), (232, 122), (300, 122), (300, 210)]
OAK_R = [(1330, -9), (1330, 130), (1232, 130), (1232, 96), (1248, 74), (1262, 52), (1288, 44), (1295, -9)]
OAK_L = [(556, 60), (556, 40), (590, 4), (700, 4), (700, 120), (612, 120), (606, 84), (572, 84)]
ROOT = [(160, 1090), (180, 1130), (200, 1146), (262, 1172), (262, 1200), (160, 1200)]
SPEC = dict(edge_bush=((62, -4, 292, 172), 5, [LEVEL, HEARTS, OAK_UL, [(84, 128), (172, 128), (172, 172), (84, 172)], [(150, 48), (164, 48), (170, 100), (146, 118), (142, 100)]]),
            edge_bush_paint=((80, 30, 196, 174), 5, [LEVEL, HEARTS, OAK_UL, [(80, 30), (196, 30), (196, 48), (80, 48)], [(139, 70), (160, 70), (160, 94), (139, 94)], [(164, 92), (200, 92), (200, 134), (178, 134), (164, 118)]]),
            edge_sapling=((362, -4, 566, 56), 5, [HEARTS, OAK_L]),
            edge_sapling_paint=((500, 44, 566, 168), 4, [HEARTS]),
            edge_shrub=((462, 74, 664, 176), 5, [HEARTS, OAK_L, [(516, 60), (526, 60), (548, 130), (552, 150), (540, 150), (528, 110)], [(520, 176), (520, 170), (600, 168), (600, 176)]]),
            edge_glade=((1144, -4, 1312, 74), 5, [OAK_R, [(1214, 76), (1214, 44), (1236, 18), (1262, 18), (1262, 76)], [(1186, 50), (1210, 50), (1210, 74), (1186, 74)]]),
            edge_rock_paint=((1184, 14, 1268, 100), 4, [OAK_R]),
            edge_mound=((1170, 78, 1240, 120), 4, [OAK_R, [(1160, 64), (1204, 64), (1204, 88), (1184, 94), (1160, 94)]]),
            edge_tuft=((164, 1086, 302, 1178), 5, [ROOT]))
# what may be behind the instruments: quiet leaves, a little darker than those around them
GUESS = dict(edge_bush=[([(15, 10), (88, 10), (88, 133), (15, 133)], (42, 52, 22)), ([(88, 10), (143, 10), (143, 133), (88, 133)], (74, 80, 28)), ([(178, 31), (240, 31), (240, 125), (180, 125), (165, 96), (165, 60)], (104, 110, 34)),
                        ([(240, 31), (300, 31), (300, 125), (240, 125)], (78, 88, 28))],
             edge_sapling=[([(362, 31), (490, 31), (503, 60), (362, 60)], (52, 64, 20))], edge_shrub=[([(460, 31), (490, 31), (503, 60), (503, 96), (488, 125), (460, 125)], (40, 54, 24))])
SPREAD = ([(0, 0), (2048, 0), (2048, 7), (0, 7)], [(0, 0), (8, 0), (8, 1270), (0, 1270)], [(0, 1259), (2048, 1259), (2048, 1270), (0, 1270)])                             # the painted frame


def with_guess(paint, name):
    im = Image.fromarray((np.clip(linear_to_srgb(paint), 0, 1) * 255 + 0.5).astype(np.uint8))
    m = Image.new('L', im.size, 0)
    for p, c in GUESS.get(name, ()):
        ImageDraw.Draw(im).polygon(p, fill=c)
        ImageDraw.Draw(m).polygon(p, fill=255)
    a, b = (np.asarray(q.filter(ImageFilter.GaussianBlur(6))).astype(float) / 255 for q in (im, m))
    m = np.asarray(m)[..., None] / 255 * b[..., None]
    return paint * (1 - m) + srgb_to_linear(a) * m


CALM = 0.4


def fields(spec, name):
    (x0, y0, x1, y1), cell, away = spec
    if name in GUESS:
        away = [p for p in away if p not in (LEVEL, HEARTS)]
    xs, ys = np.arange(x0, x1 + 1, cell), np.arange(y0, y1 + 1, cell)
    im = Image.new('L', (4096, 2600), 0)
    d = ImageDraw.Draw(im)
    for p in [*away, *SPREAD]:
        d.polygon([(2 * x, 2 * y + 40) for x, y in p], fill=255)
    X, Y = np.meshgrid(xs, ys)
    hid = np.asarray(im)[np.clip(2 * Y + 40, 0, 2599), np.clip(2 * X, 0, 4095)] > 0
    return xs, ys, ~(hid | (Y < 7)), 255 > np.asarray(im)[40:2580:2, 0:4096:2]


def carry(uv, known):
    """Fields that the painting hides take the numbers of those around."""
    uv, known = uv.copy(), known.copy()
    if known.all() or not known.any():
        return uv
    jj, ii = np.mgrid[0:known.shape[0], 0:known.shape[1]]
    kj, ki = jj[known], ii[known]
    for j, i in zip(jj[~known], ii[~known]):
        w = 1 / ((kj - j) ** 2 + (ki - i) ** 2 + 0.5) ** 1.5
        uv[:, j, i] = (uv[:, kj, ki] * w).sum(1) / w.sum()
    return uv


def pack(uv):
    b = np.clip((uv * 1000).round().astype(int), 0, 1000)
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    return [[''.join(d[v // 36] + d[v % 36] for v in row) for row in g] for g in b]


def unpack(t):
    return np.array([[int(r[i:i + 2], 36) for i in range(0, len(r), 2)] for r in t['u'] + t['v']], float).reshape(2, len(t['u']), -1) / 1000


def soft(a, s):
    k = np.exp(-0.5 * (np.arange(-3 * int(s + 1), 3 * int(s + 1) + 1) / s) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, len(k) // 2, 'edge'), k, 'valid'), ax, a)
    return a


MOST = dict(edge_rock_paint=0.0, edge_bush_paint=-0.33)          # the most blue against green (logarithm) of stone and bark: brown from every side


def directions(c, w, wood=False):
    """The nine numbers for own_palette(): how the colours c (linear light) of a plant change with the lightness, and the direction in which they spread most."""
    c = np.maximum(c, 0.0015)
    x, y = np.log(c @ [0.3, 0.6, 0.1]), np.log(c[:, [0, 2]] / c[:, 1:2])
    k, less = w / w.sum(), np.array([1.0, 0.15])                                              # blue is dark in all of them and counts less
    for _ in range(3):
        mx, my = (k * x).sum(), (k[:, None] * y).sum(0)
        s = np.clip((k[:, None] * (x - mx)[:, None] * (y - my)).sum(0) / ((k * (x - mx) ** 2).sum() + 0.02), [-0.20, 0.0 if wood else -0.12], [0.05 if wood else 0.20, 0.12])                   # wood and stone stay warm in the shade
        r = (y - my - s * (x - mx)[:, None]) * less
        val, vec = np.linalg.eigh((k[:, None, None] * r[:, :, None] * r[:, None, :]).sum(0) + 1e-5 * np.eye(2))
        d = vec[:, 1] * (1 if vec[0, 1] >= 0 else -1)
        far = np.linalg.norm(r, axis=1)                                                    # single fields that lie far off count less
        k = w * np.minimum(1, 2.0 * np.sqrt(val.sum()) / np.maximum(far, 1e-6))
        k = k / k.sum()
    p = np.sort(r @ d)
    lo, hi = np.interp([0.04, 0.96], (np.arange(len(x)) + 0.5) / len(x), np.sort(x))
    lo = max(lo, hi - 3.2)
    m = 0.5 * (p[int(0.02 * len(p))] + p[int(0.98 * len(p)) - 1])                            # the middle of the spread
    q = max(0.12, 0.5 * (p[int(0.98 * len(p)) - 1] - p[int(0.02 * len(p))]) * 1.05)
    d = d / less
    a = my + m * d - s * mx
    return [round(float(v), 4) for v in (a[0], s[0], a[1], s[1], d[0], d[1], q, lo, hi)]


def main():
    out = json.load(open(TABLE)) if os.path.exists(TABLE) else {}
    start = sys.argv[1] == 'start'
    paint = srgb_to_linear(np.asarray(Image.open(sys.argv[2 if start else 3]).convert('RGB')).astype(float) / 255)
    only = [a for a in sys.argv[3 if start else 4:] if a in SPEC]
    if not start:
        scene = srgb_to_linear(np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float) / 255)
        ids = np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((2048, 1270), Image.NEAREST)).astype(float)
        items = json.load(open('../layout.json'))['items']
        code = np.round((ids[..., 0] - 8) / 16) + 16 * np.round((ids[..., 1] - 8) / 16)
        clean = (np.abs(ids[..., 0] - 8 - 16 * np.round((ids[..., 0] - 8) / 16)) < 3) & (np.abs(ids[..., 1] - 8 - 16 * np.round((ids[..., 1] - 8) / 16)) < 3)
        step = float(next((a for a in sys.argv[4:] if a.replace('.', '').isdigit()), 0.8))
    for name, spec in SPEC.items():
        if only and name not in only:
            continue
        pal = own_palette(out[name]['pal']) if 'pal' in out.get(name, {}) else WOOD if name.endswith('_paint') else LEAF
        xs, ys, known, free = fields(spec, name)
        cell = spec[1]
        x0, y0, x1, y1 = max(xs[0] - 12, 0), max(ys[0] - 12, 0), min(xs[-1] + 13, 2048), min(ys[-1] + 13, 1270)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        target = with_guess(paint, name)
        P = target[y0:y1, x0:x1]
        gx, gy = np.exp(-0.5 * ((xx[0][:, None] - xs) / (0.55 * cell)) ** 2), np.exp(-0.5 * ((yy[:, 0][:, None] - ys) / (0.55 * cell)) ** 2)
        mean = lambda a, m: np.einsum('yx,yj,xi->ji', a * m, gy, gx)
        if start:
            m = free[y0:y1, x0:x1].astype(float)
            w = mean(np.ones_like(m), m)
            c = np.stack([mean(P[..., k], m) for k in range(3)], -1) / np.maximum(w, 1e-6)[..., None]
            known &= w > 2
            uv = place_of(linear_to_srgb(c.reshape(-1, 3)) * 255, pal).T.reshape(2, len(ys), len(xs))
        else:
            asset = name.replace('_paint', '')
            k = next(i for i, it in enumerate(items) if it['asset'] == asset) + 1
            mine = (code == k) & clean & (np.abs(ids[..., 2] - (48 if name.endswith('_paint') else 208)) < 4)
            m = (mine & free)[y0:y1, x0:x1].astype(float)
            w = mean(np.ones_like(m), m)
            S, Q = (np.stack([mean(a[y0:y1, x0:x1, c], m) for c in range(3)], -1) / np.maximum(w, 1e-6)[..., None] for a in (scene, target))
            seen = known & (w > 0.15 * cell * cell)
            uv = unpack(out[name])
            h, wide = pal.shape[:2]
            j, i = np.clip((uv[1] * h).astype(int), 0, h - 1), np.clip((uv[0] * wide).astype(int), 0, wide - 1)
            a = srgb_to_linear(pal[j, i])
            r = np.log(np.clip((Q + 0.003) / (S + 0.003), 0.3, 3.3))
            k = np.where(seen, np.minimum(w, cell * cell), 0) + 1e-6                          # the correction runs over smoothly from field to field
            calm = lambda q, s: np.stack([soft(q[..., c] * k, s) / soft(k, s) for c in range(3)], -1)
            q = np.log(np.maximum(a, 0.001))                                                 # the scene is out of focus: what is finer than that would only grow into specks
            a = np.clip(np.exp((1 - CALM) * q + CALM * calm(q, 1.1) + step * calm(r, 0.9)), 0.0, 1.2)
            known = seen
            nums = directions(a[seen], k[seen], name.endswith('_paint')) + ([MOST[name]] if name in MOST else [])
            pal = own_palette(nums)
            new = place_of(linear_to_srgb(a).reshape(-1, 3) * 255, pal, 1.0).T.reshape(2, len(ys), len(xs))
            light = np.median(Q[seen] / np.maximum(a[seen], 0.004), 0)
            uv = np.where(seen, new, uv)
            d = (np.abs(linear_to_srgb(S) - linear_to_srgb(Q)) * 255)[seen]
            print('%-20s %4d fields seen, mean difference red green blue %s, brightness painting %.0f scene %.0f' % (name, seen.sum(), d.mean(0).round(1), 255 * linear_to_srgb(Q)[seen].mean(), 255 * linear_to_srgb(S)[seen].mean()))
            known = seen
        uv = carry(uv, known)
        u, v = pack(uv)
        out[name] = dict(x=int(xs[0]), y=int(ys[0]), cell=cell, u=u, v=v)
        if not start:
            out[name].update(pal=nums, light=[round(float(v), 3) for v in np.clip(light, 0.25, 1.4)])
            print('    palette', nums, 'light', out[name]['light'])
    if not start and (not only or 'edge_flowers' in sys.argv[4:]):
        flowers(out, scene, paint, step)
    json.dump(out, open(TABLE, 'w'), indent=0, sort_keys=True)


def flowers(out, scene, paint, step):
    """One factor for every colour of every flower group: the mean of the painting over the mean of the scene at its blossoms and leaves."""
    yy, xx = np.mgrid[0:1270, 0:2048]
    f, now = out.setdefault('edge_flowers', {}), {}
    for g, (foot, heads, leaves) in GROUPS.items():
        spots = [(x, y, 0.7 * r, c) for x, y, r, c, z in heads]
        for x, y, x0, y0, w, c, z in leaves:
            X, Y = 0.7 * x + 0.3 * x0, 0.7 * y + 0.3 * y0
            if all(np.hypot(X - q[0], Y - q[1]) > q[2] + 3 for q in heads):
                spots.append((X, Y, 3.5, c))
        for x, y, r, c in spots:
            if x - r > 8 and y + r < 1259:
                m = (xx - x) ** 2 + (yy - y) ** 2 <= r * r
                now.setdefault(g + ' ' + c, []).append(np.log((paint[m].mean(0) + 0.002) / (scene[m].mean(0) + 0.002)))
        mean = {k: np.mean(v, 0) for k, v in now.items() if k.startswith(g + ' ')}
        both = np.mean(list(mean.values()), 0)
        for k in ROW:
            if k.startswith(g + ' '):
                r = np.exp(step * mean.get(k, both)) * f.get(k, [1, 1, 1])
                m, few = np.exp(np.log(r).mean()), 1.15 if k.split()[1] in ('dark', 'green', 'pale', 'lime', 'mint', 'moss', 'stem') else 1.35          # leaves stay green, blossoms keep their kind of colour
                r = m * np.clip(r / m, 1 / few, few)
                f[k] = [round(float(v), 3) for v in np.clip(r, 0.12, 2.5)]
        print(g, {k.split()[1]: np.exp(v).round(2).tolist() for k, v in mean.items()})


if __name__ == '__main__':
    main()
