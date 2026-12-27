"""Pines after the painting: a pointed cap and tiers of separate boughs. A bough is one soft plump body like a mitten: a thick middle lobe with a round end, three to five
short lobes at each side that spread like the lobes of an oak leaf, and notches between them that reach down to the branch. Dark inside, a free stout trunk on roots of its own.
Every bough that the painting shows ends at the pixel where it is painted (table TREES). The rest of a ring is filled up at the back, so a tree looks whole from every side.
Run: python3 build_pine.py <out.glb> [seed] [tall|front|right|leina|back|left] [turn]
Without a name: the camp pine. tall: the pine at the right edge. front and right: the pines before the birch and at its right. leina: the one behind Leina. back: the one behind the
camp pine. left: the one at the lower left. turn: by how many degrees the scene turns the tree. --show=picture.png: a quick drawing beside the painting, without the renderer."""
import os, sys, time
import traced
from clay import *
from foliage import *
from sculpt import *
from campose import Cam

out = sys.argv[1]
words = [a for a in sys.argv[2:] if not a.startswith('--')]
seed = int(words[0]) if words else 5
who = next((k for k in ('tall', 'front', 'right', 'leina', 'back', 'left') if k in words), 'camp')
right, front = who == 'right', who in ('front', 'right')                       # these two have a warmer paint, light on every lobe and a slender hat
turned_ = [a for a in words[1:] if a.lstrip('-').replace('.', '', 1).isdigit()]
yaw = np.radians(float(turned_[0])) if turned_ else 0.0                       # how far the scene turns this tree
t0 = time.time()
rng = np.random.default_rng(seed)

# hands
# Every bough is 1 long, from the trunk (x 0) to its tip, and one soft solid (sculpt.py): round lobes and the skin between them, melted together and then thinned.
# main: where the middle lobe leaves the body, middle of its round end, radius, how much of it stands free. pairs, from the tip back to the trunk, one lobe to each side:
# where it leaves the spine, middle of its round end along and sideways, radius, free length. fall: how steeply both sides go down from the spine.
# tops: lobes that lie on the back of the bough and end free above it, the second tip on the upper edge: start, end, sideways, height, radius. wrist: radius of the stem at the trunk.
# odd: how much the lobes differ. way: how a lobe bends from the spine to its end. hang, nod: how far the free ends of the side lobes and of the middle lobe give to their weight.
# LONG, SIDE, MID, TOP: from the long boughs of the lower tiers up to the small ones under the hat. _F: seen from the front, spread flat. _S: seen from the side, the lobes hang.
LONG_F = dict(main=(0.46, 0.928, 0.072, 0.129), pairs=((0.45, 0.800, 0.142, 0.053, 0.071), (0.34, 0.685, 0.244, 0.054, 0.071), (0.20, 0.490, 0.268, 0.052, 0.067)), fall=0.26, tops=((0.20, 0.50, 0.075, 0.022, 0.042),), wrist=0.115, odd=1.0, way=(0.54, 0.46), hang=0.030, nod=0.030)
LONG_S = dict(main=(0.58, 0.942, 0.058, 0.129), pairs=((0.66, 0.885, 0.108, 0.050, 0.063), (0.52, 0.755, 0.178, 0.055, 0.071), (0.39, 0.615, 0.206, 0.055, 0.071), (0.27, 0.475, 0.220, 0.053, 0.067), (0.16, 0.345, 0.210, 0.048, 0.059)), fall=1.04, tops=((0.32, 0.650, 0.018, 0.094, 0.052), (0.14, 0.410, -0.030, 0.060, 0.046)), wrist=0.115, odd=1.0, way=(0.52, 0.48), hang=0.030, nod=0.0)
MID_F = dict(main=(0.40, 0.905, 0.092, 0.155), pairs=((0.38, 0.755, 0.180, 0.068, 0.084), (0.25, 0.600, 0.290, 0.068, 0.084), (0.10, 0.390, 0.300, 0.063, 0.071)), fall=0.26, tops=((0.14, 0.44, 0.080, 0.028, 0.052),), wrist=0.130, odd=1.0, way=(0.54, 0.46), hang=0.030, nod=0.030)
MID_S = dict(main=(0.50, 0.922, 0.074, 0.146), pairs=((0.57, 0.860, 0.132, 0.063, 0.076), (0.41, 0.705, 0.214, 0.067, 0.084), (0.26, 0.540, 0.246, 0.066, 0.080), (0.12, 0.375, 0.240, 0.059, 0.067)), fall=1.04, tops=((0.22, 0.560, 0.020, 0.105, 0.064),), wrist=0.130, odd=1.0, way=(0.52, 0.48), hang=0.030, nod=0.0)
TOP_F = dict(main=(0.34, 0.870, 0.120, 0.189), pairs=((0.30, 0.665, 0.230, 0.092, 0.101), (0.10, 0.420, 0.310, 0.086, 0.080)), fall=0.30, tops=(), wrist=0.145, odd=0.9, way=(0.54, 0.46), hang=0.030, nod=0.030)
TOP_S = dict(main=(0.46, 0.900, 0.092, 0.172), pairs=((0.54, 0.845, 0.160, 0.074, 0.088), (0.36, 0.690, 0.246, 0.078, 0.097), (0.21, 0.515, 0.270, 0.076, 0.088), (0.08, 0.350, 0.262, 0.070, 0.076)), fall=1.00, tops=(), wrist=0.145, odd=0.9, way=(0.52, 0.48), hang=0.030, nod=0.0)
SOFT = 0.028                                                        # how softly the lobes melt together
TAPER = ([0, 0.30, 0.55, 0.80, 1.0], [0.90, 1.02, 1.08, 1.06, 0.90])  # a lobe is plump in the middle and smaller at its round end


def spine(x):
    """Down by 45 degrees at the trunk, nearly level at the tip: it sags softly and its end looks up."""
    return -1.00 * x + 0.42 * x * x


