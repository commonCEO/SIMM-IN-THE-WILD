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
    # roots that the painting shows: middle of the visible root in pixels, how high that point lies above the floor, half its width in pixels
    ROOTS = {'left': (((192, 562, 0.40, 18), (176, 594, 0.20, 17), (154, 610, 0.105, 15.5), (136, 618.5, 0.055, 12.5)),
                      ((195, 566, 0.42, 23), (187, 599, 0.26, 24), (178, 624, 0.13, 25), (165, 645, 0.06, 19), (153, 657, 0.035, 12)),
                      ((232, 566, 0.42, 22), (237, 602, 0.27, 23), (240, 631, 0.15, 25), (243, 650, 0.09, 23), (252, 667, 0.05, 16.5), (264, 681, 0.03, 9.5)),
                      ((238, 562, 0.40, 18), (245, 600, 0.21, 17), (273, 621, 0.12, 16.5), (300, 632, 0.075, 14.5), (321, 638, 0.055, 12.5), (336, 641, 0.045, 9))),
             'smith': (((1472, 284, 0.38, 19), (1449, 307, 0.25, 17), (1423, 321, 0.155, 12.5), (1398, 331, 0.085, 10), (1372, 341, 0.05, 8)),
                       ((1472, 285, 0.42, 22), (1465, 316, 0.24, 24), (1457, 346, 0.12, 24), (1446, 366, 0.065, 18.5), (1432, 381, 0.035, 10.5)),
                       ((1509, 285, 0.42, 21), (1514, 317, 0.23, 20), (1524, 346, 0.12, 20), (1534, 365, 0.065, 15.5), (1543, 381, 0.035, 10.5)),
                       ((1514, 285, 0.38, 19), (1534, 315, 0.20, 16.5), (1564, 332.5, 0.10, 13), (1589, 341, 0.065, 11.5), (1607, 349, 0.045, 8.5))),
             'front': (((82, 1088, 0.38, 24), (60, 1123, 0.20, 20), (28, 1144, 0.105, 15), (0, 1153, 0.06, 12)),
                       ((82, 1096, 0.42, 26), (66, 1132, 0.26, 24), (48, 1168, 0.13, 19), (32, 1194, 0.065, 15), (17, 1212, 0.035, 10.5)),
                       ((122, 1092, 0.42, 27), (127, 1130, 0.27, 28), (134, 1167, 0.14, 26), (142, 1195, 0.07, 20), (149, 1217, 0.04, 12.5)),
                       ((126, 1088, 0.38, 23), (149, 1128, 0.23, 21), (184, 1160, 0.115, 17.5), (217, 1172, 0.07, 14.5), (244, 1181, 0.05, 10))),
             'low': ()}[which]

    def dive(P, rad):
        """A root ends in the ground: its last third gets lower and thinner, the round end lies half under the grass."""
        w = (P[-1] - P[-2]) * [1, 0, 1]
        return P + [P[-1] * [1, 0, 1] + 0.035 * w / np.linalg.norm(w) - [0, 0.022, 0]], rad + [0.92 * rad[-1]]
    out = []
    for pts in LIMBS:
        P = [seen(x, y, z) for x, y, z, _ in pts]
        out.append((P, [r / pixel(p)[1][0] for p, (_, _, _, r) in zip(P, pts)]))
    at = np.array([seen(*{'low': (763, 160), 'left': (215, 540), 'smith': (1492, 262), 'front': (109, 1060)}[which], 0)[0], 0, 0])
    for pts, rad in (([(0.03, 0.72, -0.08), (0.04, 0.96, -0.14), (0.05, 1.32, -0.36), (0.16, 1.62, -0.62), (0.36, 1.95, -0.80)], [0.17, 0.150, 0.105, 0.075, 0.052]), ([(-0.03, 0.72, -0.08), (-0.04, 0.96, -0.14), (-0.05, 1.30, -0.36), (-0.16, 1.60, -0.62), (-0.40, 1.92, -0.78)], [0.17, 0.150, 0.105, 0.075, 0.055])):
        out.append(([at + p for p in np.array(pts)], rad))
    feet = []
    for pts in ROOTS:
        P = [EYE_AT + ray(x, y) * (h * s - EYE_AT[1]) / ray(x, y)[1] for (x, y, h, _), s in zip(pts, [1] * (len(pts) - 2) + [0.60, 0.0])]
        feet.append(dive(P, [r * s / pixel(p)[1][0] for p, (_, _, _, r), s in zip(P, pts, [1] * (len(pts) - 2) + [0.95, 0.85])]))
    thick = {'smith': 1.0, 'front': 1.0, 'left': 1.0, 'low': 0.80}[which]
    for deg, long, bend in {'smith': ((248, 0.87, 0.02), (295, 0.85, 0.05)), 'left': ((248, 0.87, -0.05), (280, 0.75, -0.06)), 'front': ((240, 0.87, 0.0), (266, 0.78, -0.05)), 'low': ((83, 0.93, 0.03), (114, 0.69, 0.04), (198, 0.66, -0.05), (239, 0.90, -0.05), (277, 0.77, -0.04), (323, 0.66, 0.05))}[which]:      # behind the tree, where the painting shows none
        way, side = np.array([np.cos(np.radians(deg)), 0, np.sin(np.radians(deg))]), np.array([-np.sin(np.radians(deg)), 0, np.cos(np.radians(deg))])
        s = np.array([0.17, 0.28, 0.42, 0.42 + 0.45 * (long - 0.42), long])
        feet.append(dive([at + way * u + side * bend * w + [0, h, 0] for u, w, h in zip(s, (0, 0.05, 0.3, 1, 0.8), (0.42, 0.24, 0.115, 0.04, -0.005))], list(thick * np.array([0.150, 0.155, 0.125, 0.092, 0.055]))))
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
    return tube(P * np.array([1, 1, 1.08], F32), [FOOT + [0, y, 0] for y in (-0.12, 0.06, 0.20, 0.40, 0.80)], np.array([1.32, 1.18, 1.06, 1.01, 1.02]) * WAIST, 0.02)


