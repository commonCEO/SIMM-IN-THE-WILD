"""Oak after the painting: a thick soft trunk on plump roots, two low arms, and a wide closed dome of round leaf balls that overlap each other.
Run: python3 build_oak.py <out.glb> seed which. which: left, low (behind the red-haired girl), smith or front. Each of the four has tables of its own, measured in the painting for the side that it shows.
A leaf ball is one soft solid (sculpt.py): a smooth dark ball out of which plump leaves grow. How far the light reaches down every ball, how dark and how warm its other side is, stands in leaf_tones.json (measured by ballfit.py)."""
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
             'left': (((238, 505, 0.03, 30), (262, 481, 0.06, 20), (287, 466, 0.08, 15), (313, 453, 0.10, 12), (340, 441, 0.12, 10), (368, 429, 0.15, 8.5), (400, 412, 0.25, 7)), ((316, 449, 0.10, 9), (327, 426, 0.12, 8), (337, 404, 0.14, 7), (347, 383, 0.20, 6), (352, 350, 0.40, 5)),
                      ((345, 384, 0.20, 6), (325, 386, 0.20, 5.5), (305, 394, 0.30, 5)), ((208, 505, 0.0, 36), (207, 470, 0.0, 26), (211, 430, 0.0, 22), (216, 390, 0.0, 20), (219, 350, 0.0, 19), (219, 325, 0.02, 18)),
                      ((207, 335, 0.02, 11), (194, 318, 0.06, 9), (181, 300, 0.10, 8), (165, 265, 0.30, 6)), ((219, 330, 0.0, 13), (218, 305, 0.05, 10), (218, 260, 0.20, 7)), ((230, 335, 0.02, 11), (240, 315, 0.06, 9), (247, 298, 0.10, 8), (265, 255, 0.30, 6)),
                      ((238, 480, 0.05, 14), (243, 450, 0.08, 12.5), (250, 420, 0.10, 11), (270, 380, 0.05, 10), (288, 352, 0.0, 9), (297, 330, 0.05, 7)),
                      ((186, 505, 0.02, 30), (163, 489, 0.05, 20), (138, 470, 0.08, 14), (112, 452, 0.10, 11), (85, 439, 0.12, 9), (58, 430, 0.14, 8), (30, 421, 0.18, 6.5), (0, 405, 0.25, 6)),
                      ((72, 434, 0.13, 8), (67, 415, 0.14, 7.5), (64, 395, 0.16, 7), (66, 375, 0.25, 6), (80, 345, 0.45, 5)), ((210, 446, 0.10, 12), (208, 436, 0.50, 9), (206, 426, 0.76, 6))),
             'smith': (((1480, 262, 0.04, 31), (1454, 214, 0.06, 20), (1427, 191, 0.06, 14.5), (1399, 175, 0.05, 10), (1372, 165, 0.05, 7), (1346, 157, 0.04, 5), (1322, 146, 0.0, 4)), ((1413, 183, 0.10, 10), (1401, 155, 0.10, 7.5), (1388, 125, 0.16, 5.5), (1366, 90, 0.45, 4.5)),
                       ((1492, 262, 0.0, 36), (1490, 205, 0.0, 23), (1488, 170, 0.0, 19), (1491, 130, -0.03, 15), (1498, 60, 0.0, 12), (1500, 15, 0.05, 9)), ((1492, 140, -0.02, 13), (1525, 90, 0.10, 10), (1560, 50, 0.30, 7)), ((1492, 130, -0.05, 12), (1467, 85, -0.22, 9), (1440, 50, 0.05, 7)),
                       ((1506, 262, 0.03, 30), (1531, 213, 0.05, 19), (1555, 193, 0.08, 14.5), (1582, 179, 0.12, 9.5), (1608, 163, 0.16, 6.5), (1622, 128, 0.0, 5))),
             'front': (((98, 1066, 0.04, 34), (72, 1024, 0.07, 21), (46, 1004, 0.10, 15.5), (20, 993, 0.13, 12.5), (-6, 985, 0.16, 11), (-40, 965, 0.20, 9), (-80, 915, 0.30, 7)), ((114, 1066, 0.0, 44), (117, 1012, 0.0, 29), (122, 976, 0.0, 23), (141, 941, 0.02, 17), (165, 906, 0.05, 13), (190, 850, 0.15, 9)),
                       ((114, 985, 0.0, 15), (117, 940, 0.0, 11), (119, 900, 0.0, 9), (110, 850, 0.10, 7)), ((132, 1066, 0.03, 32), (152, 1022, 0.05, 20), (179, 998, 0.08, 15), (210, 984, 0.07, 12.5), (243, 978, 0.05, 10), (280, 955, 0.0, 7)))}[which]
    TIPS = {'low': ((692, 229, 0.05), (776, 254, 0.05), (716, 247, -0.05), (826, 226, -0.05)), 'left': ((126, 616, 0.05), (266, 682, 0.05), (152, 652, -0.05), (341, 641, -0.05)), 'smith': ((1350, 344, 0.05), (1552, 382, 0.05), (1413, 377, -0.05), (1620, 350, -0.05)), 'front': ((-2, 1155, 0.05), (151, 1228, 0.05), (6, 1216, -0.05), (257, 1190, -0.05))}[which]
    out = []
    for pts in LIMBS:
        P = [seen(x, y, z) for x, y, z, _ in pts]
        out.append((P, [r / pixel(p)[1][0] for p, (_, _, _, r) in zip(P, pts)]))
    at = np.array([seen(*{'low': (763, 160), 'left': (214, 540), 'smith': (1493, 262), 'front': (113, 1066)}[which], 0)[0], 0, 0])
    for pts, rad in (([(0.03, 0.72, -0.08), (0.04, 0.96, -0.14), (0.05, 1.32, -0.36), (0.16, 1.62, -0.62), (0.36, 1.95, -0.80)], [0.17, 0.150, 0.105, 0.075, 0.052]), ([(-0.03, 0.72, -0.08), (-0.04, 0.96, -0.14), (-0.05, 1.30, -0.36), (-0.16, 1.60, -0.62), (-0.40, 1.92, -0.78)], [0.17, 0.150, 0.105, 0.075, 0.055])):
        out.append(([at + p for p in np.array(pts)], rad))
    feet = []
    for x, y, b in TIPS:
        d = floor(x, y) - at
        feet.append((np.arctan2(d[2], d[0]), np.hypot(d[0], d[2]) - 0.05, b, {'smith': 0.95, 'front': 0.95, 'left': 1.02, 'low': 0.74}[which], 0.5))
    return out, feet + [(np.radians(248), 0.92, -0.07, 1.0, 0.6), (np.radians(295 if which == 'smith' else 283), 0.90 if which == 'smith' else 0.80, 0.08 if which == 'smith' else -0.03, 1.0, 0.7)], at, {'smith': (0.335, 0.335), 'front': (0.325, 0.320), 'left': (0.325, 0.318), 'low': (0.265, 0.255)}[which]
