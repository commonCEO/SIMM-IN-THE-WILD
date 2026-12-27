"""Oak after the painting: a thick soft trunk on plump roots, two low arms, and a wide closed dome of round leaf balls that overlap each other.
Run: python3 build_oak.py <out.glb> [seed] [drop] [which]. drop: metres the crown hangs lower, for the trees along the top of the picture.
which: smith or front, the oak behind the smith and the one at the front left. Both have tables of their own, measured in the painting for the side that it shows.
Every ball has its own place: the front (+Z) follows the oak at the left of the painting, the back the oak behind the smith, the left side the oak behind the red-haired girl."""
import sys, time
from clay import *
from foliage import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 11
drop = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
which = sys.argv[4] if len(sys.argv) > 4 else ''
t0 = time.time()
rng = np.random.default_rng(seed)


def low(p):
    """Hangs a point lower: nothing at the roots, the whole drop from 1.7 m on. The group of balls before the trunk then also sits closer to it."""
    p = np.array(p, float)
    p[1] -= drop * np.clip((p[1] - 0.55) / 1.15, 0, 1)
    p[2] -= 0.48 * drop * np.clip((p[2] - 0.98) / 0.30, 0, 1)
    return p


# crown: the leaf balls as x, y, z, radius. The first 26 are the painted balls of the front, measured in the picture, then three seen between them, the back, the left side and the balls that close the top
BALLS = ((0.08, 2.95, 0.12, 0.251), (-0.38, 2.87, 0.26, 0.263), (0.52, 2.88, -0.12, 0.294), (-0.50, 2.72, 0.58, 0.207), (-0.21, 2.73, 0.60, 0.194), (0.11, 2.74, 0.70, 0.232), (0.57, 2.71, 0.62, 0.311), (-0.97, 2.62, 0.36, 0.197),
         (1.18, 2.56, 0.18, 0.292), (-0.04, 2.55, 0.98, 0.220), (0.36, 2.51, 0.96, 0.209), (-0.71, 2.40, 0.84, 0.283), (0.75, 2.33, 0.96, 0.210), (0.95, 2.39, 0.62, 0.166), (1.07, 2.17, 0.86, 0.284), (1.38, 1.97, -0.02, 0.324),
         (-0.41, 2.14, 0.88, 0.280), (-0.84, 1.95, 0.91, 0.231), (0.18, 2.00, 1.31, 0.340), (0.62, 1.88, 1.31, 0.313), (-0.17, 1.84, 1.43, 0.312), (0.30, 1.74, 1.51, 0.264), (-0.21, 1.48, 1.31, 0.273), (1.21, 1.71, 0.58, 0.316),
         (1.21, 1.36, 0.34, 0.201), (1.46, 1.55, -0.24, 0.179), (0.79, 2.81, 0.02, 0.186), (0.85, 2.69, 0.34, 0.197), (0.28, 2.79, 0.46, 0.195), (1.18, 2.28, -0.48, 0.248), (1.09, 2.05, -0.73, 0.238), (0.73, 2.40, -0.77, 0.259),
         (0.84, 2.12, -0.97, 0.236), (0.47, 2.10, -1.11, 0.324), (0.12, 2.35, -1.03, 0.271), (-0.26, 2.11, -1.14, 0.346), (-0.71, 2.17, -1.04, 0.303), (-1.17, 1.71, -0.63, 0.238), (1.38, 1.62, 0.17, 0.278), (0.92, 1.77, -0.95, 0.268),
         (1.18, 1.63, -0.70, 0.262), (1.24, 1.41, -0.42, 0.242), (1.01, 1.24, -0.22, 0.255), (0.14, 1.92, -1.21, 0.210), (0.39, 1.63, -1.15, 0.243), (-0.14, 1.61, -1.15, 0.348), (-0.71, 1.69, -1.05, 0.350), (-0.82, 1.31, -0.78, 0.271),
         (-1.02, 1.97, -0.84, 0.273), (-1.32, 1.64, -0.31, 0.268), (-1.26, 2.13, -0.45, 0.216), (-1.35, 1.99, -0.14, 0.281), (-1.36, 1.85, 0.25, 0.308), (-1.38, 2.24, 0.13, 0.271), (-1.25, 2.27, 0.48, 0.271), (-1.08, 2.03, 0.77, 0.343),
         (-0.51, 2.73, -0.50, 0.315), (0.11, 2.72, -0.63, 0.315), (-1.03, 2.57, -0.31, 0.315), (0.85, 2.63, -0.40, 0.315), (-0.81, 2.43, -0.69, 0.296), (-0.23, 2.52, -0.84, 0.223), (-0.10, 2.86, -0.27, 0.277), (-0.76, 2.76, -0.10, 0.232),
         (-1.17, 2.59, 0.13, 0.333), (1.29, 1.91, -0.48, 0.236))