class Weave:
    """Points with a name are shared by the fingers that touch there. Each point knows its place: along (0 root, 1 end), across a finger (0 back, 1 side)."""

    def __init__(self):
        self.P, self.at, self.ac, self.T = [], [], [], []

    def pt(self, p, along, across):
        self.P.append(np.asarray(p, float))
        self.at.append(along)
        self.ac.append(across)
        return len(self.P) - 1

    def strip(self, rows, whole=False):
        """Triangles between rows of points, the outside up; a row of one point is the middle of a fan."""
        T = []
        for A, C in zip(rows, rows[1:]):
            for c in range(max(len(A), len(C)) - 1):
                a0, a1 = (A[c], A[c + 1]) if len(A) > 1 else (A[0], A[0])
                b0, b1 = (C[c], C[c + 1]) if len(C) > 1 else (C[0], C[0])
                T += [t for t in ((a0, b0, a1), (a1, b0, b1)) if len(set(t)) == 3]
        V, T = np.array(self.P), np.array(T)
        top = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:None if whole else len(rows[1]), 1].sum()
        self.T += (T if top > 0 else T[:, ::-1]).tolist()

    def done(self):
        V, T = np.array(self.P), np.array(self.T)
        f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        N = np.zeros_like(V)
        for k in range(3):
            np.add.at(N, T[:, k], f)
        return V, unit(N), T, np.array(self.at), np.array(self.ac)


def bough(name, k, kind, tris):
    """One bough as soft clay, 1 long. Every lobe is a round finger that is plump in its middle; between two lobes lies a skin that sinks and ends at the notch."""
    r = np.random.default_rng(300 + k)
    b0, xe, re, free0 = kind['main']
    odd, fall = kind['odd'], kind['fall']

    def some(s):
        return float(np.clip(r.normal(), -1.4, 1.4)) * s * odd

    def sheet(x, z):
        """The curved roof in which all lobes lie."""
        return spine(x) - fall * (np.hypot(z, 0.020) - 0.020)
    re, zoff = re * (1 + some(0.04)), some(0.022)

    def midm(u):
        """Middle line of the main lobe."""
        x = xe * u
        q = np.clip((x - b0) / (xe - b0), 0, 1)
        return np.array([x, spine(x) - kind['nod'] * max(q - 0.3, 0) ** 2 / 0.49, zoff * q ** 2])
    us = np.array([0.02, 0.25, 0.46, 0.64, 0.80, 0.90, 1.0])
    lobes = [Lobe([midm(u) for u in us], re * np.interp(us, [0, 0.5, 0.80, 1], [0.95, 1.05, 1.06, 0.90]), 1.0)]
    web = []
    for side in (1, -1):
        F = []
        for x0, x1, z1, rad, free in kind['pairs']:
            g = 1 + some(0.10)                                              # longer or shorter as a whole
            a = np.array([x0, side * 0.012])
            c = np.array([x0 + (x1 - x0) * g + some(0.010), side * z1 * (1 + 0.8 * (g - 1) + some(0.035))])
            m = a + (c - a) * kind['way']
            drop, n = some(0.012), float(np.hypot(*(c - a)))
            F.append((a, m, c, rad * (1 + some(0.08)), 1 - free * (1 + some(0.16)) / n, drop))

        def mid(j, u, F=F):
            a, m, c, _, _, drop = F[j]
            q = (1 - u) ** 2 * a + 2 * u * (1 - u) * m + u * u * c
            return np.array([q[0], float(sheet(q[0], q[1])) + drop * u ** 2 - kind['hang'] * max(u - 0.5, 0) ** 2 / 0.25, q[1]])
        us = np.array([0.0, 0.22, 0.42, 0.60, 0.80, 1.0])
        for j, f in enumerate(F):
            lobes.append(Lobe([mid(j, u) for u in us], f[3] * np.interp(us, *TAPER), (0.86, 0.74, 0.64, 0.56, 0.50)[j] + some(0.09)))
        for j in range(-1, len(F) - 1):                                      # the skin between two lobes
            ua, ub, ra, rb = ((xe - free0) / xe, F[0][4], re, F[0][3]) if j < 0 else (F[j][4], F[j + 1][4], F[j][3], F[j + 1][3])
            line = [((midm(lerp(b0 / xe * 0.6, ua, t)) if j < 0 else mid(j, ua * t)) + mid(j + 1, ub * t)) / 2 for t in (0.0, 0.35, 0.70, 1.0)]
            rr = (ra + rb) / 2
            web.append((np.array(line) - np.array([0.0, 0.00, 0.10, 0.48])[:, None] * [0, rr, 0], np.array([1.05, 1.10, 1.08, 0.86]) * rr))
    for x0, x1, z1, up, rad in kind['tops']:                                  # the second tip on the upper edge
        x1, z1 = x1 + some(0.030), z1 + some(0.018)
        lobes.append(Lobe([np.array([lerp(x0, x1, u), float(sheet(lerp(x0, x1, u), z1 * u)) + up * u ** 1.2, z1 * u]) for u in (0.0, 0.3, 0.55, 0.8, 1.0)], rad * np.array([0.70, 0.95, 1.08, 1.02, 0.86]), 0.95))
    w0 = kind['wrist']
    wrist = [(-0.03, 1.05), (0.12, 1.0), (0.26, 0.84), (0.42, 0.62)]
    body = ([np.array([x, spine(x) + 0.040 - w0 * w, 0]) for x, w in wrist], [w0 * w for x, w in wrist])
    f = melt([lambda P: tube(P, *body)] + [lambda P, q=q: q.far(P) for q in lobes] + [lambda P, w=w: tube(P, *w) for w in web], SOFT)

    def keep(V):
        """Without the underside, which nobody sees: the round ends stay whole except right below."""
        n = normals(f, V.astype(F32), 0.012)[:, 1]
        out_ = step(0.40, 0.60, np.hypot(V[:, 0], 1.6 * V[:, 2]))
        return (n > lerp(-0.15, -0.80, out_)) & (V[:, 0] > 0.02)
    hi = np.max([q.pts.max(0) + q.radii.max() for q in lobes], 0) + 0.05
    lo = np.min([q.pts.min(0) - q.radii.max() for q in lobes], 0) - 0.05
    p = Part(name, f, np.minimum(lo, [-0.16, -9, -0.16]) * [1, 0, 1] + [0, lo[1], 0], np.maximum(hi, [0, 0.16, 0.16]), 0.0125, tris, None, keep=keep)
    p.lobes = lobes
    return p


