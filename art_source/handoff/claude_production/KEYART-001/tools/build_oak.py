"""Oak after the painting: a thick soft trunk on plump roots, two low arms, and a wide closed dome of round leaf balls that overlap each other.
Run: python3 build_oak.py <out.glb> seed which. which: left, low (behind the red-haired girl), smith or front. Each of the four has tables of its own, measured in the painting for the side that it shows.
A clump is one soft solid (sculpt.py): a smooth dark dome from whose top broad leaves hang down in rows. How light and how yellow every clump and its leaves are stands in leaf_tones.json and leaf_light.json (measured by leaffit.py)."""
import sys, time
from clay import *
from foliage import *
from sculpt import *

out = sys.argv[1]
seed, which = int(sys.argv[2]), sys.argv[3]
t0 = time.time()
rng = np.random.default_rng(seed)


# crown
# The four trees were measured in the painting, 2048 x 1270 pixels, for the side that it shows (+Z looks at the viewer, yaw 0). foot: where the tree stands, size: its scale in layout.py, lean: as there
from campose import Cam
from PIL import Image, ImageDraw
EYE = Cam(pitch=38.0, fov=22.0, ppm=192.0)
foot, size = {'low': ((758, 236), 0.78), 'left': ((227, 628), 0.8876), 'smith': ((1468, 338), 0.8313), 'front': ((120, 1150), 0.78)}[which]
GROUND, LEAN = EYE.ground(*foot), np.radians(21.0)
TILT = np.array([[1, 0, 0], [0, np.cos(LEAN), np.sin(LEAN)], [0, -np.sin(LEAN), np.cos(LEAN)]])      # model to scene
EYE_AT = (EYE.C - GROUND) @ TILT / size                                     # the camera, seen from the model

def ray(px, py):
    """The line of sight through a pixel of the painting, in the space of the model."""
    d = EYE.F + (px - 1024) / EYE.s * EYE.R - (py - 635) / EYE.s * EYE.U
    return d @ TILT

def seen(px, py, z):
    """The point of the model at the depth z that the painting shows at this pixel."""
    d = ray(px, py)
    return EYE_AT + d * (z - EYE_AT[2]) / d[2]

def floor(px, py):
    d = ray(px, py)
    return EYE_AT + d * (0.03 - EYE_AT[1]) / d[1]

def pixel(P):
    """Where the scene shows points of the model, and how many pixels one unit of the model is long there."""
    W = np.atleast_2d(P) * size @ TILT.T + GROUND
    return EYE.project(W), EYE.s / EYE.depth(W) * size

# the painted balls: middle and radius in pixels, place between the front of the dome (1), its middle plane (0) and its back (-1; below -1.1: the depth itself less 1), how far down the light reaches (higher is less), how light the leaves without light are
SEEN = {'low': ((590, 55, 36, 0.60, 0.35, 0.95), (627, 32, 33, 0.80, 0.30, 0.95), (672, 47, 34, 1.00, 0.40, 0.85), (643, 90, 33, 0.90, 0.50, 0.75), (708, 70, 41, 1.05, 0.65, 0.55), (688, 2, 34, 0.90, 0.35, 0.90),
                (765, 28, 43, 0.95, 0.55, 0.65), (812, 37, 38, 0.60, 1.05, 0.45), (800, -6, 36, 0.60, 0.50, 0.75), (742, -18, 36, 0.80, 0.35, 0.90), (620, -12, 34, 0.50, 0.30, 0.95), (655, -25, 34, 0.60, 0.30, 0.95), (776, 47, 28, 1.05, 0.85, 0.45),
                (602, 62, 34, -1.35, 0.70, 0.60), (590, -8, 35, 10.08, 0.35, 0.92), (606, -42, 36, 10.05, 0.30, 0.95), (608, -26, 34, 10.38, 0.30, 0.95), (594, 14, 35, 9.80, 0.45, 0.85), (612, 12, 34, -1.62, 0.60, 0.70)),
        'left': ((212, 160, 36, 0.45, 0.25, 0.95), (256, 163, 30, 0.42, 0.40, 0.90), (250, 238, 30, 0.72, 0.70, 0.60), (297, 172, 44, 0.55, 0.55, 0.80), (125, 186, 36, 0.45, 0.25, 0.95), (335, 206, 26, 0.35, 1.00, 0.60), (183, 214, 33, 0.75, 0.30, 0.95), (224, 208, 35, 0.70, 0.45, 0.80),
                 (278, 232, 46, 0.85, 0.55, 0.72), (140, 214, 33, 0.70, 0.30, 0.95), (88, 228, 35, 0.65, 0.35, 0.90), (28, 239, 31, 0.65, 0.30, 0.95), (58, 218, 18, 0.35, 0.30, 0.95), (155, 270, 40, 1.00, 0.45, 0.72),
                 (228, 274, 36, 1.00, 0.55, 0.62), (47, 288, 46, 0.90, 0.35, 0.85), (393, 247, 47, 0.55, 0.65, 0.60), (340, 242, 30, 0.45, 1.10, 0.50), (105, 333, 47, 0.95, 0.60, 0.55), (297, 305, 37, 0.80, 0.85, 0.50),
                 (357, 300, 33, 0.75, 0.80, 0.55), (353, 346, 45, 0.85, 0.85, 0.42), (447, 340, 48, 0.40, 1.05, 0.42), (22, 371, 38, 0.95, 0.60, 0.60), (158, 366, 36, 1.15, 0.30, 0.85), (212, 364, 39, 1.12, 0.62, 0.60),
                 (270, 399, 49, 1.05, 0.62, 0.48), (127, 408, 45, 1.20, 0.45, 0.70), (206, 427, 37, 1.25, 0.65, 0.55), (402, 405, 50, 0.55, 1.20, 0.30), (395, 435, 34, 0.35, 1.40, 0.15), (130, 463, 41, 1.15, 0.80, 0.45),
                 (462, 388, 34, 0.25, 1.35, 0.22), (-30, 265, 44, 0.60, 0.30, 0.90), (-42, 330, 46, 0.70, 0.50, 0.70), (-38, 385, 42, 0.60, 0.70, 0.55),
                 (170, 318, 26, -1.45, 1.40, 0.12), (256, 325, 26, -1.45, 1.40, 0.12), (300, 345, 26, -1.45, 1.40, 0.12), (366, 400, 28, -1.30, 1.40, 0.15)),
        'smith': ((1325, 5, 32, 0.6, 0.60, 0.97), (1402, -8, 41, 0.6, 0.60, 0.97), (1285, 79, 34, 0.5, 0.55, 0.97), (1346, 58, 34, 0.7, 0.60, 0.94), (1386, 48, 33, 0.8, 0.67, 0.87), (1440, 59, 43, 1, 0.75, 0.76),
                  (1261, 112, 32, 0.6, 0.60, 0.92), (1357, 102, 34, 1, 0.70, 0.78), (1304, 137, 33, 1.7, 0.73, 0.82), (1271, 163, 30, 0.6, 0.77, 0.74), (1398, 98, 25, 0.95, 0.95, 0.78), (1459, 135, 34, 1.15, 0.62, 0.76),
                  (1449, 152, 30, 0.6, 1.30, 0.45), (1498, 98, 32, 1, 0.62, 0.78), (1531, 134, 48, 1.1, 0.80, 0.66), (1573, 50, 48, 0.9, 0.70, 0.68), (1490, 8, 36, 0.8, 0.75, 0.68), (1661, 36, 45, 0.55, 0.85, 0.72),
                  (1614, 124, 50, 0.95, 0.75, 0.76), (1682, 98, 39, 0.45, 0.85, 0.74), (1624, 170, 37, 0.75, 1.10, 0.48), (1662, 150, 33, 0.35, 1.05, 0.55), (1351, 172, 33, -1.28, 1.40, 0.30), (1622, 78, 30, 0.45, 1.05, 0.55),
                  (1298, 164, 27, 0.3, 1.10, 0.50), (1545, -8, 36, 0.4, 1.05, 0.60), (1610, -6, 36, 0.4, 1.00, 0.65), (1405, 140, 28, -1.4, 1.40, 0.22), (1443, 168, 25, -1.5, 1.40, 0.22), (1520, 165, 27, -1.55, 1.40, 0.22), (1562, 152, 30, -1.45, 1.40, 0.22),
                  (1377, 146, 23, -1.45, 1.40, 0.18), (1474, 88, 26, 0.1, 1.40, 0.25), (1546, 88, 28, 0.2, 1.40, 0.25), (1580, 118, 28, 0.2, 1.30, 0.40), (1500, 40, 36, -1.45, 1.40, 0.12), (1445, 12, 30, 0.5, 0.95, 0.70)),
        'front': ((72, 691, 42, 0.7, 0.10, 1.00), (133, 669, 28, 0.4, 0.00, 1.00), (170, 702, 46, 0.7, 0.30, 0.95), (12, 696, 33, 0.7, 0.10, 1.00), (17, 748, 39, 0.95, 0.15, 0.95), (85, 745, 41, 0.95, 0.15, 0.92),
                  (152, 760, 46, 1, 0.35, 0.86), (246, 750, 44, 0.7, 0.42, 0.85), (99, 812, 46, 1.1, 0.60, 0.76), (320, 811, 41, 0.6, 0.65, 0.82), (237, 832, 49, 1.05, 0.65, 0.76), (6, 806, 32, 1, 0.65, 0.72),
                  (28, 866, 38, 1.05, 0.82, 0.66), (159, 876, 43, 1.1, 0.88, 0.70), (66, 918, 46, 1.1, 0.95, 0.60), (-8, 925, 40, 0.9, 1.00, 0.48), (364, 888, 44, 0.4, 0.85, 0.82), (306, 888, 32, 0.9, 0.90, 0.76),
                  (252, 936, 43, 1, 0.88, 0.76), (336, 934, 43, 0.75, 0.80, 0.84), (316, 996, 37, 0.7, 1.00, 0.60), (274, 1000, 32, 0.5, 1.20, 0.42), (358, 982, 29, 0.4, 1.00, 0.62), (208, 784, 30, 0.6, 0.95, 0.60),
                  (202, 884, 30, 0.6, 1.10, 0.48), (190, 800, 26, 0.75, 0.95, 0.60), (112, 866, 28, 0.45, 1.20, 0.40), (212, 930, 31, 0.25, 1.40, 0.24), (286, 782, 30, 0.55, 0.95, 0.74),
                  (-42, 712, 40, 0.5, 0.25, 0.95), (-58, 775, 44, 0.7, 0.45, 0.80), (-48, 845, 44, 0.9, 0.75, 0.67), (-82, 905, 44, 0.6, 0.95, 0.57),
                  (54, 782, 28, 0.9, 0.70, 0.74), (120, 716, 24, 0.85, 0.15, 0.95), (42, 722, 24, 0.9, 0.10, 0.98), (210, 718, 25, 0.55, 0.45, 0.85), (278, 852, 28, 0.8, 0.95, 0.68), (62, 850, 26, 0.95, 0.90, 0.56), (284, 962, 27, 0.8, 0.95, 0.60),
                  (352, 846, 28, 0.55, 0.85, 0.76), (322, 814, 37, -1.5, 0.75, 0.60), (348, 876, 40, -1.5, 0.80, 0.55), (330, 928, 38, -1.46, 0.90, 0.45), (296, 850, 36, -1.46, 1.10, 0.40))}[which]
# behind the low groups at the edge, hidden from the front: they carry the group back to the crown, so that it does not hang there alone when somebody walks around the tree
BACKED = {'left': (), 'low': (), 'smith': ((1288, 114, 34, -1.40), (1290, 146, 32, -1.36), (1318, 130, 34, -1.40), (1300, 90, 38, -1.55), (1345, 100, 44, -1.65), (1655, 130, 38, -1.25), (1640, 100, 44, -1.45)),
          'front': ((318, 968, 36, 0.05), (320, 940, 42, -0.45), (290, 900, 46, -0.75), (345, 880, 42, -0.75), (330, 850, 46, -0.98), (270, 850, 46, -0.98))}[which]
# outline of the crown, also where the picture ends, and the opening above the fork, where nothing may stand before the arms
EDGE = {'low': ((557, 50), (565, 30), (585, 10), (590, -20), (600, -50), (630, -80), (680, -105), (730, -105), (780, -90), (820, -60), (840, -30), (848, 10), (846, 45), (835, 70), (800, 78), (755, 74), (750, 95), (735, 108), (700, 106), (680, 108),
                (660, 118), (625, 120), (608, 95), (590, 92), (570, 75)),
        'left': ((-10, 235), (5, 226), (15, 214), (30, 207), (55, 204), (64, 196), (80, 188), (85, 165), (110, 155), (150, 157), (170, 150), (185, 137), (215, 128), (240, 135), (270, 128), (300, 130), (320, 143), (345, 165), (350, 195), (375, 200), (405, 203),
                 (425, 225), (443, 250), (442, 285), (455, 292), (475, 305), (490, 335), (493, 370), (487, 400), (470, 420), (450, 415), (448, 430), (440, 445), (425, 460), (405, 470), (380, 465), (360, 450), (352, 430), (350, 400), (345, 385),
                 (325, 395), (318, 420), (305, 445), (280, 447), (255, 440), (240, 445), (225, 462), (205, 467), (180, 460), (175, 480), (150, 492), (125, 495), (100, 485), (90, 465), (88, 440), (80, 430), (75, 405), (55, 410), (20, 410), (-10, 405),
                 (-60, 400), (-95, 370), (-105, 320), (-95, 265), (-60, 225)),
        'smith': ((1300, 25), (1308, 46), (1275, 48), (1250, 65), (1245, 85), (1232, 110), (1236, 140), (1240, 170), (1262, 192), (1285, 197), (1312, 185), (1325, 202), (1350, 206), (1375, 198), (1400, 178), (1460, 196), (1560, 182), (1592, 182), (1612, 200),
                  (1640, 202), (1660, 180), (1685, 172), (1692, 145), (1712, 118), (1712, 70), (1702, 30), (1690, -10), (1655, -58), (1590, -88), (1500, -100), (1410, -90), (1340, -55), (1300, -15)),
        'front': ((0, 672), (40, 655), (70, 650), (100, 650), (125, 642), (150, 643), (165, 658), (190, 658), (205, 670), (215, 685), (218, 705), (235, 702), (262, 715), (275, 730), (285, 755), (310, 775), (340, 785), (358, 800), (362, 835), (385, 845), (400, 865), (402, 895),
                  (395, 925), (380, 945), (380, 975), (352, 1015), (318, 1035), (265, 1036), (246, 995), (200, 962), (170, 930), (130, 930), (60, 975), (0, 985), (-60, 990), (-110, 985), (-150, 940), (-172, 880), (-160, 810), (-125, 750), (-80, 700), (-40, 676))}[which]