FLAT = 0.98                                                                     # a ball is a dome: so much of its width is its height
MID, RAD = np.array([b[:3] for b in BALLS + INNER]), np.array([b[3] for b in BALLS + INNER])
ROUND = np.array([1, 1 / FLAT, 1])                                              # stretched like this every dome is a ball
HEART = DOME[0] + [0, 0.10, -0.38], DOME[1] * [0.58, 0.44, 0.24]              # the dark middle of the crown
if which == 'left':                                                              # behind the opening above the fork, in which the painting shows the branches
    HEART = DOME[0] + [0, 0.12, -0.52], DOME[1] * [0.60, 0.50, 0.30]

# wood: limbs as (points, radii), roots as (angle, length, side bend, thickness, how high they leave the trunk)
rng.normal(size=12)                                                             # the draws of a table that is gone: without them every leaf would lie elsewhere
limbs, roots, FOOT, STEM = grown()
# long furrows as (angle around the trunk, upper end, lower end, width, strength). They stay at their angle, so they run straight down from the fork and out along the roots and never meet
FURROWS = ((5, 0.98, -0.30, 0.017, 0.9), (24, 0.86, 0.02, 0.015, 0.7), (45, 1.02, 0.05, 0.018, 0.9), (57, 0.62, -0.50, 0.017, 0.8), (70, 0.80, -0.45, 0.018, 0.9), (93, 1.05, 0.15, 0.018, 1.0), (113, 0.78, -0.30, 0.018, 0.9), (131, 1.00, -0.35, 0.016, 0.8), (155, 0.85, 0.05, 0.019, 1.0),
           (178, 1.02, -0.35, 0.017, 0.9), (194, 0.72, -0.45, 0.017, 0.8), (216, 1.00, 0.08, 0.019, 1.0), (237, 0.76, -0.40, 0.017, 0.8), (252, 1.00, -0.35, 0.017, 0.9), (274, 1.04, 0.05, 0.019, 1.0), (298, 0.78, -0.45, 0.017, 0.8), (312, 1.00, -0.40, 0.018, 0.9), (338, 0.90, 0.06, 0.018, 0.9))