KINDS = dict(long_f=(LONG_F, 1250, 4), long_s=(LONG_S, 1550, 4), mid_f=(MID_F, 1000, 4), mid_s=(MID_S, 1200, 4), top_f=(TOP_F, 600, 3), top_s=(TOP_S, 760, 3))
HANDS = {n: [bough(f'{n}{k}', 20 * i + k, kind, tris) for k in range(many)] for i, (n, (kind, tris, many)) in enumerate(KINDS.items())}
pieces(section(__file__, '# hands', '# tree'), [p for q in HANDS.values() for p in q])

# tree
# Where each tree stands in the painting (2048 x 1270 pixels) and where its boughs end there. foot, size, tilt, squash: as in layout.py, keep both the same. rows: the tiers from the top down,
# every bough with the pixel of its tip and the direction in which it points as seen in the painting (0 towards the viewer, -90 left, 90 right). A bough that points at the viewer needs its
# reach instead, because the picture does not tell it: fourth number. A letter picks the bough: t, m, l = small, middle, long. A last number makes it narrower. hat: hem below the top, half width of the hem, width of the cone.
TREES = dict(
    camp=dict(foot=(1784, 592), size=0.9003, tilt=3.89, stem=1.0, hat=(0.29, 0.156, 1.0), rows=[
        [(1718, 154, -72, 0, 't'), (1796, 175, 16, 0.36, 't', 0.70), (1845, 159, 74, 0, 't')],
        [(1672, 233, -82, 0, 'm'), (1735, 262, -36, 0, 'm', 0.72), (1776, 229, -4, 0.44, 't', 0.80), (1810, 260, 30, 0, 'm', 0.70), (1887, 233, 83, 0, 'm')],
        [(1624, 315, -84, 0, 'l'), (1770, 328, -5, 0.84, 'l', 0.76), (1856, 352, 40, 0, 'l', 0.72), (1931, 308, 86, 0, 'l')],
        [(1594, 397, -84, 0, 'l'), (1728, 407, -18, 1.02, 'l', 0.90), (1891, 445, 40, 0, 'l', 0.74), (1964, 396, 86, 0, 'l')],
        [(1619, 504, -72, 0, 'l'), (1767, 497, -6, 1.00, 'l', 0.90), (1889, 524, 44, 0, 'l', 0.74), (1945, 488, 82, 0, 'l')]]),
    tall=dict(foot=(2023, 847.6), size=0.916, tilt=0.0, stem=1.0, hat=(0.29, 0.156, 1.0), rows=[
        [(2018, 304, -78, 0, 't'), (2088, 334, 10, 0.32, 't'), (2134, 304, 78, 0, 't')],
        [(1955, 369, -82, 0, 'm'), (2052, 397, -10, 0.56, 'm'), (2120, 392, 30, 0, 'm'), (2190, 366, 82, 0, 'm')],
        [(1907, 455, -84, 0, 'm'), (1988, 480, -32, 0, 'm'), (2048, 476, -4, 0.80, 'm'), (2140, 482, 38, 0, 'm'), (2222, 452, 84, 0, 'm')],
        [(1845, 543, -84, 0, 'l'), (1970, 593, -28, 0, 'l'), (2050, 572, -2, 0.98, 'l'), (2170, 590, 42, 0, 'm'), (2262, 545, 86, 0, 'm')],
        [(1793, 648, -84, 0, 'l'), (1980, 702, -20, 1.16, 'l'), (2064, 696, 4, 1.10, 'l'), (2176, 700, 44, 0, 'm'), (2286, 648, 86, 0, 'm')],
        [(1794, 731, -80, 0, 'l'), (1984, 812, -14, 1.12, 'l'), (2100, 806, 22, 1.12, 'l'), (2262, 742, 82, 0, 'm')],
        [(1818, 817, -76, 0, 'l'), (1900, 856, -38, 0, 'm'), (2030, 866, 0, 0.90, 'm'), (2220, 826, 74, 0, 'm')]]),
    front=dict(foot=(1328, 1312), size=0.6677, tilt=0.88, stem=1.0, hat=(0.34, 0.170, 0.80), rows=[
        [(1280, 931, -80, 0, 't'), (1326, 949, -8, 0.36, 't'), (1392, 936, 80, 0, 't')],
        [(1236, 981, -80, 0, 'm'), (1277, 1000, -44, 0, 't'), (1330, 995, -4, 0.50, 't'), (1366, 1012, 28, 0, 't'), (1428, 989, 80, 0, 'm')],
        [(1197, 1047, -82, 0, 'm'), (1268, 1072, -40, 0, 'm'), (1345, 1088, 8, 0.70, 'm'), (1404, 1084, 42, 0, 'm'), (1472, 1063, 80, 0, 'm')],
        [(1174, 1110, -80, 0, 'm'), (1240, 1138, -46, 0, 'm'), (1316, 1142, -6, 0.86, 'm'), (1408, 1140, 40, 0, 'm'), (1484, 1102, 78, 0, 'm')],
        [(1150, 1182, -80, 0, 'm'), (1232, 1214, -42, 0, 'm'), (1420, 1212, 38, 0, 'm'), (1512, 1152, 80, 0, 'm')],
        [(1136, 1248, -80, 0, 'l'), (1216, 1270, -44, 0, 'm'), (1408, 1276, 34, 0, 'm'), (1516, 1252, 80, 0, 'l')]]),
    right=dict(foot=(1932, 1196), size=0.6531, tilt=0.58, stem=1.0, hat=(0.37, 0.200, 1.35), rows=[
        [(1890, 841, -80, 0, 't'), (1973, 875, 10, 0.44, 't'), (2033, 847, 80, 0, 't')],
        [(1849, 912, -82, 0, 'm'), (1964, 949, 4, 0.60, 't'), (2062, 932, 80, 0, 'm')],
        [(1803, 992, -84, 0, 'm'), (1922, 1042, -14, 0.86, 'm'), (2012, 1024, 38, 0, 'm'), (2100, 1006, 82, 0, 'm')],
        [(1748, 1085, -84, 0, 'l'), (1866, 1142, -32, 0, 'm'), (1976, 1120, 14, 0.94, 'm'), (2058, 1122, 48, 0, 'm'), (2130, 1092, 82, 0, 'l')]]),
    leina=dict(foot=(971, 254), size=0.700, tilt=0.0, stem=1.42, hat=(0.29, 0.156, 1.0), rows=[
        [(941, -52, -80, 0, 't'), (971, -42, 0, 0.30, 't'), (1001, -52, 80, 0, 't')],
        [(908, -14, -80, 0, 'm'), (926, 10, -44, 0, 'm'), (1004, 10, 24, 0.62, 'm'), (1040, -12, 80, 0, 'm')],
        [(880, 53, -80, 0, 'm'), (944, 81, -16, 0.96, 'm'), (1038, 93, 36, 0, 'm', 0.70), (1094, 54, 82, 0, 'm')],
        [(845, 110, -92, 0, 'm'), (868, 123, -56, 0, 'm', 0.80), (1122, 125, 82, 0, 'm')],
        [(836, 153, -98, 0, 'm'), (854, 183, -60, 0, 'm', 0.80), (935, 178, -18, 1.16, 'm', 0.86), (1072, 174, 44, 0, 'm', 0.70), (1097, 171, 82, 0, 'm')]]),
    back=dict(foot=(1768, 388.5), size=1.0, tilt=1.8, stem=1.0, hat=(0.29, 0.156, 1.0), rows=[
        [(1744, -84, -80, 0, 't'), (1786, -68, 0, 0.26, 't'), (1830, -84, 80, 0, 't')],
        [(1716, -36, -80, 0, 'm'), (1786, -16, 0, 0.44, 't'), (1856, -36, 80, 0, 'm')],
        [(1687, 17, -80, 0, 'm'), (1742, 34, -28, 0, 'm'), (1822, 32, 24, 0.60, 'm'), (1881, 17, 80, 0, 'm')],
        [(1697, 62, -84, 0, 'm'), (1734, 90, -32, 0, 'm'), (1824, 78, 28, 0, 'm'), (1887, 60, 84, 0, 'm')],
        [(1684, 130, -82, 0, 'm'), (1740, 152, -24, 0.80, 'm'), (1846, 152, 34, 0, 'm'), (1909, 143, 84, 0, 'm')],
        [(1611, 220, -84, 0, 'm'), (1712, 236, -30, 0, 'm'), (1846, 236, 34, 0, 'm'), (1932, 205, 84, 0, 'm')],
        [(1601, 294, -84, 0, 'm'), (1720, 310, -24, 0.86, 'm'), (1836, 310, 32, 0, 'm'), (1907, 285, 84, 0, 'm')]]),
    left=dict(foot=(416, 1420), size=0.6149, tilt=-2.64, stem=1.0, hat=(0.40, 0.170, 1.15), rows=[
        [(355, 1062, -80, 0, 't'), (411, 1088, 0, 0.36, 't'), (468, 1060, 80, 0, 't')],
        [(310, 1114, -82, 0, 't'), (358, 1159, -32, 0, 't'), (442, 1157, 28, 0, 't'), (514, 1119, 82, 0, 't')],
        [(271, 1188, -82, 0, 't'), (328, 1239, -38, 0, 't'), (468, 1234, 26, 0, 't'), (549, 1188, 82, 0, 't')],
        [(258, 1252, -82, 0, 't'), (334, 1306, -36, 0, 't'), (490, 1306, 32, 0, 't'), (574, 1254, 82, 0, 't')],
        [(262, 1330, -78, 0, 't'), (400, 1372, -4, 0.92, 't'), (510, 1356, 40, 0, 't'), (572, 1330, 80, 0, 't')]]))