OPEN = {'low': ((750, 80), (845, 80), (840, 110), (755, 125), (690, 125), (680, 114), (742, 112)),
        'left': (((165, 300), (262, 300), (265, 325), (315, 338), (300, 360), (250, 345), (235, 335), (165, 335)), ((318, 380), (350, 380), (350, 430), (318, 440)), ((57, 380), (80, 380), (82, 430), (57, 425))),
        'smith': ((1340, 160), (1385, 120), (1425, 120), (1428, 168), (1470, 190), (1480, 160), (1495, 185), (1560, 184), (1610, 160), (1600, 190), (1540, 215), (1480, 230), (1420, 200)),
        'front': ((-10, 975), (60, 968), (100, 945), (112, 885), (190, 900), (200, 950), (245, 970), (245, 1005), (60, 1010))}[which]
DOME = {'low': (seen(702, 0, -0.10), np.array([1.32, 0.98, 1.15])), 'left': (seen(205, 300, -0.10), np.array([1.78, 1.00, 1.32])), 'smith': (seen(1472, 48, -0.10), np.array([1.78, 1.04, 1.34])), 'front': (seen(114, 838, -0.10), np.array([1.70, 1.08, 1.32]))}[which]      # middle and half widths of the crown

GROW = 1.07 if which == 'smith' else 1.10                                   # the painted balls overlap

def dome(px, py, r, k):
    """A ball that the painting shows at this pixel, laid on the dome of the crown."""
    if k < -1.1:
        return seen(px, py, k + 1)
    if k > 5:                                                               # the depth itself and 10 more
        return seen(px, py, k - 10)
    A = DOME[1] - 0.8 * r
    d = ray(px, py) / A
    o = (EYE_AT - DOME[0]) / A
    m = -(o @ d) / (d @ d)
    h = (np.maximum(0, 1 - ((o + m * d) ** 2).sum()) / (d @ d)) ** 0.5
    return EYE_AT + (m - k * h) * d * A

def shape(P):
    im = Image.new('L', (900, 700))
    ImageDraw.Draw(im).polygon([(x - X0, y - Y0) for x, y in P], fill=255)
    return np.argwhere(np.asarray(im) > 0)[:, ::-1] + [X0, Y0]

X0, Y0 = foot[0] - 420, foot[1] - 620
IN, HOLE = shape(EDGE), (np.concatenate([shape(q) for q in OPEN]) if which == 'left' else shape(OPEN))[::7]
RIM = np.array([np.linspace(a, b, 12) for a, b in zip(EDGE, EDGE[1:] + EDGE[:1])]).reshape(-1, 2)
INSET = set(map(tuple, IN))

def fill(have, n, share, r, gap, tone, rs, low_end):
    """More balls that close the crown where the painting does not show it: evenly spread over the dome, never outside the painted outline, never before a painted ball or the opening above the fork."""
    have, shown = np.array(have), len(SEEN)
    i = np.arange(n) + 0.5
    y, a = 1 - 2 * i / n, i * 2.399963
    D = np.stack([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)], 1)
    P = DOME[0] + D * (DOME[1] - 0.8 * r) * share
    q, m = pixel(P)
    ok = (D[:, 1] > low_end) & np.array([tuple(np.round(v).astype(int)) in INSET for v in q]) & (np.linalg.norm(q[:, None] - RIM[None], axis=2).min(1) > 0.80 * r * m)
    if share > 0.8:                                                          # behind the painted balls or beside them, and never far out on the painted side
        Q, mq = pixel(have[:shown, :3])
        before = (np.linalg.norm(q[:, None] - Q[None], axis=2) < 0.80 * (r * m[:, None] + have[None, :shown, 3] * mq)) & (EYE.depth(P * size @ TILT.T + GROUND)[:, None] < EYE.depth(have[:shown, :3] * size @ TILT.T + GROUND)[None] + 0.10)
        off = q[:, 1] + r * m < 6 if which in ('smith', 'low') else q[:, 0] + r * m < 6
        ok &= ~before.any(1) & ((D @ unit(EYE_AT - DOME[0]) < (0.45 if which == 'smith' else 0.62)) | off)
    ok &= ~((np.linalg.norm(q[:, None] - HOLE[None], axis=2).min(1) < 1.05 * r * m) & (P[:, 2] > (-0.45 if which == 'smith' else -0.20)))
    P, new = P[ok], []
    near = np.linalg.norm(P[:, None] - have[None, :, :3], axis=2) - 0.75 * have[None, :, 3] if share > 0.8 else np.full((len(P), 1), 9.0)
    near = near.min(1)
    while len(P) and near.max() > gap:
        k = int(near.argmax())
        s = r * rs.uniform(0.86, 1.14)
        new.append((*P[k], s, *tone(P[k], rs)))
        near = np.minimum(near, np.linalg.norm(P - P[k], axis=1) - 0.75 * s)
    return new

def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def hits(O, D, C, R):
    """How far each ray runs until it meets the first ball, 99 for none."""
    q = C[None] - O[:, None]
    b = (q * D[:, None]).sum(2)
    h = b * b - (q * q).sum(2) + R[None] ** 2
    t = np.where((h > 0) & (b > 0), b - np.sqrt(np.maximum(h, 0)), 99.0)
    return np.where(t > 0, t, 99.0).min(1)