def grain(P):
    """The wood along its growth: angle around the trunk, distance from its axis, and the way down the trunk and out along a root, which goes on below zero."""
    x, z = P[:, 0] - FOOT[0], P[:, 2]
    r = np.hypot(x, z)
    return np.arctan2(z, x), r, P[:, 1] - 0.75 * np.maximum(r - 0.36, 0) * step(0.62, 0.30, P[:, 1])


def furrows(P):
    """Soft long furrows, 0 to 1, the thin raised ridge beside some of them, and broad gentle folds, -1 to 1."""
    a, r, s = grain(P)
    f, g = np.zeros(len(P), F32), np.zeros(len(P), F32)
    for k, (deg, hi, lo, wid, much) in enumerate(FURROWS):
        # three or four cracks are seen from each side, the other furrows are only brushed
        hi, lo, much = (hi - 0.25 * (k % 2), lo + 0.35, much) if k % 5 == 2 else (hi, lo, 0.20 * much)
        d = a - np.radians(deg) + 0.13 * noise(np.stack([s * 1.7, np.full(len(P), 7.3 * k), 0 * s], 1), 1.0, 5)
        d = (np.mod(d + np.pi, 2 * np.pi) - np.pi) * np.clip(r, 0.12, 0.60) / wid
        run = much * step(lo - 0.16, lo + 0.10, s) * step(hi + 0.10, hi - 0.16, s)
        f = np.maximum(f, run * np.exp(-0.5 * d * d))
        if k % 2:
            g = np.maximum(g, run * np.exp(-0.5 * ((d - 2.6) / 0.9) ** 2))
    return f, g, noise(np.stack([1.7 * np.cos(a), 1.7 * np.sin(a), 0.9 * s], 1), 1.0, 31)


def folds(P):
    """0 to 1 in the gap between two neighbouring roots: there the foot of the trunk folds inwards. Every gap runs up the trunk and fades at a height of its own."""
    a, r, s = grain(P)
    q, f = np.sort(np.mod([w[0] for w in roots], 2 * np.pi)), np.zeros(len(P), F32)
    for i in range(len(q)):
        wide = np.mod(q[(i + 1) % len(q)] - q[i], 2 * np.pi)
        d = a - q[i] - 0.5 * wide + 0.10 * noise(np.stack([s * 1.5, np.full(len(P), 3.1 * i + 50), 0 * s], 1), 1.0, 7)
        d = np.mod(d + np.pi, 2 * np.pi) - np.pi
        turn = np.degrees(np.mod(q[i] + 0.5 * wide, 2 * np.pi))                                 # 90 looks at the viewer. The deep fold lies in the middle, a shallow one to its right
        top, much = ((1.05, 1.0) if which == 'smith' else (0.90, 0.72)) if 72 < turn < 135 else (0.80, 0.30) if turn <= 72 or turn > 330 else (0.75, 0.65) if turn < 215 else (0.95, 0.80)
        f = np.maximum(f, much * np.exp(-0.5 * (d / (0.15 * min(wide, 1.3))) ** 2) * step(top, top - 0.55, s))
    return f