HERE_ = TREES[who]
H, B = 3.20, Bunch()
EYE, LEAN, TIP = Cam(pitch=38.0, fov=22.0, ppm=192.0), np.radians(21.0), (1.0, -0.590)              # TIP: where the end of the middle lobe lies in a bough
c_, s_, w_ = np.cos(LEAN), np.sin(LEAN), np.radians(HERE_['tilt'])
WORLD = np.array([[1, 0, 0], [0, c_, s_], [0, -s_, c_]]) @ np.array([[np.cos(w_), -np.sin(w_), 0], [np.sin(w_), np.cos(w_), 0], [0, 0, 1]]) \
    @ np.array([[np.cos(yaw), 0, np.sin(yaw)], [0, 1, 0], [-np.sin(yaw), 0, np.cos(yaw)]]) * HERE_['size']                                  # model to scene, as in clearing.gd
FOOT, BACKWARDS = EYE.ground(*HERE_['foot']), np.linalg.inv(WORLD)
EYE_AT = BACKWARDS @ (EYE.C - FOOT)
print('tip at', np.round(EYE.project(FOOT + WORLD @ np.array([0, 3.178, 0]))))


def aim(px, py, az, reach=0, pitch=0.0):
    """Height at the trunk, direction and reach in the model of the bough whose end the painting shows at this pixel."""
    d = BACKWARDS @ (EYE.F + (px - 1024) / EYE.s * EYE.R - (py - 635) / EYE.s * EYE.U)
    if reach:
        a, b, c = d[0] ** 2 + d[2] ** 2, d[0] * EYE_AT[0] + d[2] * EYE_AT[2], EYE_AT[0] ** 2 + EYE_AT[2] ** 2 - reach ** 2
        P = EYE_AT + d * (-b - np.sqrt(max(b * b - a * c, 0))) / a
    else:
        t = np.radians(az) - yaw
        n = np.array([np.cos(t), 0, -np.sin(t)])
        P = EYE_AT - d * (n @ EYE_AT) / (n @ d)
    q = np.radians(pitch)
    x, y = np.cos(q) * TIP[0] + np.sin(q) * TIP[1], -np.sin(q) * TIP[0] + np.cos(q) * TIP[1]
    s = np.hypot(P[0], P[2]) / x
    return float(P[1] - s * y), float(np.degrees(np.arctan2(P[0], P[2]))), float(s)