# darker balls further in, behind the gaps of the outer ones: the crown is closed from all sides, only the painted opening above the fork stays free
INNER = ((1.04, 1.94, 0.37, 0.240), (-0.48, 1.78, 0.84, 0.240), (-0.38, 2.43, 0.58, 0.240), (0.41, 2.40, -0.68, 0.240), (0.54, 1.62, -0.78, 0.240), (1.02, 2.22, -0.07, 0.240), (0.53, 1.87, 0.90, 0.240), (-0.56, 2.59, 0.20, 0.240),
         (-0.87, 2.45, 0.48, 0.240), (0.82, 2.22, 0.45, 0.240), (0.34, 2.66, 0.18, 0.240), (-0.99, 2.02, -0.39, 0.240), (0.36, 2.63, -0.27, 0.240), (0.86, 1.46, -0.45, 0.240), (-0.49, 2.40, -0.72, 0.240), (1.22, 1.50, -0.05, 0.240),
         (0.72, 2.53, -0.02, 0.240), (-0.09, 1.63, 1.09, 0.240), (0.83, 1.91, 0.68, 0.200), (-0.15, 2.68, 0.22, 0.240), (-0.19, 2.18, 0.93, 0.240), (-0.96, 1.48, -0.50, 0.200), (0.77, 2.18, -0.56, 0.240), (-1.12, 2.23, -0.12, 0.240),
         (0.09, 2.56, 0.74, 0.240), (-1.12, 1.94, 0.48, 0.240), (-0.52, 1.53, -0.91, 0.240), (0.66, 2.52, 0.52, 0.240), (-0.19, 2.62, -0.23, 0.240), (1.22, 1.92, -0.29, 0.240), (-0.63, 2.19, 0.66, 0.240), (-0.10, 2.38, -0.61, 0.240),
         (0.04, 1.83, 1.16, 0.250), (0.38, 1.87, 1.16, 0.250), (0.57, 1.88, -0.80, 0.240), (-0.40, 1.87, -0.80, 0.250), (-0.76, 1.98, -0.72, 0.230), (0.08, 1.98, -0.84, 0.220))
if drop > 0:                                                                    # in front of the end of the left arm, which the lower crown would leave bare
    BALLS += ((-1.28, 1.69, 0.37, 0.265),)