def trunk_f(P):
    d = cone(P * np.array([1, 1, 1.10], F32), FOOT + [0, 0.05, 0], FOOT + [0, 0.80, 0], *STEM)
    # the foot widens softly, so that the roots flow together
    d = smin(d, cone(P, FOOT + [0, -0.06, 0], FOOT + [0, 0.40, 0], 0.350, 0.30), 0.06)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.04), 0.030)
    for a, L, b, w, up in roots:
        dr, side = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        pts = [dr * r + side * b * t * t + [0, y, 0] + FOOT for r, y, t in ((0.150, 0.95, 0), (0.205, 0.55 + 0.06 * up, 0), (0.325, 0.285 + 0.10 * up, 0.1), (0.490, 0.120 + 0.09 * up, 0.4), (0.650, 0.050 + 0.04 * up, 0.75), (L, 0.004, 1.1))]
        d = smin(d, tube(P, pts, np.array([0.130, 0.167, 0.164, 0.142, 0.108, 0.058]) * w, 0.03), 0.09)
    d = d + 0.055 * folds(P) * step(0.62, 0.42, np.hypot(P[:, 0] - FOOT[0], P[:, 2]))
    f, g, m = furrows(P)
    big = 1 - 0.6 * step(1.05, 1.40, P[:, 1])
    if which == 'front':
        big = 0.45 * big
    return d + (0.011 * f - 0.004 * g - 0.014 * m) * big


def trunk_paint(P, N):
    """Warm brown in one soft gradient, lighter on the left and darker on the right for those who stand before or behind the tree, with soft long furrows only a little darker than the wood beside them, moss on the front root."""
    a, r, s = grain(P)
    f, g, m = furrows(P)
    c = np.repeat(hexc('8c5f3c')[None], len(P), 0) * (1 + 0.05 * fbm(np.stack([3 * np.cos(a), 3 * np.sin(a), 1.2 * s], 1).astype(F32), 1.6, 3, 9)[:, None])
    low_ = step(1.25, 0.75, P[:, 1])
    c = c * (1 + low_ * (0.13 * -np.sin(2 * a) + 0.05 * m))[:, None]
    warm = (step(0.45, 0.10, P[:, 1]) * step(0.0, 0.7, N[:, 1] + 0.3))[:, None] * 0.18
    c = c * (1 - warm) + hexc('a5795a') * warm
    f, g = f * (0.45 if which == 'front' else 0.85), g * 0.6
    c = c * (1 - 0.17 * f * (0.5 + 0.5 * low_) + 0.10 * g * low_)[:, None]
    # soft dark folds between the roots, light backs on them
    w = folds(P)
    c = c * (1.05 - 0.46 * w * step(0.62, 0.40, r) - 0.17 * N[:, 0] * np.clip(3 * N[:, 2], -1, 1))[:, None]
    # many fine lines along the growth, soft like brush strokes
    fine = noise(np.stack([11 * np.cos(a), 11 * np.sin(a), 0.9 * s], 1).astype(F32), 1.0, 41) + 0.6 * noise(np.stack([21 * np.cos(a), 21 * np.sin(a), 1.3 * s], 1).astype(F32), 1.0, 43)
    c = c * ((0.90 if which == 'front' else 0.80) + (0.05 if which == 'front' else 0.08) * low_ * np.clip(fine, -1, 1))[:, None]
    dark = (step(0.75, 1.10, P[:, 1]) * (0.30 if which == 'smith' else 0.24) + step(0.42, 0.10, P[:, 1]) * step(0.44, 0.34, r) * 0.12)[:, None]
    c = c * (1 - dark)
    # hardly any light falls on the foot between the roots: it goes over into the dark grass
    near = np.min([np.abs(np.mod(a - q[0] + np.pi, 2 * np.pi) - np.pi) for q in roots], 0)
    gap = (0.80 * step(0.16, 0.40, near) * step(0.40, 0.06, P[:, 1]) * step(0.50, 0.38, r))[:, None]
    c = c * (1 - gap) + hexc('2b2612') * gap
    turn = np.abs(np.mod(a - roots[1][0] + np.pi, 2 * np.pi) - np.pi)
    # a soft dull patch low on both roots in front
    turn = np.minimum(turn, np.abs(np.mod(a - roots[2][0] + np.pi, 2 * np.pi) - np.pi))
    moss = (step(0.32, 0.12, turn) * step(0.42, 0.62, r) * step(1.05, 0.80, r) * step(0.10, 0.60, N[:, 1] + 0.45 * fbm(P, 5.0, 2, 13)))[:, None] * (0.34 if which == 'front' else 0.38)
    c = c * (1 - moss) + hexc('67662a') * moss
    up = step(1.20, 1.85, P[:, 1])[:, None] * (0.72 if which == 'smith' else 0.50)
    return c * (1 - up) + hexc('4d3019') * up