# a ring: height at the trunk, and its boughs: direction in the model, reach, height above the ring, kind, number of the kind. Neighbours take different ones
tiers, LETTER = [], dict(t='top', m='mid', l='long')
for ti, row in enumerate(HERE_['rows']):
    ends = [aim(*q[:4]) for q in (row[0], row[-1])]
    y, r = [float(np.mean([e[k] for e in ends])) for k in (0, 2)]
    seen = []
    for q in row:
        e = aim(*q[:4])
        if not q[3] and q not in (row[0], row[-1]) and abs(q[2]) <= 60:                 # turned to the viewer: the reach with which it starts at the height of its ring
            e = min((aim(*q[:3], r * f) for f in np.linspace(0.66, 1.06, 41)), key=lambda e: abs(e[0] - y + 0.03))
        seen.append((*e, q[4], q[5] if len(q) > 5 else 0.80 if abs(q[2]) <= 60 and who not in ('front', 'right', 'left') else 1.0))
    ring = [(a, s, h - y, k, w) for h, a, s, k, w in seen]
    behind = dict(l='m', m='t' if who == 'front' else 'm', t='t')[row[0][4]]          # the side that the painting does not show: the same tree with simpler boughs
    ring += [(az - np.degrees(yaw), r * f, dy, behind, 1.0) for az, f, dy in (((150, 0.84, 0.01), (181, 0.90, -0.03), (211, 0.78, 0.03)) if who == 'tall' else ((138, 0.93, 0.01), (181, 0.94, -0.03), (223, 0.96, 0.03)))]
    tiers.append((y, ring))
    print('tier %.2f reach %.2f' % (y, r), ' '.join('%d:%.2f%+.2f' % ((q[0] + np.degrees(yaw) + 180) % 360 - 180, q[1], q[2]) for q in ring))


def put(p, base_, turn, pitch, roll, s, depth, top, wide=1.0):
    R = rot(0, turn - 90, 0) @ rot(0, 0, -pitch) @ rot(roll, 0, 0)
    V, own_n = (p.V * [s, s, s * wide]) @ R.T + base_, unit(p.N * [1, 1, 1 / wide])
    a = np.radians(turn)
    out_ = np.array([np.sin(a), 0, np.cos(a)])                        # the whole bough looks away from the trunk: so the tree has a sunny and a shady side
    side = unit(0.6 * out_ + 0.4 * unit(V * [1, 0, 1]))
    r_ = np.hypot(p.V[:, 0], p.V[:, 2])
    t, deep, g = p.along, 1 - p.open, np.array([q.glow for q in p.lobes])[p.lobe]
    end = step(0.45, 0.95, t) * step(0.30, 0.62, r_)
    own = (0.56 + 0.36 * end)[:, None]
    lit = (own_n @ R.T) @ unit(np.array([-0.62, 0.60, 0.50]))
    N = unit(own * (own_n @ R.T) + (1 - own) * unit(side + [0, 0.55, 0]))
    far = step(0.12, 0.80, r_)                                        # the root stays dark, the body is one smooth middle green
    warm = 0.5 + 0.5 * np.cos(a + yaw + 1.05)                               # only the hue: the lobes on the left end in yellow-green, on the right in blue-green, as painted
    tint = 0.22 * fbm((V * 3.4 + 7).astype(F32), 1.0, 2, 23)
    if front:                                                         # painted light on every lobe: from the upper left, almost black at the root
        back = np.clip(lit, 0, 1)
        v = 0.06 + 0.24 * step(0.05, 0.42, r_) + 0.14 * g * step(0.35, 0.90, t) * step(0.25, 0.62, r_) + 0.38 * back ** 1.3 * step(0.12, 0.56, r_)
        v = v * (1.04 - 0.14 * step(-0.35, 0.9, np.sin(a)))
        u = (0.12 + 0.14 * warm * end + 0.62 * back * (1 - 0.55 * end) if right else 0.20 + 0.50 * warm * end + 0.18 * lit) + tint * far
    else:
        v = 0.11 + 0.02 * depth + top * (1 - 0.4 * far) + 0.11 * step(0.10, 0.36, r_) + 0.25 * step(0.26, 0.70, r_) + g * (0.16 * step(0.35, 0.80, t) + 0.16 * step(0.70, 1.0, t)) * step(0.30, 0.62, r_) - 0.12 * step(0.10, -0.60, p.N[:, 1])
        v = v + 0.10 * np.clip(lit, -0.3, 1) * far
        u = 0.05 + (0.30 + 0.42 * warm) * end + tint * far
    v = v * (1 - lerp(0.46, 0.74, end) * np.clip(deep * 1.15, 0, 1) ** 1.1)            # soft contact shade in the creases, deepest between the free ends
    v = v + 0.08 * fbm((V * 5.0).astype(F32), 1.0, 2, 11) * far       # brush strokes: lighter and darker places on the back
    B.add(V, N, p.T, np.stack([np.clip(u, 0, 1), np.clip(v, 0.02, 0.98)], 1))


# boughs that the painting shows and that are traced lobe by lobe take the place of the ones above
TRACED = traced.Tree(who, EYE, EYE_AT, BACKWARDS)
MADE = TRACED.boughs(section(__file__, '# hands', '# tree'))
SEEN = np.array([q for b in TRACED.D if b['tier'] > 0 for q in [b['spine'][-1]] + [v[2:4] for v in b['lobes']]] or [(-999, -999)], float)
turn_no = {}
for ti, (y, ring) in enumerate(tiers):
    for (turn, reach, lift, k, wide), q in zip(ring, list(HERE_['rows'][ti]) + [None] * 9):
        if q and (np.abs(SEEN - q[:2]) < [48, 40]).all(1).any():
            continue
        az = (turn + np.degrees(yaw) + 180) % 360 - 180                                 # as seen in the painting
        if len(TRACED.D) > 12 and abs(az) < 100:                                       # this side of the tree is traced as a whole
            continue
        if len(TRACED.D) > 12:                                                         # behind the traced boughs
            reach = 0.70 * reach
        kind = LETTER[k] + ('_s' if 60 < abs(az) < 120 else '_f')
        n = turn_no[kind] = turn_no.get(kind, -1) + 1
        a = np.radians(turn)
        roll = 0 if kind.endswith('_s') else 20 * np.sin(2 * np.radians(az))            # the side that looks at the viewer hangs a little lower
        put(HANDS[kind][n % len(HANDS[kind])], np.array([np.sin(a) * 0.02, y + lift, np.cos(a) * 0.02]), turn, 0.0, roll + 2 * rng.normal(), reach, y / H, 0.05 if front else 0.17 * float(step(2.05, 2.6, y)), wide)