def patch(have, r=0.27, most=12):
    """Balls for the hollows that one would look into when walking around the tree. Each one hides behind the painted balls or stands outside the picture."""
    A, new, found = DOME[1] * 0.84, [], []
    C, R = np.array(have)[:, :3], np.array(have)[:, 3]
    for e in (0.15, 0.45, 0.75):
        for a in 2 * np.pi * np.arange(24) / 24:
            v = np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)])
            F = frame(v, (0, 1, 0))
            g = np.arange(-1.7, 1.71, 0.085)
            u, w = [m.ravel() for m in np.meshgrid(g, g)]
            O = DOME[0] + 4 * v + u[:, None] * F[:, 0] + w[:, None] * F[:, 2]
            o, d = (O - DOME[0]) / A, np.tile(-v / A, (len(O), 1))
            b, dd = (o * d).sum(1), (d * d).sum(1)
            h = b * b - dd * ((o * o).sum(1) - 1)
            t = (-b - np.sqrt(np.maximum(h, 0))) / dd
            bad = (h > 0) & (O[:, 1] - v[1] * t > DOME[0][1] - 0.62) & (hits(O, np.tile(-v, (len(O), 1)), C, R * 0.96) > t + 0.30)
            found.append(O[bad] - v * (t[bad] + 0.45 * r)[:, None])
    H = np.concatenate(found)
    P = H[::max(1, len(H) // 1500)]
    P = np.concatenate([P + (DOME[0] - P) * k for k in (0, 0.12, 0.24)])      # also a little further in
    px, m = pixel(P)
    rim = np.stack([np.cos(np.arange(9) * 0.785), np.sin(np.arange(9) * 0.785)], 1) * np.where(np.arange(9) < 8, 0.98, 0)[:, None]
    hidden = np.zeros(len(P))
    for q in rim:
        D = np.array([ray(*z) for z in px + q * r * m[:, None]])
        L = np.linalg.norm(D, axis=1)
        far = np.linalg.norm(P - EYE_AT, axis=1) - r * (1 - (q * q).sum()) ** 0.5
        hidden += hits(np.tile(EYE_AT, (len(P), 1)), D / L[:, None], C, R) < far
    off = px[:, 1] + r * m < 4 if which in ('smith', 'low') else px[:, 0] + r * m < 4
    dark = np.hypot(px[:, 0] - 1502, px[:, 1] - 50) < 48                      # the dark gap with the branch, in the middle of the smith's oak
    P = P[((hidden >= 9) | off) & ~dark]
    while len(P) and len(new) < most:
        n = (np.linalg.norm(P[:, None] - H[None], axis=2) < r).sum(1)
        k = int(n.argmax())
        if n[k] < 25:
            break
        new.append((*P[k], r, 0.85, 0.66))
        H = H[np.linalg.norm(H - P[k], axis=1) > 1.15 * r]
        P = P[np.linalg.norm(P - P[k], axis=1) > 1.05 * r]
    print('hollow points', len(np.concatenate(found)), 'left', len(H), 'new balls', np.round(np.array(new)[:, :3], 2).tolist() if new else '')
    return new

rs = np.random.default_rng(seed + 100)
ALL = []
FIT = json.load(open('leaf_tones.json')).get(which) if os.path.exists('leaf_tones.json') else None        # measured by ballfit.py
for n, (px, py, rp, k, lit, deep) in enumerate(SEEN):
    lit, deep = FIT[n][:2] if FIT else (lit, deep)
    rp = rp * GROW
    r = rp / pixel(DOME[0])[1][0]
    for _ in range(3):
        P = dome(px, py, r, k)
        r = rp / pixel(P)[1][0]
    ALL.append((*P, r, lit, deep))
ALL += [(*dome(px, py, 0.27, k), rp / pixel(dome(px, py, 0.27, k))[1][0], *((1.10, 0.36) if which == 'smith' else (0.85, 0.62))) for px, py, rp, k in BACKED]
shade_of = lambda p, g: (0.72 + 0.35 * np.clip((DOME[0][1] + 0.3 - p[1]) / 0.8, 0, 1) + 0.1 * g.uniform(-1, 1), 0.80 - 0.35 * np.clip((DOME[0][1] + 0.3 - p[1]) / 0.8, 0, 1))
big = 0.33 if which == 'smith' else 0.31
ALL += fill(ALL, 900, 1, big, 0.155, shade_of, rs, -0.62)
ALL += fill(ALL, 900, 0.86, big, 0.08, shade_of, rs, -0.55)                # the holes that are left, a little further in
ALL += fill(ALL, 1500, 0.92, 0.23, 0.10, shade_of, rs, -0.55)               # small ones near the outline
if which != 'left':                                                         # this one is closed all round without it, and the opening above the fork stays free
    ALL += patch(ALL)
DARK = fill(ALL, 500, 0.72, 0.28, 0.26, lambda p, g: (1.40, 0.18), rs, -0.50)
BALLS, INNER, TONE = tuple(b[:4] for b in ALL), tuple(b[:4] for b in DARK), [b[4:] for b in ALL + DARK]
HUE = [f[2] if len(f) > 2 else None for f in FIT or []]                      # how warm the shade of a ball is, where it was measured
PEAK = [f[3] if len(f) > 3 else None for f in FIT or []]                     # how bright its lit leaves are
KNOWN = [i for i, f in enumerate(FIT or []) if len(f) > 3]
if KNOWN:                                                                   # a ball that the painting hides gets the light of the four measured ones next to it
    HUE, PEAK = HUE + [None] * (len(TONE) - len(HUE)), PEAK + [None] * (len(TONE) - len(PEAK))
    for i, b in enumerate(ALL + DARK):
        if i not in KNOWN:
            d2 = ((np.array([ALL[k][:3] for k in KNOWN]) - b[:3]) ** 2).sum(1) + 0.02
            near = np.argsort(d2)[:4]
            lit, deep, HUE[i], PEAK[i] = (np.array([FIT[KNOWN[k]] for k in near]) * (1 / d2[near])[:, None]).sum(0) / (1 / d2[near]).sum()
            TONE[i] = (1.40, 0.6 * deep) if i >= len(ALL) else (0.5 * lit + 0.5 * TONE[i][0], deep)
TINTS = [(0.0, '081004', '101a04', '161c05'), (0.25, '274a26', '4d6e21', '768636'), (0.5, '2d5a33', '5d7f27', 'cdc62e'), (0.75, '457a48', '95a83a', 'f8e83c'), (1.0, '6e9a58', 'bcc44a', 'fff6a0')]

UP = np.array([0.0, np.cos(LEAN), np.sin(LEAN)])                                # straight up in the scene, seen from the model: the layout leans the tree back, so that the lawn in front of it lies lower than the floor of the model


def soil(P):
    """Height above the lawn. Behind the tree the floor of the model counts."""
    return np.where(P[:, 2] > 0, P[:, 1] * UP[1] + P[:, 2] * UP[2], P[:, 1]).astype(F32)


def grown():
    """The wood as the painting shows it: limbs as pixel, depth, radius in pixels, roots by the pixels of their tips, and more of both at the back."""
    LIMBS = {'low': (((775, 140, 0.03, 20), (790, 115, 0.06, 12), (806, 100, 0.08, 9.5), (822, 84, 0.08, 7.5), (828, 62, 0.0, 6), (818, 36, -0.05, 5)), ((763, 140, 0.0, 24), (763, 112, 0.0, 17), (764, 85, 0.0, 14.5), (765, 50, 0.0, 12), (765, 0, 0.0, 9)),
                     ((750, 142, 0.02, 20), (728, 124, 0.05, 12), (703, 114, 0.08, 9.5), (676, 108, 0.10, 8), (645, 95, 0.14, 7), (610, 70, 0.20, 5.5)), ((757, 100, 0.10, 9), (735, 85, 0.35, 7.5), (712, 72, 0.70, 6))),
             'left': (((236, 508, 0.03, 27), (263, 483, 0.06, 18.5), (288, 466, 0.08, 14.5), (313, 453, 0.10, 12), (340, 441, 0.12, 10), (368, 429, 0.15, 8.5), (400, 412, 0.25, 7)), ((316, 449, 0.10, 9), (327, 426, 0.12, 8), (337, 404, 0.14, 7), (347, 383, 0.20, 6), (352, 350, 0.40, 5)),
                      ((345, 384, 0.20, 6), (325, 386, 0.20, 5.5), (305, 394, 0.30, 5)), ((207, 510, 0.0, 32), (206, 474, 0.02, 23), (211, 430, 0.0, 21), (216, 390, 0.0, 20), (219, 350, 0.0, 19), (219, 325, 0.02, 18)),
                      ((207, 335, 0.02, 11), (194, 318, 0.06, 9), (181, 300, 0.10, 8), (165, 265, 0.30, 6)), ((219, 330, 0.0, 13), (218, 305, 0.05, 10), (218, 260, 0.20, 7)), ((230, 335, 0.02, 11), (240, 315, 0.06, 9), (247, 298, 0.10, 8), (265, 255, 0.30, 6)),
                      ((232, 500, -0.16, 16), (243, 455, -0.14, 12.5), (250, 420, -0.02, 11), (270, 380, 0.05, 10), (288, 352, 0.0, 9), (297, 330, 0.05, 7)),
                      ((190, 516, 0.02, 26), (164, 501, 0.05, 15.5), (138, 477, 0.08, 12.5), (112, 452, 0.10, 11), (85, 439, 0.12, 9), (58, 430, 0.14, 8), (30, 421, 0.18, 6.5), (0, 405, 0.25, 6)),
                      ((72, 434, 0.13, 8), (67, 415, 0.14, 7.5), (64, 395, 0.16, 7), (66, 375, 0.25, 6), (80, 345, 0.45, 5)), ((210, 446, 0.10, 12), (208, 436, 0.50, 9), (206, 426, 0.76, 6))),
             'smith': (((1478, 262, 0.04, 29), (1450, 215, 0.06, 18), (1427, 191, 0.06, 13.5), (1399, 175, 0.05, 10), (1372, 165, 0.05, 7), (1346, 157, 0.04, 5), (1322, 146, 0.0, 4)), ((1413, 183, 0.10, 10), (1401, 155, 0.10, 7.5), (1388, 125, 0.16, 5.5), (1366, 90, 0.45, 4.5)),
                       ((1492, 262, 0.0, 34), (1490, 208, 0.0, 22), (1488, 170, 0.0, 19), (1491, 130, -0.03, 15), (1498, 60, 0.0, 12), (1500, 15, 0.05, 9)), ((1492, 140, -0.02, 13), (1525, 90, 0.10, 10), (1560, 50, 0.30, 7)), ((1492, 130, -0.05, 12), (1467, 85, -0.22, 9), (1440, 50, 0.05, 7)),
                       ((1508, 262, 0.03, 28), (1534, 213, 0.05, 17.5), (1556, 193, 0.08, 13.5), (1582, 179, 0.12, 9.5), (1608, 163, 0.16, 6.5), (1622, 128, 0.0, 5))),
             'front': (((92, 1066, 0.04, 32), (62, 1022, 0.07, 19), (40, 1001, 0.10, 15), (20, 993, 0.13, 12.5), (-6, 985, 0.16, 11), (-40, 965, 0.20, 9), (-80, 915, 0.30, 7)), ((110, 1066, 0.0, 42), (111, 1012, 0.0, 27), (118, 976, 0.0, 23), (141, 941, 0.02, 17), (165, 906, 0.05, 13), (190, 850, 0.15, 9)),
                       ((114, 985, 0.0, 15), (117, 940, 0.0, 11), (119, 900, 0.0, 9), (110, 850, 0.10, 7)), ((126, 1066, 0.03, 32), (150, 1022, 0.05, 19), (178, 998, 0.08, 14.5), (210, 984, 0.07, 12.5), (243, 978, 0.05, 10), (280, 955, 0.0, 7)))}[which]
    # the painting hides the foot of the low oak behind a figure: its roots stand in the table by direction further down
    # roots that the painting shows: middle of the visible root in pixels, how high that point lies above the lawn, half its width in pixels
    # they lie half in the ground: the middle of a root stands a little less than half its half width above it
    ROOTS = {'left': (((184, 566, 0.36, 20), (172, 590, 0.21, 18.5), (158, 607, 0.125, 16), (144, 617, 0.085, 13), (132, 621, 0.055, 9), (125, 620.5, 0.025, 5.5)),
                      ((194, 572, 0.36, 21), (188, 604, 0.18, 22.5), (180, 628, 0.095, 22), (169, 646, 0.050, 15.5), (161, 659, 0.024, 9)),
                      ((233, 568, 0.42, 21), (236, 600, 0.25, 21), (237, 623, 0.14, 22), (241, 641, 0.085, 21.5), (250, 658, 0.050, 15.5), (261, 673, 0.028, 9.5), (267, 684, 0.012, 5)),
                      ((236, 562, 0.45, 18), (249, 588, 0.30, 18), (268, 607, 0.20, 16), (287, 621, 0.145, 13.5), (305, 631, 0.115, 12), (322, 638, 0.080, 9), (337, 642, 0.040, 5.8))),
             'smith': (((1471, 268, 0.52, 22), (1452, 297, 0.31, 18), (1431, 315, 0.175, 11.5), (1413, 323.5, 0.135, 9), (1392, 331, 0.095, 7), (1375, 338, 0.050, 5.5), (1364, 344, 0.012, 3.8)),
                       ((1473, 285, 0.38, 21), (1466, 316, 0.20, 21), (1456, 342, 0.10, 19.5), (1444, 361, 0.048, 13), (1432, 375, 0.024, 8.5), (1424, 384, 0.010, 5)),
                       ((1508, 285, 0.38, 20), (1515, 316, 0.19, 18), (1525, 342, 0.095, 15.5), (1536, 361, 0.045, 11), (1544, 376, 0.022, 7.5), (1549, 387, 0.010, 4.5)),
                       ((1514, 268, 0.46, 22), (1534, 303, 0.23, 18), (1561, 328, 0.115, 13), (1583, 340, 0.075, 11), (1601, 348, 0.045, 8), (1615, 354, 0.018, 5))),
             'front': (((82, 1088, 0.38, 24), (58, 1121, 0.21, 20.5), (34, 1141, 0.120, 16.5), (10, 1153, 0.080, 14), (-12, 1163, 0.050, 10.5), (-32, 1173, 0.018, 6.5)),
                       ((82, 1096, 0.42, 26), (68, 1135, 0.23, 23), (53, 1163, 0.115, 18.5), (38, 1185, 0.058, 13), (24, 1204, 0.028, 8.8), (14, 1217, 0.011, 5.5)),
                       ((122, 1092, 0.42, 27), (129, 1133, 0.24, 27), (137, 1167, 0.13, 25), (145, 1192, 0.075, 19), (152, 1212, 0.045, 14), (156, 1229, 0.022, 9.5)),
                       ((126, 1088, 0.42, 23), (153, 1126, 0.27, 21), (184, 1154, 0.165, 18.5), (212, 1168, 0.125, 15.5), (236, 1177, 0.090, 12), (254, 1184, 0.050, 8))),
             'low': ()}[which]

    def dive(P, rad):
        """A root ends in the ground: its thin tip goes on a little below the grass."""
        w = (P[-1] - P[-2]) * [1, 0, 1]
        return P + [P[-1] + (P[-1] - P[-2]) * 0.05 / np.linalg.norm(w) - [0, 0.030, 0]], rad + [0.75 * rad[-1]]
    out = []
    for pts in LIMBS:
        P = [seen(x, y, z) for x, y, z, _ in pts]
        out.append((P, [r / pixel(p)[1][0] for p, (_, _, _, r) in zip(P, pts)]))
    at = np.array([seen(*{'low': (763, 160), 'left': (215, 540), 'smith': (1492, 262), 'front': (109, 1060)}[which], 0)[0], 0, 0])
    for pts, rad in (([(0.03, 0.72, -0.08), (0.04, 0.96, -0.14), (0.05, 1.32, -0.36), (0.16, 1.62, -0.62), (0.36, 1.95, -0.80)], [0.17, 0.150, 0.105, 0.075, 0.052]), ([(-0.03, 0.72, -0.08), (-0.04, 0.96, -0.14), (-0.05, 1.30, -0.36), (-0.16, 1.60, -0.62), (-0.40, 1.92, -0.78)], [0.17, 0.150, 0.105, 0.075, 0.055])):
        out.append(([at + p for p in np.array(pts)], rad))
    feet = []
    for pts in ROOTS:
        P = [EYE_AT + ray(x, y) * (h - EYE_AT @ UP) / (ray(x, y) @ UP) for x, y, h, _ in pts]
        feet.append(dive(P, [r / pixel(p)[1][0] for p, (_, _, _, r) in zip(P, pts)]))
    thick = {'smith': 1.0, 'front': 1.0, 'left': 1.0, 'low': 0.64}[which]
    for deg, long, bend in {'smith': ((248, 0.87, 0.02), (295, 0.85, 0.05)), 'left': ((248, 0.87, -0.05), (280, 0.75, -0.06)), 'front': ((240, 0.87, 0.0), (266, 0.78, -0.05)), 'low': ((62, 0.38, 0.02), (118, 0.42, 0.0), (177, 0.52, 0.02), (214, 0.62, -0.04), (262, 0.78, -0.04), (307, 0.74, 0.04), (352, 0.50, 0.04))}[which]:      # behind the tree, where the painting shows none
        way, side = np.array([np.cos(np.radians(deg)), 0, np.sin(np.radians(deg))]), np.array([-np.sin(np.radians(deg)), 0, np.cos(np.radians(deg))])
        s = np.array([0.17, 0.28, 0.42, 0.42 + 0.45 * (long - 0.42), long]) if long > 0.5 else np.array([0.16, 0.24, 0.31, 0.36, long])
        fall = -0.33 * way @ [np.cos(np.radians(110)), 0, np.sin(np.radians(110))] if which == 'low' else 0          # this one stands twice in the picture, turned by 0 and by 40 degrees: its roots follow the lawn half way between
        feet.append(dive([at + way * u + side * bend * w + [0, h + fall * max(u - 0.25, 0), 0] for u, w, h in zip(s, (0, 0.05, 0.3, 1, 0.8), (0.28, 0.15, 0.08, 0.03, -0.005) if which == 'low' else (0.42, 0.24, 0.115, 0.04, -0.005))], list(thick * np.array([0.150, 0.155, 0.115, 0.078, 0.042]))))
    return out, feet, at, {'smith': 0.362, 'front': 0.342, 'left': 0.312, 'low': 0.252}[which]
FLAT = 0.98                                                                     # a ball is a dome: so much of its width is its height
MID, RAD = np.array([b[:3] for b in BALLS + INNER]), np.array([b[3] for b in BALLS + INNER])
ROUND = np.array([1, 1 / FLAT, 1])                                              # stretched like this every dome is a ball
HEART = DOME[0] + [0, 0.10, -0.38], DOME[1] * [0.58, 0.44, 0.24]              # the dark middle of the crown
if which == 'left':                                                              # behind the opening above the fork, in which the painting shows the branches
    HEART = DOME[0] + [0, 0.12, -0.52], DOME[1] * [0.60, 0.50, 0.30]

# wood: limbs and roots as (points, radii), FOOT the middle of the trunk on the floor, WAIST half its width where it is narrowest
rng.normal(size=12)                                                             # the draws of a table that is gone: without them every leaf would lie elsewhere
limbs, roots, FOOT, WAIST = grown()
TURN = np.array([np.arctan2(*(np.mean(p[2:-1], 0) - FOOT)[[2, 0]]) for p, _ in roots])                  # the way each root goes


def grain(P):
    """The wood along its growth: angle around the trunk, distance from its axis, and the way down the trunk and out along a root, which goes on below zero."""
    x, z = P[:, 0] - FOOT[0], P[:, 2]
    r = np.hypot(x, z)
    return np.arctan2(z, x), r, P[:, 1] - 0.75 * np.maximum(r - 0.36, 0) * step(0.62, 0.30, P[:, 1])


def along(P, n, s, seed):
    """Soft noise that runs along the growth: n bumps for each radian around the trunk, s for each metre of the way."""
    a, _, q = grain(P)
    return noise(np.stack([n * np.cos(a), s * q, n * np.sin(a)], 1).astype(F32), 1.0, seed)


def column(P):
    return tube(P * np.array([1, 1, 1.08], F32), [FOOT + [0, y, 0] for y in (-0.30, 0.06, 0.20, 0.40, 0.80)], np.array([1.10, 1.06, 1.02, 1.00, 1.02]) * WAIST, 0.02)


def fin(P, pts, rad):
    """A root: round on top, and under its middle it goes on down into the ground like a wall, so that no light shines through below it."""
    d = tube(P, pts, rad, 0.03)
    for a, b, ra, rb in zip(pts[:-1], pts[1:], rad[:-1], rad[1:]):
        e, q = b - a, P - a
        l2 = max(float(e[0] ** 2 + e[2] ** 2), 1e-6)
        t = np.clip((q[:, 0] * e[0] + q[:, 2] * e[2]) / l2, 0, 1)
        o = q - t[:, None] * e
        v = np.sqrt(o[:, 0] ** 2 + o[:, 2] ** 2 + np.maximum(o[:, 1], -0.50 * o[:, 1]) ** 2) - ra - t * (rb - ra)
        d = np.minimum(d, v / (1 + 0.6 * e[1] ** 2 / l2) ** 0.5)
    return d.astype(F32)


def bare(P):
    """The wood without its bark: a thick closed column that goes down to the ground, roots that flow out of its lowest third, the limbs."""
    d = column(P)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.04), 0.030)
    foot = np.full(len(P), 9.0, F32)
    for pts, rad in roots:
        foot = smin(foot, fin(P, pts, rad), 0.03)                                   # neighbours stay apart, with a deep hollow between them
    d = smin(d, foot, 0.09)
    low_ = step(1.10, 0.60, P[:, 1])
    ribs = 0.009 * along(P, 2.3, 0.9, 61) + 0.005 * along(P, 5.2, 1.5, 62)              # soft ribs that run down the trunk and out along the roots
    return d + (0.008 * noise(P, 3.1, 5) + 0.004 * noise(P, 7.0, 6) + ribs) * low_       # and soft bulges


def seat(O, D, far):
    """Where lines of sight O + t D meet the bare wood, and the way the wood looks there."""
    t = np.full(len(O), far, float)
    for _ in range(90):
        t += np.clip(0.75 * bare((O + t[:, None] * D).astype(F32)), -0.02, 0.10)
    P = (O + t[:, None] * D).astype(F32)
    return P, normals(bare, P, 0.006)