def bare(P):
    """The wood without its bark: a thick closed column that goes down to the ground, roots that flow out of its lowest third, the limbs."""
    d = column(P)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.04), 0.030)
    for pts, rad in roots:
        d = smin(d, tube(P, pts, rad, 0.05), 0.085)
    low_ = step(1.10, 0.60, P[:, 1])
    ribs = 0.012 * along(P, 2.3, 0.9, 61) + 0.006 * along(P, 5.2, 1.5, 62)              # soft ribs that run down the trunk and out along the roots
    return d + (0.013 * noise(P, 3.1, 5) + 0.007 * noise(P, 7.0, 6) + ribs) * low_       # and soft bulges


def seat(O, D, far):
    """Where lines of sight O + t D meet the bare wood, and the way the wood looks there."""
    t = np.full(len(O), far, float)
    for _ in range(90):
        t += np.clip(0.75 * bare((O + t[:, None] * D).astype(F32)), -0.02, 0.10)
    P = (O + t[:, None] * D).astype(F32)
    return P, normals(bare, P, 0.006)


# grooves of the bark that the painting shows: pixels along the line, half its width in pixels, how deep it is (1 a full groove), and whether an end runs out softly (1) or goes on into a hollow (0)
GROOVES = {
    'left': ((((210, 526), (211, 548), (210, 570), (208, 592), (207, 615), (208, 641)), 4.2, 0.9, 1, 0), (((189, 545), (183, 566), (178, 584), (170, 601), (161, 616), (153, 636)), 3.0, 1.0, 1, 0), (((177, 486), (178, 500), (177, 520), (178, 541), (176, 562), (169, 586), (160, 600)), 3.0, 0.8, 0, 1),
             (((229, 540), (234, 558), (240, 575), (245, 591), (252, 608), (259, 626)), 2.8, 0.7, 1, 0), (((254, 545), (256, 566), (260, 590), (264, 606), (268, 618)), 2.4, 0.5, 1, 1),
             (((251, 499), (247, 514), (251, 526), (259, 529), (265, 518), (266, 506)), 2.2, 0.7, 1, 1), (((236, 462), (235, 478), (230, 498), (227, 514), (222, 532)), 4.6, 1.5, 0, 1), (((213, 506), (214, 518)), 2.6, 0.45, 1, 1),
             (((203, 480), (201, 500), (199, 522)), 2.8, 0.4, 1, 1), (((168, 616), (176, 606), (187, 604), (197, 612)), 2.2, 0.45, 1, 1), (((221, 612), (228, 598), (238, 596)), 2.2, 0.4, 1, 1), (((222, 556), (220, 576), (217, 594)), 2.2, 0.4, 1, 1), (((169, 530), (168, 552), (162, 578)), 2.2, 0.45, 1, 1),
             (((296, 624), (293, 632), (288, 640)), 2.6, 0.5, 1, 1), (((228, 636), (236, 640), (247, 638)), 2.4, 0.35, 1, 1)),
    'smith': ((((1477, 245), (1476, 258), (1474, 274), (1470, 294)), 2.4, 1.0, 1, 1), (((1461, 268), (1457, 288), (1451, 306), (1442, 324), (1435, 344), (1424, 364)), 2.8, 0.95, 1, 0), (((1456, 228), (1450, 244), (1449, 262), (1445, 282), (1436, 300)), 2.3, 0.55, 1, 1),
              (((1491, 262), (1493, 288), (1495, 312), (1493, 336), (1488, 358)), 4.6, 0.95, 1, 0), (((1511, 270), (1510, 292), (1508, 314), (1512, 334)), 2.6, 0.55, 1, 1), (((1532, 276), (1538, 304), (1543, 326), (1551, 346), (1558, 366)), 3.0, 0.9, 1, 0),
              (((1521, 192), (1520, 206), (1520, 222), (1524, 240), (1523, 258)), 4.4, 1.4, 0, 1), (((1463, 192), (1465, 206), (1465, 222), (1462, 238)), 4.0, 1.3, 0, 1), (((1488, 212), (1489, 232), (1487, 250)), 2.6, 0.45, 1, 1), (((1503, 222), (1505, 246), (1503, 270)), 2.6, 0.45, 1, 1),
              (((1466, 312), (1470, 300), (1478, 299)), 2.2, 0.4, 1, 1), (((1518, 318), (1527, 322), (1532, 332)), 2.2, 0.4, 1, 1)),
    'front': ((((70, 984), (76, 1000), (79, 1016), (77, 1042)), 7.0, 1.3, 0, 1), (((146, 984), (139, 1000), (136, 1016), (134, 1042)), 7.0, 1.3, 0, 1), (((94, 1092), (96, 1125), (98, 1158), (98, 1190)), 6.5, 1.0, 1, 0),
              (((64, 1112), (54, 1134), (40, 1150), (18, 1172)), 5.0, 0.9, 1, 0), (((152, 1124), (160, 1152), (166, 1182)), 5.0, 0.8, 1, 0), (((114, 1086), (113, 1112), (115, 1135)), 4.5, 0.4, 1, 1), (((66, 1050), (62, 1076), (56, 1100)), 4.5, 0.4, 1, 1)),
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
        wave = np.stack([noise(Q, 9.0, 70 + 2 * i), 0.3 * noise(Q, 9.0, 90 + i), noise(Q, 9.0, 71 + 2 * i)], 1) * 0.8 * wid.max()              # no line is straight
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
    return bare(P) + 0.010 * f + 0.009 * w - 0.004 * g


def region(P):
    """The trunk, a limb or a root: each gets places of its own in the texture, so that a root never lies over the foot of the trunk behind it."""
    root, limb = np.stack([tube(P, pts, rad, 0.05) for pts, rad in roots]), np.stack([tube(P, pts, rad, 0.04) for pts, rad in limbs])
    return np.where((P[:, 1] < 0.50) & (root.min(0) < column(P)), 1 + root.argmin(0), np.where(P[:, 1] > 1.12, 20 + limb.argmin(0), 0))


wood = [Part('wood', trunk_f, (-1.95, -0.08, -1.45), (1.95, 2.90, 1.85), 0.0125, 13500, lambda P, N: trunk_paint(P, N), keep=lambda V: V[:, 1] > -0.03, group=region)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = np.minimum(FW(P), ellipsoid(P, *HEART))
        for c, r in zip(MID, RAD):
            d = np.minimum(d, ellipsoid(P, c, r * np.array([1, FLAT, 1])))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5, ground=0.0)


cached(section(__file__, '# crown', '# paint of the wood') + f'{seed} ' + which, wood, make_wood)

# paint of the wood
# colours of the wood, measured in the painting and set by trunkfit.py: place in pixels, colour under the light of the scene. The sides that the painting does not show get the same tones by height, by root and by the hollows between the roots
TONES = {
    'left': '248,440,5a3d1b 320,440,28170c 332,440,392410 344,440,51331c 356,440,60411a 242,451,5a3914 314,451,3d2310 326,451,5b3c22 236,461,1a1007 248,461,553115 272,461,221407 284,461,301d0a 296,461,51321b 308,461,694627 182,472,1e1306 194,472,2d1d07 206,472,38290c 218,472,472d13 230,472,2d1107 242,472,190f07 254,472,1e1007 266,472,331f0f 278,472,513319 290,472,62401e 188,482,291607 200,482,352208 212,482,43311d 224,482,714026 236,482,1a1007 248,482,35200d 260,482,54361c 272,482,6a4125 158,493,4a310e 170,493,2e1b07 182,493,221507 194,493,3c2307 206,493,3e280e 218,493,755030 230,493,5a3620 242,493,36230f 254,493,6c472a 266,493,784c31 164,503,623c14 176,503,442b0d 188,503,3f260a 200,503,4d300f 212,503,57341b 224,503,ab6947 236,503,3d2815 248,503,6f4325 260,503,7c533e 170,514,533215 182,514,452c10 194,514,4f2e15 206,514,4f3117 218,514,73492d 230,514,623a25 242,514,643e2b 254,514,7b4f35 176,524,63401d 188,524,563318 200,524,4e2f15 212,524,573821 224,524,71472f 236,524,6d482f 248,524,90532b 260,524,7a4b2a 170,535,724623 182,535,603a1c 194,535,553218 206,535,643d21 218,535,603b25 230,535,734832 242,535,8d5d48 254,535,86543a 164,545,7e5328 176,545,84542d 188,545,58341d 200,545,643e23 212,545,674022 224,545,70462d 236,545,805341 248,545,875743 260,545,7a543e 170,556,774a2d 182,556,784e2e 194,556,663e23 206,556,885631 218,556,603b23 230,556,9a644a 242,556,714938 254,556,975e45 266,556,876043 164,566,844d2e 176,566,754c2c 188,566,7b4a27 200,566,754927 212,566,543419 224,566,653f27 236,566,75503e 248,566,6c412c 260,566,754f34 170,575,764c2d 182,575,744827 194,575,563117 206,575,7e4f28 218,575,4b2f18 230,575,654132 242,575,4e3526 254,575,a06855 266,575,885f52 164,586,895432 176,586,693c23 188,586,5a351b 200,586,6f4328 212,586,6f4725 224,586,4a2f18 236,586,68483d 248,586,5c3e35 260,586,8f6158 158,596,b37250 170,596,7d4b2e 182,596,835639 194,596,673c23 206,596,9f6934 218,596,402814 230,596,67432b 242,596,755149 254,596,714e46 266,596,754d41 152,607,e79c79 164,607,75452b 176,607,7e4f35 188,607,59331f 200,607,be8056 212,607,3c2712 224,607,52331f 236,607,4f332b 248,607,684740 260,607,714d46 272,607,58433c 134,617,eaa791 146,617,e89a74 158,617,5e371d 170,617,b97b56 182,617,7d513a 194,617,7b503b 206,617,8a603a 218,617,2f1b0c 230,617,593c2d 242,617,654b43 254,617,65463f 266,617,724942 278,617,6c4a43 290,617,523933 152,628,3f2710 164,628,b97d5c 176,628,8c5d48 188,628,8b604f 200,628,e5ab76 212,628,26180c 224,628,4d3019 236,628,493514 248,628,684c3a 260,628,573528 272,628,876f40 284,628,6e543e 296,628,705445 308,628,5e4a42 158,638,ca8451 170,638,976148 182,638,ab795e 194,638,95865e 218,638,352211 230,638,5d471e 242,638,494516 254,638,625735 302,638,6b5c3c 314,638,4d4130 326,638,6c5148 176,649,86624f 188,649,d3b577 224,649,634722 236,649,5a481d 248,649,463a19 242,659,594e1f 254,659,56481e 260,670,4d3d22 266,680,4a3e30 187,314,5c3d28 199,314,5c3d27 211,314,5c3d26 235,314,5c3d26 67,398,5c442b 61,408,5d432b 337,408,4f3420 31,419,5c3f27 67,419,5d422a 331,419,4a2f1d 49,429,5c4028 61,429,5c4029 73,429,5c4029 325,429,3e2616 79,440,5d4029',
    'smith': '1387,172,643e21 1399,172,59381b 1411,172,2f1c0c 1471,172,4c3417 1405,183,764d2b 1417,183,452911 1429,183,251409 1477,183,744f26 1573,183,25160b 1585,183,3d2812 1423,193,6c4926 1435,193,593a1c 1447,193,2f1c0b 1459,193,1b1007 1471,193,4e2e12 1483,193,5a3816 1495,193,3b2307 1507,193,2a1807 1519,193,180e06 1531,193,180f07 1543,193,1c0f07 1555,193,2d1c0d 1567,193,3e2717 1429,204,825538 1441,204,6a4122 1453,204,482a13 1465,204,2f1909 1477,204,6e4725 1489,204,45270b 1501,204,2d1b07 1513,204,1f0f07 1525,204,180f07 1537,204,311e0f 1549,204,52311c 1435,214,67452c 1447,214,774b2e 1459,214,472c15 1471,214,623f26 1483,214,553318 1495,214,39200a 1507,214,2a170b 1519,214,231209 1531,214,3b210e 1543,214,412d19 1441,225,6d4d28 1453,225,6b4128 1465,225,593925 1477,225,51341e 1489,225,5d381a 1501,225,38220f 1513,225,321d0d 1525,225,412813 1537,225,3d260d 1447,235,915a38 1459,235,694127 1471,235,774b30 1483,235,5d371d 1495,235,4c2c17 1507,235,3a2511 1519,235,573618 1531,235,382213 1453,246,855136 1465,246,8a5639 1477,246,74452a 1489,246,59351c 1501,246,533418 1513,246,422d19 1525,246,3d2914 1537,246,3b2613 1447,256,a76f3c 1459,256,a05f46 1471,256,af6d48 1483,256,805036 1495,256,52311b 1507,256,51321a 1519,256,442d21 1531,256,3d2816 1453,267,b16f4e 1465,267,b47357 1477,267,945a3e 1489,267,764c2e 1501,267,603d20 1513,267,503524 1525,267,472f24 1537,267,462f1b 1447,277,b4734f 1459,277,8e5337 1471,277,a96c48 1483,277,a56b52 1495,277,653d21 1507,277,6b4329 1519,277,452f24 1531,277,462f1f 1441,288,a86a47 1453,288,b26c58 1465,288,aa633c 1477,288,72462d 1489,288,7c4a27 1501,288,6b462b 1513,288,4b3120 1525,288,39251c 1537,288,452d22 1447,298,a66343 1459,298,a96445 1471,298,885335 1483,298,995934 1495,298,533519 1507,298,4f2f1b 1519,298,372418 1531,298,3d261d 1543,298,362516 1429,307,985e37 1441,307,db8875 1453,307,965531 1465,307,d28a75 1477,307,5d3518 1489,307,603915 1501,307,784c27 1513,307,482b16 1525,307,38231b 1537,307,42291f 1549,307,2e1f14 1423,318,eb9b84 1435,318,e99f70 1447,318,8a4627 1459,318,db8e6c 1471,318,65391f 1483,318,6b3e1e 1495,318,7f5621 1507,318,603a24 1519,318,583726 1531,318,2d1f13 1543,318,433024 1555,318,36251d 1405,328,edae9c 1417,328,ecac95 1429,328,e9a85b 1441,328,552d18 1453,328,d9a998 1465,328,995e44 1477,328,4b2d18 1489,328,856125 1501,328,744e38 1513,328,75482f 1525,328,543a2c 1537,328,21160a 1549,328,4b392c 1561,328,372622 1573,328,36241b 1375,339,e19469 1387,339,e8995a 1399,339,edba65 1411,339,ecac5c 1435,339,492c0e 1447,339,9a6d44 1459,339,7d5333 1471,339,4b2f1b 1483,339,52351d 1495,339,594925 1507,339,9b634c 1519,339,996857 1531,339,4f3d22 1543,339,241608 1555,339,564d2e 1567,339,6c5f2d 1579,339,4f3c26 1591,339,2f1e1b 1441,349,906955 1453,349,6c5d1b 1465,349,36260c 1477,349,524218 1489,349,575613 1501,349,5c4825 1513,349,a27837 1525,349,755f25 1537,349,574519 1585,349,6e6949 1597,349,49392c 1609,349,3e3125 1435,360,915d54 1447,360,564020 1459,360,3f3310 1471,360,654e1a 1507,360,959245 1519,360,776528 1531,360,7e5b3a 1543,360,4f3b26 1429,370,7c4f47 1441,370,4a3326 1453,370,3f301a 1537,370,66443d 1549,370,1f1810 1423,381,8d6c3f 1435,381,856a3d 1531,381,585436 1543,381,5b473f 1396,140,60422b 1402,149,5d3f28 1352,159,6b432a 1364,159,6d4429 1396,159,5a3a23 1408,159,53361f 1369,168,6f4428 1380,168,694024 1391,168,5d3a21 1402,168,54351e 1413,168,462c18',
    'front': '126,930,190f07 140,930,281507 155,930,55340d 119,942,1a0f07 134,942,321a09 147,942,633b13 98,954,180e07 113,954,1b0f07 126,954,482810 140,954,623d1c 92,966,1e0f07 105,966,210f07 119,966,422511 134,966,6c4623 14,978,1e1007 84,978,1d0f07 98,978,341d09 113,978,482d17 126,978,684426 140,978,603a19 182,978,261507 197,978,2f1607 8,992,4e2f12 21,992,4b290f 35,992,371e10 77,992,291607 92,992,301a0b 105,992,4b3017 119,992,503118 134,992,532c10 147,992,1b1007 161,992,331e0c 176,992,432610 189,992,502c11 203,992,573a14 218,992,5c3a14 231,992,492a0f 29,1004,62411a 42,1004,674127 56,1004,402715 71,1004,211107 84,1004,2a1708 98,1004,4e321a 113,1004,5b3a1f 126,1004,64361c 140,1004,351a0d 155,1004,503013 168,1004,6a4222 182,1004,67421a 50,1016,5a3b1e 63,1016,4e321a 77,1016,3b1e0c 92,1016,4d2d15 105,1016,654324 119,1016,784a2c 134,1016,5d3920 147,1016,56361b 161,1016,714821 56,1028,573817 71,1028,593c21 84,1028,4d3017 98,1028,6e4827 113,1028,7b5436 126,1028,78492d 140,1028,613d1f 155,1028,683d1c 168,1028,7b4f22 50,1040,603f19 63,1040,59391a 77,1040,5c3d20 92,1040,72492d 105,1040,7b5234 119,1040,805635 134,1040,744727 147,1040,744922 161,1040,795323 56,1052,664219 71,1052,673d1f 84,1052,764c2c 98,1052,855737 113,1052,845739 126,1052,845737 140,1052,714524 155,1052,744626 50,1064,6d4c26 63,1064,7a4822 77,1064,6d4622 92,1064,815733 105,1064,7f5435 119,1064,865a39 134,1064,7f5235 147,1064,6e4426 161,1064,744e2b 56,1076,a26734 71,1076,6e401d 84,1076,794f2c 98,1076,855736 113,1076,8b5939 126,1076,936042 140,1076,8a5a36 155,1076,925f3a 168,1076,a17a46 50,1089,a46b41 63,1089,864f27 77,1089,895731 92,1089,8a5735 105,1089,86593a 119,1089,956547 134,1089,8b5d40 147,1089,916140 161,1089,93613f 42,1101,d3944e 56,1101,aa6438 71,1101,814e28 84,1101,935d36 98,1101,764d2c 113,1101,7c5439 126,1101,765036 140,1101,7f543a 155,1101,8f5f3c 168,1101,8f6548 50,1113,e99056 63,1113,92542a 77,1113,88502d 92,1113,885733 105,1113,684023 119,1113,6f4731 134,1113,795339 147,1113,a06e52 161,1113,8b5d41 176,1113,89624b 42,1125,eb905d 56,1125,c7774a 71,1125,8e552c 84,1125,8d593b 98,1125,6c4726 113,1125,633e21 126,1125,6f4b34 140,1125,7e5947 155,1125,a97964 168,1125,795545 21,1137,b8795b 35,1137,eb9668 50,1137,eb8957 63,1137,aa623b 77,1137,a8693f 92,1137,825634 105,1137,5a361a 119,1137,644124 134,1137,6f4d3e 147,1137,9e7057 161,1137,71523d 176,1137,6d4e3f 0,1149,ea9c76 14,1149,ea9873 29,1149,e99961 42,1149,bc713d 56,1149,eb8b57 71,1149,c37344 84,1149,cd9263 98,1149,624023 113,1149,5b381c 126,1149,82553d 140,1149,845b52 155,1149,ab7555 168,1149,533a26 182,1149,624a3c 197,1149,785342 8,1161,e9a566 21,1161,724a28 35,1161,664419 50,1161,eaa15a 63,1161,cb7852 77,1161,e8a97d 92,1161,66452b 105,1161,55331e 119,1161,8c5a36 134,1161,825b3e 147,1161,906951 161,1161,835537 176,1161,513726 189,1161,7e5a4e 203,1161,6e4f40 218,1161,593f38 29,1173,593b1d 42,1173,e9a569 56,1173,cf9d50 71,1173,c69762 84,1173,695326 98,1173,5b4717 113,1173,8e5c32 126,1173,9e683b 140,1173,6b5731 155,1173,7f6536 168,1173,5e422a 182,1173,60492f 197,1173,7c623a 210,1173,80613c 224,1173,987659 239,1173,62493d 21,1187,5c4328 35,1187,e8907b 50,1187,e7a356 105,1187,473913 119,1187,8e6f26 134,1187,a66847 147,1187,806344 161,1187,594333 218,1187,8c702d 231,1187,6c5427 245,1187,a48762 14,1199,6b4d31 29,1199,dd967d 42,1199,b37f5a 126,1199,9a8931 140,1199,946250 155,1199,6e4e46 8,1211,6e5936 21,1211,ae7e5b 35,1211,615126 134,1211,8f7a40 147,1211,7d5448 161,1211,825e55 155,1223,9e7f56 119,927,2d1c0d 133,927,321f0e 147,927,422811 161,927,4f3012',
    'low': '759,82,3f2d09 771,82,6d4913 753,92,70420e 765,92,563814 777,92,7f4f1e 813,92,361807 759,103,935428 771,103,5a3617 783,103,221108 795,103,3e220c 807,103,573115 741,113,3e230d 753,113,422811 765,113,6e4826 777,113,3b220d 789,113,5a3a18 723,124,94652a 735,124,7e431e 747,124,482b0e 759,124,553519 771,124,623a1a 783,124,52341a 729,134,c28e3d 741,134,7c4a1b 753,134,623d1a 765,134,754c20 777,134,5a361e 747,145,985b24 759,145,7b4e2a 771,145,7a5024 783,145,604024 753,155,ab6a33 765,155,895e35 777,155,6b482c 771,166,7b553a 783,166,715036 777,176,78513b 783,187,80573d 777,197,915b36 789,197,5f4331 783,208,9e6b39 795,208,4d312c 777,217,945a2a 789,217,4f2c1c 771,227,774318 783,227,321c11 765,238,7b501e 777,238,563c15',
}
SPOTS = np.array([[float(x), float(y), *hexc(c)] for x, y, c in (q.split(',') for q in TONES[which].split())])
WIDE = {'left': 7.0, 'smith': 7.0, 'front': 8.5, 'low': 7.5}[which]            # how far a spot reaches, in pixels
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
    """Tones after the painting, the bark a little darker down in its grooves and lighter on the ridges beside them, light from the upper left on its relief, faint lines along the growth."""
    a, r, s = grain(P)
    f, w, g = furrows(P)
    much = {'front': 0.75, 'low': 0.75}.get(which, 1.0)
    c = tones(P, N) * (1 - much * np.minimum(0.10 * f + 0.06 * w - 0.04 * g, 0.22))[:, None]
    fine, bald = normals(par(trunk_f), P, 0.005), normals(par(bare), P, 0.02)
    c = c * np.clip((1 + 0.45 * fine @ SUNNY) / np.maximum(1 + 0.45 * bald @ SUNNY, 0.35), 0.82, 1.22)[:, None] ** much
    line = along(P, 9.0, 1.3, 41) + 0.7 * along(P, 17.0, 2.0, 43)
    return c * (1 + 0.07 * much * np.clip(line, -1.2, 1.2))[:, None]


# leaves
# Every clump is a smooth dark ball with real leaves that grow from one root near its top and hang over it in layers, like the cloths of an umbrella (hung): small ones around the root, broad ones below.
# bloom sets a clump into the crown. A leaf lies in the light or in the shade as a whole; how far it does so comes from its place, and for a leaf that the painting shows from leaf_light.json,
# which leaffit.py measures. leaf_tones.json (ballfit.py) holds the tones of each clump. Who changes the layers below numbers the leaves anew: then delete leaf_light.json, build, draw and fit again.
# painted clumps of which place or radius were measured once more for the hanging leaves: number in SEEN, middle and radius in pixels
PLACE = {'left': {0: (210, 166, 36), 1: (268, 157, 28), 3: (298, 188, 44), 4: (123, 194, 38), 6: (184, 217, 31), 7: (223, 211, 33), 9: (139, 213, 31), 12: (62, 222, 20), 15: (50, 293, 43), 16: (389, 250, 46), 22: (443, 342, 46), 24: (157, 369, 31), 25: (212, 366, 34), 27: (127, 413, 42), 31: (133, 462, 42)},
         'front': {9: (316, 814, 40), 22: (350, 980, 29)}, 'low': {12: (777, 58, 26)}}.get(which, {})
# so far (metres of the model) a clump moves along the line of sight towards the viewer until it touches its neighbours: its place in the picture stays, and none hangs free
NEAR = {'left': {24: -0.14, 25: -0.14}, 'smith': {12: 0.12}, 'front': {26: 0.22, 27: 0.15}, 'low': {12: 0.10}}[which]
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
B = Bunch()
CROWN = DOME[0] - [0, 0.45, -0.1]


def open_to(P, own):
    """The share of the lines of sight, 0 to 1, on which somebody who walks around the tree sees each point: a line counts when it passes all balls."""
    free, R2 = np.zeros(len(P)), np.where(np.arange(len(RAD)) == own, 0.72, 0.94) ** 2 * RAD ** 2
    for v in LOOK:
        w = v * ROUND / np.linalg.norm(v * ROUND)
        q = (P[:, None] - MID[None]) * ROUND
        b = q @ w
        D = b * b - (q * q).sum(2) + R2[None]
        free += ~((D > 0) & (np.sqrt(np.maximum(D, 0)) - b > 0)).any(1)
    return free / len(LOOK)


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
    free = np.mean([np.clip(away(V + N * q, own) / q, 0, 1) for q in (0.04, 0.09, 0.17)], 0)
    p = Dome()
    p.V, p.N, p.T, p.lobe, p.along, p.open, p.mid = V, N, T[~gone[T].all(1)], own, up, free, np.array([w[0][5] for w in ways])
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
                base[int(j)] = v
    USED.append(base)
    on = lerp(0, 0.5 + 0.5 * np.tanh(1.5 * (base[p.lobe] + 0.10)), leaf)        # 1 on a leaf in the light, 0 on one in the shade: that one is only part of the smooth body
    seen_ = np.maximum(on, CLEAR * step(-0.10, 0.75, w))                        # how clearly a leaf stands out: at the upper left of a clump, hardly at its lower right
    one = base[p.lobe] + ROUNDED * STEP * (w - (mid @ sun)[p.lobe]) / 0.62 + 0.75 * (p.along - 0.50)            # a leaf is lit as a whole or not at all
    rest = np.minimum(0.8 * STEP * (w - dark(d, 0.35)) / 0.62 - GAP, 0.35)                                         # the ball between the leaves is one step darker
    key = lerp(rest, one, leaf) - 0.30 + lerp(0.20, 0.80, seen_) * ((N - d) @ sun)      # each leaf has a light upper left and a darker lower right
    crest = lerp(1, step(0.30, 0.92, (N * d).sum(1)), leaf)                     # 1 on the back of a leaf, 0 down at its edges
    u, v = glow((0.60 if which == 'front' else 0.85) * key, 0.12 * leaf * (p.along - 0.4), warm, deep, peak)
    shut = np.where(leaf > 0, np.clip((1 - p.open) * 1.5 - 0.10, 0, 1), 0.35 if which == 'front' else 0.60)
    lit_ = np.clip((u - warm) / max(1 - warm, 0.2), 0, 1)
    free = (0.50 + 0.50 * step(-0.75, 0.35, w)) * (1 - rim * step(0.70, 1.0, np.sqrt(np.clip(1 - (d @ eye) ** 2, 0, 1))))      # darker at the lower right and towards the outline
    if i < len(BALLS):
        free = free * (1 - 0.82 * dim(P, d, i))                                 # and where the next clumps stand close
    u = u - np.maximum(u - 0.32, 0) * (1 - free) * (1 - lit_)                   # the deeper the shade, the greener
    v = v * free * (1 - lerp(CREASE[0], CREASE[1], np.maximum(seen_, lit_)) * shut) * (1 + 0.04 * luck) * lerp(lerp(0.94, 0.70, seen_), 1.0, crest)
    v = v * lerp(1.0, 0.84, lit_) + (0.12 if which == 'front' else 0.24) * min(peak, 1) * lit_ * leaf * step(0.90, 1.0, unit(N + 0.35 * UPW) @ unit(sun + 0.5 * d.mean(0) + 0.35 * UPW))      # the white spot where a leaf shines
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


OWNER, GUESS, USED = [], [], []                                                 # clump and leaf of every triangle, for leaffit.py
LEAFLIGHT = json.load(open('leaf_light.json')).get(which, {}) if os.path.exists('leaf_light.json') else {}      # measured by leaffit.py
WARM, TOPS = {}, {}
OWN2 = {'front': (0.05, 0.40)}.get(which, (0.07, 0.50))                                                               # how much the shape of a leaf in the shade and of one in the light shades it, the rest is the ball and the crown as a whole
CREASE = {'front': (0.12, 0.30)}.get(which, (0.16, 0.42))                                                           # how dark the grooves between leaves in the shade and between leaves in the light are
CLEAR = 0.50                                                                    # how clearly the leaves in the shade stand out at the upper left of a clump
GAP = {'left': 0.60, 'front': 0.25}.get(which, 0.45)                                                                      # how much darker the ball between the leaves is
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
    SMALL = (BUD(0.150, 0.42), ((-94, -26, 42), 0.02, 0.46, 0.150, 1.07, 1.13, 0.15), ((-132, -80, -28, 24, 76, 124), 0.18, 0.84, 0.192, 1.02, 1.12, 0.32), ((-154, -108, -62, -16, 30, 76, 122), 0.46, 1.34, 0.225, 0.98, 1.10, 0.42),
             ((-112, -70, -28, 14, 56, 98), 0.90, 1.92, 0.240, 0.92, 1.06, 0.45), ((-104, -62, -20, 22, 64, 106), 1.50, 2.38, 0.285, 0.87, 1.01, 0.4))
    LARGE = (BUD(0.120, 0.36), ((-108, -48, 12, 72), 0.02, 0.36, 0.118, 1.08, 1.13, 0.15), ((-138, -92, -46, 0, 46, 92, 134), 0.18, 0.72, 0.147, 1.03, 1.12, 0.32), ((-156, -118, -80, -42, -4, 34, 72, 110, 146), 0.44, 1.22, 0.178, 0.99, 1.10, 0.42),
             ((-120, -86, -52, -18, 16, 50, 84, 118), 0.82, 1.92, 0.190, 0.93, 1.06, 0.45), ((-104, -62, -20, 22, 64, 106), 1.50, 2.40, 0.265, 0.87, 1.01, 0.4))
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
    return [[hung(first + 10 * j + k, r, *mesh, 0.86, 0.80) for k in range(8)] for j, r in enumerate((SMALL, LARGE))]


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