# inside
# A plain dark cone under every tier closes the tree. In front of its hem hangs a row of dark blunt fingers.


def fringe(n, y, r0, r1, ln, rad, ph):
    """A ring of blunt fingers that hang from the stem: y height of their roots, r0 and r1 distance from the stem at root and end, ln how far they hang."""
    W = Weave()
    for k in range(n):
        a = ph + 2 * np.pi * (k + 0.18 * rng.normal()) / n
        d = np.array([np.sin(a), 0, np.cos(a)])
        l, w0 = ln * (1 + 0.20 * rng.uniform(-1, 1)), rad * (1 + 0.12 * rng.uniform(-1, 1))
        p = [d * r0 + [0, y, 0], d * lerp(r0, r1, 0.52) + [0, y - 0.42 * l, 0], d * r1 + [0, y - l, 0]]
        rows = []
        for u, fat, end in ((0.0, 0.7, 0.0), (0.45, 0.95, 0.0), (0.90, 1.0, 0.0), (1.0, 0.80, 0.45), (1.0, 0.42, 0.86), (1.0, 0.0, 1.0)):
            m = (1 - u) ** 2 * p[0] + 2 * u * (1 - u) * p[1] + u * u * p[2]
            ax = unit((1 - u) * (p[1] - p[0]) + u * (p[2] - p[1]))
            nn = unit(d - ax * (d @ ax))
            w = np.cross(ax, nn)
            ring = np.radians([-130, -68, 0, 68, 130]) if fat else [0.0]
            rows.append([W.pt(m + ax * w0 * end + w0 * fat * (np.cos(q) * nn + np.sin(q) * w), u + 0.1 * end, abs(q) / 2.3) for q in ring])
        W.strip(rows, True)
    return W.done()


def cloak(y, reach, m=12):
    a = np.arange(m) * 2 * np.pi / m + 0.3
    V = np.concatenate([np.stack([np.sin(a) * reach * x, np.full(m, y + reach * spine(x) + dy), np.cos(a) * reach * x], 1) for x, dy in ((0.04, -0.03), (0.24, -0.06), (0.44, -0.08), (0.30, -0.15))])
    k = len(V) // m
    T = np.array([q for i in range(k - 1) for j in range(m) for q in ([i * m + j, i * m + m + j, i * m + (j + 1) % m], [i * m + (j + 1) % m, i * m + m + j, i * m + m + (j + 1) % m])])
    B.add(V, unit(unit(V * [1, 0, 1]) + [0, 0.35, 0]), T, np.stack([np.repeat([0.05, 0.1, 0.2, 0.05], m), np.repeat([0.10, 0.12, 0.13, 0.06], m)], 1))


for ti, (y, ring) in enumerate(tiers):
    mean = float(np.mean([q[1] for q in ring]))
    y += 0.8 * min(0.0, *(q[2] for q in ring))                          # below the lowest bough of the ring, so that no root is covered
    cloak(y - 0.01, mean * (1.0 if ti else 0.8))
    if ti:
        V, N, T, al, ac = fringe(min(8 + 2 * ti, 13 if who == 'tall' else 15), y + mean * spine(0.28) - 0.04, 0.27 * mean, 0.54 * mean, (0.26 if ti < 4 else 0.22) * mean, min(0.040 + 0.007 * ti, 0.060), 0.9 * ti)
        B.add(V, unit(0.35 * N + 0.65 * unit(unit(V * [1, 0, 1]) + [0, 0.35, 0])), T, np.stack([0.05 + 0.4 * np.clip(al, 0, 1), (0.12 + 0.11 * step(0.35, 1.0, al)) * (1 - 0.35 * ac ** 2)], 1))
m = 10                                                                # a dark stem around the trunk between the cloaks
a, low = np.arange(m) * 2 * np.pi / m, tiers[-1][0] - 0.34
prof = [(0.03, 2.94), (0.10, 2.40), (0.17, 1.70), (0.19, low + 0.07), (0.13, low)]
V = np.concatenate([np.stack([np.cos(a) * r, np.full(m, h), np.sin(a) * r], 1) for r, h in prof])
N = np.concatenate([np.stack([np.cos(a), np.full(m, 0.2), np.sin(a)], 1) for _ in prof])
T = [q for i in range(len(prof) - 1) for k in range(m) for q in ([i * m + k, i * m + (k + 1) % m, i * m + m + k], [i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k])]
B.add(V, unit(N), np.array(T), np.tile([[0.05, 0.09]], (len(V), 1)))

# tip
# A second ring of small fingers hangs close under the hat, so it grows into the first tier without a step.