# grooves of the bark that the painting shows: pixels along the line, half its width in pixels, how deep it is (1 a full groove), and whether an end runs out softly (1) or goes on into a hollow (0)
GROOVES = {
    'left': ((((209, 540), (211, 556), (210, 575), (210, 598), (208, 613), (207, 632), (210, 650)), 2.8, 0.7, 1, 0), (((191, 545), (187, 560), (182, 573), (177, 585), (172, 595), (166, 604), (158, 616), (149, 630)), 2.7, 1.05, 1, 0),
             (((181, 474), (181, 490), (181, 505), (183, 518), (184, 531), (182, 545), (181, 557)), 2.2, 0.8, 0, 1), (((174, 505), (174, 520), (173, 536), (170, 552)), 1.8, 0.45, 1, 1),
             (((237, 543), (238, 556), (240, 569), (244, 584), (247, 594), (251, 606), (256, 620), (261, 631)), 2.0, 0.9, 1, 0), (((251, 560), (249, 568), (243, 572)), 1.7, 0.6, 1, 1), (((258, 552), (259, 566), (261, 577)), 1.8, 0.7, 1, 1),
             (((262, 588), (264, 602), (268, 616)), 1.8, 0.45, 1, 1), (((229, 505), (229, 517), (231, 527), (234, 535), (238, 537)), 1.9, 0.75, 1, 1), (((250, 499), (246, 512), (248, 524), (253, 529), (259, 527), (264, 518), (265, 505)), 1.9, 0.85, 1, 1),
             (((262, 498), (267, 499), (272, 497)), 2.6, 0.9, 1, 1), (((238, 455), (235, 468), (233, 480), (232, 493), (231, 506)), 3.2, 1.25, 0, 1), (((213, 502), (214, 516), (211, 534)), 1.9, 0.5, 1, 1),
             (((201, 484), (200, 502), (199, 522), (200, 538)), 1.8, 0.35, 1, 1), (((221, 541), (224, 558), (227, 577)), 1.7, 0.45, 1, 1), (((227, 592), (222, 606), (217, 621), (213, 634)), 2.4, 0.6, 1, 0),
             (((176, 611), (183, 605), (190, 604), (196, 609)), 1.7, 0.55, 1, 1), (((294, 625), (291, 632), (293, 642)), 1.9, 0.7, 1, 1), (((198, 556), (197, 574), (195, 590)), 1.7, 0.4, 1, 1), (((231, 556), (232, 574), (230, 590)), 1.6, 0.35, 1, 1),
             (((190, 492), (190, 508), (192, 524)), 1.7, 0.4, 1, 1), (((222, 486), (221, 502), (222, 520)), 1.6, 0.35, 1, 1), (((168, 556), (165, 574), (159, 592), (150, 604)), 1.7, 0.4, 1, 1), (((243, 486), (241, 500), (240, 514)), 1.7, 0.4, 1, 1)),
    'smith': ((((1484, 216), (1480, 236), (1478, 252), (1477, 267), (1474, 281), (1471, 297)), 2.1, 1.35, 1, 1), (((1462, 226), (1458, 242), (1456, 256)), 1.9, 0.75, 1, 1), (((1462, 272), (1457, 294), (1451, 308), (1446, 321), (1438, 334), (1432, 348), (1426, 360)), 2.3, 1.2, 1, 0),
              (((1493, 236), (1492, 256), (1491, 280), (1492, 306), (1493, 326), (1492, 348), (1490, 362)), 2.8, 1.1, 1, 0), (((1503, 236), (1499, 246), (1496, 256)), 1.7, 0.5, 1, 1), (((1511, 280), (1508, 296), (1504, 314), (1502, 326)), 2.0, 0.9, 1, 1),
              (((1518, 320), (1511, 330), (1507, 344)), 1.9, 0.9, 1, 1), (((1536, 316), (1542, 334), (1548, 352), (1555, 370)), 2.5, 1.1, 1, 0), (((1477, 304), (1473, 315), (1469, 326)), 1.8, 0.65, 1, 1),
              (((1518, 192), (1516, 206), (1516, 220), (1519, 236)), 3.2, 1.4, 0, 1), (((1464, 190), (1463, 204), (1464, 219), (1463, 232)), 2.6, 1.2, 0, 1), (((1487, 208), (1488, 226), (1487, 244)), 1.7, 0.5, 1, 1), (((1503, 206), (1504, 224), (1505, 242)), 1.7, 0.4, 1, 1),
              (((1449, 238), (1449, 254), (1446, 272)), 1.7, 0.5, 1, 1), (((1521, 252), (1522, 272), (1520, 292)), 1.8, 0.4, 1, 1), (((1534, 262), (1533, 282), (1535, 300)), 1.7, 0.35, 1, 1), (((1485, 300), (1483, 318), (1481, 336)), 1.7, 0.45, 1, 1),
              (((1470, 238), (1467, 256), (1464, 270)), 1.6, 0.45, 1, 1), (((1530, 330), (1526, 340), (1522, 352)), 1.7, 0.45, 1, 1), (((1440, 196), (1446, 208), (1451, 222)), 1.7, 0.45, 1, 1)),
    'front': ((((72, 986), (78, 1002), (79, 1018), (76, 1040)), 4.5, 1.3, 0, 1), (((146, 984), (139, 1000), (136, 1016), (134, 1040)), 4.5, 1.2, 0, 1), (((92, 1100), (95, 1125), (97, 1150), (96, 1176), (98, 1192)), 4.5, 1.1, 1, 0),
              (((60, 1118), (50, 1136), (40, 1150), (28, 1163), (14, 1174)), 3.6, 1.1, 1, 0), (((157, 1132), (162, 1152), (165, 1172), (168, 1188)), 3.6, 0.9, 1, 0), (((114, 1086), (113, 1112), (114, 1136)), 3.0, 0.4, 1, 1), (((64, 1050), (61, 1076), (57, 1100)), 3.0, 0.45, 1, 1),
              (((76, 1080), (76, 1106), (72, 1130), (66, 1150)), 2.8, 0.45, 1, 1), (((134, 1076), (136, 1100), (134, 1122)), 2.8, 0.35, 1, 1)),
    'low': ((((745, 122), (746, 140), (744, 160)), 2.8, 0.7, 0, 1), (((771, 122), (771, 140), (774, 160)), 2.8, 0.7, 0, 1), (((754, 165), (753, 190), (753, 222)), 3.2, 0.9, 1, 0), (((781, 165), (785, 185), (793, 208), (800, 222)), 2.6, 0.7, 1, 0),
            (((738, 170), (733, 192), (722, 214)), 2.6, 0.7, 1, 0), (((762, 150), (763, 170), (761, 190)), 2.4, 0.4, 1, 1))}
# and those on the sides that it does not show: angle around the trunk in degrees (270 lies behind) and height
BEHIND = ((((205, 0.98), (207, 0.72), (204, 0.45), (208, 0.20)), 0.018, 0.8), (((222, 0.80), (225, 0.55), (222, 0.34)), 0.017, 0.6), (((243, 1.02), (240, 0.78), (244, 0.55)), 0.018, 0.7), (((262, 0.88), (266, 0.62), (265, 0.35), (266, 0.10)), 0.024, 0.9),
          (((284, 1.00), (281, 0.80), (285, 0.60), (283, 0.44)), 0.018, 0.7), (((303, 0.70), (306, 0.50), (310, 0.30), (316, 0.10)), 0.018, 0.8), (((322, 1.00), (320, 0.76), (325, 0.52)), 0.017, 0.7), (((342, 0.86), (340, 0.60), (343, 0.36), (342, 0.14)), 0.018, 0.8),
          (((254, 0.50), (250, 0.33), (252, 0.22)), 0.016, 0.5), (((2, 0.98), (4, 0.74), (0, 0.54)), 0.017, 0.7), (((190, 0.84), (187, 0.64), (189, 0.48)), 0.016, 0.6))


def lines():
    """All grooves on the bare wood: points, the way the wood looks there, half the width in metres, depth, the two ends."""
    G = GROOVES[which]
    q = np.concatenate([np.array(g[0], float) for g in G])
    P, N = seat(np.tile(EYE_AT, (len(q), 1)), unit(np.array([ray(*v) for v in q])), np.linalg.norm(EYE_AT) - 2.2)
    a, h = np.array([v for g in BEHIND for v in g[0]]).T
    D = np.stack([np.cos(np.radians(a)), 0 * a, np.sin(np.radians(a))], 1)
    P1, N1 = seat(FOOT + D + np.stack([0 * a, h, 0 * a], 1), -D, 0.0)
    w = np.concatenate([np.repeat([g[1] for g in G], [len(g[0]) for g in G]) / pixel(P)[1], np.repeat([g[1] for g in BEHIND], [len(g[0]) for g in BEHIND]) * WAIST / 0.32])
    P, N, out, k = np.concatenate([P, P1]), np.concatenate([N, N1]), [], 0
    for g in G + tuple((*g, 1, 1) for g in BEHIND):
        n = len(g[0])
        out.append((P[k:k + n], N[k:k + n], w[k:k + n], *g[2:]))
        k += n
    return out


LINES = lines()


def furrows(P):
    """Bark, 0 to 1 each: the grooves, the wide soft hollow around them, and the rounded ridges beside them."""
    f, w, g = np.zeros(len(P), F32), np.zeros(len(P), F32), np.zeros(len(P), F32)
    for i, (L, N, wid, much, a0, a1) in enumerate(LINES):
        far = 5.0 * wid.max()
        m = np.flatnonzero(((P > L.min(0) - far) & (P < L.max(0) + far)).all(1))
        if not len(m):
            continue
        Q, run = P[m], np.concatenate([[0], np.cumsum(np.linalg.norm(L[1:] - L[:-1], axis=1))])
        wave = np.stack([noise(Q, 9.0, 70 + 2 * i), 0.3 * noise(Q, 9.0, 90 + i), noise(Q, 9.0, 71 + 2 * i)], 1) * 0.5 * wid.max()              # no line is straight
        swell = 1 + 0.35 * noise(Q, 11.0, 120 + i)                                                   # now wider, now narrower
        Q = Q + wave
        best, u, r = np.full(len(m), 1e9), np.zeros(len(m)), np.ones(len(m))
        for k in range(len(L) - 1):
            a, b = L[k], L[k + 1]
            t = np.clip((Q - a) @ (b - a) / max(float((b - a) @ (b - a)), 1e-12), 0, 1)
            q, n = Q - a - t[:, None] * (b - a), N[k] + t[:, None] * (N[k + 1] - N[k])
            off = (q * n).sum(1)
            d = (q * q).sum(1) - off * off + np.maximum(np.abs(off) - 0.05, 0) ** 2 * 9          # along the surface; what lies far below or above it does not count
            c = d < best
            best[c], u[c], r[c] = d[c], (run[k] + t[c] * (run[k + 1] - run[k])) / run[-1], (wid[k] + t[c] * (wid[k + 1] - wid[k]))
        d = np.sqrt(np.maximum(best, 0)) / (r * swell)
        run = much * (step(-0.04, 0.30, u) if a0 else 1) * (step(1.04, 0.70, u) if a1 else 1) * (0.85 + 0.3 * noise(P[m], 7.0, 150 + i))
        f[m] = np.maximum(f[m], run * np.exp(-0.5 * d * d))
        w[m] = np.maximum(w[m], run * np.exp(-0.5 * (d / 2.3) ** 2))
        g[m] = np.maximum(g[m], run * np.exp(-0.5 * ((d - 2.9) / 0.9) ** 2))
    return f, w, g


def trunk_f(P):
    f, w, g = furrows(P)
    return bare(P) + 0.008 * f + 0.005 * w - 0.003 * g


def courses(P):
    """The ways of the growth for each point, two at most: places on a sheet that runs around and along the trunk, a limb or a root, in metres, and how much each counts."""
    D = np.stack([column(P)] + [tube(P, pts, rad, 0.03) for pts, rad in limbs + roots], 1)
    near = np.argsort(D, 1)[:, :2]
    d = np.take_along_axis(D, near, 1)
    w = step(0.05, 0.0, d[:, 1] - d[:, 0]) * 0.5
    out = []
    for k, much in ((0, 1 - w), (1, w)):
        Q = np.zeros((len(P), 3), F32)
        for b in np.unique(near[:, k]):
            m = np.flatnonzero((near[:, k] == b) & (much > 0.01))
            if not len(m):
                continue
            if b == 0:
                a, r, q = grain(P[m])
                Q[m] = np.stack([1.15 * WAIST * np.cos(a), q, 1.15 * WAIST * np.sin(a)], 1)
                continue
            pts, rad = (limbs + roots)[b - 1]
            L = np.array(pts, float)
            way = unit(np.gradient(L, axis=0))
            side = unit(np.cross(way, np.tile([0.0, 1.0, 0.0] if np.abs(way[:, 1]).mean() < 0.75 else [0.0, 0.0, 1.0], (len(L), 1))))
            top = np.cross(side, way)
            run, best = np.concatenate([[0], np.cumsum(np.linalg.norm(L[1:] - L[:-1], axis=1))]), np.full(len(m), 1e9)
            for j in range(len(L) - 1):
                e = L[j + 1] - L[j]
                s = np.clip((P[m] - L[j]) @ e / max(float(e @ e), 1e-12), 0, 1)
                o = P[m] - L[j] - s[:, None] * e
                c = (o * o).sum(1)
                ok = c < best
                best[ok] = c[ok]
                S, U = side[j] + s[:, None] * (side[j + 1] - side[j]), top[j] + s[:, None] * (top[j + 1] - top[j])
                a = np.arctan2((o * U).sum(1), (o * S).sum(1))
                R = 0.6 * (rad[j] + s * (rad[j + 1] - rad[j])) + 0.03
                Q[m[ok]] = np.stack([R * np.cos(a) + 7 * b, run[j] + s * (run[j + 1] - run[j]), R * np.sin(a)], 1)[ok]
        out.append((Q, much))
    return out


def bark(P):
    """Fine bark: narrow cracks of uneven length that run along the growth, 0 to 1, and the height of the ridges between them, about -1 to 1."""
    crack, high = np.zeros(len(P), F32), np.zeros(len(P), F32)
    for Q, much in courses(P):
        wave = 0.013 * noise(Q * [7.0, 5.0, 7.0], 1.0, 201)
        S = Q + np.stack([wave, 0 * wave, 0.013 * noise(Q * [7.0, 5.0, 7.0], 1.0, 202)], 1)
        a, b = noise(S * [30.0, 3.6, 30.0], 1.0, 203), noise(S * [62.0, 7.5, 62.0], 1.0, 204)
        some = step(-0.25, 0.45, noise(S * [11.0, 4.5, 11.0], 1.0, 205))
        crack += much * some * np.exp(-0.5 * (a / 0.20) ** 2)
        high += much * (0.7 * a + 0.5 * b)
    return crack, high


def region(P):
    """The trunk, a limb or a root: each gets places of its own in the texture, so that a root never lies over the foot of the trunk behind it."""
    root, limb = np.stack([fin(P, pts, rad) for pts, rad in roots]), np.stack([tube(P, pts, rad, 0.04) for pts, rad in limbs])
    return np.where((P[:, 1] < 0.50) & (root.min(0) < column(P)), 1 + root.argmin(0), np.where(P[:, 1] > 1.12, 20 + limb.argmin(0), 0))