def region(P):
    """The trunk, a limb or a root: each gets places of its own in the texture, so that a root never lies over the foot of the trunk behind it."""
    a, r, s = grain(P)
    turn = np.stack([np.abs(np.mod(a - q[0] + np.pi, 2 * np.pi) - np.pi) for q in roots])
    limb = np.argmin(np.stack([tube(P, pts, rad, 0.04) for pts, rad in limbs]), 0)
    return np.where((P[:, 1] < 0.50) & (r > 0.36), 1 + turn.argmin(0), np.where(P[:, 1] > 1.12, 20 + limb, 0))


wood = [Part('wood', trunk_f, (-1.95, -0.08, -1.45), (1.95, 2.90, 1.85), 0.0170, 6000, trunk_paint, keep=lambda V: V[:, 1] > -0.03, group=region)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = np.minimum(FW(P), ellipsoid(P, *HEART))
        for c, r in zip(MID, RAD):
            d = np.minimum(d, ellipsoid(P, c, r * np.array([1, FLAT, 1])))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5, ground=0.0)


cached(section(__file__, '# crown', '# leaves') + f'{seed} ' + which, wood, make_wood)

# leaves
B = Bunch()
CROWN = DOME[0] - [0, 0.45, -0.1]
TOP = MID[:, 1].max()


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