def cap(hem, wide, cone_, k=7):
    """The leader: a small round hat whose hem ends in blunt lobes of different length. hem: how far below the top, wide: half its width there, cone_: how stout it is above the hem."""
    r, lobes = np.random.default_rng(41), []
    sy, sx = hem / 0.29, wide / 0.156
    fat = 0.5 * (sx + min(sy, 1.25))
    for i in range(k):
        a = 2 * np.pi * (i + 0.16 * r.uniform(-1, 1)) / k + 0.35
        d, ln, w = np.array([np.sin(a), 0, np.cos(a)]), (1.10, 0.70, 0.86, 0.72, 1.12, 0.66, 0.84)[i], 1 + 0.10 * r.uniform(-1, 1)
        P = [d * 0.004 * sx, d * 0.034 * sx * cone_, d * 0.064 * sx * (1 + cone_) / 2, d * (0.070 + 0.048 * ln) * sx]
        lobes.append(Lobe([p + [0, 3.178 - q * sy, 0] for p, q in zip(P, (0.068, 0.133, 0.193, 0.193 + 0.062 * ln))], np.array([0.024 * cone_, 0.031 * cone_, 0.034, 0.033]) * w * fat, 1.0))
    core = [(0, 3.158, 0), (0, 3.178 - 0.118 * sy, 0), (0, 3.178 - 0.213 * sy, 0)]
    f = melt([lambda P: tube(P, core, [0.020, 0.044 * sx * cone_, 0.076 * sx])] + [lambda P, q=q: q.far(P) for q in lobes], 0.024)
    e = wide + 0.06
    p = Part('cap', f, (-e, 3.12 - hem, -e), (e, 3.20, e), 0.0075, 900, None, keep=lambda V: normals(f, V.astype(F32), 0.005)[:, 1] > -0.75)
    p.lobes = lobes
    return p


HAT = not any(b['tier'] == 0 for b in TRACED.D)                       # a traced tip has its own hat; the plain one then stays inside, a little smaller
CAP, = pieces(section(__file__, 'def cap(', '# trunk\n') + repr(HERE_['hat']), [cap(*HERE_['hat'])], (0.010, 0.024, 0.045))
t, sy, sx = CAP.along, HERE_['hat'][0] / 0.29, HERE_['hat'][1] / 0.156
v = (0.62 + 0.24 * step(0.30, 1.0, t) - 0.12 * step(0.1, -0.7, CAP.N[:, 1])) * (1 - 0.72 * np.clip((1 - CAP.open) * 1.15, 0, 1) ** 1.1)
if front:
    v = (0.26 + 0.58 * np.clip(CAP.N @ unit(np.array([-0.80, 0.30, 0.52])), 0, 1) ** 1.2) * (1 - 0.72 * np.clip((1 - CAP.open) * 1.15, 0, 1) ** 1.1)
if not HAT:
    CAP.V = (CAP.V - [0, 3.16, 0]) * [0.72, 0.86, 0.72] + [0, 3.15, 0]
B.add(CAP.V, unit(0.62 * CAP.N + 0.38 * unit(unit(CAP.V * [1, 0, 1]) + [0, 0.45, 0])), CAP.T, np.stack([0.25 + 0.50 * t, v], 1))
V, N, T, al, ac = fringe(8, 3.178 - 0.193 * sy, 0.030 * sx, 0.106 * sx, 0.120 * sy, 0.030 * sx, 0.75)
B.add(V, unit(0.40 * N + 0.60 * unit(unit(V * [1, 0, 1]) + [0, 0.45, 0])), T, np.stack([0.2 + 0.6 * np.clip(al, 0, 1), (0.16 + 0.28 * step(0.35, 1.0, al)) * (1 - 0.35 * ac ** 2)], 1))

# trunk
# A stout column that widens softly into three uneven roots; two low folds run up between them.
ROOTS = ((-1.15, 0.46, 0.80), (0.10, 0.40, 1.0), (1.45, 0.42, 0.92), (2.75, 0.44, 0.86), (-2.45, 0.40, 0.72))                 # direction, half width, strength
if who == 'leina':
    ROOTS = ((-1.15, 0.42, 1.0), (0.10, 0.38, 0.62), (1.45, 0.42, 0.80), (2.75, 0.44, 0.80), (-2.45, 0.40, 0.62))
STEM = HERE_['stem']
SPREAD, LOW = (0.30, 0.085) if who == 'leina' else (0.070, 0.055)                           # how far the roots reach: far at the tree behind Leina, where the painting shows them, short at the others


def fold(a, y):
    a = a + 0.16 * np.sin(y * 2.3 + 0.6)
    f = np.zeros_like(a)
    for c, w, g in ROOTS:
        d = np.abs((a - c + np.pi) % (2 * np.pi) - np.pi)
        f = np.maximum(f, g * np.exp(-(d / w) ** 2))
    return f


def trunk(m=44):
    a = np.linspace(0, 2 * np.pi, m + 1)
    ys = np.array([-0.05, 0.0, 0.020, 0.045, 0.080, 0.130, 0.20, 0.31, 0.47, 0.72, 1.10])
    A, Y = np.meshgrid(a, ys)
    f = fold(A, Y)
    foot, root = np.exp(-np.maximum(Y, 0) / 0.170), np.exp(-np.maximum(Y, 0) / LOW)
    r = STEM * np.interp(Y, [0, 0.45, 1.1], [0.166, 0.160, 0.140]) + foot * (0.004 + 0.036 * f ** 1.5) + root * SPREAD * f ** 3.0 + 0.008 * (f - 0.45) * np.exp(-Y / 0.7)
    V = np.stack([np.sin(A) * r, Y, np.cos(A) * r], 2)
    du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0)
    seam = (V[:, 1] - V[:, -2]) / 2                                    # the two ends of a row are the same place
    du[:, 0] = du[:, -1] = seam
    N = unit(np.cross(dv, du))
    N = np.where((N * V * [1, 0, 1]).sum(2, keepdims=True) < 0, -N, N)
    n, w = V.shape[:2]
    I = np.arange(n * w).reshape(n, w)
    T = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, :-1]], 2).reshape(-1, 3), np.stack([I[:-1, 1:], I[1:, 1:], I[1:, :-1]], 2).reshape(-1, 3)])
    uv = np.stack([0.02 + 0.96 * np.arange(w)[None].repeat(n, 0) / m, 0.98 - 0.96 * (Y + 0.05) / 1.15], 2).reshape(-1, 2)
    V, N = V.reshape(-1, 3), N.reshape(-1, 3)
    if (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T[:, 0]]).sum() < 0:
        T = T[:, ::-1]
    return V.astype(F32), N.astype(F32), T, uv.astype(F32)