wood = [Part('wood', trunk_f, (-1.95, -0.52, -1.45), (1.95, 2.90, 1.85), 0.0125, 13500, lambda P, N: trunk_paint(P, N), keep=lambda V: (V[:, 1] > np.maximum(-0.40 * np.hypot(V[:, 0], V[:, 2]) - 0.03, -0.46)) if which in ('left', 'low') else soil(V) > -0.05, group=region)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = np.minimum(np.minimum(FW(P), ellipsoid(P, *HEART)), soil(P))
        for c, r in zip(MID, RAD):
            d = np.minimum(d, ellipsoid(P, c, r * np.array([1, FLAT, 1])))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5)


cached(section(__file__, '# crown', '# paint of the wood') + f'{seed} ' + which, wood, make_wood)

# paint of the wood
# colours of the wood, measured in the painting and set by trunkfit.py: place in pixels, colour under the light of the scene. The sides that the painting does not show get the same tones by height, by root and by the hollows between the roots
TONES = {
    'left': '248,440,63431d 320,440,2e1b0f 332,440,3e2812 344,440,55361a 356,440,66471c 242,451,6b461e 314,451,422712 326,451,5c3c1f 236,461,381907 248,461,583313 272,461,251709 284,461,34200c 296,461,55351d 308,461,6b4826 182,472,231606 194,472,2a1b07 206,472,3a2a0d 218,472,472d12 230,472,3a1c0b 242,472,211007 254,472,211207 266,472,342010 278,472,633f1e 290,472,67431d 188,482,2a1807 200,482,302008 212,482,4b371f 224,482,4e2f1c 236,482,201107 248,482,34210f 260,482,57381d 272,482,734726 158,493,49300c 170,493,3f2609 182,493,3b2309 194,493,372008 206,493,452d12 218,493,6d4b2b 230,493,5f3921 242,493,4d3117 254,493,71492a 266,493,805233 164,503,643e13 176,503,422b0d 188,503,42290c 200,503,4f310f 212,503,643c1f 224,503,74472e 236,503,51341c 248,503,6e4325 260,503,7d5239 170,514,5a3717 182,514,513313 194,514,512f14 206,514,5a371a 218,514,71472b 230,514,6c412c 242,514,825035 254,514,764b2f 176,524,5e3c1b 188,524,593618 200,524,553316 212,524,623f23 224,524,825237 236,524,7d5235 248,524,975930 260,524,89542e 170,535,784b25 182,535,734522 194,535,5d371a 206,535,5a361c 218,535,633c25 230,535,754931 242,535,8d5c44 254,535,8f5a3d 164,545,7e5329 176,545,7c4f29 188,545,55331c 200,545,643e21 212,545,633d21 224,545,774a2e 236,545,7e513d 248,545,865640 260,545,7f563d 170,556,7a4d2f 182,556,744b2c 194,556,613a20 206,556,724726 218,556,794a2b 230,556,7a4f38 242,556,7f523e 254,556,8c573d 266,556,886042 164,566,905636 176,566,885935 188,566,7c4b28 200,566,653e20 212,566,653e1e 224,566,7f4e31 236,566,96644c 248,566,764a32 260,566,865937 170,575,8a5938 182,575,a06439 194,575,6c3e1f 206,575,734723 218,575,623c21 230,575,815242 242,575,835743 254,575,855949 266,575,7b543f 164,586,945e3c 176,586,9e5e3c 188,586,6a3f24 200,586,603a21 212,586,734829 224,586,6a4227 236,586,7c5444 248,586,8d6153 260,586,7f584c 158,596,8d5c42 170,596,b06c45 182,596,7f5237 194,596,663c22 206,596,6e4422 218,596,603e22 230,596,784c33 242,596,9e6c61 254,596,91665c 266,596,644538 152,607,c28264 164,607,a06442 176,607,a1694b 188,607,5e3722 200,607,66402a 212,607,4d311a 224,607,67422b 236,607,714b41 248,607,a07166 260,607,805c53 272,607,614841 134,617,eb9a84 146,617,ea9266 158,617,8f5a36 170,617,9e6a4a 182,617,734c36 194,617,734933 206,617,553620 218,617,52331e 230,617,6a4637 242,617,78584f 254,617,9e6d62 266,617,7f574e 278,617,704b44 290,617,5b4039 140,628,d79164 152,628,b87e3e 164,628,9b6a52 176,628,835740 188,628,6c4836 200,628,62442e 212,628,412a1a 224,628,5b3b22 236,628,4c3817 248,628,694f3a 260,628,8e5e47 272,628,836641 284,628,85624c 296,628,6b513d 308,628,5a493e 158,638,b97b4d 170,638,895940 182,638,835c42 194,638,584528 218,638,3c2818 230,638,60491e 242,638,4b4517 254,638,645934 302,638,645537 314,638,4a3d2e 326,638,61473e 176,649,6e513c 188,649,655130 224,649,72542b 236,649,5f4c1f 248,649,4d421d 242,659,72632a 254,659,584a1f 260,670,645030 266,680,564331 187,314,5c3d28 199,314,5c3d27 211,314,5c3d26 235,314,5c3d26 67,398,5c442b 61,408,5d432b 337,408,472d1a 31,419,5c3f27 67,419,5d422a 331,419,442c19 49,429,5c4028 61,429,5c4029 73,429,5c4029 325,429,3f2816 79,440,5d4029',
    'smith': '1384,172,6d4320 1396,172,5c3b1b 1408,172,462b15 1576,172,251307 1600,172,403215 1402,183,85562c 1414,183,513316 1426,183,2d1a0b 1474,183,6c4722 1570,183,2a190d 1582,183,422d14 1420,193,774f27 1432,193,634322 1444,193,3c230f 1456,193,1b1007 1468,193,39220e 1480,193,6b431b 1492,193,432809 1504,193,2d1c07 1516,193,2a1307 1528,193,1d0f07 1540,193,1f1107 1552,193,2d1b0e 1564,193,3a2615 1438,204,7c4e2b 1450,204,523119 1462,204,2a1709 1474,204,6e4624 1486,204,502f11 1498,204,331e07 1510,204,301809 1522,204,1f0f07 1534,204,2c1b0c 1546,204,482d18 1444,214,7e512f 1456,214,59391e 1468,214,56351f 1480,214,5e3b1f 1492,214,47280e 1504,214,361e0c 1516,214,2e180c 1528,214,3b230e 1540,214,412d18 1450,225,6f4527 1462,225,5c3a23 1474,225,614029 1486,225,593519 1498,225,3d2510 1510,225,3c2410 1522,225,392310 1534,225,40270e 1456,235,905c36 1468,235,774a31 1480,235,724525 1492,235,5c371d 1504,235,422812 1516,235,432c15 1528,235,452913 1540,235,3b2913 1450,246,a26742 1462,246,8c5536 1474,246,995e39 1486,246,653d22 1498,246,563418 1510,246,4c321a 1522,246,3e2a16 1534,246,3c2712 1456,256,a66544 1468,256,ad6b4c 1480,256,8f5636 1492,256,744729 1504,256,57351b 1516,256,483021 1528,256,402a19 1540,256,442e19 1450,267,aa6e41 1462,267,ad6c4e 1474,267,b77049 1486,267,9c6341 1498,267,56371d 1510,267,593922 1522,267,4c3226 1534,267,49331f 1444,277,955e36 1456,277,b0694a 1468,277,c37956 1480,277,976048 1492,277,794727 1504,277,6c4427 1516,277,4f3426 1528,277,483122 1540,277,402d1b 1450,288,db8a71 1462,288,ba6c45 1474,288,935a38 1486,288,915735 1498,288,57351e 1510,288,6f462e 1522,288,473025 1534,288,493027 1546,288,362816 1444,298,bc7450 1456,298,c87449 1468,298,c27d60 1480,298,8d553b 1492,298,563219 1504,298,9d613a 1516,298,4b3124 1528,298,493129 1540,298,463023 1552,298,352c12 1426,307,865330 1438,307,e9936f 1450,307,bf6c45 1462,307,e99b89 1474,307,985d39 1486,307,6d4223 1498,307,6e4324 1510,307,5f3a21 1522,307,573a30 1534,307,452d23 1546,307,3d2c22 1420,318,db8e69 1432,318,eb9d6f 1444,318,cb7349 1456,318,e9946e 1468,318,b36f4b 1480,318,613c23 1492,318,523117 1504,318,7d4b2b 1516,318,935e44 1528,318,4e3a30 1540,318,412d1f 1552,318,433027 1402,328,eca789 1414,328,eca386 1426,328,eca158 1438,328,cf7e43 1450,328,db9a86 1462,328,cb866c 1474,328,5a3825 1486,328,50341d 1498,328,4c2f1d 1510,328,bb7450 1522,328,865842 1534,328,312316 1546,328,3f2f21 1558,328,4b372c 1570,328,3e2d1f 1582,328,2f2019 1372,339,ea9e73 1384,339,e79b5b 1396,339,d59d52 1408,339,d89b4f 1420,339,ecb032 1432,339,d59628 1444,339,c3895a 1456,339,c9905d 1468,339,593521 1480,339,3b2819 1492,339,312213 1504,339,8d5537 1516,339,cc896e 1528,339,78593b 1540,339,3a2913 1552,339,544625 1564,339,52461f 1576,339,4e3d1d 1588,339,3e2b20 1600,339,2d1f18 1438,349,a7786c 1450,349,bc973e 1462,349,674c1b 1474,349,413219 1486,349,3d3116 1498,349,35260f 1510,349,a77539 1522,349,a98b3b 1534,349,6e5823 1546,349,281e0f 1582,349,4d4627 1594,349,473727 1606,349,453725 1444,360,8b5f48 1456,360,6b551d 1468,360,514020 1480,360,645f14 1504,360,4f481c 1516,360,988531 1528,360,d6a360 1540,360,755339 1438,370,754b3f 1450,370,5d482b 1534,370,dd9d87 1546,370,432e21 1420,381,88613c 1432,381,b27b46 1540,381,e5aa8d 1552,381,2c2112 1396,140,5c3b23 1402,149,5b3a21 1352,159,6c4327 1364,159,6b4326 1396,159,5b3a20 1408,159,57361e 1369,168,6a4224 1380,168,674022 1391,168,5f3b20 1402,168,5a381e 1413,168,53351a',
    'front': '126,930,2b1507 140,930,321d0a 155,930,5c3913 119,942,301808 134,942,38200c 147,942,613a13 98,954,1e0f07 113,954,2e1708 126,954,452911 140,954,653f1b 92,966,1f1007 105,966,291507 119,966,452913 134,966,6f4722 14,978,271007 84,978,231007 98,978,341e0a 113,978,4d3017 126,978,613f21 140,978,643f1c 182,978,221207 197,978,301807 8,992,4e2f10 21,992,4c2b0f 35,992,392111 77,992,341b07 92,992,361e0d 105,992,4c3117 119,992,4e3117 134,992,502c11 147,992,381908 161,992,331e0c 176,992,43270f 189,992,4f2c0f 203,992,593912 218,992,634216 231,992,492c0f 29,1004,634018 42,1004,674125 56,1004,3f2817 71,1004,2d1808 84,1004,2d1909 98,1004,52351a 113,1004,5d3c20 126,1004,4f2c16 140,1004,3e210f 155,1004,472d13 168,1004,6e4520 182,1004,673f18 50,1016,583a1d 63,1016,482f18 77,1016,41230f 92,1016,523117 105,1016,6d4827 119,1016,674025 134,1016,673e21 147,1016,513218 161,1016,764a20 56,1028,513617 71,1028,5d3e20 84,1028,4f3119 98,1028,744b28 113,1028,765031 126,1028,77492c 140,1028,694121 155,1028,6d411c 168,1028,7c4e1f 50,1040,5e3e19 63,1040,57381a 77,1040,5d3d1f 92,1040,754b2d 105,1040,805534 119,1040,7f5432 134,1040,774827 147,1040,774b22 161,1040,7b5220 56,1052,68431a 71,1052,643b1d 84,1052,764c29 98,1052,855635 113,1052,855837 126,1052,815433 140,1052,734624 155,1052,724523 50,1064,754f25 63,1064,7a4820 77,1064,6d4521 92,1064,7f5530 105,1064,835634 119,1064,845836 134,1064,7c5031 147,1064,724626 161,1064,774d2a 56,1076,a86a33 71,1076,71421e 84,1076,784e29 98,1076,835533 113,1076,8c5937 126,1076,8d5b3b 140,1076,875733 155,1076,8e5d36 168,1076,a87a42 50,1089,a86d3f 63,1089,8d5329 77,1089,8b572e 92,1089,80502e 105,1089,875837 119,1089,956342 134,1089,946242 147,1089,8e5e3c 161,1089,93603a 42,1101,b47c3f 56,1101,c67742 71,1101,9a5c2e 84,1101,82512e 98,1101,754b2a 113,1101,966341 126,1101,966445 140,1101,8b5d40 155,1101,90613d 168,1101,956645 50,1113,ea9255 63,1113,b66b38 77,1113,854e2b 92,1113,895630 105,1113,81502e 119,1113,89563b 134,1113,926243 147,1113,926549 161,1113,885c3e 176,1113,7a5039 42,1125,de8553 56,1125,ea8e57 71,1125,995b2f 84,1125,74492e 98,1125,7e502d 113,1125,744827 126,1125,85573b 140,1125,8c614c 155,1125,89634d 168,1125,785441 21,1137,885437 35,1137,eb9462 50,1137,eb8e59 63,1137,b96d40 77,1137,6b4025 92,1137,7d4e2c 105,1137,653d20 119,1137,794e2d 134,1137,9a6a55 147,1137,9b7057 161,1137,825e45 176,1137,6f4f3d 0,1149,aa6c48 14,1149,c97e59 29,1149,ea995e 42,1149,ae6c3a 56,1149,ea925b 71,1149,935630 84,1149,70492e 98,1149,673f24 113,1149,754928 126,1149,87583f 140,1149,906255 155,1149,ad7b5a 168,1149,6a4b33 182,1149,674c3c 197,1149,694836 8,1161,db935e 21,1161,ce8943 35,1161,483014 50,1161,eaa65d 63,1161,bc744a 77,1161,83563d 92,1161,613d24 105,1161,643f24 119,1161,8a5834 134,1161,805a3d 147,1161,916a50 161,1161,b37e52 176,1161,5c402c 189,1161,785746 203,1161,684b38 218,1161,6c4d40 29,1173,724a28 42,1173,e9a967 56,1173,dea654 71,1173,85593d 84,1173,5f4323 98,1173,493519 113,1173,946133 126,1173,9a673b 140,1173,796138 155,1173,7c6537 168,1173,765433 182,1173,523b27 197,1173,674f2f 210,1173,7d5c39 224,1173,7a5b41 239,1173,7e604b 21,1187,4f3521 35,1187,e89779 50,1187,de9f5b 63,1187,807326 77,1187,4a3d1d 105,1187,483c1c 119,1187,a17e2f 134,1187,a26846 147,1187,896948 161,1187,594534 218,1187,675327 231,1187,735c30 245,1187,836747 14,1199,573b26 29,1199,e8a17e 42,1199,9f7255 126,1199,a59037 140,1199,a5705a 155,1199,6d4e44 8,1211,563c24 21,1211,dc9e70 134,1211,968048 147,1211,936655 161,1211,71544a 155,1223,5c452d 119,927,311c0b 133,927,39200c 147,927,44280f 161,927,4e2f10',
    'low': '759,82,3f2c0c 753,92,673f0d 765,92,583712 777,92,714318 813,92,411e0a 747,103,4b2e12 759,103,915023 771,103,5d3715 783,103,311609 795,103,3e200b 807,103,502c12 681,113,774f23 693,113,7c5b1f 705,113,93621e 717,113,8f5920 729,113,713816 741,113,40270e 753,113,432b11 765,113,734825 777,113,3c230d 789,113,533314 723,124,a67430 735,124,8b4b1f 747,124,55320f 759,124,593618 771,124,6c3f1b 783,124,4f3218 729,134,c8943e 741,134,9c5a1f 753,134,633c18 765,134,7a4d1f 777,134,5d381d 747,145,965c21 759,145,7a4c26 771,145,925f29 783,145,5c3c20 753,155,a8672e 765,155,9a6937 777,155,714b2b 771,166,865c3a 783,166,6a482d 777,176,734c33 783,187,805535 777,197,6e432b 789,197,694a2e 783,208,6f4a26 795,208,5d3e38 777,217,764526 789,217,5f391e 771,227,56341a 783,227,4a2f18 765,238,4e2e17 777,238,452b16',
}
SPOTS = np.array([[float(x), float(y), *hexc(c)] for x, y, c in (q.split(',') for q in TONES[which].split())])
WIDE = {'left': 7.0, 'smith': 7.0, 'front': 8.5, 'low': 7.0}[which]            # how far a spot reaches, in pixels
AXIS = unit(EYE_AT * [1, 0, 1])                                                 # from the trunk towards the viewer, level
SUNNY = unit(np.array([-0.55, 0.55, 0.63]))                                     # the painter's light on the bark