if which:
    # These two trees were measured in the painting, 2048 x 1270 pixels, for the side that it shows (+Z looks at the viewer, yaw 0). foot: where the tree stands, size: its scale in layout.py, lean: as there
    from campose import Cam
    from PIL import Image, ImageDraw
    EYE = Cam(pitch=38.0, fov=22.0, ppm=192.0)
    foot, size = {'low': ((758, 236), 0.78), 'left': ((227, 645), 0.8876), 'smith': ((1468, 352), 0.8313), 'front': ((120, 1176), 0.78)}[which]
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
                     (278, 232, 46, 0.85, 0.55, 0.72), (140, 214, 33, 0.70, 0.30, 0.95), (88, 228, 35, 0.65, 0.35, 0.90), (32, 238, 36, 0.65, 0.30, 0.95), (40, 206, 26, 0.35, 0.30, 0.95), (155, 270, 40, 1.00, 0.45, 0.72),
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
            'left': ((-10, 215), (10, 205), (35, 190), (60, 190), (80, 180), (85, 165), (110, 155), (150, 157), (170, 150), (185, 137), (215, 128), (240, 135), (270, 128), (300, 130), (320, 143), (345, 165), (350, 195), (375, 200), (405, 203),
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
        az = np.degrees(np.arctan2(H[:, 0] - DOME[0][0], H[:, 2] - DOME[0][2])) % 360
        print(np.histogram(az, 12, (0, 360))[0].tolist())
        print('hollow points', len(np.concatenate(found)), 'left', len(H), 'new balls', np.round(np.array(new)[:, :3], 2).tolist() if new else '')
        return new

    rs = np.random.default_rng(seed + 100)
    ALL = []
    for px, py, rp, k, lit, deep in SEEN:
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
    BALLS, INNER, TONES = tuple(b[:4] for b in ALL), tuple(b[:4] for b in DARK), [b[4:] for b in ALL + DARK]
    TINTS = {'smith': [(0.0, '0d160a', '1c210a', '22230c'), (0.25, '2b4a28', '4f6d2b', '76863e'), (0.5, '305a35', '5a7d30', 'cfd03c'), (0.75, '457a48', '82a23a', 'eeea56'), (1.0, '669656', '9ab040', 'f4ec62')],
             'front': [(0.0, '0d160a', '1c210a', '22230c'), (0.25, '2b4a28', '526d2b', '76863e'), (0.5, '2f5733', '5f7d30', 'dbdd40'), (0.75, '457748', '8ca63c', 'f7f767'), (1.0, '6e9a58', 'b0b83e', 'fff068')]}['smith' if which == 'smith' else 'front']

    def grown():
        """The wood as the painting shows it: limbs as pixel, depth, radius in pixels, roots by the pixels of their tips, and more of both at the back."""
        LIMBS = {'low': (((775, 140, 0.03, 20), (790, 115, 0.06, 12), (806, 100, 0.08, 9.5), (822, 84, 0.08, 7.5), (828, 62, 0.0, 6), (818, 36, -0.05, 5)), ((763, 140, 0.0, 24), (763, 112, 0.0, 17), (764, 85, 0.0, 14.5), (765, 50, 0.0, 12), (765, 0, 0.0, 9)),
                         ((750, 142, 0.02, 20), (728, 124, 0.05, 12), (703, 114, 0.08, 9.5), (676, 108, 0.10, 8), (645, 95, 0.14, 7), (610, 70, 0.20, 5.5)), ((757, 100, 0.10, 9), (735, 85, 0.35, 7.5), (712, 72, 0.70, 6))),
                 'left': (((238, 505, 0.03, 30), (262, 481, 0.06, 20), (287, 466, 0.08, 15), (313, 453, 0.10, 12), (340, 441, 0.12, 10), (368, 429, 0.15, 8.5), (400, 412, 0.25, 7)), ((316, 449, 0.10, 9), (327, 426, 0.12, 8), (337, 404, 0.14, 7), (347, 383, 0.20, 6), (352, 350, 0.40, 5)),
                          ((345, 384, 0.20, 6), (325, 386, 0.20, 5.5), (305, 394, 0.30, 5)), ((208, 505, 0.0, 36), (207, 470, 0.0, 26), (211, 430, 0.0, 22), (216, 390, 0.0, 20), (219, 350, 0.0, 19), (219, 325, 0.02, 18)),
                          ((207, 335, 0.02, 11), (194, 318, 0.06, 9), (181, 300, 0.10, 8), (165, 265, 0.30, 6)), ((219, 330, 0.0, 13), (218, 305, 0.05, 10), (218, 260, 0.20, 7)), ((230, 335, 0.02, 11), (240, 315, 0.06, 9), (247, 298, 0.10, 8), (265, 255, 0.30, 6)),
                          ((238, 480, 0.05, 14), (243, 450, 0.08, 12.5), (250, 420, 0.10, 11), (270, 380, 0.05, 10), (288, 352, 0.0, 9), (297, 330, 0.05, 7)),
                          ((186, 505, 0.02, 30), (163, 489, 0.05, 20), (138, 470, 0.08, 14), (112, 452, 0.10, 11), (85, 439, 0.12, 9), (58, 430, 0.14, 8), (30, 421, 0.18, 6.5), (0, 405, 0.25, 6)),
                          ((72, 434, 0.13, 8), (67, 415, 0.14, 7.5), (64, 395, 0.16, 7), (66, 375, 0.25, 6), (80, 345, 0.45, 5)), ((210, 446, 0.10, 12), (208, 436, 0.50, 9), (206, 420, 0.85, 8))),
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
            feet.append((np.arctan2(d[2], d[0]), np.hypot(d[0], d[2]) - 0.05, b, {'smith': 0.95, 'front': 0.86, 'left': 0.80, 'low': 0.74}[which], 0.5))
        return out, feet + [(np.radians(248), 0.92, -0.07, 1.0, 0.6), (np.radians(295 if which == 'smith' else 283), 0.90 if which == 'smith' else 0.80, 0.08 if which == 'smith' else -0.03, 1.0, 0.7)], at, {'smith': (0.335, 0.335), 'front': (0.325, 0.320), 'left': (0.325, 0.318), 'low': (0.265, 0.255)}[which]
FLAT = 0.98 if which else 0.90                                                                     # a ball is a dome: so much of its width is its height
MID, RAD = np.array([low(b[:3]) for b in BALLS + INNER]), np.array([b[3] for b in BALLS + INNER])
ROUND = np.array([1, 1 / FLAT, 1])                                              # stretched like this every dome is a ball
HEART = low((0.0, 2.26, -0.34)), np.array([0.98, 0.52, 0.50])                   # the dark middle of the crown
if which:
    HEART = DOME[0] + [0, 0.10, -0.38], DOME[1] * [0.58, 0.44, 0.24]
if which == 'left':                                                              # behind the opening above the fork, in which the painting shows the branches
    HEART = DOME[0] + [0, 0.12, -0.52], DOME[1] * [0.60, 0.50, 0.30]

# wood: limbs as (points, radii), roots as (angle, length, side bend, thickness, how high they leave the trunk). Trunk, arms and the branches in the opening were measured in the picture
limbs = [([low(p) for p in pts], rad) for pts, rad in (
    ([(0.05, 0.66, 0.02), (0.205, 1.00, 0.05), (0.366, 1.14, 0.08), (0.49, 1.215, 0.10), (0.61, 1.27, 0.12), (0.77, 1.33, 0.16), (0.96, 1.41, 0.22), (1.10, 1.50, 0.26)], [0.19, 0.148, 0.115, 0.094, 0.075, 0.058, 0.047, 0.040]),      # right arm
    ([(0.64, 1.31, 0.12), (0.726, 1.52, 0.16), (0.794, 1.66, 0.24), (0.95, 2.00, 0.70)], [0.056, 0.047, 0.041, 0.034]),
    ([(0.00, 1.50, 0.06), (0.39, 1.78, 0.12), (0.54, 1.96, 0.28), (0.70, 2.26, 0.80)], [0.065, 0.054, 0.048, 0.038]),
    ([(-0.07, 0.66, 0.02), (-0.085, 1.03, 0.09), (-0.07, 1.24, 0.10), (-0.01, 1.55, 0.11), (0.07, 1.88, 0.13)], [0.21, 0.150, 0.140, 0.122, 0.100]),       # stem, with the branches in the opening
    ([(0.07, 1.86, 0.13), (-0.005, 2.05, 0.17), (-0.09, 2.21, 0.24), (-0.10, 2.46, 0.70)], [0.055, 0.046, 0.041, 0.034]),
    ([(0.08, 1.86, 0.13), (0.10, 2.05, 0.16), (0.11, 2.20, 0.22), (0.16, 2.60, 0.50)], [0.075, 0.066, 0.054, 0.040]),
    ([(0.10, 1.86, 0.13), (0.19, 2.05, 0.17), (0.25, 2.20, 0.24), (0.34, 2.44, 0.70)], [0.055, 0.044, 0.039, 0.034]),
    ([(-0.12, 0.66, 0.02), (-0.33, 1.00, 0.05), (-0.47, 1.11, 0.07), (-0.60, 1.19, 0.09), (-0.76, 1.28, 0.10), (-0.95, 1.35, 0.12), (-1.15, 1.43, 0.16), (-1.34, 1.80, 0.24)], [0.18, 0.122, 0.096, 0.076, 0.058, 0.051, 0.045, 0.036]),   # left arm
    ([(-0.78, 1.30, 0.10), (-0.825, 1.50, 0.16), (-0.87, 1.66, 0.28), (-0.80, 1.92, 0.80)], [0.050, 0.045, 0.039, 0.032]),
    ([(-0.04, 1.28, 0.08), (0.0, 1.44, 0.45), (0.03, 1.58, 0.80), (0.08, 1.72, 1.10)], [0.090, 0.070, 0.056, 0.042]),                                      # to the lobe before the trunk
    ([(0.05, 0.72, -0.08), (0.08, 0.96, -0.12), (0.22, 1.30, -0.38), (0.40, 1.56, -0.72), (0.46, 1.75, -1.02)], [0.17, 0.150, 0.105, 0.075, 0.052]),        # back
    ([(-0.12, 0.72, -0.08), (-0.14, 0.96, -0.12), (-0.28, 1.26, -0.42), (-0.50, 1.50, -0.74), (-0.66, 1.66, -0.96)], [0.17, 0.150, 0.105, 0.075, 0.055]))]
roots = [(np.radians(a + 2 * rng.normal()), L * (1 + 0.02 * rng.normal()), b, w, up) for a, L, b, w, up in
         ((12, 0.80, -0.05, 0.90, 0.5), (62, 1.02, 0.07, 1.06, 0.4), (125, 0.82, -0.05, 1.02, 0.4), (184, 0.98, 0.06, 1.08, 1.0), (244, 0.94, -0.07, 1.00, 0.6), (305, 0.96, 0.08, 1.02, 0.7))]
FOOT = np.array([-0.065, 0, 0])                                                 # the trunk stands a little left of the middle
STEM = 0.318, 0.298
if which:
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
        d = a - np.radians(deg) + 0.055 * noise(np.stack([s * 2.4, np.full(len(P), 7.3 * k), 0 * s], 1), 1.0, 5)
        d = (np.mod(d + np.pi, 2 * np.pi) - np.pi) * np.clip(r, 0.12, 0.60) / wid
        run = much * step(lo - 0.16, lo + 0.10, s) * step(hi + 0.10, hi - 0.16, s)
        f = np.maximum(f, run * np.exp(-0.5 * d * d))
        if k % 2:
            g = np.maximum(g, run * np.exp(-0.5 * ((d - 2.6) / 0.9) ** 2))
    return f, g, noise(np.stack([1.7 * np.cos(a), 1.7 * np.sin(a), 0.9 * s], 1), 1.0, 31)


def trunk_f(P):
    d = cone(P * np.array([1, 1, 1.10], F32), FOOT + [0, 0.05, 0], FOOT + [0, 0.80, 0], *STEM)
    if which:                                                                   # the foot widens softly, so that the roots flow together
        d = smin(d, cone(P, FOOT + [0, -0.06, 0], FOOT + [0, 0.40, 0], 0.425, 0.31), 0.08)
    for pts, rad in limbs:
        d = smin(d, tube(P, pts, rad, 0.04), 0.030)
    for a, L, b, w, up in roots:
        dr, side = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)])
        pts = [dr * r + side * b * t * t + [0, y, 0] + FOOT * (1 if which else 1 - t) for r, y, t in ((0.200, 0.80, 0), (0.258, 0.50 + 0.06 * up, 0), (0.350, 0.265 + 0.10 * up, 0.1), (0.490, 0.120 + 0.09 * up, 0.4), (0.650, 0.050 + 0.04 * up, 0.75), (L, 0.004, 1.1))]
        d = smin(d, tube(P, pts, np.array([0.085, 0.122, 0.142, 0.132, 0.106, 0.068]) * w, 0.03), 0.10 if which else 0.055)
    f, g, m = furrows(P)
    big = 1 - 0.6 * step(1.05, 1.40, P[:, 1] + 0.6 * drop)
    if which == 'front':
        big = 0.45 * big
    return d + (0.011 * f - 0.004 * g - 0.014 * m) * big