def trunk_paint(P, N):
    a = np.arctan2(P[:, 0], P[:, 2])
    f = fold(a, P[:, 1])[:, None]
    Q = np.stack([np.sin(a) * 2.2, P[:, 1] * 0.75, np.cos(a) * 2.2], 1).astype(F32)       # soft fibres that run up the trunk, uneven in width
    c = hexc('643f28')[None] * (1 + 0.07 * fbm(P * np.array([6, 1.8, 6], F32), 2.0, 3, 9) + 0.17 * fbm(Q, 2.1, 2, 4))[:, None]
    c = c * (0.88 + 0.17 * f)                                         # a fold is a little lighter than the hollow beside it
    return lerp(c, hexc('24160e')[None], (0.60 * step(0.46, 0.90, P[:, 1]))[:, None])


wood = [Part('wood', None, (0, 0, 0), (1, 1, 1), 0.01, 0, trunk_paint)]
V, N, T, uv = trunk()
wood[0].V, wood[0].N, wood[0].T, wood[0].UV = V, N, T, uv[T]
wood[0].ao = np.clip(0.45 + 0.55 * step(-0.02, 0.16, V[:, 1]), 0, 1).astype(F32)

# colours
# the paint that gives the painted colours in the light of the scene, on the sunny side as well as in the shade
pal = palette([(0.00, '030b0a', '030b0a', '030b0a'), (0.12, '092223', '0a2321', '0b241f'), (0.24, '113233', '133431', '14352f'), (0.36, '1f4742', '22493f', '244a3c'), (0.48, '335e53', '37614f', '3b6349'), (0.62, '497862', '4e7c5f', '547f55'), (0.76, '63956f', '6a9a6a', '739d5d'), (0.90, '82b885', '8abe7f', '98c26c'), (1.00, '9ad396', 'a4da8f', 'b6de78')], seed=4)
if front:                                                             # a warmer green than the pines at the back
    pal = palette([(0.00, '030a05', '030a05', '030a05'), (0.12, '091f14', '0b2212', '102410'), (0.24, '11301f', '16331b', '1f3817'), (0.36, '1f4631', '294c29', '365221'), (0.48, '316041', '41693a', '557030'), (0.62, '477a50', '5b8548', '738c3c'), (0.76, '619562', '799f56', '94a84a'), (0.90, '7fae74', '99ba66', 'b6c45a'), (1.00, '94bf84', 'aecb76', 'cad468')])
if right:                                                             # blue-green in the shade, yellow-green in the light
    pal = palette([(0.00, '030b0a', '030b08', '030a05'), (0.12, '092223', '0a221a', '102410'), (0.24, '113233', '143326', '1f3817'), (0.36, '1f4742', '244b36', '365221'), (0.48, '335e53', '3a6447', '557030'), (0.62, '497862', '528250', '738c3c'), (0.76, '63956f', '6f9c5e', '94a84a'), (0.90, '82b885', '8fbc70', 'b6c45a'), (1.00, '9ad396', 'a6d27f', 'cad468')])
PLAIN = len(B.V)
if MADE:
    TRACED.lay(MADE, B, pal, who)
Vw, Nw, Tw = np.concatenate(B.V), np.concatenate(B.N), np.concatenate(B.T)
see = sky(Vw, Nw, Tw)
print('open sky, tenths', np.round(np.percentile(see, [5, 25, 50, 75, 95]), 2))
i = 0
for uv_ in B.UV[:PLAIN]:                            # dark where the tier above covers a bough; a traced one has its own measured colours
    low_ = 0.40 + 0.22 * step(2.15, 2.70, Vw[i:i + len(uv_), 1])
    uv_[:, 1] = np.clip(uv_[:, 1] * (low_ + (1.06 - low_) * step(0.08, 0.66, see[i:i + len(uv_)])), 0.02, 0.98)
    i += len(uv_)
import shown
shown.lay('pine' if who == 'camp' else 'pine_' + who, B)              # the light that the painting shows on this tree
for a in sys.argv:                                                    # a quick look: the painter's way, from back to front, with a plain light, beside the painting. No blur, no shadows
    if a.startswith('--show='):
        from PIL import Image, ImageDraw
        V, N, T, UV = B.arrays()
        px, z = EYE.project(V @ WORLD.T + FOOT), EYE.depth(V @ WORLD.T + FOOT)
        box = [max(px[:, 0].min() - 14, 0), max(px[:, 1].min() - 14, 0), min(px[:, 0].max() + 14, 2048), min(EYE.project(FOOT)[1] + 14, 1270)]
        Z = 1000 / (box[3] - box[1])
        w, h = int((box[2] - box[0]) * Z), 1000
        c = srgb_to_linear(pal[np.clip((UV[:, 1] * 127).astype(int), 0, 127), np.clip((UV[:, 0] * 127).astype(int), 0, 127)])
        c = linear_to_srgb(np.clip(c * (0.75 + 0.85 * np.clip((N @ WORLD.T / HERE_['size']) @ np.array([-0.578, 0.731, -0.361]), 0, 1))[:, None], 0, 1))
        paint_ = Image.open(os.path.join(os.environ.get('S', '.'), 'ref', 'painting.png')).convert('RGB').crop([int(q) for q in box]).resize((w, h), 3)
        im = Image.new('RGB', (w, h), (120, 118, 60))
        d, q = ImageDraw.Draw(im), (px - box[:2]) * Z
        tw = wood[0].V @ WORLD.T + FOOT
        for k in np.argsort(-EYE.depth(tw)[wood[0].T].mean(1)):
            d.polygon([tuple(e) for e in ((EYE.project(tw[wood[0].T[k]]) - box[:2]) * Z)], fill=(82, 50, 30))
        for k in np.argsort(-z[T].mean(1)):
            d.polygon([tuple(e) for e in q[T[k]]], fill=tuple(int(255 * e) for e in c[T[k]].mean(0)))
        both = Image.new('RGB', (2 * w + 8, h), (255, 0, 255))
        both.paste(paint_, (0, 0)); both.paste(im, (w + 8, 0)); both.save(a[7:])
nt, V = save_plant(out, 'pine', B, pal, wood, wood_size=512)
print(f'{time.time() - t0:5.1f}s', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