def marks(P):
    """What the tone of the wood follows on every side: height, the backs of the roots, the hollows between them."""
    a, r, s = grain(P)
    h, near = np.clip(P[:, 1], 0, 1.5), np.min([np.abs(np.mod(a - q + np.pi, 2 * np.pi) - np.pi) for q in TURN], 0)
    low_ = step(0.45, 0.10, P[:, 1])
    return np.stack([np.ones(len(P)), h, h * h, step(0.38, 0.62, r) * step(0.50, 0.25, P[:, 1]), low_ * step(0.18, 0.42, near) * step(0.56, 0.44, r)], 1)


def shared():
    """These tones as a sum of the marks, fitted to the spots."""
    P, N = seat(np.tile(EYE_AT, (len(SPOTS), 1)), unit(np.array([ray(x, y) for x, y in SPOTS[:, :2]])), np.linalg.norm(EYE_AT) - 2.2)
    A = marks(P)
    return np.linalg.solve(A.T @ A + np.diag([1e-3, 0.3, 0.3, 0.6, 0.6]), A.T @ SPOTS[:, 2:] + np.array([1e-3, 0, 0, 0, 0])[:, None] * SPOTS[:, 2:].mean(0))


SHEET = {}


def tones(P, N):
    """The tone of the bark: on the side that the painting shows soft spots of measured colour, elsewhere the same tones by their marks."""
    a, s = SPOTS[:, :2].min(0) - 14, 1.5                                       # the spots, once laid out on a sheet of 1.5 pixels
    if not SHEET:
        n = ((SPOTS[:, :2].max(0) + 14 - a) / s).astype(int) + 2
        q, out = a + s * np.stack(np.meshgrid(np.arange(n[0]), np.arange(n[1])), 2).reshape(-1, 2), []
        for k in range(0, len(q), 20000):
            d = ((q[k:k + 20000, None] - SPOTS[None, :, :2]) ** 2).sum(2) / WIDE ** 2
            w = np.exp(-0.5 * d) + 1e-5 / (1 + d) ** 3
            out.append(w @ SPOTS[:, 2:] / w.sum(1)[:, None])
        SHEET['c'] = np.concatenate(out).reshape(n[1], n[0], 3)
    c = SHEET['c']
    q = np.clip((pixel(P)[0] - a) / s, 0, np.array(c.shape[1::-1]) - 1.001)
    i, u = q.astype(int), q - q.astype(int)
    x, y, u, v = i[:, 0], i[:, 1], u[:, :1], u[:, 1:]
    out = (c[y, x] * (1 - u) + c[y, x + 1] * u) * (1 - v) + (c[y + 1, x] * (1 - u) + c[y + 1, x + 1] * u) * v
    o = P - FOOT
    deep, side = o @ AXIS, np.abs(o[:, 0] * AXIS[2] - o[:, 2] * AXIS[0])
    front = step(-0.40, 0.05, (N * unit(EYE_AT - P)).sum(1)) * (1 - step(-0.02, -0.22, deep) * step(0.50, 0.36, side))
    return front[:, None] * out + (1 - front[:, None]) * np.clip(marks(P) @ shared(), 0.02, 1)


def trunk_paint(P, N):
    """Tones after the painting. Grooves and cracks are darker, and the light from the left lies on every ridge between them."""
    much, soft = {'front': 0.20, 'low': 0.60}.get(which, 1.0), {'front': 0.65}.get(which, 1.0)         # the one in front is out of focus
    f, w, g = furrows(P)
    crack, high = bark(P)
    c = tones(P, N) * (1 - soft * np.minimum(0.24 * f + 0.05 * w, 0.42) - 0.09 * much * crack + 0.05 * much * np.clip(high, -1, 1))[:, None]
    T = np.cross(np.array([0.0, 1.0, 0.0]), N)                                   # to the right, as somebody sees it who looks at this place
    T = (T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 0.25)).astype(F32)

    def relief(Q):
        f, _, g = furrows(Q)
        k, h = bark(Q)
        return soft * (0.003 * g - 0.011 * f) + much * (0.0014 * h - 0.0017 * k)
    e = 0.004
    rise = (par(relief)(P + e * T) - par(relief)(P - e * T)) / (2 * e)
    return np.clip(c * np.clip(1 + 0.42 * rise, 0.80, 1.22)[:, None], 0.02, 1)


# leaves
# Every clump is a smooth dark ball with real leaves that grow from one root near its top and hang over it in layers, like the cloths of an umbrella (hung): small ones around the root, broad ones below.
# bloom sets a clump into the crown. A leaf lies in the light or in the shade as a whole; how far it does so comes from its place, and for a leaf that the painting shows from leaf_light.json,
# which leaffit.py measures. leaf_tones.json (ballfit.py) holds the tones of each clump. Who changes the layers below numbers the leaves anew: then delete leaf_light.json, build, draw and fit again.
# painted clumps of which place or radius were measured once more for the hanging leaves: number in SEEN, middle and radius in pixels
PLACE = {'left': {0: (210, 166, 36), 1: (268, 157, 28), 3: (298, 188, 44), 4: (123, 194, 38), 6: (184, 217, 31), 7: (223, 211, 33), 9: (139, 213, 31), 12: (62, 222, 20), 15: (50, 293, 43), 16: (389, 250, 46), 22: (448, 345, 47), 32: (459, 379, 37), 24: (157, 369, 31), 25: (212, 366, 34), 27: (127, 413, 42), 31: (133, 462, 42)},
         'front': {9: (316, 814, 40), 22: (350, 980, 29)}, 'low': {12: (777, 58, 26), 3: (645, 91, 36), 18: (672, 97, 30)}, 'smith': {31: (1366, 142, 31), 27: (1408, 141, 33), 13: (1497, 89, 30), 33: (1543, 97, 26), 23: (1640, 96, 32), 19: (1683, 108, 35), 21: (1661, 149, 29), 18: (1615, 126, 45)}}.get(which, {})
# so far (metres of the model) a clump moves along the line of sight towards the viewer until it touches its neighbours: its place in the picture stays, and none hangs free
NEAR = {'left': {24: -0.14, 25: -0.14}, 'smith': {12: 0.12, 18: 0.12}, 'front': {26: 0.22, 27: 0.15}, 'low': {12: 0.10}}[which]
MID, RAD = MID.copy(), RAD.copy()
RAD[:len(SEEN)] *= 1.03 / GROW                                                  # the leaves reach as far as the painted ones, the clumps overlap a little
for n, (px, py, rp) in PLACE.items():
    k = SEEN[n][3]
    for _ in range(3):
        RAD[n] = 1.03 * rp / pixel(MID[n])[1][0]
        MID[n] = dome(px, py, RAD[n], k)
for n, v in NEAR.items():
    way = EYE_AT - MID[n]
    MID[n], RAD[n] = MID[n] + unit(way) * v, RAD[n] * (1 - v / np.linalg.norm(way))
# a clump that the painting does not show stays inside the painted outline of the crown: it gets a little smaller and moves in
for n in range(len(SEEN), len(MID)):
    was = RAD[n]
    for _ in range(6):
        q, m = pixel(MID[n])[0][0], pixel(MID[n])[1][0]
        d = np.linalg.norm(RIM - q, axis=1)
        j, inside = d.argmin(), tuple(np.round(q).astype(int)) in INSET
        over = 1.08 * RAD[n] * m + 3 - (d[j] if inside else -d[j])
        if over < 0.5:
            break
        RAD[n] = max(RAD[n] - 0.5 * over / m, 0.72 * was)
        q = q + (q - RIM[j]) / max(d[j], 1) * (1 if inside else -1) * 0.5 * over
        MID[n] = EYE_AT + unit(ray(*q)) * np.linalg.norm(MID[n] - EYE_AT)
# what hangs behind the fork is only a dark ground for the branches: it is never measured, the wood in front of it would spoil the number
for n in range(len(SEEN)):
    if SEEN[n][3] < -1.1 and which in ('left', 'smith'):
        TONE[n], HUE[n], PEAK[n] = (1.5, 0.03), 0.45, 0.55
B = Bunch()
CROWN = DOME[0] - [0, 0.45, -0.1]