def bloom(i):
    """One painted leaf ball: a smooth dark ball out of which plump leaves grow, the light cap at its upper left."""
    c, s, far = MID[i], RAD[i], i >= len(BALLS)
    o = (c - DOME[0]) / DOME[1]
    a = np.arctan2(o[0], o[2]) if np.hypot(o[0], o[2]) > 0.15 else 0.0
    b = 0.0 if i < len(SEEN) and c[2] > -0.44 or abs(a) < 1.6 else np.pi * np.sign(a)
    left, high, rim = LIGHT if i < len(SEEN) else (0.55, 0.60, 0.20)
    way = b + 0.25 * np.clip(a - b, -1.6, 1.6) - left if i < len(SEEN) else a - left      # the others look outwards, so there is no seam around the tree
    sun = unit(0.80 * np.array([np.sin(way), 0, np.cos(way)]) + high * UPW)
    out_ = np.array([np.sin(way + left), 0, np.cos(way + left)])
    eye = unit(EYE_AT - c) if i < len(SEEN) else unit(out_ + 0.30 * UPW)                                 # a rosette the painting shows looks at the viewer, the others look outwards
    right = unit(np.cross(UPW, eye))
    u0, v0 = np.array(STAR) + [0.16, 0.12] * rng.uniform(-1, 1, 2)                                       # where its middle lies in the round outline, in radii to the right and up
    ax = right * u0 + np.cross(eye, right) * v0 + eye * (1 - u0 * u0 - v0 * v0) ** 0.5
    sq = 1 + [0.04, 0.05, 0.04] * np.clip(rng.normal(size=3), -1.5, 1.5)
    lit, deep = TONE[i]
    side = -(c[0] - DOME[0][0]) * (1 if np.cos(way) > 0 else -1)
    warm = 0.36 * np.clip(0.40 + 0.55 * (c[1] - DOME[0][1]) + 0.30 * side, 0, 1)
    if i < len(HUE) and HUE[i] is not None:
        warm = HUE[i]
    peak = PEAK[i] if i < len(PEAK) and PEAK[i] is not None else 0.7 if which == 'front' else 0.9
    WARM[i], TOPS[i] = float(warm), float(peak)
    p = (FINE if i < len(SEEN) else COARSE)[int(BIG[i])][rng.integers(8)]
    Z = unit(-UPW + ax * ax[1])                                                 # the way a leaf hangs
    X = np.cross(ax, Z)
    z, flip = 0.30 * rng.uniform(-1, 1), rng.choice([-1, 1])                    # turned a little about its axis and one half of them mirrored
    R = np.stack([flip * (np.cos(z) * X + np.sin(z) * Z), ax, np.cos(z) * Z - np.sin(z) * X], 1)
    Q, N = p.V @ R.T, p.N @ R.T
    P, d = c + Q * s * sq, unit(Q)
    mid = unit(np.array([q.pts[3] for q in p.lobes])) @ R.T
    leaf = step(0.10, 0.02, p.near[:, 0])                                       # 1 on a leaf, 0 on the smooth ball between them
    luck = np.clip(rng.normal(size=len(p.lobes)), -1.6, 1.6)[p.lobe]
    w = d @ sun
    m = 0.65 * (mid[p.lobe] * sun).sum(1) + 0.35 * (mid[p.lobe] @ ax)                                    # the inner leaves of a rosette stand highest and catch the light first
    on = lerp(0, 0.5 + 0.5 * np.tanh(1.5 * (STEP * (m - lit) / 0.62 + 0.55 * luck + 0.10)), leaf)      # 1 on a leaf in the light, 0 on one in the shade: that one is only part of the smooth ball
    seen_ = np.maximum(on, 0.65 * step(-0.10, 0.75, w))                         # how clearly a leaf stands out: all over the upper left of a ball, hardly at its lower right
    one = STEP * (0.70 * m + 0.30 * w - lit) / 0.62 + 0.40 * luck + 0.45 * (p.along - 0.45)            # a leaf is lit as a whole or not at all
    rest = np.minimum(0.8 * STEP * (w - lit) / 0.62 - GAP, 0.35)                                         # the ball between the leaves is one step darker
    key = lerp(rest, one, leaf) - 0.30 + lerp(0.25, 0.80, seen_) * ((N - d) @ sun)      # each leaf has a light upper left and a darker lower right
    crest = lerp(1, step(0.30, 0.92, (N * d).sum(1)), leaf)                     # 1 on the back of a leaf, 0 down at its edges
    u, v = glow((0.60 if which == 'front' else 0.85) * key, 0.12 * leaf * (p.along - 0.4), warm, deep, peak)
    shut = np.clip((1 - p.open) * 1.7 - 0.10, 0, 1)
    lit_ = np.clip((u - warm) / max(1 - warm, 0.2), 0, 1)
    free = (0.50 + 0.50 * step(-0.75, 0.35, w)) * (1 - rim * step(0.70, 1.0, np.sqrt(np.clip(1 - (d @ eye) ** 2, 0, 1))))      # darker at the lower right and towards the outline
    if i < len(BALLS):
        free = free * (1 - 0.82 * dim(P, d, i))                                 # and where the next balls stand close
    u = u - np.maximum(u - 0.32, 0) * (1 - free) * (1 - lit_)                   # the deeper the shade, the greener
    v = v * free * (1 - lerp(CREASE[0], CREASE[1], np.maximum(seen_, lit_)) * shut) * (1 + 0.05 * luck) * lerp(lerp(0.88, 0.68, seen_), 1.0, crest)
    v = v * lerp(1.0, 0.84, lit_) + (0.12 if which == 'front' else 0.24) * min(peak, 1) * lit_ * leaf * step(0.90, 1.0, unit(N + 0.35 * UPW) @ unit(sun + 0.5 * d.mean(0) + 0.35 * UPW))      # the white spot where a leaf shines
    own = lerp(OWN2[0], OWN2[1], np.maximum(seen_, 0.6 * lit_))[:, None]
    n = unit(own * N + (1 - own) * ((1 - FAR) * d + FAR * unit(P - CROWN)) + [0, UP, 0])
    T = p.T[:, ::int(flip)]
    M = P[T].mean(1) + unit(N[T].mean(1)) * 0.01
    T = T[(open_to(M, i) > (0.03 if i < len(SEEN) else 0.06)) | (shown(M, i) > 0)]
    if not len(T):
        return
    k = np.unique(T)
    m = np.zeros(len(P), int)
    m[k] = np.arange(len(k))
    B.add(P[k], n[k], m[T], np.stack([np.clip(u[k], 0.02, 0.98), np.clip(v[k], 0.02, 0.98)], 1))


