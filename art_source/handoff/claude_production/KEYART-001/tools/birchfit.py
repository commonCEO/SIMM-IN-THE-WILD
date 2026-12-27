"""birchfit.py: the leaves of the birch, measured in the painting one by one. Run in this folder, in this order:

birchfit.py find painting.png             looks for the painted leaves and writes birch_leaves.json
birchfit.py outline painting.png          lets the leaves of the outline stand out as far as the softness of the finished picture takes away again
build_birch.py ../assets/birch.glb        builds the tree and leaves in cache/birch_net.npz which leaf fills which place of the picture
birchfit.py tone sharp.png painting.png   compares the tree with the painting leaf by leaf and corrects hue and light. sharp.png: shot.sh sharp.png 1040x880 --plain --set=hud:0 --crop=1390,670,1910,1110
                                          Build again after it. Three or four rounds are enough.

A row of birch_leaves.json is one leaf that the painting shows: middle in painted pixels, the way its tip points (degrees, 0 right, 90 down), length, width, how clearly it stands out,
1 when it hangs behind a branch, hue (0 olive green to 1 gold) and light (0 to 1), both places in the palette of build_birch.py, and how much lighter it gets towards its tip and towards
its left side. No pixel of the painting is kept.
The leaves are found by matching pursuit: the crown is taken as a sum of soft ovals, each lighter than a ring round it. The strongest comes first and is taken out of the picture before
the next is looked for. No two lie closer than leaves do that hang over each other like shingles. What stays free, the calm parts in the shade, is filled with leaves that hang down.
The finished picture is softer than the painting: at the birch it blurs by a disc of 5 pixels. Leaves side by side would melt into one lump, so the light ones must be lighter and the
dark ones darker than they are painted, just so much that they look like the painted ones after the blur. That is what the last step solves."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, 'birch_leaves.json')
X0, Y0, X1, Y1 = 1390, 670, 1910, 1110
GREY = np.array([0.30, 0.59, 0.11])
# outline of the crown, in pixels of the picture enlarged four times, corner at X0, Y0. Inside it the colour tells leaves from wood and from the dark gaps
OUTLINE = [(515, 330), (518, 290), (545, 250), (575, 224), (620, 222), (690, 218), (740, 190), (790, 196), (830, 232), (880, 268), (912, 300), (930, 350), (934, 400), (922, 440), (950, 440), (985, 425), (992, 390), (988, 345), (1000, 310), (996, 280),
           (1020, 255), (1062, 215), (1078, 185), (1110, 173), (1150, 185), (1180, 205), (1200, 195), (1200, 140), (1240, 95), (1290, 62), (1335, 28), (1380, 16), (1412, 38), (1428, 72), (1450, 58), (1490, 36), (1530, 42), (1562, 70), (1598, 76), (1614, 100),
           (1640, 128), (1652, 160), (1642, 200), (1622, 240), (1660, 238), (1704, 246), (1748, 268), (1786, 300), (1802, 350), (1816, 430), (1812, 482), (1782, 520), (1748, 556), (1716, 548), (1712, 600), (1722, 622), (1790, 618), (1826, 592), (1862, 594),
           (1890, 622), (1930, 622), (1958, 650), (1972, 690), (2006, 730), (2020, 800), (2012, 850), (1960, 888), (1910, 908), (1862, 940), (1834, 980), (1842, 1030), (1866, 1050), (1870, 1130), (1866, 1150), (1868, 1232), (1800, 1234), (1730, 1246),
           (1690, 1238), (1630, 1190), (1626, 1240), (1620, 1300), (1606, 1350), (1604, 1420), (1572, 1480), (1560, 1540), (1545, 1580), (1500, 1592), (1468, 1572), (1452, 1510), (1486, 1440), (1474, 1380), (1452, 1320), (1400, 1306), (1330, 1300), (1340, 1240),
           (1280, 1190), (1280, 1100), (1330, 1010), (1400, 940), (1200, 840), (1130, 900), (1062, 900), (1060, 960), (1036, 990), (990, 1034), (965, 1032), (940, 990), (930, 940), (860, 980), (840, 960), (850, 1080), (920, 1086), (1000, 1062), (1060, 1080),
           (1090, 1120), (1140, 1130), (1144, 1250), (1050, 1230), (1066, 1340), (1040, 1380), (1016, 1440), (1010, 1500), (980, 1518), (955, 1505), (944, 1450), (936, 1380), (900, 1330), (850, 1320), (836, 1200), (730, 1200), (734, 1262), (640, 1280), (600, 1290),
           (650, 1400), (620, 1440), (626, 1490), (648, 1540), (630, 1576), (600, 1574), (566, 1546), (556, 1600), (546, 1676), (500, 1676), (484, 1610), (450, 1560), (440, 1500), (446, 1420), (424, 1390), (440, 1330), (490, 1278), (560, 1270), (440, 1230), (420, 1240),
           (400, 1290), (370, 1300), (366, 1372), (330, 1374), (306, 1340), (292, 1256), (276, 1290), (276, 1370), (264, 1436), (240, 1420), (200, 1370), (196, 1330), (160, 1300), (162, 1240), (158, 1200), (130, 1190), (100, 1130), (92, 1070), (64, 1010), (64, 960),
           (84, 900), (120, 850), (134, 800), (160, 772), (215, 768), (236, 748), (280, 748), (316, 772), (352, 748), (330, 720), (290, 680), (272, 620), (280, 570), (300, 540), (312, 500), (350, 460), (380, 432), (440, 428), (500, 430), (540, 440), (556, 420), (540, 390), (516, 350)]
# pine needles that the colour alone would take for leaves
NEEDLES = [((1660, 236), (1704, 244), (1748, 268), (1790, 300), (1800, 340), (1786, 330), (1764, 306), (1730, 280), (1700, 256), (1672, 250), (1650, 262)),
           ((1960, 890), (2020, 850), (2030, 900), (1900, 960), (1850, 985), (1836, 980), (1862, 942), (1910, 910)), ((60, 1000), (66, 960), (70, 1000), (84, 1030), (100, 1080), (104, 1130), (130, 1190), (120, 1190), (80, 1080))]


def lin(v):
    return np.where(v <= 0.04045, v / 12.92, ((np.maximum(v, 0) + 0.055) / 1.055) ** 2.4)


def picture(path, blur=0.0):
    im = Image.open(path).convert('RGB')
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(float)[Y0:Y1, X0:X1]


def painted(a):
    """Where the painting shows leaves, and where it shows wood inside the crown."""
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = 0.2126 * R + 0.7152 * G + 0.0722 * B
    im = Image.new('L', ((X1 - X0) * 4, (Y1 - Y0) * 4))
    d = ImageDraw.Draw(im)
    d.polygon(OUTLINE, fill=255)
    for p in NEEDLES:
        d.polygon(p, fill=0)
    out = np.asarray(im.resize((X1 - X0, Y1 - Y0), Image.BOX)) > 127
    pale = (R > 225) & (G > 200)
    wood = (B > 0.50 * G) & (R > 1.02 * G) & (R < 244) & ~pale
    leaf = ((R > 0.80 * G) & (B < 0.62 * np.minimum(R, G)) & (L > 58)) | ((R > 205) & (G > 185))
    return leaf & out & ~wood, wood


def clumps():
    """The table of the clumps out of build_birch.py: top x, top y, half width, height, depth ... """
    t = open(os.path.join(HERE, 'build_birch.py')).read()
    ns = {}
    exec(t[t.index('CLUMPS = ['):t.index('# end of the clumps')], ns)
    return ns['CLUMPS']


def hanging(x, y, C):
    """The way a leaf hangs at this place: out from the top of its clump and down. Angle, 0 right, 90 down."""
    best, out = 9e9, np.pi / 2
    for c in C:
        cx, cy, w, h = c[:4]
        u, v = (x - cx) / w, (y - cy) / h
        far = np.hypot(u, max(1 - v, 0)) if v < 1 else max(abs(u), 0.6 + 0.4 * (y - cy) / (c[5] - cy)) if len(c) > 5 else abs(u) + 0.5 * (v - 1)
        far -= 0.25 * c[4]
        if far < best:
            best, out = far, np.arctan2(0.40 + 0.8 * np.clip(v, 0, 1.5), 0.95 * np.clip(u, -1.2, 1.2) * max(0.25, 1 - 0.75 * max(v - 0.9, 0)))
    return out


def ellipse(x, y, th, l, w, xg, yg):
    c, s = np.cos(th), np.sin(th)
    return np.hypot(((xg - x) * c + (yg - y) * s) / (l / 2), (-(xg - x) * s + (yg - y) * c) / (w / 2))


def find(painting):
    K = 2
    a = picture(painting)
    leaf, wood = painted(a)
    C = clumps()
    lum = a @ [0.35, 0.45, 0.20]                                                # blue counts more than for the eye: it tells the pale tips from the yellow
    up = lambda q, m=3: np.asarray(Image.fromarray(q.astype(np.float32)).resize((q.shape[1] * K, q.shape[0] * K), m)).astype(float)
    I = np.log(np.maximum(up(lum), 8) + 20)
    H, W = I.shape
    F = np.fft.rfft2
    fy, fx = np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W)[None]
    blur = lambda q, s: np.fft.irfft2(F(q) * np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2)), s=(H, W))
    m, tan = up(leaf.astype(float), 2) > 0.5, up(wood.astype(float), 2) > 0.5
    w = m.astype(float)
    near, has = blur(I * w, 6 * K) / np.maximum(blur(w, 6 * K), 1e-4), blur(w, 6 * K) > 2e-3
    J = np.where(m, I - near, np.where(tan, 0.0, -0.12)) * has
    yg, xg = np.mgrid[0:H, 0:W]
    hang = np.array([[hanging(X0 + (x + 0.5) / K, Y0 + (y + 0.5) / K, C) for x in range(0, W, 8)] for y in range(0, H, 8)])
    hang = np.kron(hang, np.ones((8, 8)))[:H, :W]
    N = 12 * K
    yy, xx = np.mgrid[-N:N + 1, -N:N + 1].astype(float)
    shapes, turns = [(12, 9), (14, 10), (16, 11)], np.arange(12) * np.pi / 12
    atoms, par = [], []
    for l, wd in shapes:
        for th in turns:
            r = ellipse(0, 0, th, l * K, wd * K, xx, yy)
            pos, ring = np.exp(-(r / 0.75) ** 2.4), np.exp(-((r - 1.25) / 0.26) ** 2)
            k = pos / pos.sum() - ring / ring.sum()
            atoms.append(k / np.sqrt((k * k).sum()))
            par.append((th, l, wd))
    atoms, n = np.array(atoms), len(par)
    FJ, R = F(J), np.zeros((n, H, W), np.float32)
    for i, k in enumerate(atoms):
        P = np.zeros((H, W))
        P[:2 * N + 1, :2 * N + 1] = k
        P = np.roll(P, (-N, -N), (0, 1))
        R[i] = np.fft.irfft2(FJ * np.conj(F(P)), s=(H, W)) * (108 / par[i][1] / par[i][2]) ** 0.22 * (0.78 + 0.22 * np.cos(par[i][0] - hang) ** 2)
    Z = 128
    FA = np.fft.rfft2(np.pad(atoms, ((0, 0), (0, Z - 2 * N - 1), (0, Z - 2 * N - 1))))
    deep = blur(w, 1.5 * K)
    shut = ~(m & (deep > 0.72))                                                 # the middle of a leaf lies inside the outline
    R[:, shut] = -9
    top, out = R.max(0), []
    while True:
        y, x = divmod(int(top.argmax()), W)
        v = top[y, x]
        if v < 0.25:
            break
        i = int(R[:, y, x].argmax())
        th, l, wd = par[i]
        out.append([X0 + (x + 0.5) / K, Y0 + (y + 0.5) / K, th, l, wd, atoms[i].max() * v])
        g = np.fft.fftshift(np.fft.irfft2(np.conj(FA[i])[None] * FA, s=(Z, Z)), (1, 2))
        ry, rx = np.arange(max(0, y - 2 * N), min(H, y + 2 * N + 1)), np.arange(max(0, x - 2 * N), min(W, x + 2 * N + 1))
        q = R[np.ix_(np.arange(n), ry, rx)] - (v * g[:, (Z // 2 - (ry - y)) % Z][:, :, (Z // 2 - (rx - x)) % Z]).astype(np.float32)
        q[:, ellipse(x, y, th, 1.40 * l * K, 1.72 * wd * K, rx[None], ry[:, None]) < 1] = -9
        q[:, shut[np.ix_(ry, rx)]] = -9
        R[np.ix_(np.arange(n), ry, rx)] = q
        top[np.ix_(ry, rx)] = q.max(0)
    clear = len(out)
    # the weak ones and the ones that fill calm parts hang the way of their clump
    for o in out:
        h = hang[min(H - 1, int((o[1] - Y0) * K)), min(W - 1, int((o[0] - X0) * K))]
        if np.cos(o[2] - h) < 0:
            o[2] += np.pi
        k = np.clip((o[5] - 0.03) / 0.06, 0.15, 1)
        t = np.arctan2(np.sin(o[2]) * k + np.sin(h) * (1 - k), np.cos(o[2]) * k + np.cos(h) * (1 - k))
        o[2] = float(t)
    px = lambda o: ((o[0] - X0) * K - 0.5, (o[1] - Y0) * K - 0.5, o[2], o[3] * K, o[4] * K)
    cov = np.full((H, W), 9.0)
    for o in out:
        cov = np.minimum(cov, ellipse(*px(o), xg, yg))
    luck = np.random.default_rng(5)
    room = m & (deep > 0.80)
    while True:
        q = np.where(room, cov, 0)
        y, x = divmod(int(q.argmax()), W)
        if q[y, x] < 1.36:
            break
        o = [X0 + (x + 0.5) / K, Y0 + (y + 0.5) / K, float(hang[y, x] + 0.30 * np.clip(luck.normal(), -1.5, 1.5)), 14, 10, 0.0]
        out.append(o)
        cov = np.minimum(cov, ellipse(*px(o), xg, yg))
    # a leaf that reaches over the outline moves inwards
    gy, gx = np.gradient(blur((m | tan).astype(float), 3 * K))
    rows = []
    for o in out:
        for k in range(24):
            e = ellipse(*px(o), xg, yg) < 1.0
            over = (e & ~m & ~tan).sum() / e.sum()
            if over < 0.12:
                break
            y, x = int(np.clip((o[1] - Y0) * K, 0, H - 1)), int(np.clip((o[0] - X0) * K, 0, W - 1))
            g = np.hypot(gx[y, x], gy[y, x])
            o[0] += 0.35 * gx[y, x] / max(g, 1e-6)
            o[1] += 0.35 * gy[y, x] / max(g, 1e-6)
            if k > 11:
                o[3], o[4] = max(o[3] * 0.985, 10.5), max(o[4] * 0.985, 7.8)
        e = ellipse(*px(o), xg, yg) < 0.9
        rows.append([round(o[0], 1), round(o[1], 1), round(float(np.degrees(o[2])) % 360, 0), round(o[3], 1), round(o[4], 1), round(float(o[5]), 3), int((e & tan).sum() > 0.10 * e.sum())])
    keep = []                                                                   # moved ones may now lie on each other
    for r in sorted(rows, key=lambda r: -r[5]):
        if all(ellipse(q[0], q[1], np.radians(q[2]), 1.0 * q[3], 1.25 * q[4], r[0], r[1]) > 1 for q in keep):
            keep.append(r)
    old = {}
    a1 = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(float)
    for r in keep:                                                              # first guess of hue and light
        c = around(a1, r, leaf)
        r += [round(float(np.clip((c[0] / max(c[1], 1) - 0.82) / 0.34, 0.05, 0.95)), 3), round(float(np.clip((c @ [0.35, 0.50, 0.15] / 235) ** 0.9, 0.05, 0.97)), 3), 0.0, 0.0]
    keep.sort(key=lambda r: (r[1], r[0]))
    save(keep)
    cov = np.full((H, W), 9.0)
    for r in keep:
        cov = np.minimum(cov, ellipse((r[0] - X0) * K - 0.5, (r[1] - Y0) * K - 0.5, np.radians(r[2]), r[3] * K, r[4] * K, xg, yg))
    print(len(keep), 'leaves,', sum(r[5] > 0.05 for r in keep), 'of them stand out clearly,', sum(r[6] for r in keep), 'behind a branch. They cover %.2f of the painted leaves and %.3f beside them' % ((cov < 1)[m].mean(), ((cov < 1) & ~m & ~tan).sum() / m.sum()))


def around(a, r, ok=None, share=0.62):
    """Mean colour of the middle of a leaf in a picture of the part X0 Y0 X1 Y1."""
    x, y, h = r[0] - X0 - 0.5, r[1] - Y0 - 0.5, 9
    x0, x1, y0, y1 = int(max(0, x - h)), int(min(X1 - X0, x + h + 1)), int(max(0, y - h)), int(min(Y1 - Y0, y + h + 1))
    yg, xg = np.mgrid[y0:y1, x0:x1]
    w = np.clip((share - ellipse(x, y, np.radians(r[2]), r[3], r[4], xg, yg)) * 5 + 0.5, 0, 1)
    if ok is not None and (w * ok[y0:y1, x0:x1]).sum() > 0.3 * w.sum():
        w = w * ok[y0:y1, x0:x1]
    return (a[y0:y1, x0:x1] * w[..., None]).sum((0, 1)) / max(w.sum(), 1e-6)


def save(rows):
    with open(TABLE, 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')


def soft(shape, r=5.0, s=1.8, k=1):
    """The softness of the finished picture at the birch: a disc of r pixels and a sigma of s, measured from a sharp and a finished picture of the same tree. k: squares to a pixel."""
    H, W = shape
    n = int(k * r + 3)
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    d = np.clip(k * r + 0.5 - np.hypot(x, y), 0, 1)
    D = np.zeros((H, W))
    D[:2 * n + 1, :2 * n + 1] = d / d.sum()
    f = np.exp(-2 * (np.pi * k * s) ** 2 * (np.fft.rfftfreq(W)[None] ** 2 + np.fft.fftfreq(H)[:, None] ** 2))
    return np.fft.rfft2(np.roll(D, (-n, -n), (0, 1))) * f


def matte(a, leaf, wood):
    """How much of a pixel at the border belongs to the leaves: where its colour stands between the leaves inside and what lies beside the crown. So the notches between single leaves show."""
    H, W = leaf.shape

    def g(m, s):
        return np.fft.irfft2(np.fft.rfft2(m) * np.exp(-2 * (np.pi * s) ** 2 * (np.fft.rfftfreq(W)[None] ** 2 + np.fft.fftfreq(H)[:, None] ** 2)), s=(H, W))

    big, L = g(leaf.astype(float), 3.0), np.log(a + 12)

    def mean(m):
        w = g(m.astype(float), 7)
        return np.stack([g(L[..., c] * m, 7) for c in range(3)], -1) / np.maximum(w, 1e-5)[..., None], w > 1e-3

    (F, f), (B, b) = mean((big > 0.90) & ~wood), mean((big < 0.06) & ~wood)
    d = F - B
    t = np.clip(((L - B) * d).sum(-1) / np.maximum((d * d).sum(-1), 0.02), 0, 1)
    return np.where(big > 0.97, 1, np.where(big < 0.03, 0, np.where(f & b, t, leaf))), (big > 0.02) & (big < 0.975)


def outline(painting):
    """Moves, stretches or drops the leaves at the border of the crown and of its gaps, until the blurred outline is the painted one."""
    a = picture(painting)
    leaf, wood = painted(a)
    H, W = leaf.shape
    rows = [r[:] for r in json.load(open(TABLE))]
    K = soft((H, W))
    want, edge = matte(a, leaf, wood)
    yg, xg = np.mgrid[0:H, 0:W]
    R = 16

    def stamp(r):
        x, y = r[0] - X0 - 0.5, r[1] - Y0 - 0.5
        x0, x1, y0, y1 = max(0, int(x) - R), min(W, int(x) + R + 1), max(0, int(y) - R), min(H, int(y) + R + 1)
        e = ellipse(x, y, np.radians(r[2]), r[3], r[4], xg[y0:y1, x0:x1], yg[y0:y1, x0:x1])
        return (slice(y0, y1), slice(x0, x1)), np.clip((1 - e) * 5 + 0.5, 0, 1)

    n = 9
    D = np.fft.irfft2(K, s=(H, W))
    core = np.roll(D, (n, n), (0, 1))[:2 * n + 1, :2 * n + 1]
    count = np.zeros((H, W))                                                    # how often a pixel is covered
    st = [stamp(r) for r in rows]
    for q, m in st:
        count[q] += m
    see = lambda c: np.minimum(c, 1)
    now = np.fft.irfft2(np.fft.rfft2(see(count)) * K, s=(H, W))
    near = np.fft.irfft2(np.fft.rfft2(leaf.astype(float)) * soft((H, W), 1.0, 5.0), s=(H, W))
    weigh = np.where(edge & ~wood, 1.0, 0.0)
    print('the outline is off by %.4f' % np.sqrt((weigh * (now - want) ** 2).sum() / weigh.sum()))
    gy, gx = np.gradient(near)
    alive, moved, dropped = np.ones(len(rows), bool), 0, 0

    def change(i, new):
        """How much better the picture gets when leaf i becomes new (None: goes away)."""
        q, m = st[i]
        x0, y0 = max(0, q[1].start - n - 5), max(0, q[0].start - n - 5)
        x1, y1 = min(W, q[1].stop + n + 5), min(H, q[0].stop + n + 5)
        big = (slice(y0, y1), slice(x0, x1))
        c = count[big].copy()
        old = see(c)
        c[q[0].start - y0:q[0].stop - y0, q[1].start - x0:q[1].stop - x0] -= m
        if new is not None:
            p, k = new
            if p[0].start < y0 or p[1].start < x0 or p[0].stop > y1 or p[1].stop > x1:
                return -1, None
            c[p[0].start - y0:p[0].stop - y0, p[1].start - x0:p[1].stop - x0] += k
        d = see(c) - old
        h, w = d.shape
        d = np.fft.irfft2(np.fft.rfft2(d, (h + 2 * n, w + 2 * n)) * np.fft.rfft2(core, (h + 2 * n, w + 2 * n)), s=(h + 2 * n, w + 2 * n))[n:n + h, n:n + w]
        e = now[big] - want[big]
        return (weigh[big] * (e ** 2 - (e + d) ** 2)).sum(), (big, d)

    for turn in range(8):
        done = 0
        for i in np.argsort([-r[5] for r in rows]):
            r = rows[i]
            x, y = int(np.clip(r[0] - X0, 0, W - 1)), int(np.clip(r[1] - Y0, 0, H - 1))
            if not alive[i] or r[6] or near[y, x] > 0.96:
                continue
            g = np.hypot(gx[y, x], gy[y, x]) + 1e-9
            ox, oy = -gx[y, x] / g, -gy[y, x] / g
            best = (0.03, None, None, None)
            tries = [[r[0] + k * ox + j * oy, r[1] + k * oy - j * ox, r[2], r[3], r[4]] for k in (-1, 0, 1) for j in (-1, 0, 1) if k or j]
            tries += [[r[0], r[1], r[2], min(r[3] * 1.07, 18), min(r[4] * 1.07, 13)], [r[0], r[1], r[2], max(r[3] * 0.94, 11.5), max(r[4] * 0.94, 8.5)]]
            for t in tries:
                p = stamp(t)
                v, d = change(i, p)
                if v > best[0]:
                    best = (v, p, d, t)
            if r[5] < 0.05:
                v, d = change(i, None)
                if v > max(best[0], 0.15):
                    best = (v, None, d, None)
            v, p, d, t = best
            if d is None:
                continue
            q, m = st[i]
            count[q] -= m
            now[d[0]] += d[1]
            done += 1
            if p is None:
                alive[i] = False
                dropped += 1
            else:
                count[p[0]] += p[1]
                st[i] = p
                r[0], r[1], r[3], r[4] = t[0], t[1], t[3], t[4]
        now = np.fft.irfft2(np.fft.rfft2(see(count)) * K, s=(H, W))
        print(done, 'changes, %d dropped, off by %.4f' % (dropped, np.sqrt((weigh * (now - want) ** 2).sum() / weigh.sum())))
        if done < 5:
            break
    rows = [[round(float(v), 1) for v in r[:5]] + r[5:] for r, k in zip(rows, alive) if k]
    save(rows)
    print(len(rows), 'leaves')


def tone(sharp, painting, step=1.0):
    """Hue and light of every leaf, so that the blurred tree looks like the painting."""
    rows = json.load(open(TABLE))
    net = np.load(os.path.join(HERE, '..', 'cache', 'birch_net.npz'))
    ids, back = net['ids'], net['back']                                         # which leaf fills a place, two places to a pixel, and how much of its light a leaf has in the mean, between the gaps
    pal = lin(np.asarray(net['pal']).astype(float) / 255)
    H, W = ids.shape
    s = Image.open(sharp).convert('RGB')
    s = lin(np.asarray(s if s.size == (W, H) else s.resize((W, H), Image.LANCZOS)).astype(float) / 255)
    p = lin(picture(painting) / 255)
    leaf, wood = painted(picture(painting))
    K = soft((H, W), k=2)
    n = len(rows)
    own = np.where(ids >= 0, ids, n)
    area = np.bincount(own.ravel(), minlength=n + 1)[:n]
    half = lambda q: q.reshape(H // 2, 2, W // 2, 2).mean((1, 3))
    double = lambda q: np.kron(q, np.ones((2, 2))) / 4
    F, I = np.fft.rfft2, lambda q: np.fft.irfft2(q, s=(H, W))
    # the picture as it is, against the painting
    now = np.stack([half(I(F(s[..., c]) * K)) for c in range(3)], -1)
    look = lambda q: np.where(q <= 0.0031308, q * 12.92, 1.055 * np.maximum(q, 1e-9) ** (1 / 2.4) - 0.055) * 255
    d = look(now[leaf]) - look(p[leaf])
    e = d @ GREY
    print('leaves: mean off by', d.mean(0).round(1), ' single places by %.1f of 255, painting spreads by %.1f, tree by %.1f' % (np.sqrt((e ** 2).mean()), (look(p[leaf]) @ GREY).std(), (look(now[leaf]) @ GREY).std()))
    # every leaf gets three numbers: its light, how it grows towards the tip and how it grows towards the left side
    R = np.array([r[:5] for r in rows] + [[0, 0, 0, 10, 10]], float)[own]
    yg, xg = np.mgrid[0:H, 0:W]
    dx, dy, th = X0 + (xg + 0.5) / 2 - R[..., 0], Y0 + (yg + 0.5) / 2 - R[..., 1], np.radians(R[..., 2])
    B = [np.ones((H, W)), np.clip((dx * np.cos(th) + dy * np.sin(th)) / R[..., 3] * 2, -1.2, 1.2), np.clip((dy * np.cos(th) - dx * np.sin(th)) / R[..., 4] * 2, -1.2, 1.2)]
    gain = np.ones((n, 2, 3))
    for c in range(2):
        w = leaf * (p[..., c] + 0.03) ** -0.55                                  # as the eye sees it: the same step in the shade counts more
        w2 = (w / w[leaf].mean()) ** 2
        rest = half(I(F(np.where(ids >= 0, 0, s[..., c])) * K))
        mine = np.where(ids >= 0, s[..., c], 0)
        t = p[..., c] - rest
        forth = lambda g: half(I(F(mine * sum(np.append(g[k * n:(k + 1) * n], 0)[own] * B[k] for k in range(3))) * K))

        def backw(q):
            q = mine * I(F(double(q)) * np.conj(K))
            return np.concatenate([np.bincount(own.ravel(), (q * b).ravel(), n + 1)[:n] for b in B])

        mean = np.bincount(own.ravel(), mine.ravel(), n + 1)[:n] / np.maximum(area, 1)
        x = np.tile(np.where(area > 0, 0.25 / np.maximum(mean, 1e-3), 1), 3)     # in units in which all leaves are alike
        hold = np.tile(0.018 * np.maximum(area, 1) / 4 * 0.0625, 3)
        start = np.concatenate([np.ones(n), np.zeros(2 * n)]) / x
        least, most = np.concatenate([np.full(n, 0.10), np.full(2 * n, -0.6)]) / x, np.concatenate([np.full(n, 6.0), np.full(2 * n, 0.6)]) / x
        z, y, q = start, start, 1.0
        v = np.random.default_rng(1).random(3 * n)
        for _ in range(12):
            v = x * backw(w2 * forth(x * v)) + hold * v
            L = np.linalg.norm(v)
            v = v / L
        for _ in range(150):
            grad = x * backw(w2 * (forth(x * y) - t)) + hold * (y - start)
            new = np.clip(y - grad / L / 1.05, least, most)
            q1 = (1 + np.sqrt(1 + 4 * q * q)) / 2
            y = new + (q - 1) / q1 * (new - z)
            z, q = new, q1
        gain[:, c] = (z * x).reshape(3, n).T
        r = look(np.maximum(forth(z * x) + rest, 0))[leaf] - look(p[..., c])[leaf]
        print('red green'.split()[c], 'can come to %.1f of 255' % np.sqrt((r ** 2).mean()))
    turn = (gain[:, :, 1:] / gain[:, :, :1]) @ np.eye(2)                          # per leaf and colour: the slopes against its own light
    turn = 0.4 * turn[:, 0] + 0.6 * turn[:, 1]
    gain = gain[:, :, 0]
    # behind a branch or before it: what does the painting show where the leaf lies on the wood of the tree?
    yg, xg = np.mgrid[0:H // 2, 0:W // 2]
    bark = half(net['wood'].astype(float)) > 0.5
    pale = wood.copy()
    for ax, k in ((0, 1), (0, -1), (1, 1), (1, -1)):
        pale |= np.roll(wood, k, ax)
    for r in rows:
        o = ellipse(r[0] - X0 - 0.5, r[1] - Y0 - 0.5, np.radians(r[2]), 1.1 * r[3], 1.1 * r[4], xg, yg) < 1
        e = o & bark
        r[6] = int(e.sum() > 3 and ((e & pale).sum() > 0.40 * e.sum() or (o & pale).sum() > 0.14 * o.sum()))
    # from gains to places in the palette. The hue changes slowly from leaf to leaf, the light as fast as it must
    at = np.array([r[:2] for r in rows])
    q = np.log(gain[:, 0] / gain[:, 1])
    far = ((at[:, None] - at[None]) ** 2).sum(-1)
    k = np.exp(-far / 2 / 9.0 ** 2) * np.maximum(area, 1)[None]
    q = 0.35 * q + 0.65 * (k @ q) / k.sum(1)
    light = np.log(gain) @ [0.4, 0.6]
    lp = np.log(pal[..., :2] + 0.002)                                           # rows: light, columns: hue
    grey, hue = lp @ [0.4, 0.6], lp[..., 0] - lp[..., 1]
    N = pal.shape[0]
    vs, us = (np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N
    moved = 0
    for i, r in enumerate(rows):
        if area[i] < 12:
            continue
        u, v = r[7], r[8] * back[i, 0] - back[i, 1]                              # where the leaf stands in the mean
        iv, iu = np.abs(vs - v).argmin(), np.abs(us - u).argmin()
        g, h = grey[iv, iu] + step * light[i], hue[iv, iu] + step * q[i]
        j = ((grey - g) ** 2 + 1.5 * (hue - h) ** 2).argmin()
        nv, nu = vs[j // N], us[j % N]
        r[7] = round(float(np.clip(nu, 0.03, 0.97)), 3)
        r[8] = round(float(np.clip((nv + back[i, 1]) / back[i, 0], 0.12, 1.20)), 3)
        lo, hi = max(j // N - 6, 0), min(j // N + 6, N - 1)
        climb = max((grey[hi, iu] - grey[lo, iu]) / (vs[hi] - vs[lo]), 0.8) * back[i, 0]      # how fast the light grows in the palette here
        for k in range(2):
            r[9 + k] = round(float(np.clip(r[9 + k] + step * turn[i, k] / climb, -0.30, 0.30)), 3)
        moved += abs(nv - v)
    # where the painting wants no light at all there is a gap: no leaf
    dark = [r for r in rows if r[8] < 0.17 and r[5] < 0.10 and around(picture(painting), r) @ GREY < 70]
    rows = [r for r in rows if r not in dark]
    save(rows)
    print(len(dark), 'leaves went where the painting has a gap')
    print('light moved by %.3f in the mean, now %s' % (moved / n, np.percentile([r[8] for r in rows], [5, 25, 50, 75, 95]).round(2)), 'hue', np.percentile([r[7] for r in rows], [5, 25, 50, 75, 95]).round(2))


if __name__ == '__main__':
    dict(find=find, outline=outline, tone=tone)[sys.argv[1]](*sys.argv[2:4], *map(float, sys.argv[4:5]))