def open_to(P, own):
    """The share of the lines of sight, 0 to 1, on which somebody who walks around the tree sees each point: a line counts when it passes all balls."""
    R2 = (np.where(np.arange(len(RAD)) == own, 0.72, 0.94) ** 2 * RAD ** 2).astype(F32)
    W = LOOK * ROUND
    W = (W / np.linalg.norm(W, axis=1)[:, None]).astype(F32).T
    out_ = []
    for p in np.array_split(P, len(P) // 4000 + 1):
        q = ((p[:, None] - MID[None]) * ROUND).astype(F32)
        b, far = q @ W, (q * q).sum(2)
        out_.append(1 - ((b * b > (far - R2)[:, :, None]) & ((b < 0) | (far < R2)[:, :, None])).any(1).mean(1))
    return np.concatenate(out_)


def shown(P, own):
    """Whether the side that the painting shows has a free view of each point."""
    w = unit(EYE_AT - DOME[0]) * ROUND
    w /= np.linalg.norm(w)
    q = (P[:, None] - MID[None]) * ROUND
    b = q @ w
    D = b * b - (q * q).sum(2) + (np.where(np.arange(len(RAD)) == own, 0.72, 0.82) ** 2 * RAD ** 2)[None]
    return ~((D > 0) & (np.sqrt(np.maximum(D, 0)) - b > 0)).any(1)


def dim(P, N, own):
    """Soft contact shade, 0 none to 1 dark: how much of the view of each point the neighbouring balls take."""
    v = np.ones(len(P))
    for j in np.flatnonzero(np.linalg.norm((MID - MID[own]) * ROUND, axis=1) < 1.0):
        if j != own:
            d = (MID[j] - P) * ROUND
            L = np.linalg.norm(d, axis=1)
            v *= 1 - 0.80 * np.clip((N * d).sum(1) / L + 0.15, 0, 1) * np.minimum(1, (RAD[j] / L) ** 2) * (0.75 + 0.25 * np.clip(d[:, 1] / L, -1, 1))
    return 1 - v


PIX, PIX_R = pixel(MID)[0], pixel(MID)[1] * RAD                                 # the clumps in the picture, and how far away each one stands
AWAY = np.linalg.norm(MID - EYE_AT, axis=1)


def halo(P, own):
    """Soft shade, 0 none to 1 dark, that a clump throws on the ones behind it, close around its outline as the painting shows it: HALO holds how strong it is and how many pixels wide."""
    q, far = pixel(P)[0], np.linalg.norm(P - EYE_AT, axis=1)
    v = np.ones(len(P))
    for j in np.flatnonzero((AWAY < AWAY[own] - 0.02) & (np.linalg.norm(PIX - PIX[own], axis=1) < PIX_R + PIX_R[own] + 12)):
        if j < len(SEEN):
            e = np.linalg.norm(q - PIX[j], axis=1) - 0.94 * PIX_R[j]
            v *= 1 - HALO[0] * np.exp(-np.maximum(e, 0) / HALO[1]) * step(0.0, 0.30, far - AWAY[j] + 0.35 * RAD[j])
    return 1 - v


UPW = np.array([0.0, 1.0, 0.0])
FAR, UP = 0.26, 0.04                                                 # normals: share of the whole crown (balls on the far side of the sun stay dark at every turn), a little more light from above


def hung(k, layers, along, around, body, lean, ball=2):
    """One clump of leaves as the painting has them, radius 1: a smooth dark ball, and leaves that all grow from one root (+Y) and hang over it in layers like the cloths of an umbrella.
    layers: the ways of the leaves in degrees around the root (0 straight down, 90 to the side, 180 over the top to the back), where they begin and end (angle from the root), half the width of a leaf,
    how high its back stands at the root and at the tip, how much it gives to its weight. The upper layers are small, the lower ones broad. lean: angle between +Y and the true upright (+Z hangs down).
    Points, the way they look, triangles, leaf, place along the leaf, how open a point lies, middle of each leaf."""
    r = np.random.default_rng(900 + k)
    down, ways = np.array([0.0, -np.cos(lean), np.sin(lean)]), []
    for turns, a0, a1, wide, low, high, hang in layers:
        for q in turns:
            az, pol, run = np.radians(q + 0.20 * 360 / max(len(turns), 5) * r.uniform(-1, 1)), max(a0 + 0.06 * r.normal(), 0.01), (a1 - a0) * (1 + 0.20 * r.uniform(-1, 1))
            e = np.array([np.sin(pol) * np.sin(az), np.cos(pol), np.sin(pol) * np.cos(az)])
            give, L, turn = hang if hang >= 1 else hang * step(-0.98, -0.20, np.cos(az)), [e], 0.34 * r.uniform(-1, 1)             # a leaf that goes over the top to the back keeps its way, only the bud lies across the root
            for _ in range(8):
                t, g = unit(e * e[1] - UPW), unit(down - e * (down @ e))
                e = unit(e + unit((1 - give) * t + give * g + turn * np.cross(e, t)) * run / 8)
                L.append(e)
            L = np.array(L)
            ways.append((L, unit(np.gradient(L, axis=0)), wide * (1 + 0.16 * r.uniform(-1, 1)), low, high * (1 + 0.012 * r.normal()), run))

    def at(w, x):                                                            # middle line and its direction
        s = np.clip(x, 0, 1) * 8
        i = np.minimum(s.astype(int), 7)
        f = (s - i)[..., None]
        m = unit(w[0][i] * (1 - f) + w[0][i + 1] * f)
        t = w[1][i] * (1 - f) + w[1][i + 1] * f
        return m, unit(t - m * (t * m).sum(-1, keepdims=True))

    def broad(w, x):                                                         # half the width along the leaf: narrow at the root, a soft point at the tip
        s = np.sqrt(np.maximum(4 * x * (1 - x), 0))
        return w[2] * s ** lerp(0.72, 1.45, step(0.35, 1.0, x))

    def thick(w):
        return w[2] * lerp(0.72, 0.42, np.clip((w[2] - 0.13) / 0.16, 0, 1))

    def back(w, x):
        return lerp(w[3], w[4], x ** 0.8) - 0.045 * step(0.70, 1.0, x)

    def skin(w, a, b):
        x = 0.5 * (1 - np.cos(a))
        m, t = at(w, x)
        q, h = broad(w, x) * np.sin(b), thick(w)
        rad = back(w, x) - h + h * np.sin(np.clip(a, 0, np.pi)) ** 0.6 * np.cos(b) - 0.55 * q * q / w[2]
        return unit(m + np.cross(m, t) * q[..., None]) * rad[..., None]

    def away(P, own):                                                        # about how far a point lies from the nearest other leaf or the ball
        d = np.where(own < 0, 9.0, np.linalg.norm(P, axis=1) - body)
        R = np.linalg.norm(P, axis=1)
        E = P / R[:, None]
        for j, w in enumerate(ways):
            m = np.flatnonzero((own != j) & (E @ w[0][4] > np.cos(0.55 * w[5] + 0.75)))
            A, D = w[0][:-1], w[0][1:] - w[0][:-1]
            q = E[m][:, None] - A[None]
            f = np.clip((q * D).sum(2) / (D * D).sum(1), 0, 1)
            o = q - f[..., None] * D
            l = np.linalg.norm(o, axis=2)
            i = l.argmin(1)
            y, x, h = l[np.arange(len(m)), i], (i + f[np.arange(len(m)), i]) / 8, thick(w)
            half = np.maximum(broad(w, np.clip(x, 0.06, 0.94)), 0.03)
            u, v = y / half, (R[m] - (back(w, x) - h - 0.55 * np.minimum(y, half) ** 2 / w[2])) / h
            v = np.where(v < 0, 0.35 * v, v)                                 # below its edge a leaf goes on for a while
            k0, k1 = np.sqrt(u * u + v * v), np.sqrt((u / half) ** 2 + (v / h) ** 2)
            d[m] = np.minimum(d[m], k0 * (k0 - 1) / np.maximum(k1, 1e-6))
        return d

    V, T = ico(ball)
    Vs, Ns, Ts, own, up, n = [V * body], [V], [T], [np.full(len(V), -1)], [np.zeros(len(V))], len(V)
    for j, w in enumerate(ways):
        al, ar = (along, around) if j < len(ways) - sum(len(q[0]) for q in layers[-3:]) else (max(along - 1, 3), max(around - 2, 3))
        a, b = np.meshgrid(np.linspace(0, np.pi, al + 1), np.radians(np.linspace(-108, 108, ar + 1)), indexing='ij')
        P, a_ = skin(w, a, b), np.clip(a, 0.16, np.pi - 0.16)
        N = unit(np.cross(skin(w, a_ + 0.02, b) - skin(w, a_ - 0.02, b), skin(w, a_, b + 0.03) - skin(w, a_, b - 0.03)))
        N *= np.sign((N * P).sum(-1)[al // 2, ar // 2])
        g = np.arange((al + 1) * (ar + 1)).reshape(al + 1, ar + 1)
        F = np.concatenate([np.stack([g[1:-1, :-1], g[1:-1, 1:], g[2:, 1:]], -1).reshape(-1, 3), np.stack([g[:-2, :-1], g[1:-1, 1:], g[1:-1, :-1]], -1).reshape(-1, 3)])
        P, N = P.reshape(-1, 3), N.reshape(-1, 3)
        if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * N[F].mean(1)).sum() < 0:
            F = F[:, ::-1]
        Vs.append(P); Ns.append(N); Ts.append(F + n); own.append(np.full(len(P), j)); up.append(0.5 * (1 - np.cos(a)).ravel())
        n += len(P)
    V, N, T, own, up = map(np.concatenate, (Vs, Ns, Ts, own, up))
    gone = away(V, own) < -0.025
    b, k = T[(own[T] < 0).all(1)], len(ico(ball)[1])                          # a triangle of the ball may only go when a leaf covers all of it: small holes would show the inside
    b = np.array([[(V[q[i]] + V[q[j]]) / 2 for i, j in ((0, 1), (1, 2), (2, 0))] + [V[q].mean(0)] for q in b]).reshape(-1, 3)
    bare = (away(b, np.full(len(b), -1)) > -0.025).reshape(-1, 4).any(1)
    free = np.mean([np.clip(away(V + N * q, own) / q, 0, 1) for q in (0.04, 0.09, 0.17)], 0)
    p = Dome()
    go = gone[T].all(1)
    go[:k] &= ~bare
    p.V, p.N, p.T, p.lobe, p.along, p.open, p.mid = V, N, T[~go], own, up, free, np.array([w[0][5] for w in ways])
    near = np.argmax(V[own < 0] @ p.mid.T, 1)
    p.lobe = np.where(own < 0, 0, own)
    p.lobe[own < 0], p.leaf = near, (own >= 0).astype(float)                 # the ball takes the number of the leaf that lies nearest
    return p


class Dome:
    pass


def under(i):
    """How much of the sky straight above a clump the other clumps take, 0 to 1."""
    d = MID - MID[i]
    return min(((d[:, 1] > 0.5 * RAD[i]) * np.clip(1.6 - 1.2 * np.hypot(d[:, 0], d[:, 2]) / RAD, 0, 1)).max(), 1)


def bloom(i):
    """One painted clump of leaves. Its root lies where the painting shows it, the light on its upper left."""
    c, s, shows = MID[i], RAD[i], i < len(SEEN)
    o = (c - DOME[0]) / DOME[1]
    a = np.arctan2(o[0], o[2]) if np.hypot(o[0], o[2]) > 0.15 else 0.0
    b = 0.0 if shows and c[2] > -0.44 or abs(a) < 1.6 else np.pi * np.sign(a)
    left, high, rim = LIGHT if shows else (0.55, 0.60, 0.20)
    way = b + 0.25 * np.clip(a - b, -1.6, 1.6) - left if shows else a - left      # the others look outwards, so there is no seam around the tree
    sun = unit(0.80 * np.array([np.sin(way), 0, np.cos(way)]) + high * UPW)
    out_ = np.array([np.sin(way + left), 0, np.cos(way + left)])
    eye = unit(EYE_AT - c) if shows else unit(out_ + 0.30 * UPW)             # a clump that the painting shows hangs towards the viewer, the others hang outwards
    right = unit(np.cross(UPW, eye))
    u0, v0 = np.array(STAR) + [0.14, 0.08] * rng.uniform(-1, 1, 2)
    if i in ROOT:                                                            # measured in the painting
        px, py, rp = (*pixel(c)[0][0], pixel(c)[1][0] * s)
        u0, v0 = np.clip((ROOT[i][0] - px) / rp, -0.6, 0.6), np.clip((py - ROOT[i][1]) / rp, 0.15, 0.80)
    ax = right * u0 + np.cross(eye, right) * v0 + eye * max(1 - u0 * u0 - v0 * v0, 0.01) ** 0.5
    ax = unit(ax)
    sq = 1 + [0.04, 0.05, 0.04] * np.clip(rng.normal(size=3), -1.5, 1.5)
    lit = min(TONE[i][0], 1.15)
    shut_in = under(i)                                                          # below the crown a clump gets no light, but where the painting shows light on it
    lit = lit if shows else lerp(lit, 1.15, shut_in)
    dark = lambda v, least: lerp(max(lit, least), 1.15, shut_in * step(0.05, 0.45, -(v @ eye)))
    deep = min(TONE[i][1], lerp(0.70, 0.40, step(0.3, 1.0, lit)))                # a clump without light is dark
    side = -(c[0] - DOME[0][0]) * (1 if np.cos(way) > 0 else -1)
    warm = 0.36 * np.clip(0.40 + 0.55 * (c[1] - DOME[0][1]) + 0.30 * side, 0, 1)
    if i < len(HUE) and HUE[i] is not None:
        warm = HUE[i]
    peak = PEAK[i] if i < len(PEAK) and PEAK[i] is not None else 0.7 if which == 'front' else 0.9
    WARM[i], TOPS[i] = float(warm), float(peak)
    p = (FINE if shows else COARSE)[int(BIG[i])][rng.integers(8)]
    Z = unit(-UPW + ax * ax[1])                                                 # the way a leaf hangs
    X = np.cross(ax, Z)
    z, flip = 0.12 * rng.uniform(-1, 1), rng.choice([-1, 1])                    # turned a little about its root and one half of them mirrored
    R = np.stack([flip * (np.cos(z) * X + np.sin(z) * Z), ax, np.cos(z) * Z - np.sin(z) * X], 1)
    Q, N, leaf = p.V @ R.T, p.N @ R.T, p.leaf
    P, d, mid = c + (Q + STRETCH * (Q @ right)[:, None] * right) * s * SIZE * sq, unit(Q), p.mid @ R.T
    chance = np.clip(np.append(rng.normal(size=len(p.mid) - LAST), np.zeros(LAST)), -1.6, 1.6)
    luck = chance[p.lobe]
    w = d @ sun
    m = 0.70 * mid @ sun + 0.30 * mid @ ax                                      # the leaves next to the root stand highest and catch the light first
    base = STEP * (m - dark(mid, -9)) / 0.62 + LUCK * chance                              # how far each leaf lies in the light: above 0 it is a light one
    GUESS.append(base)
    if shows and str(i) in LEAFLIGHT:                                           # leaves that the painting shows have a number of their own
        for j, v in LEAFLIGHT[str(i)].items():
            if int(j) < len(base):
                base[int(j)] = min(v, GUESS[-1][int(j)] + 1.5)                  # but no leaf at the dark side of a clump lights up all alone
    if TONE[i][0] >= 1.45:                                                      # a clump in the deepest shade has no lit leaves at its lower edge
        base = np.minimum(base, -0.35)
    USED.append(base)
    on = lerp(0, 0.5 + 0.5 * np.tanh(1.5 * (base[p.lobe] + 0.10)), leaf)        # 1 on a leaf in the light, 0 on one in the shade: that one is only part of the smooth body
    seen_ = np.maximum(on, CLEAR * step(-0.10, 0.75, w))                        # how clearly a leaf stands out: at the upper left of a clump, hardly at its lower right
    one = base[p.lobe] + ROUNDED * STEP * (w - (mid @ sun)[p.lobe]) / 0.62 + 0.75 * (p.along - 0.50)            # a leaf is lit as a whole or not at all
    rest = np.minimum(0.8 * STEP * (w - dark(d, 0.35)) / 0.62 - GAP, 0.35)                                         # the ball between the leaves is one step darker
    rest = np.minimum(rest, base[p.lobe] - 0.5 * GAP) if shows else rest        # and never lighter than the leaf beside it
    key = lerp(rest, one, leaf) - 0.30 + lerp(0.20, 0.80, seen_) * ((N - d) @ sun)      # each leaf has a light upper left and a darker lower right
    crest = lerp(1, step(0.30, 0.92, (N * d).sum(1)), leaf)                     # 1 on the back of a leaf, 0 down at its edges
    u, v = glow((0.60 if which == 'front' else 0.85) * key, 0.12 * leaf * (p.along - 0.4), warm, deep, peak)
    shut = np.where(leaf > 0, np.clip((1 - p.open) * 1.5 - 0.10, 0, 1), 0.35 if which == 'front' else 0.60)
    lit_ = np.clip((u - warm) / max(1 - warm, 0.2), 0, 1)
    sees = open_to(P + d * 0.02, i)                                             # how much of the view from outside reaches a point: the hollows between the clumps lose the light
    free = (FALL + (1 - FALL) * step(-0.75, 0.35, w)) * (1 - rim * step(0.70, 1.0, np.sqrt(np.clip(1 - (d @ eye) ** 2, 0, 1))))      # darker at the lower right and towards the outline
    free = free * lerp(HOLLOW[0], 1, step(HOLLOW[1], HOLLOW[2], sees))
    if i < len(BALLS):
        free = free * (1 - 0.82 * dim(P, d, i)) * (1 - halo(P, i))                                 # and where the next clumps stand close
    u = u - np.maximum(u - 0.32, 0) * (1 - free) * (1 - lit_)                   # the deeper the shade, the greener
    v = v * free * (1 - lerp(CREASE[0], CREASE[1], np.maximum(seen_, lit_)) * shut) * (1 + 0.04 * luck) * lerp(lerp(0.94, 0.70, seen_), 1.0, crest)
    v = v * lerp(1.0, 0.84, lit_) + SHINE * min(peak, 1) * lit_ * leaf * step(0.87, 0.99, unit(N + 0.35 * UPW) @ unit(sun + 0.5 * d.mean(0) + 0.35 * UPW))      # the white spot where a leaf shines
    own = lerp(OWN2[0], OWN2[1], np.maximum(seen_, 0.6 * lit_))[:, None]
    n = unit(own * N + (1 - own) * ((1 - FAR) * d + FAR * unit(P - CROWN)) + [0, UP, 0])
    T = p.T[:, ::int(flip)]
    keep, small = np.zeros(len(P), bool), np.flatnonzero(p.leaf == 0)
    for q, t in ((small, None), (np.flatnonzero((p.leaf > 0) & (np.abs(p.along - 0.62) < 0.36))[::2], p.lobe)):       # a leaf stays whole or goes: no torn edges
        M = P[q] + n[q] * 0.01
        ok = (open_to(M, i) > (0.03 if shows else 0.07)) | (shown(M, i) > 0)
        if t is None:
            keep[q[ok]] = True
        else:
            keep |= (p.leaf > 0) & np.isin(t, np.unique(t[q[ok]]))
    T = T[keep[T].any(1)]
    if not len(T):
        return
    k = np.unique(T)
    m = np.zeros(len(P), int)
    m[k] = np.arange(len(k))
    B.add(P[k], n[k], m[T], np.stack([np.clip(u[k], 0.02, 0.98), np.clip(v[k], 0.02, 0.98)], 1))
    OWNER.append(np.stack([np.full(len(T), i), np.where(p.leaf[T[:, 0]] > 0, p.lobe[T[:, 0]], -1)], 1))


TINTS = [(0.0, '050a03', '0a1003', '0e1204'), (0.25, '274a26', '4d6e21', '768428'), (0.5, '2d5a33', '5d7f26', 'cdc624'), (0.75, '457a48', '95a82a', 'f8e840'), (1.0, '6e9a58', 'bcc43e', 'fffcd4')]      # the palette of the leaves: across from the leaf in the shade to the one in the sun, down from the hollow to the light
HOLLOW = {'smith': (0.12, 0.02, 0.26), 'left': (0.35, 0.01, 0.20), 'front': (1.0, 0.01, 0.20)}.get(which, (0.25, 0.01, 0.20))      # how much light is left where nobody outside can look in, and between which shares of free view it comes back
HALO = {'smith': (0.60, 6.0), 'left': (0.48, 5.0), 'low': (0.45, 5.0)}.get(which, (0.0, 7.0))
FALL = {'smith': 0.44}.get(which, 0.50)                          # how much light is left at the lower right of a clump
SHINE = {'front': 0.12, 'smith': 0.46, 'left': 0.36}.get(which, 0.24)            # the white spot on a leaf
OWNER, GUESS, USED = [], [], []                                                 # clump and leaf of every triangle, for leaffit.py
LEAFLIGHT = json.load(open('leaf_light.json')).get(which, {}) if os.path.exists('leaf_light.json') else {}      # measured by leaffit.py
WARM, TOPS = {}, {}
OWN2 = {'front': (0.05, 0.40), 'left': (0.18, 0.50), 'smith': (0.14, 0.50)}.get(which, (0.07, 0.50))                                                               # how much the shape of a leaf in the shade and of one in the light shades it, the rest is the ball and the crown as a whole
CREASE = {'front': (0.12, 0.30), 'left': (0.30, 0.42), 'smith': (0.24, 0.46)}.get(which, (0.16, 0.42))                                                           # how dark the grooves between leaves in the shade and between leaves in the light are
CLEAR = 0.75 if which == 'left' else 0.50                                                                    # how clearly the leaves in the shade stand out at the upper left of a clump
GAP = {'left': 0.60, 'front': 0.25, 'smith': 0.25}.get(which, 0.45)                                                                      # how much darker the ball between the leaves is
ROUNDED = 0.60 if which == 'front' else 0.25                                     # how much the light on a leaf follows the round of its clump
STEP = 3.4                                                                      # how hard the step from leaves in the light to leaves in the shade is
LUCK = 0.40                                                                     # how much one leaf of a clump differs from the next in the light it gets
LIGHT = {'left': (0.32, 0.48, 0.40), 'smith': (0.72, 0.60, 0.15), 'front': (0.48, 0.60, 0.20), 'low': (0.55, 0.60, 0.25)}[which]      # where the light comes from, measured over all painted balls: how far from the left, how far from above, and how dark the outline of a ball is
STAR = (-0.08, 0.50)                                                            # root of the leaves of a clump, in radii to the right of and above the middle of its outline: the mean of the painted ones
# and where the painting shows it, in pixels, by the number of the painted ball
ROOT = {'left': {0: (209, 147), 1: (268, 141), 2: (248, 222), 3: (284, 152), 4: (122, 171), 6: (186, 197), 7: (216, 189), 8: (268, 203), 9: (136, 193), 10: (95, 206), 11: (34, 220), 13: (158, 250), 14: (222, 262), 15: (42, 268), 16: (397, 226), 18: (91, 312),
                 19: (304, 292), 20: (366, 294), 21: (350, 329), 22: (450, 300), 23: (23, 350), 24: (160, 355), 25: (206, 347), 26: (262, 368), 27: (140, 392), 28: (200, 406), 29: (411, 383), 31: (116, 449)},
        'smith': {2: (1290, 69), 3: (1352, 38), 4: (1392, 22), 5: (1432, 31), 6: (1265, 89), 7: (1362, 80), 8: (1302, 115), 9: (1268, 148), 10: (1398, 84), 11: (1463, 116), 13: (1500, 83), 14: (1524, 106), 15: (1567, 30), 17: (1655, 14), 18: (1620, 104), 19: (1672, 80)},
        'low': {0: (592, 29), 1: (630, 12), 2: (680, 32), 3: (643, 70), 4: (703, 47), 6: (768, 6), 7: (805, 15), 12: (777, 42)}}.get(which, {})
# the layers of a clump, see hung(). A painted leaf is 20 to 26 pixels wide and 30 to 46 long, those next to the root 10 to 13 and 14 to 20: in a small clump they take more of its width.
BUD = lambda wide, run: ((180,), 0.42 * run, 1.42 * run, wide, 1.09, 1.14, 1.0)      # one small leaf lies over the root
if which == 'left':
    SMALL = (BUD(0.155, 0.44), ((-88, -20, 48), 0.02, 0.48, 0.170, 1.08, 1.16, 0.15), ((-126, -70, -12, 46, 108), 0.16, 0.90, 0.268, 1.02, 1.15, 0.32), ((-150, -96, -42, 12, 66, 122), 0.46, 1.36, 0.355, 0.96, 1.11, 0.42),
             ((-78, -26, 26, 78), 1.02, 1.86, 0.380, 0.91, 1.06, 0.45), ((-100, -48, 0, 48, 100), 1.58, 2.38, 0.360, 0.87, 1.00, 0.4))
    LARGE = (BUD(0.135, 0.38), ((-100, -38, 18, 74), 0.02, 0.40, 0.145, 1.09, 1.16, 0.15), ((-128, -76, -24, 28, 80, 126), 0.14, 0.82, 0.225, 1.03, 1.15, 0.32), ((-152, -104, -54, -6, 44, 92, 138), 0.42, 1.24, 0.312, 0.97, 1.11, 0.42),
             ((-90, -44, 0, 44, 90), 0.94, 1.76, 0.340, 0.91, 1.06, 0.45), ((-108, -64, -20, 24, 68, 110), 1.52, 2.34, 0.330, 0.87, 1.00, 0.4))
if which == 'smith':                                                            # its painted leaves are smaller, 11 to 14 pixels wide, there are more of them, and the ones in the shade are long ribs
    SMALL = (BUD(0.150, 0.42), ((-94, -26, 42), 0.02, 0.48, 0.160, 1.07, 1.14, 0.15), ((-136, -82, -28, 24, 78, 128), 0.22, 0.88, 0.200, 1.00, 1.13, 0.32), ((-156, -108, -62, -18, 28, 74, 122), 0.58, 1.26, 0.260, 0.95, 1.10, 0.42),
             ((-128, -84, -40, 4, 48, 92, 132), 1.00, 1.70, 0.290, 0.91, 1.06, 0.45), ((-106, -62, -18, 26, 70, 108), 1.42, 2.30, 0.310, 0.87, 1.02, 0.4))
    LARGE = (BUD(0.120, 0.36), ((-108, -48, 12, 72), 0.02, 0.40, 0.128, 1.08, 1.14, 0.15), ((-138, -92, -46, 0, 46, 92, 134), 0.20, 0.78, 0.158, 1.02, 1.13, 0.32), ((-158, -118, -80, -42, -4, 34, 72, 110, 150), 0.50, 1.10, 0.215, 0.97, 1.11, 0.42),
             ((-126, -92, -58, -24, 10, 44, 78, 116), 0.88, 1.50, 0.250, 0.93, 1.08, 0.45), ((-114, -76, -38, 0, 38, 76, 114), 1.24, 1.92, 0.280, 0.89, 1.05, 0.45), ((-98, -58, -20, 20, 58, 98), 1.62, 2.40, 0.300, 0.86, 1.01, 0.4))
if which == 'low':                                                              # small leaves like eggs, 13 to 18 pixels wide in the painting
    SMALL = (BUD(0.150, 0.42), ((-90, -20, 50), 0.02, 0.45, 0.145, 1.06, 1.12, 0.15), ((-130, -76, -22, 32, 86), 0.18, 0.84, 0.215, 1.02, 1.11, 0.32), ((-155, -108, -61, -14, 33, 80, 127), 0.50, 1.20, 0.250, 0.98, 1.09, 0.42),
             ((-90, -45, 0, 45, 90), 0.94, 1.66, 0.275, 0.93, 1.06, 0.45), ((-100, -60, -20, 20, 60, 100), 1.42, 2.20, 0.280, 0.88, 1.02, 0.45), ((-50, 0, 50), 1.95, 2.60, 0.320, 0.86, 0.98, 0.4))
    LARGE = (BUD(0.150, 0.40), ((-100, -20, 60), 0.02, 0.44, 0.150, 1.06, 1.12, 0.15), ((-140, -88, -36, 16, 68, 120), 0.22, 0.80, 0.205, 1.02, 1.11, 0.32), ((-158, -114, -70, -26, 18, 62, 106, 146), 0.58, 1.18, 0.225, 0.98, 1.09, 0.42),
             ((-92, -46, 0, 46, 92), 0.98, 1.62, 0.250, 0.93, 1.06, 0.45), ((-100, -60, -20, 20, 60, 100), 1.36, 2.04, 0.255, 0.90, 1.03, 0.45), ((-80, -40, 0, 40, 80), 1.74, 2.42, 0.270, 0.87, 1.00, 0.4))
if which == 'front':                                                            # out of focus: round lumps at the root, soft ribs below
    SMALL = LARGE = (BUD(0.215, 0.52), ((-95, -20, 55), 0.06, 0.58, 0.215, 1.05, 1.11, 0.15), ((-130, -76, -22, 32, 86), 0.30, 1.02, 0.250, 1.01, 1.10, 0.32), ((-155, -108, -61, -14, 33, 80, 127), 0.64, 1.44, 0.270, 0.97, 1.08, 0.42),
                     ((-90, -45, 0, 45, 90), 1.12, 1.92, 0.290, 0.92, 1.05, 0.45), ((-100, -60, -20, 20, 60, 100), 1.62, 2.40, 0.300, 0.87, 1.00, 0.4))
SMALL, LARGE = (q[:2] + (((126, -160), 0.04, 0.58, 1.15 * q[1][3], 1.03, 1.08, 0.0),) + q[2:] + (((180, 140, -140), 0.42, 1.42, 0.350, 0.95, 1.05, 0.0), ((158, -158, 119, -119), 1.24, 2.14, 0.360, 0.96, 1.05, 0.0), ((180, 118, -118), 1.90, 2.86, 0.430, 0.97, 1.05, 0.0)) for q in (SMALL, LARGE))      # and the back
LAST = 3                                                                        # so many leaves stand in the last layer
SIZE, STRETCH = 0.965, 0.10                                                        # the leaves reach a little beyond the ball: so much of its radius, that the outline lies where it is painted, and a painted clump is wider than high
BIG = (pixel(MID)[1] * RAD / 1.03 > {'low': 34}.get(which, 40)) & ((which == 'left') | (np.arange(len(MID)) < len(SEEN)))


def domes(first, *mesh):
    """Eight clumps of each size."""
    return [[hung(first + 10 * j + k, r, *mesh, 0.90 if which == 'smith' else 0.86, 0.80) for k in range(8)] for j, r in enumerate((SMALL, LARGE))]


FINE = domes(0, *{'left': (7, 6), 'smith': (6, 5)}.get(which, (6, 4)))
COARSE = domes(40, *((4, 3) if which == 'low' else (4, 4)))


def glow(key, ridge, warm, deep, peak):
    """Tone and openness of a leaf from how far it is turned to the light: either lit or not, with few in between, lighter towards its tip and along its middle.
    warm: tone of the leaves without light, deep: how open, that is how light, they are, peak: how bright the ones in the light are."""
    g = 0.5 + 0.5 * np.tanh(1.5 * key)
    u, v = max(warm, lerp(0.45, 1.0, peak)), max(deep, lerp(0.40, 1.0, peak))
    u = warm + (u - warm) * g
    return u + ridge * (0.4 + u), deep + (v - deep) * g


V, T = ico(2)
P = HEART[0] + V * HEART[1]
T = T[open_to(P[T].mean(1), None) > 0]
B.add(P, V, T, np.stack([np.full(len(V), 0.10), np.full(len(V), 0.12)], 1))
for i in range(len(MID)):
    bloom(i)
at, big = pixel(MID[:len(SEEN)])                                                # where the painting shows the balls, for ballfit.py
far = EYE.depth(MID[:len(SEEN)] * size @ TILT.T + GROUND)
json.dump([[round(float(v), 4) for v in (*at[i], big[i] * RAD[i] / 1.03, far[i], *TONE[i], WARM[i], TOPS[i])] for i in range(len(SEEN))], open('../cache/balls_%s.json' % which, 'w'))
V, _, T, _ = B.arrays()                                                          # and the leaves in the picture, for leaffit.py
q, far = pixel(V)[0], EYE.depth(V * size @ TILT.T + GROUND)
np.savez('../cache/leaves_%s.npz' % which, at=np.column_stack([q, far]).astype(F32), T=T[-sum(map(len, OWNER)):], own=np.concatenate(OWNER), guess=np.array([(i, j, v, w) for i in range(len(SEEN)) for j, (v, w) in enumerate(zip(GUESS[i], USED[i]))]))
nt, V = save_plant(out, 'oak' if which in ('left', 'low') else 'oak_' + which, B, palette(TINTS), wood)
print(f'{time.time() - t0:5.1f}s', len(BALLS), '+', len(INNER), 'balls,', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