WARM, TOPS = {}, {}
OWN2 = 0.15, 0.50                                                               # how much the shape of a leaf in the shade and of one in the light shades it, the rest is the ball and the crown as a whole
CREASE = 0.26, 0.38                                                             # how dark the grooves between leaves in the shade and between leaves in the light are
GAP = 0.80                                                                      # how much darker the ball between the leaves is
STEP = 3.4                                                                      # how hard the step from leaves in the light to leaves in the shade is
LIGHT = {'left': (0.32, 0.48, 0.40), 'smith': (0.72, 0.60, 0.15), 'front': (0.48, 0.60, 0.20), 'low': (0.55, 0.60, 0.25)}[which]      # where the light comes from, measured over all painted balls: how far from the left, how far from above, and how dark the outline of a ball is
STAR = 0.0, 0.27                                                                # middle of a painted rosette, in radii to the right of and above the middle of its outline
# rings of a rosette: number of leaves, where they begin and end (angle from its middle), half the width of a leaf, how high its back stands at the root and at the tip.
# A painted leaf is 12 to 18 pixels wide in small and in large balls: the large ones have more of them.
SMALL = ((4, 0.04, 0.50, 0.154, 1.06, 1.17), (7, 0.34, 0.92, 0.166, 1.00, 1.16), (9, 0.74, 1.36, 0.176, 0.94, 1.13), (10, 1.16, 1.78, 0.184, 0.89, 1.08), (9, 1.58, 2.14, 0.190, 0.86, 1.03), (6, 1.96, 2.44, 0.195, 0.83, 0.99))
LARGE = ((5, 0.03, 0.39, 0.123, 1.04, 1.14), (8, 0.27, 0.72, 0.132, 1.00, 1.13), (11, 0.58, 1.08, 0.141, 0.95, 1.11), (12, 0.93, 1.44, 0.149, 0.91, 1.08), (12, 1.28, 1.80, 0.156, 0.88, 1.05), (11, 1.63, 2.12, 0.162, 0.85, 1.01), (8, 1.97, 2.42, 0.167, 0.83, 0.98))
BROAD = ((4, 0.04, 0.54, 0.158, 1.06, 1.17), (7, 0.36, 1.02, 0.170, 0.99, 1.16), (8, 0.80, 1.48, 0.182, 0.93, 1.13), (9, 1.26, 1.92, 0.192, 0.88, 1.08), (8, 1.68, 2.28, 0.198, 0.85, 1.02), (5, 2.04, 2.52, 0.200, 0.83, 0.98))
if which == 'front':                                                            # out of focus in the painting: broad leaves everywhere
    SMALL = LARGE = BROAD
SOFT = 0.02
BIG = pixel(MID)[1] * RAD / GROW > 41


def rosettes(name, tris, *mesh):
    return [eggs(str((r, HANG)) + name, [leaf_ball(f'{name}{k}', k, tris, r, 0.86, SOFT, lean=1.0, hang=HANG) for k in range(8)], *mesh, 0.3, 0.80, sum(q[0] for q in r[:3])) for r in (SMALL, LARGE)]


HANG = 0.16                                                                     # how much a leaf gives to its weight
FINE = rosettes('fine', 1500, 5, 6, 2)
COARSE = rosettes('coarse', 520, 4, 4, 1)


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
json.dump([[round(float(v), 4) for v in (*at[i], big[i] * RAD[i] / GROW, far[i], *TONE[i], WARM[i], TOPS[i])] for i in range(len(SEEN))], open('../cache/balls_%s.json' % which, 'w'))
nt, V = save_plant(out, 'oak' if which in ('left', 'low') else 'oak_' + which, B, palette(TINTS), wood)
print(f'{time.time() - t0:5.1f}s', len(BALLS), '+', len(INNER), 'balls,', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