def trunk_paint(P, N):
    """Warm brown in one soft gradient, lighter on the left and darker on the right for those who stand before or behind the tree, with soft long furrows only a little darker than the wood beside them, moss on the front root."""
    a, r, s = grain(P)
    f, g, m = furrows(P)
    c = np.repeat(hexc('8c5f3c')[None], len(P), 0) * (1 + 0.05 * fbm(np.stack([3 * np.cos(a), 3 * np.sin(a), 1.2 * s], 1).astype(F32), 1.6, 3, 9)[:, None])
    low_ = step(1.25, 0.75, P[:, 1] + 0.6 * drop)
    c = c * (1 + low_ * (0.13 * -np.sin(2 * a) + 0.05 * m))[:, None]
    warm = (step(0.45, 0.10, P[:, 1]) * step(0.0, 0.7, N[:, 1] + 0.3))[:, None] * 0.35
    c = c * (1 - warm) + hexc('a5795a') * warm
    if which:
        f, g = f * (0.45 if which == 'front' else 0.85), g * 0.6
    c = c * (1 - 0.17 * f * (0.5 + 0.5 * low_) + 0.10 * g * low_)[:, None]
    if which:                                                                   # many fine lines along the growth, soft like brush strokes
        fine = noise(np.stack([11 * np.cos(a), 11 * np.sin(a), 0.9 * s], 1).astype(F32), 1.0, 41) + 0.6 * noise(np.stack([21 * np.cos(a), 21 * np.sin(a), 1.3 * s], 1).astype(F32), 1.0, 43)
        c = c * ((0.90 if which == 'front' else 0.80) + (0.07 if which == 'front' else 0.14) * low_ * np.clip(fine, -1, 1))[:, None]
    dark = (step(0.75, 1.10, P[:, 1] + 0.6 * drop) * {'': 0.20, 'smith': 0.30, 'front': 0.24, 'left': 0.24, 'low': 0.24}[which] + step(0.42, 0.10, P[:, 1]) * step(0.44, 0.34, r) * (0.12 if which else 0.22))[:, None]
    c = c * (1 - dark)
    turn = np.abs(np.mod(a - roots[1][0] + np.pi, 2 * np.pi) - np.pi)
    moss = (step(0.34, 0.20, turn) * step(0.30, 0.42, r) * step(1.02, 0.80, r) * step(0.10, 0.55, N[:, 1] + 0.35 * fbm(P, 5.0, 2, 13)) * step(0.60, 0.30, P[:, 1]))[:, None] * (0.40 if which == 'front' else 0.75)
    if which:                                                                   # a soft dull patch low on both roots in front
        turn = np.minimum(turn, np.abs(np.mod(a - roots[2][0] + np.pi, 2 * np.pi) - np.pi))
        moss = (step(0.32, 0.12, turn) * step(0.42, 0.62, r) * step(1.05, 0.80, r) * step(0.10, 0.60, N[:, 1] + 0.45 * fbm(P, 5.0, 2, 13)))[:, None] * (0.34 if which == 'front' else 0.38)
    c = c * (1 - moss) + hexc('67662a') * moss
    up = step(1.20, 1.85, P[:, 1] + drop)[:, None] * (0.72 if which == 'smith' else 0.50)
    return c * (1 - up) + hexc('4d3019') * up


def region(P):
    """The trunk, a limb or a root: each gets places of its own in the texture, so that a root never lies over the foot of the trunk behind it."""
    a, r, s = grain(P)
    turn = np.stack([np.abs(np.mod(a - q[0] + np.pi, 2 * np.pi) - np.pi) for q in roots])
    limb = np.argmin(np.stack([tube(P, pts, rad, 0.04) for pts, rad in limbs]), 0)
    return np.where((P[:, 1] < 0.50) & (r > 0.36), 1 + turn.argmin(0), np.where(P[:, 1] + 0.6 * drop > 1.12, 20 + limb, 0))


wood = [Part('wood', trunk_f, (-1.90, -0.08, -1.35) if which else (-1.50, -0.08, -1.20), (1.90, 2.90, 1.45) if which else (1.36, 2.76, 1.28), 0.0170, 6000 if which else 8000, trunk_paint, keep=lambda V: V[:, 1] > -0.03, group=region)]


def make_wood():
    build(wood, log=lambda s: print(f'{time.time() - t0:5.1f}s', s))
    FW = union(wood)

    def FA(P):
        d = np.minimum(FW(P), ellipsoid(P, *HEART))
        for c, r in zip(MID, RAD):
            d = np.minimum(d, ellipsoid(P, c, r * np.array([1, FLAT, 1])))
        return d
    shade(wood, FA, reach=0.34, n=20, steps=5, ground=0.0)


cached(section(__file__, '# crown', '# leaves') + f'{seed} {drop}' + which, wood, make_wood)

# leaves
B = Bunch()
CROWN = DOME[0] - [0, 0.45, -0.1] if which else low((0, 1.70, 0))
TOP = MID[:, 1].max()


def oval_leaf(na, wide=0.54):
    """A plump leaf, a smooth pointed oval, that lies on a ball: along 0 (base) to 1 (tip), side -1 to 1, lift over the ball in radii, ridge 0 to 1, triangles."""
    al, sd, up, top = [0.0], [0.0], [-0.05], [0.0]
    for i in range(1, na):
        t = (1 - np.cos(np.pi * i / na)) / 2
        w = max(0.0, 1 - ((wide - t) / wide) ** 2.4) ** (1 / 2.4) if t < wide else max(0.0, 1 - ((t - wide) / (1 - wide)) ** 2) ** 0.62
        for u in (-1, 0, 1):
            al.append(t)
            sd.append(u * w)
            up.append(-0.05 * (1 - t) ** 3 + 0.03 * np.sin(np.pi * min(t * 0.84, 1.0)))
            top.append(w if u == 0 else 0.0)
    al.append(1.0)
    sd.append(0.0)
    up.append(0.01)
    top.append(0.0)
    T = [[0, 1, 2], [0, 2, 3]]
    for i in range(na - 2):
        p = 1 + 3 * i
        for k in (0, 1):
            T += [[p + k, p + k + 3, p + k + 1], [p + k + 1, p + k + 3, p + k + 4]]
    e = 1 + 3 * (na - 2)
    T += [[e, e + 3, e + 1], [e + 1, e + 3, e + 2]]
    return np.array(al), np.array(sd), np.array(up), np.array(top), np.array(T)


def ico(n):
    """Points and triangles of a round ball of radius 1, every triangle of the twenty cut in four n times."""
    a = (1 + 5 ** 0.5) / 2
    V = [np.array(v, float) / np.hypot(1, a) for v in ((-1, a, 0), (1, a, 0), (-1, -a, 0), (1, -a, 0), (0, -1, a), (0, 1, a), (0, -1, -a), (0, 1, -a), (a, 0, -1), (a, 0, 1), (-a, 0, -1), (-a, 0, 1))]
    T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, W = {}, []

        def half(i, j):
            k = (min(i, j), max(i, j))
            if k not in mid:
                m = V[i] + V[j]
                V.append(m / np.linalg.norm(m))
                mid[k] = len(V) - 1
            return mid[k]
        for a_, b_, c_ in T:
            x, y, z = half(a_, b_), half(b_, c_), half(c_, a_)
            W += [(a_, x, z), (b_, y, x), (c_, z, y), (x, y, z)]
        T = W
    return np.array(V), np.array(T)


LOOK = np.array([[np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)] for e, n in ((-0.10, 16), (0.18, 20), (0.42, 20), (0.70, 14), (1.10, 8)) for a in 2 * np.pi * (np.arange(n) + 0.5 * (n % 4 == 0)) / n])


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
OWN, FAR, UP = 0.24, 0.26, 0.04                                                 # normals: share of the single leaf, share of the whole crown (balls on the far side of the sun stay dark at every turn), a little more light from above


def put_leaf(P, T, d, u, v, own):
    """Adds one piece on ball number own. d: directions from the middle of the ball, u: tone from 0 blue-green shade to 1 yellow light, v: 1 open to 0 deep between the leaves. The light runs over the ball as a whole, the single leaf only shows as a soft crease."""
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (f * d[T].mean(1)).sum() < 0:
        T, f = T[:, ::-1], -f
    n = np.zeros_like(P)
    for q in range(3):
        np.add.at(n, T[:, q], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    e = d * ROUND
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    w = P - CROWN
    w /= np.linalg.norm(w, axis=1, keepdims=True)
    n = OWN * n + (1 - OWN) * ((1 - FAR) * e + FAR * w) + [0, UP, 0]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if own < len(BALLS):
        v = v * (1 - 0.82 * dim(P, e, own))
    B.add(P, n, T, np.stack([np.clip(u, 0.02, 0.98), np.clip(v, 0.02, 0.98)], 1))


def light_of(i):
    """Where the painted light of ball i sits: on the face it shows to those who look from before or behind (the balls at the sides turn half towards them), a little to their left and up. Level direction and the whole direction."""
    o = (MID[i] - low((0, 1.85, 0))) / [1.42, 1, 1.22]
    a = np.arctan2(o[0], o[2]) if np.hypot(o[0], o[2]) > 0.15 else 0.0
    b = 0.0 if -2.0 < a < 1.9 else np.pi * np.sign(a)
    a = b + 0.45 * (a - b) - 0.38
    return a, unit(0.74 * np.array([np.sin(a), 0, np.cos(a)]) + 0.62 * UPW)


LEAF, CORE = {n: oval_leaf(n) for n in (4, 5, 6, 7)}, ico(1)


def pompon(i):
    """One painted leaf ball. The leaves lie in a spiral around an axis that leans towards the viewer, like the scales of a cone, the upper always over the lower: small plump ones around the axis, larger ones below. Only the lowest two rows hang free, 10 to 30 degrees off the ball, so that the lower outline is made of leaf tips. Whether a leaf is light or dark is decided leaf by leaf, by its direction to the light and a little chance."""
    c, s, far = MID[i], RAD[i], i >= len(BALLS)
    way, sun = light_of(i)
    lean, turn = np.radians(rng.uniform(22, 42)), way + 0.45 * rng.uniform(-1, 1)
    ax = np.cos(lean) * UPW + np.sin(lean) * np.array([np.sin(turn), 0, np.cos(turn)])
    sq = [1, FLAT, 1] * (1 + [0.05, 0.08, 0.05] * np.clip(rng.normal(size=3), -1.5, 1.5))
    lit, deep = TONE[i]
    side = -(c[0] - CROWN[0]) * (1 if np.cos(way) > 0 else -1)                  # to the left, for those who look at this side of the tree
    warm = 0.42 * np.clip(0.42 + 0.60 * (c[1] - CROWN[1] - 0.5) + 0.38 * side, 0, 1)      # the shade is warm olive at the top and on the left, deep green low on the right
    V, T = CORE
    P = c + V * np.where(V[:, 1:2] < 0, [0.80, 0.52, 0.80], 0.84) * s * sq
    put_leaf(P, T[open_to(c + V[T].mean(1) * s * sq * 0.84, i) > 0.01], V, np.full(len(V), 0.10 + 0.5 * warm), 0.30 * deep + (0.68 - 0.30 * deep) * step(-0.1, 0.8, V[:, 1]), i)          # dark below, like a shaded leaf on top
    F = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    cz, az = np.cos(0.10), rng.random() * 6.28
    while True:
        pol = np.arccos(cz)
        g = np.clip((pol - 0.25) / 0.95, 0, 1)
        long = (0.84 + 0.20 * g if far else 0.46 + 0.36 * g ** 1.2) * (0.270 / s) ** 0.60
        cz -= PACK * long * long / SLIM / (2 * np.pi)
        if cz < np.cos(2.45):
            break
        big = 1 + 0.16 * rng.uniform(-1, 1)
        az += 2.399963                                                          # golden angle: every leaf lies over the gap between two others
        p, turned = pol + 0.05 * rng.normal(), 0.18 * rng.normal()
        e = np.cos(p) * ax + np.sin(p) * (np.cos(az + turned) * F[:, 0] + np.sin(az + turned) * F[:, 2])
        psi = np.arccos(np.clip(e[1], -1, 1))                                   # from straight up
        if psi > 1.84:
            continue
        hang = step(1.20, 1.55, psi)
        t1 = (1 - hang) * unit(e * np.cos(p) - ax) + hang * unit(e * np.cos(psi) - UPW)
        t1 = unit(t1 - e * (t1 @ e))
        t2 = np.cross(e, t1)
        a = (0.24 - 0.10 * hang) * rng.normal()
        t1, t2 = np.cos(a) * t1 + np.sin(a) * t2, np.cos(a) * t2 - np.sin(a) * t1
        o = open_to(c + e[None] * 0.96 * s * sq, i)[0]
        al, sd, up, top, T = LEAF[4 if far or o < 0.15 else 5 if o < 0.28 or long < 0.60 else 7 if c[2] > 0.3 else 6]    # finer where many can see it
        slim = SLIM + 0.16 * hang
        up = up * big + 0.42 * top * long * big / slim / 2
        x, y = (al - 0.46) * long * big, sd * long * big / slim / 2
        h = np.maximum(np.hypot(x, y), 1e-6)
        d = np.cos(h)[:, None] * e + (np.sin(h) / h)[:, None] * (x[:, None] * t1 + y[:, None] * t2)
        r = 0.900 - 0.040 * p + 0.050 * (al - 0.5) + up + 0.012 * rng.normal()
        P = d * r[:, None]
        if hang > 0:                                                            # straight from its base, tilted off the ball
            off = np.radians(10 + 20 * step(1.1, 1.9, psi) + 5 * rng.uniform(-1, 1))
            q = np.cos(0.46 * long * big) * e - np.sin(0.46 * long * big) * t1
            along, nor = np.cos(off) * t1 + np.sin(off) * e, np.cos(off) * e - np.sin(off) * t1
            P = (1 - hang) * P + hang * (q * 0.80 + (al * long * big)[:, None] * along + y[:, None] * t2 + (1.2 * up + 0.05 * np.sin(np.pi * al))[:, None] * nor)
        P = c + P * s * sq
        m = np.arange(2, len(P), 2)
        if open_to(P[m] + d[m] * 0.01, i).mean() < 0.055:                       # hardly anybody can see it
            continue
        crease = np.clip(1 - al / 0.72, 0, 1) ** 1.3
        w = 0.65 * (d @ sun) + 0.35 * (e @ sun)                                 # the light runs over the ball as a whole, the single leaf adds little
        key = w / 0.62 + 1.10 * (al - 0.68) + 0.10 * np.clip(rng.normal(), -1.8, 1.8)      # brightest at the tip, so that every leaf stands out from the next
        u, v = glow(key - lit / 0.62, 0.10 * (al - 0.55) + 0.05 * (1 - sd * sd), warm, deep)
        v = v * (0.95 + 0.04 * np.clip(rng.normal(), -2, 2) - (0.40 + 0.10 * hang) * crease - (0.22 - 0.28 * hang) * sd * sd * (1.15 - al)) * (0.42 + 0.58 * step(-0.80, 0.30, w))
        put_leaf(P, T, unit(d - 0.35 * hang * al[:, None] * UPW), u, v, i)


def tuft(i):
    """A leaf ball of the two measured trees: rounder than the others. Its leaves are longer and lie close, they run from the light cap at the upper left down all sides, and only their tips stand off a little at the lower edge."""
    c, s, far = MID[i], RAD[i], i >= len(BALLS)
    o = (c - DOME[0]) / DOME[1]
    a = np.arctan2(o[0], o[2]) if np.hypot(o[0], o[2]) > 0.15 else 0.0
    b = 0.0 if i < len(SEEN) and c[2] > -0.44 or abs(a) < 1.6 else np.pi * np.sign(a)
    way = b + 0.25 * np.clip(a - b, -1.6, 1.6) - 0.55 if i < len(SEEN) else a - 0.55      # the others look outwards, so there is no seam around the tree
    sun = unit(0.80 * np.array([np.sin(way), 0, np.cos(way)]) + 0.60 * UPW)
    lean = np.radians(rng.uniform(26, 40))
    turn = way + 0.35 * rng.uniform(-1, 1)
    ax = np.cos(lean) * UPW + np.sin(lean) * np.array([np.sin(turn), 0, np.cos(turn)])
    sq = 1 + [0.04, 0.05, 0.04] * np.clip(rng.normal(size=3), -1.5, 1.5)
    lit, deep = TONE[i] + (np.array([0.05, 0.12]) if which == 'smith' else np.array([0.10, 0.16]))
    deep = min(deep, 1.0)
    side = -(c[0] - DOME[0][0]) * (1 if np.cos(way) > 0 else -1)
    warm = 0.36 * np.clip(0.40 + 0.55 * (c[1] - DOME[0][1]) + 0.30 * side, 0, 1)
    V, T = CORE
    P = c + V * 0.80 * s * sq
    put_leaf(P, T[open_to(c + unit(V[T].mean(1)) * s * sq * 0.92, i) > 0], V, warm + (0.55 - warm) * step(lit + 0.1, lit + 0.6, V @ sun), 0.12 + 0.45 * deep * step(-0.6, 0.8, V[:, 1]), i)
    F = frame(ax, (0.3, 0, 1) if abs(ax[1]) > 0.95 else (0, 1, 0))
    cz, az = np.cos(0.16), rng.random() * 6.28
    while True:
        pol = np.arccos(cz)
        g = np.clip((pol - 0.20) / 0.80, 0, 1)
        long = (1.00 if far else 0.47 + 0.30 * g) * (0.300 / s) ** 0.50
        long = min(long * (1.0 if i < len(SEEN) else 1.12), 1.25)
        slim = LONG + 0.15 * g
        cz -= CLOSE * long * long / slim / (2 * np.pi)
        if cz < np.cos(2.60):
            break
        big = 1 + 0.14 * rng.uniform(-1, 1)
        az += 2.399963
        p, turned = pol + 0.05 * rng.normal(), 0.16 * rng.normal()
        e = np.cos(p) * ax + np.sin(p) * (np.cos(az + turned) * F[:, 0] + np.sin(az + turned) * F[:, 2])
        psi = np.arccos(np.clip(e[1], -1, 1))
        if psi > 2.35:
            continue
        t1 = unit(e * np.cos(p) - ax)
        fall = 0.6 * step(1.0, 1.8, psi)                                        # lower down they hang
        t1 = unit((1 - fall) * t1 - fall * UPW)
        t1 = unit(t1 - e * (t1 @ e))
        t2 = np.cross(e, t1)
        a = 0.14 * rng.normal()
        t1, t2 = np.cos(a) * t1 + np.sin(a) * t2, np.cos(a) * t2 - np.sin(a) * t1
        o = open_to(c + e[None] * 0.96 * s * sq, i)[0]
        al, sd, up, top, T = LEAF[4 if i >= len(SEEN) or o < 0.20 else 5 if o < 0.42 or which == 'front' else 6]
        x, y = (al - 0.46) * long * big, sd * long * big / slim / 2
        h = np.maximum(np.hypot(x, y), 1e-6)
        d = np.cos(h)[:, None] * e + (np.sin(h) / h)[:, None] * (x[:, None] * t1 + y[:, None] * t2)
        rim = step(1.1, 1.9, psi)
        r = 0.875 - 0.02 * p + (0.055 + 0.06 * rim) * (al - 0.5) + up * big + 0.50 * top * long * big / slim / 2 + 0.012 * rng.normal()
        P = c + d * r[:, None] * s * sq
        m = np.arange(2, len(P), 2)
        if open_to(P[m] + d[m] * 0.01, i).mean() < (0.045 if i < len(SEEN) else 0.075) and shown(P[m] + d[m] * 0.01, i).mean() < 0.15:
            continue
        w = 0.65 * (d @ sun) + 0.35 * (e @ sun)
        key = w / 0.62 + 0.80 * (al - 0.60) + 0.16 * np.clip(rng.normal(), -1.8, 1.8)
        u, v = glow(0.56 * (key - lit / 0.62), 0.10 * (al - 0.55) + 0.05 * (1 - sd * sd), warm, deep)
        crease = np.clip(1 - al / 0.60, 0, 1) ** 1.3
        v = v * (0.97 + 0.05 * np.clip(rng.normal(), -2, 2) - 0.42 * crease - GROOVE * sd * sd * (1.25 - 0.8 * al)) * (0.50 + 0.50 * step(-0.75, 0.35, w))
        put_leaf(P, T, d, u, v, i)


LONG, CLOSE, GROOVE = 1.72, 0.64, 0.40                                          # tuft: how much longer than wide a leaf is, how much of its size it leaves open to the next, how dark its sides are


def glow(key, ridge, warm, deep):
    """Tone and openness of a leaf from how far it is turned to the light: either lit or not, with few in between, lighter towards its tip and along its middle. warm: tone of the leaves without light, deep: how open, that is how light, they are. Lit leaves are always bright."""
    g = 0.5 + 0.5 * np.tanh((1.5 if which else 2.0) * key)
    u = warm + (1 - warm) * g
    return u + ridge * (0.4 + u), deep + (1 - deep) * g


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


PACK, SLIM = 0.63, 1.30                                                         # how much of its own size a leaf leaves open to the next, how much longer than wide it is
# tone of every ball after the painting: how far down its light reaches (higher is less), how light its leaves without light are. First the outer balls, then the inner ones
TONE = [(0.30, 1.00), (0.30, 1.00), (0.79, 1.00), (0.30, 1.00), (0.30, 0.40), (0.52, 1.00), (0.71, 0.83), (0.30, 1.00), (0.81, 1.00), (0.30, 1.00), (0.76, 0.90), (0.30, 1.00), (1.04, 1.00),
        (0.93, 0.40), (0.98, 0.72), (0.75, 0.72), (0.30, 0.80), (0.32, 0.64), (0.50, 0.45), (0.80, 0.45), (0.48, 0.50), (0.50, 0.50), (0.62, 0.55), (0.91, 0.40), (0.90, 0.40), (0.42, 0.90),
        (1.05, 0.86), (1.05, 1.00), (0.48, 0.40), (0.82, 1.00), (1.05, 0.97), (0.68, 1.00), (1.05, 0.40), (0.81, 0.40), (0.93, 0.51), (0.75, 0.72), (0.87, 0.63), (0.82, 0.40), (0.69, 0.42),
        (1.05, 0.40), (1.05, 0.40), (1.05, 0.62), (0.30, 0.40), (0.63, 1.00), (0.76, 0.40), (0.93, 0.53), (0.85, 0.53), (0.61, 0.40), (1.05, 1.00), (0.76, 0.40), (1.00, 0.40), (0.68, 0.47),
        (1.05, 0.40), (0.86, 0.40), (0.43, 1.00), (0.30, 0.80), (0.48, 0.71), (0.30, 1.00), (0.70, 1.00), (1.05, 1.00), (0.98, 1.00), (0.62, 0.67), (0.96, 0.61), (0.52, 0.40), (0.48, 0.45),
        (0.30, 1.00)]
INSIDE = [(0.55, 0.61), (1.05, 0.40), (0.74, 0.40), (0.84, 0.40), (0.69, 0.40), (1.05, 0.40), (0.95, 0.55), (0.30, 1.00), (0.30, 0.40), (0.95, 0.55), (0.95, 0.55), (0.95, 0.55), (0.53, 0.40),
          (1.05, 0.40), (0.52, 0.80), (0.38, 0.40), (0.95, 0.55), (0.30, 1.00), (1.05, 0.40), (0.30, 1.00), (1.05, 0.40), (1.05, 0.40), (1.05, 1.00), (1.05, 0.83), (1.30, 0.78), (1.05, 0.40),
          (1.05, 0.40), (0.93, 0.49), (0.95, 0.55), (0.95, 0.55), (0.95, 0.55), (0.30, 1.00), (0.95, 0.55), (0.95, 0.55)]
TONE = TONE + [(0.55, 0.55)] * (len(BALLS) - len(TONE)) + INSIDE + [(0.95, 0.55)] * (len(INNER) - len(INSIDE))
V, T = ico(2)
P = HEART[0] + V * HEART[1]
T = T[open_to(P[T].mean(1), None) > 0]
B.add(P, V, T, np.stack([np.full(len(V), 0.10), np.full(len(V), 0.12)], 1))
if which:
    TONE = TONES
for i in range(len(MID)):
    (tuft if which else pompon)(i)
pal = palette([(0.0, '0d160a', '1c210a', '22230c'), (0.25, '314c27', '687730', '76863e'), (0.5, '385d37', '738636', 'dbdd40'), (0.75, '4d7a4f', '9eb141', 'f7f767'), (1.0, '6e9a58', 'a4b345', 'f7f775')])
if which:
    pal = palette(TINTS)
nt, V = save_plant(out, {'': 'oak', 'left': 'oak', 'low': 'oak'}.get(which, 'oak_' + which), B, pal, wood)
print(f'{time.time() - t0:5.1f}s', len(BALLS), '+', len(INNER), 'balls,', nt, 'triangles, height', round(float(V[:, 1].max()), 2), 'width', np.round(V.max(0) - V.min(0), 2))
