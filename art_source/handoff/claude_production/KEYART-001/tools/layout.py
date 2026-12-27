"""Places everything where the painting shows it. Writes layout.json (world metres) and the ground mask.
Upright things lean back from the camera (degrees), so they are seen from the side while the floor is seen from above, as painted.
--game: the same places for the playable scene (GAME-008), written to game/. There the trees throw their own shade, because they can be felled; the
light table is gentle and has its own files; herbs to pick stand where they always did in the game."""
import json, math, os, sys
import numpy as np
from campose import Cam
from PIL import Image, ImageDraw, ImageFilter

PPM = 192.0
cam = Cam(pitch=38.0, fov=22.0, ppm=PPM)
LEAN = dict(bush_foot=8, bush_buds=8, edge_bush=6, edge_sapling=6, edge_shrub=6, edge_glade=6, edge_rock=0, edge_mound=6, edge_tuft=6, edge_flowers=6, berry_bush_b=8, berry_small=8, oak=21, oak_smith=21, oak_front=21, oak_low=21, pine=21, pine_tall=21, pine_front=21, pine_right=21, pine_leina=21, pine_back=21, pine_left=21, birch=19, simm=19, leina=20, bronkings=19, berry_bush=8, mound_a=6, mound_b=6, bush_left=6, bush_birch=6, bush_soft=6, mound_lime=6, mound_dark=6, flower_mound=6, tent=6, bench=0, boulder=0)
H0 = dict(bush_foot=0.66, bush_buds=0.66, edge_bush=1.30, edge_sapling=1.75, edge_shrub=0.50, edge_glade=0.66, edge_rock=0.60, edge_mound=0.22, edge_tuft=0.50, edge_flowers=0.25, berry_bush_b=0.66, berry_small=0.38, oak=3.20, oak_smith=3.20, oak_front=3.20, oak_low=2.75, pine=3.20, pine_tall=3.20, pine_front=3.20, pine_right=3.20, pine_leina=3.20, pine_back=3.20, pine_left=3.20, birch=3.02, simm=1.40, leina=1.50, bronkings=1.75, berry_bush=0.66, bench=0.50, boulder=0.46, tent=1.36)
items = []
GAME = '--game' in sys.argv
OUT = '../game/' if GAME else '../'
os.makedirs(OUT + 'assets', exist_ok=True)


def tip(g, h, lean):
    a = math.radians(lean)
    return np.asarray(g, float) + h * np.array([0, math.cos(a), -math.sin(a)])


# contact shade of loose things: half width, half depth, strength (they take it with them when they are picked up)
BLOT = dict(stone_a=(0.28, 0.22, 0.85), stone_b=(0.36, 0.27, 0.85), stone_c=(0.13, 0.11, 0.80), log_a=(0.36, 0.13, 0.42), log_b=(0.38, 0.16, 0.38), log_c=(0.40, 0.18, 0.42), simm=(0.30, 0.22, 0.60), leina=(0.28, 0.20, 0.60), bronkings=(0.36, 0.25, 0.60))


def put(asset, px, py, top=None, yaw=0.0, scale=None, part=None, lean=None, **kw):
    g = cam.ground(px, py)
    L = LEAN.get(asset, 0) if lean is None else lean
    if scale is None:
        lo, hi = 0.05, 9.0
        for _ in range(50):
            m = (lo + hi) / 2
            if cam.project(tip(g, m, L))[1] > top:
                lo = m
            else:
                hi = m
        scale = lo / H0[asset]
    if asset in BLOT:
        kw.setdefault('blot', [round(v * (scale if n < 2 else 1), 3) for n, v in enumerate(BLOT[asset])])
    items.append(dict(asset=asset, part=part, pos=[round(float(v), 4) for v in g], yaw=yaw, scale=round(float(scale), 4), lean=L, **kw))


def soles(*patches):
    """Dark patches under the feet, given on the painting: middle, half width, half height in its pixels, turn in degrees, strength, colour of the full shade."""
    out = []
    for px, py, w, h, turn, dark, *tint in patches:
        g = cam.ground(px, py)
        m = float(np.linalg.norm(cam.ground(px + 1, py) - g))
        out.append([round(float(v), 4) for v in (g[0], g[2], w * m, h * m / math.sin(math.radians(38)))] + [turn, dark] + tint)
    return out


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def frame2(a, b):
    """Rotation whose first column is a and whose second is b made square to a."""
    a = unit(a)
    b = unit(np.asarray(b, float) - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def quat(m):
    w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = math.copysign(math.sqrt(max(0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2, m[2, 1] - m[1, 2])
    y = math.copysign(math.sqrt(max(0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2, m[0, 2] - m[2, 0])
    z = math.copysign(math.sqrt(max(0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2, m[1, 0] - m[0, 1])
    return [round(v, 5) for v in (x, y, z, w)]


def turny(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def turnz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def least(a, b):
    """Smallest rotation from direction a to b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), np.dot(a, b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def reach(side, upper0, fore0, held0, palm0, upper=None, fore=None, held=None, bend=0.55, palm=None):
    """Turns for an arm: rest directions of the upper arm, the forearm and the held thing, and where each should point. palm: where palm0 should point, up the forearm when left out."""
    out = []
    R = np.eye(3)
    if upper is not None:
        R = least(upper0, upper)
        out.append(['upper_arm_' + side] + quat(R))
    if fore is not None:
        F = least(R @ unit(fore0), fore) @ R
        if held is not None:
            up = -unit(fore) if palm is None else unit(palm)
            H = frame2(held, up) @ frame2(held0, palm0).T
            # roll of the forearm that brings the held thing towards its aim
            a, b = F @ unit(held0), unit(held)
            f = unit(fore)
            pa, pb = unit(a - f * np.dot(a, f)), unit(b - f * np.dot(b, f))
            ang = math.atan2(np.dot(np.cross(pa, pb), f), np.dot(pa, pb)) * bend
            k = np.array([[0, -f[2], f[1]], [f[2], 0, -f[0]], [-f[1], f[0], 0]])
            F = (np.eye(3) + math.sin(ang) * k + (1 - math.cos(ang)) * k @ k) @ F
            out.append(['forearm_' + side] + quat(F @ R.T))
            out.append(['hand_' + side] + quat(H @ F.T))
            print('arm', side, 'forearm roll', round(math.degrees(ang)), 'hand turn', round(math.degrees(math.acos(np.clip((np.trace(H @ F.T) - 1) / 2, -1, 1)))))
        else:
            out.append(['forearm_' + side] + quat(F @ R.T))
    return out


# characters: extra turns per bone on top of the untouched idle, in degrees about the character's own axes
put('simm', 893, 786, top=537, yaw=42, anim='idle', turn=[['head', -2, -24, 0], ['upper_arm_l', 6, 0, -7], ['upper_arm_r', 4, 0, 7], ['forearm_l', -10, 0, 0], ['forearm_r', -10, 0, 0]])
FIST = [0.0, -0.1021, 0.0080]                  # middle of Leina's closed hand under the wrist, from build_leina.py
put('leina', 737, 442.4, top=148, yaw=14, anim='idle', hold=[['hand_l', 'watering_can', [FIST[0], FIST[1] - 0.0112, FIST[2]], [-12, 172, 3.5], 1.10], ['hand_r', 'daisies', [FIST[0], FIST[1], FIST[2] + 0.0150], [4, 0, -5], 1.25]], soles=soles((711, 449, 25, 8, 0, 0.80), (774, 441, 32, 9, -14, 0.80)),
    turn=[['spine', 0, 0, -2], ['chest', 0, 0, -2], ['head', 2.5, 3, 4.5], ['pony_base'] + quat(turnz(-7) @ turny(42)), ['pony_tip', 0, 0, -9], ['thigh_l', 0, -8, -2], ['foot_l', 0, -10, 2], ['thigh_r', 0, 6, 2], ['foot_r', 0, 8, -2]]
    + reach('l', (-0.0428, -0.1797, 0), (0, -0.1307, 0.015), (0, 0, 1), (0, 1, 0), upper=(-0.25, -0.965, -0.02), fore=(-0.42, -0.90, 0.12), held=(0.99, 0, 0.14))
    + reach('r', (0.0428, -0.1797, 0), (0, -0.1307, 0.015), (0, 0, 1), (0, 1, 0), upper=(0.20, -0.98, 0.03), fore=(0.62, 0.22, 0.75), held=(0.05, 0.97, 0.20)))
HD = unit([0.60, 0.12, -0.80])                 # hammer handle in the hanging right hand, from build_bronkings.py
put('bronkings', 1424, 681, top=403, yaw=22, anim='idle', soles=soles((1461, 691, 34, 8, -9, 0.80, [0.13, 0.17, 0.22]), (1409, 699, 15, 6, 0, 0.75, [0.13, 0.17, 0.22]), (1484, 690, 112, 21, 3, 0.85, [0.13, 0.17, 0.22])),
    turn=[['head', -2, -3, 3], ['upper_arm_l', -8, 0, -9], ['forearm_l', -4, 0, 2], ['thigh_r', 0, 0, 8], ['foot_r', 0, 16, -8]]
    + reach('r', (0.047, -0.215, 0), (0, -0.228, 0.027), HD, unit([0, 1, 0] - HD * HD[1]), upper=(0.10, -0.985, 0.14), fore=(0.530, -0.790, 0.310), held=(0.802, 0.326, -0.500), palm=(-0.436, 0.877, 0.189)))
# where posefit.py has fitted a person to places measured in the painting, that pose and that place on the ground hold
if os.path.exists('poses.json'):
    for who, q in json.load(open('poses.json')).items():
        if GAME and who == 'simm':
            continue                           # in the game Simm turns every way and keeps the calm stance from above
        for it in items:
            if it['asset'] == who:
                it.update(pos=q['pos'], turn=q['turn'])
                if 'shift' in q:                # Simm's shoulders as painted, and the backpack as full as painted (build_simm_pack.py): only here, the model stays as it is
                    it.update(shift=q['shift'], hold=[['spine', 'simm_pack', [0, 0, 0], 'with', 1.0]])
# the shades of the three people as painted are in shade.json (shadetable.py); the sun throws no shade of Simm here
if not GAME:
    next(i for i in items if i['asset'] == 'simm').update(dim=False)
    for i in items:
        if i['asset'] in ('simm', 'leina', 'bronkings'):
            i.pop('soles', None), i.pop('blot', None)
# props
put('tent', 592, 598, scale=0.98, yaw=-29)
put('bench', 1106.8, 557.7, scale=1.07, yaw=-41.1, squash=[1.0, 1.093, 0.724])    # fitted to the painted corners
put('boulder', 1316, 693, scale=1.13, yaw=0, blot=[0.01, 0.01, 0.0], soles=soles((1262, 721, 30, 9, 22, 0.95, [0.09, 0.22, 0.16]), (1318, 733, 46, 8, 0, 0.92, [0.09, 0.22, 0.16]), (1378, 727, 32, 11, -24, 0.95, [0.09, 0.22, 0.16]), (1232, 709, 14, 6, 30, 0.90, [0.09, 0.22, 0.16])))
# trees seen in the painting
put('oak', 227, 628, scale=0.8876, yaw=0, bark=[1.23, 1.26, 1.15])
put('oak_smith', 1468, 338, scale=0.8313, yaw=0, bark=[1.25, 1.28, 1.17], tone=[1.12, 1.08, 1.05])
put('oak_low', 758, 236, scale=0.78, yaw=0, tone=[0.87, 0.89, 0.79], bark=[0.94, 0.92, 1.09])
put('oak_front', 120, 1150, scale=0.78, yaw=0, tone=[0.77, 0.84, 0.85], bark=[1.42, 1.29, 1.29])    # this side has the painted outline
put('oak_low', 432, 174, scale=0.80, yaw=40, tone=[0.53, 0.56, 0.42], bark=[1.55, 1.76, 2.22])
put('pine', 1784, 592, scale=0.9003, yaw=0, tilt=3.89, bark=[1.06, 1.22, 1.10])
put('pine_leina', 971, 254, scale=0.700, yaw=0, bark=[1.10, 1.27, 1.20])
put('pine_tall', 2023, 847.6, scale=0.916, yaw=70, bark=[0.50, 0.78, 0.88])
put('pine_back', 1768, 388.5, scale=1.000, yaw=0, tilt=1.8, tone=[0.48, 0.55, 0.66])
put('pine_left', 416, 1420, scale=0.6149, yaw=0, tilt=-2.64)
put('pine_front', 1328, 1312, scale=0.6677, yaw=0, tilt=0.88)
put('pine_right', 1932, 1196, scale=0.6531, yaw=0, tilt=0.58)
put('birch', 1625, 1232, top=690, yaw=0, bark=[0.86, 0.85, 0.88])
# leaf mounds and berry bushes
# the shade that each bush throws on the ground, measured by shadefit.py: [x, z, half width, half depth, turn, strength, tint]
SH, SH2 = [0.23, 0.48, 0.72], [0.19, 0.52, 0.67]
put('berry_bush', 452, 822, scale=1.10, yaw=0, blot=[0.01, 0.01, 0.0], soles=[[-2.164, 0.473, 0.615, 0.299, -28, 0.88, SH], [-1.493, 0.483, 0.538, 0.388, 56, 0.47, SH]])
put('berry_bush_b', 643, 890, scale=0.92, yaw=0, blot=[0.01, 0.01, 0.0], soles=[[-1.148, 0.944, 0.463, 0.306, 6, 0.76, SH]])
put('berry_small', 1752, 655, scale=1.0, yaw=0, blot=[0.01, 0.01, 0.0], soles=[[4.577, -0.666, 0.620, 0.256, -1, 0.78, SH2], [4.672, -0.964, 0.393, 0.203, -3, 0.95, SH2]])
put('flower_mound', 505, 1030, scale=1.02, yaw=0, blot=[0.01, 0.01, 0.0], soles=soles((645, 1040, 48, 28, 0, 0.80, SH), (668, 1072, 50, 24, 0, 0.72, SH), (618, 1082, 48, 18, 0, 0.6, SH)))
put('bush_left', 10, 632, scale=1.0, yaw=0, tone=[1.45, 1.40, 1.30])
put('bush_buds', 120, 553, scale=0.40, yaw=0, blot=[0.01, 0.01, 0.0], soles=soles((118, 566, 50, 13, 0, 0.90, SH2), (120, 592, 44, 16, 0, 0.55, SH2), (130, 535, 50, 26, 0, 0.45, SH2)))   # the small loose bush with yellow buds behind it
put('mound_b', 123, 599, scale=0.20, yaw=0, squash=[1.0, 1.7, 1.0], tone=[1.45, 1.40, 1.20])   # the yellow tuft in front of that
put('bush_foot', 305, 602, scale=0.52, yaw=0)
put('mound_lime', 1862, 1330, scale=1.0, yaw=0, tone=[1.20, 1.15, 1.05])
put('mound_a', 1542, 1180, scale=0.65, yaw=0, tone=[1.10, 1.10, 1.00])
put('bush_birch', 1590, 1070, scale=1.0, yaw=0, tone=[1.0, 1.0, 1.0])
put('bush_soft', 1478, 962, scale=1.0, yaw=0, tone=[1.0, 1.0, 1.0])
for px, py, sc, yaw in [(1560, 985, 1.0, 310), (1668, 975, 1.1, 100)]:   # the dark leaves behind the birch
    put('mound_dark', px, py, scale=sc, yaw=yaw, tone=[0.90, 0.92, 0.86])
put('mound_b', 1378, 308, scale=1.04, yaw=0, tone=[1.15, 1.12, 1.00])
put('mound_b', 1960, 700, scale=0.9, yaw=60)
put('mound_a', 60, 330, scale=1.0, yaw=0)
put('bush_soft', 72, 487, scale=0.95, yaw=0, tone=[0.66, 0.78, 0.74], blot=[0.01, 0.01, 0.0], soles=soles((80, 500, 85, 18, 0, 0.72, SH2)))         # the dark undergrowth behind the front oak, one soft volume
# the forest edge at the back (build_edge.py): every model has the painted outline from this side. dim=False: the painting has no shade below it
put('edge_bush', 128, 168, scale=1.0)
put('edge_sapling', 556, 170, scale=1.0, dim=False)
put('edge_shrub', 556, 166, scale=1.0, dim=False)
put('edge_shrub', 1106, 44, scale=1.0, tone=[1.00, 0.77, 0.77])                 # the dark forest behind the gap
put('edge_shrub', 84, 56, scale=1.0, tone=[1.42, 1.20, 0.85])                   # and behind the bush in the corner
put('edge_glade', 1205, 64, scale=1.0)
put('edge_rock', 1238, 95, scale=1.0)
put('edge_mound', 1206, 114, scale=1.0, dim=False)
put('edge_mound', 372, 194, scale=1.0, yaw=40, tone=[1.07, 1.08, 0.96])         # pale and dark tuft at the foot of the back oak
put('edge_mound', 429, 188, scale=0.7, yaw=200, tone=[0.49, 0.68, 0.69], dim=False)
put('edge_tuft', 232, 1174, scale=1.0, dim=False)
for px, py, part, sc, yaw, *tone in [(1184, 97, 'Coral', 1.0, 0), (1153, 115, 'Orange', 1.0, 0), (1109, 105, 'Pink', 1.0, 0), (83, 1238, 'Gold', 1.0, 0), (212, 1262, 'Beige', 1.0, 0), (268, 1254, 'Pale', 1.0, 0),
                              (588, 1246, 'White', 1.0, 0), (20, 1250, 'Leaves', 1.0, 0), (22, 1138, 'Gold', 0.9, 0, [0.68, 0.90, 1.00]), (194, 1210, 'Leaves', 0.6, 30, [0.75, 0.81, 1.05])]:
    put('edge_flowers', px, py, scale=sc, yaw=yaw, part='EDGE_' + part, dim=False, **({'tone': tone[0]} if tone else {}))
put('mound_a', 660, 90, scale=0.9, yaw=30)
# loose wood and stones
put('log_a', 582, 690, scale=1.0)
put('log_b', 1183, 880, scale=0.95)
put('log_c', 1030, 962, scale=0.98)
put('stone_a', 1213, 790, scale=1.08, yaw=20)
put('stone_b', 803, 962, scale=1.05, yaw=0, soles=soles((796, 983, 21, 8, 4, 0.62, [0.20, 0.27, 0.16])))
put('stone_c', 1248, 717.5, scale=0.90, yaw=130, tone=[1.0, 0.90, 0.80])
put('stone_c', 1304, 731.5, scale=0.98, yaw=210, tone=[1.12, 0.96, 0.82])
if not GAME:                                   # the painted shade of these is in shade.json, or the sun of the scene throws it: a dark patch on top would draw rings around the blades of grass
    for i in items:
        if i['asset'] in ('stone_a', 'log_b', 'log_c'):
            i.pop('blot', None)
    TWIG = [0.16, 0.30, 0.34]                    # thin shade below the branch on the slabs, set off from the wood. It is entered at the small stone, because a branch lays only its own picture
    next(i for i in items if i['asset'] == 'stone_a').update(blot=[0.01, 0.01, 0.0], soles=soles((1145, 901, 24, 5, 12, 0.95, TWIG), (1173, 893.5, 24, 6, 16, 1.0, TWIG), (1190, 889, 14, 5, -10, 0.70, TWIG), (1239, 878.5, 14, 4, -4, 0.80, TWIG), (1216, 886.5, 22, 4, 14, 0.75, TWIG), (1221, 902, 13, 4, -8, 0.75, TWIG), (1191, 863, 9, 3, 40, 0.5, TWIG)))
# meadow flowers: every group is modelled for its painted place (GROUPS in build_posies.py), so it stands at the foot written there with scale 1 and turn 0. Behind the name: soft dark patches where the painting has a dark foot
GLOW = [(240, 1046, 13, 10, [2.6, 1.5, 1.6]), (226, 1064, 18, 12, [1.9, 1.8, 1.5]), (207, 1077, 12, 14, [1.7, 1.25, 1.3]), (250, 1062, 9, 16, [0.75, 0.62, 0.70]), (280, 1085, 10, 9, [2.0, 1.35, 1.8])]      # blurred blossoms in the lawn under the oak in front: patches that lighten it
for px, py, part, *dark in [
        (553, 224, 'RoseShade'), (474, 262, 'LilacShade'), (588, 312, 'CoralShade', (585, 311, 34, 9, 0, 0.45)), (521, 343, 'LimeCushion', (530, 342, 26, 6, 0, 0.40)), (636, 256, 'GoldShade'),        # upper left, in the shade
        (905, 326, 'BandWest'), (1006, 333, 'GrassTuft', (1000, 336, 26, 7, 0, 0.60), (1030, 335, 24, 7, 0, 0.60)), (1052, 324, 'PeachBand'), (1106, 304, 'BandEast', (1090, 325, 18, 5, 0, 0.40)), (1092, 262, 'DuskBack'),      # behind the bench
        (1204, 317, 'MainClump', (1205, 316, 16, 6, 0, 0.45)), (1253, 310, 'MainSide', (1246, 311, 26, 7, 0, 0.45)), (1232, 336, 'MainLow'), (1300, 264, 'RearGroup', (1310, 268, 32, 8, 0, 0.50)), (1344, 375, 'RootPeach', (1350, 378, 16, 5, 0, 0.45)), (1394, 387, 'RootGold'),
        (1557, 451, 'SmithTuft', (1563, 447, 50, 15, -3, 0.80)), (1505, 392, 'SmithSide'), (1596, 388, 'SmithLeaf'), (1499, 472, 'SmithLow'),                               # beside the smith
        (1602, 470, 'MeadowTop'), (1622, 531, 'MeadowOne'), (1646, 604, 'MeadowWhite'), (1682, 579, 'MeadowTwig'), (1656, 660, 'MeadowLow'), (1590, 704, 'BirchWhite'),                                 # in front of the pine
        (660, 996, 'FrontRose'), (712, 1021, 'FrontPeach'), (672, 1024, 'BedSide'), (728, 929, 'PathCream'), (812, 991, 'StoneGold'), (917, 1022, 'FrontYellow'), (888, 1057, 'FrontCream'), (1042, 1054, 'FrontWhite'),      # in front
        (515, 862, 'BerryRose'), (520, 910, 'BerryWhite'), (445, 919, 'BerryOne'), (598, 946, 'BerryCream'), (362, 556, 'BlueOak', (352, 556, 36, 9, 0, 0.40)), (372, 606, 'GoldOak'), (385, 660, 'LawnOak'), (322, 692, 'LawnRoot'), (312, 752, 'LawnGlow', (306, 747, 42, 26, 0, 0.8, [1.45, 1.42, 1.25])), (436, 478, 'LawnFar'),      # left
        (210, 1250, 'OakLow', *((x, y, w, h, 0, 0.9, tint) for x, y, w, h, tint in GLOW)), (266, 1246, 'OakLowSide'), (1524, 1264, 'GoldPack'), (1568, 1254, 'PalePair'), (1986, 180, 'FarRight'), (1974, 266, 'FarRightLow'), (1590, 236, 'PineBack')]:
    put('posies', px, py, scale=1.0, yaw=0, part='POSY_' + part, **(dict(blot=[0.01, 0.01, 0.0], soles=soles(*dark)) if dark else {}))
# four bunches where the tool bar and the crowns hide the lawn of the painting
for px, py, part, sc in [(930, 1190, 'Pink', 1.2), (820, 1130, 'Gold', 1.1), (260, 800, 'White', 1.1), (420, 380, 'Gold', 1.1)]:
    put('posies', px, py, scale=sc, yaw=(px * 7) % 360, part='POSY_' + part)
# young leaves in the light in front of the birch
for px, py, part, sc, yaw in [(1628, 1262, 'Fan', 0.62, 20), (1598, 1272, 'Skirt', 0.60, 140), (1690, 1258, 'Fan', 0.50, 250), (1562, 1268, 'Skirt', 0.55, 60)]:
    put('understory_us001', px, py, scale=sc, yaw=yaw, part='US001_' + part, tone=[0.92, 1.02, 0.56])
# grass at the feet of the oaks and the camp pine: it hides where the trunk meets the turf between two roots
for px, py, part, sc, yaw, tone in [(84, 1212, 'Skirt', 0.52, 40, 'dark'), (100, 1196, 'Fan', 0.52, 120, 'dark'), (192, 1204, 'Skirt', 0.60, 300, 'dark'), (1722, 588, 'Fan', 0.52, 15, 'dull'), (1836, 600, 'Skirt', 0.50, 260, 'dark')]:
    put('understory_us001', px, py, scale=sc, yaw=yaw, part='US001_' + part, tone=dict(dark=[0.34, 0.44, 0.26], dull=[0.72, 0.82, 0.36], fresh=[1.05, 1.10, 0.45])[tone])
# blades of grass where the painting shows them, between the roots of the oaks and before their lower edges: size, colour, places of the feet
for sc, tone, feet in [(1.4, [0.42, 0.44, 0.34], [(200, 661), (207, 659), (213, 662)]), (1.7, [0.40, 0.44, 0.27], [(273, 654), (278, 656)]), (1.1, [0.42, 0.46, 0.50], [(290, 656), (299, 658), (309, 658), (320, 657), (331, 655), (268, 662)]),
                       (1.2, [0.44, 0.45, 0.34], [(218, 667), (226, 675), (235, 682), (246, 688), (257, 694)]),
                       (1.5, [0.58, 0.54, 0.30], [(1429, 359), (1424, 357), (1418, 358), (1409, 356), (1399, 357), (1395, 355), (1383, 357)]), (1.9, [0.72, 0.70, 0.18], [(1487, 366), (1493, 364)]),
                       (1.3, [0.52, 0.50, 0.34], [(1452, 385), (1460, 380), (1469, 374), (1478, 368), (1503, 368), (1512, 374), (1520, 381)]), (1.3, [0.32, 0.36, 0.28], [(1558, 373), (1568, 369), (1578, 367), (1589, 366), (1600, 366)]),
                       (1.5, [0.43, 0.44, 0.40], [(74, 1199), (112, 1197), (120, 1206), (176, 1197), (190, 1199), (204, 1200), (218, 1201), (232, 1202), (246, 1201)]), (1.4, [0.60, 0.52, 0.34], [(56, 1206), (128, 1216), (136, 1226)])]:
    for px, py in feet:
        put('root_grass', px, py, scale=sc * (0.78 + 0.42 * (px * 7 % 11) / 10), yaw=(px * 37) % 360, dim=False, tone=tone)
# forest behind, around and in front, outside the painted spots (picture position of the foot, size)
rng = np.random.default_rng(12)
for px, py, a, s in [(-215, 330, 'pine', 1.15), (270, -60, 'oak_low', 1.1), (560, -40, 'pine', 1.1), (620, -30, 'oak_low', 1.0), (930, -130, 'pine', 1.2), (1130, -20, 'oak_low', 1.0), (1330, -160, 'pine', 1.15), (1620, -40, 'pine', 1.15),
                     (1700, 170, 'oak_low', 1.05), (2260, 330, 'pine', 1.1), (2200, 620, 'pine', 1.1), (-260, 780, 'pine', 1.0), (-330, 520, 'oak', 1.0), (400, -260, 'oak_low', 1.1), (1500, -160, 'oak_low', 1.1), (1850, -200, 'oak', 1.1), (20, -180, 'oak', 1.1), (2310, 1190, 'pine', 1.15)]:
    put(a, px, py, scale=s, yaw=float(rng.uniform(0, 360)), **(dict(bark=[0.25, 0.50, 0.75]) if (px, py) == (1700, 170) else {}))      # that one shows its wood between the smith's oak and the pine, where the painting is dark green
for px, py, a, s in [(330, 90, 'mound_dark', 1.0), (520, 60, 'mound_dark', 1.2), (860, 60, 'mound_dark', 1.0), (1420, 60, 'mound_a', 1.2), (2020, 520, 'mound_b', 1.1),
                     (75, 464, 'mound_dark', 0.85), (30, 900, 'mound_a', 1.1), (250, 330, 'mound_b', 0.8), (1100, -20, 'mound_a', 1.2), (760, 20, 'mound_a', 1.0)]:
    yaw = float(rng.uniform(0, 360))
    if (px, py) not in ((520, 60), (1100, -20), (75, 464)):                                  # build_edge.py has what the painting shows there
        put(a, px, py, scale=s, yaw=yaw)

# small plants scattered over the turf, thicker towards the trees and along the edge of the bare earth
edge = np.array([(690, 470), (745, 405), (860, 383), (1010, 372), (1150, 378), (1300, 395), (1330, 455), (1400, 520), (1520, 560), (1545, 640), (1500, 688), (1407, 704), (1345, 730), (1318, 757), (1322, 790), (1310, 818), (1283, 845), (1240, 890), (1130, 925), (1010, 935), (890, 945), (800, 935), (760, 880), (720, 820), (640, 790), (590, 740), (545, 690), (600, 655), (690, 640), (740, 590), (735, 540)], float)
kinds = [('understory_us001', 'US001_Fan', 0.50), ('understory_us001', 'US001_Skirt', 0.55)] + [None] * 5      # five of seven places stay empty: all blossoms stand at painted places now, see above
rs = np.random.default_rng(41)
made, seen = 0, []
while made < 80:
    px, py = rs.uniform(-20, 2070), rs.uniform(150, 1270)
    a, b = edge, np.roll(edge, -1, 0)
    t = np.clip((([px, py] - a) * (b - a)).sum(1) / ((b - a) ** 2).sum(1), 0, 1)
    dist = np.min(np.linalg.norm(a + (b - a) * t[:, None] - [px, py], axis=1))
    x1, y1, x2, y2 = a[:, 0], a[:, 1], b[:, 0], b[:, 1]
    inside = np.count_nonzero(((y1 > py) != (y2 > py)) & (px < (x2 - x1) * (py - y1) / np.where(y2 == y1, 1e-9, y2 - y1) + x1)) % 2 == 1
    if inside or dist < 14 or rs.random() > 0.30 + 0.5 * math.exp(-dist / 90) + 0.4 * min(dist / 500, 1):
        continue
    if any((px - q[0]) ** 2 + ((py - q[1]) * 1.4) ** 2 < 62 ** 2 for q in seen):
        continue
    seen.append((px, py))
    k = kinds[int(rs.integers(len(kinds)))]
    size, turn = (k[2] if k else 1.0) * rs.uniform(0.8, 1.25), float(rs.uniform(0, 360))
    if k and min(math.hypot(px - x, py - y) for x, y in ((704, 336), (1824, 565), (1650, 920), (1047, 344), (1177, 328))) > 6:               # nothing grows out of Leina's bag, or in the dark between the pines and behind the birch
        put(k[0], px, py, scale=size, yaw=turn, part=k[1])
    made += 1

if GAME:
    # herbs that can be picked: kind, place on the ground in metres, size, turn
    ROOM = dict(bush_foot=0.48, bush_buds=0.48, edge_bush=0.42, edge_sapling=0.20, edge_shrub=0.60, edge_glade=0.52, edge_rock=0.24, edge_mound=0.24, edge_tuft=0.24, berry_bush_b=0.48, berry_small=0.27, oak=0.60, oak_smith=0.60, oak_front=0.60, oak_low=0.60, pine=0.42, pine_tall=0.42, pine_front=0.42, pine_right=0.42, pine_leina=0.42, pine_back=0.42, pine_left=0.42, birch=0.50, berry_bush=0.48, flower_mound=0.72, tent=0.90, bench=0.80, boulder=0.66, mound_a=0.56, mound_b=0.42, mound_lime=0.85, mound_dark=0.54, bush_soft=0.52, bush_left=0.62, bush_birch=0.70)
    big = [(i['pos'][0], i['pos'][2], ROOM[i['asset']] * i['scale']) for i in items if i['asset'] in ROOM]
    herbs = [h for h in (
        ('C', 5.04, -2.31, 0.59, 351), ('C', -3.88, -0.04, 0.66, 116), ('A', 3.26, 2.31, 0.66, 47), ('C', -1.66, 2.74, 0.62, 104), ('A', -3.68, 2.51, 0.58, 35),
        ('A', -5.04, -4.86, 0.56, 312), ('C', -2.37, 2.24, 0.63, 50), ('A', 3.46, 2.03, 0.63, 149), ('C', -2.28, -2.37, 0.66, 286), ('A', 5.26, 2.19, 0.63, 236),
        ('A', 2.94, -3.96, 0.65, 218), ('A', 2.96, -0.19, 0.63, 149), ('C', -1.95, 0.7, 0.61, 11), ('A', 3.31, -0.56, 0.59, 326), ('C', 5.83, -1.03, 0.63, 50),
        ('A', -2.4, -2.85, 0.5, 164), ('C', 3.12, 1.73, 0.49, 137), ('A', 6.08, -1.88, 0.59, 218), ('A', 1.62, 1.82, 0.67, 1), ('A', 2.44, 2.81, 0.61, 8),
        ('C', -5.69, -4.22, 0.52, 61), ('A', -2.02, -1.32, 0.66, 85), ('C', -2.41, -3.74, 0.55, 137), ('A', 4.21, -1.0, 0.63, 124), ('A', -5.43, -5.34, 0.51, 44),
        ('C', 4.59, 2.6, 0.56, 95), ('C', -3.4, -2.16, 0.65, 95), ('A', 5.25, 0.88, 0.55, 288), ('C', 5.53, -5.51, 0.57, 358), ('A', 0.59, 2.2, 0.47, 23),
        ('A', 6.73, -2.37, 0.67, 205), ('C', -3.43, 1.16, 0.45, 5), ('A', -0.1, 3.21, 0.47, 55),) if all(math.hypot(h[1] - x, h[2] - z) > r for x, z, r in big)]
    items = [i for i in items if i['asset'] not in ('posies', 'understory_us001') or all(math.hypot(h[1] - i['pos'][0], h[2] - i['pos'][2]) > 0.24 for h in herbs)]
    for part, x, z, size, turn in herbs:
        items.append(dict(asset='herbs_hb001', part='HB001_' + part, pos=[x, 0.0, z], yaw=turn, scale=size, lean=0))
    # trees at the edge whose shade would lie on a lawn that is bright in the painting
    for i in items:
        if i['asset'] in ('oak', 'oak_smith', 'oak_front', 'oak_low', 'pine', 'pine_tall', 'pine_front', 'pine_right', 'pine_leina', 'pine_back', 'pine_left', 'birch'):
            px, py = cam.project(i['pos'])[:2]
            if (py < 300 and i['pos'][2] > -7.0) or px < -100 or (px < 600 and py > 1250):
                i['dim'] = False

# crowns outside the picture that only throw shade: picture position of the middle of the shadow, size
shade = []
for px, py, s, h in [(1776, 352, 1.25, 2.0), (1776, 352, 1.2, 0.9)]:    # h: height of the middle; above 0 it shades trees, at 0 the ground
    g = cam.ground(px, py)
    shade.append([round(float(g[0]), 3), round(float(g[2]) - 0.35 * h, 3), s, h])

poly = [(706, 540), (704, 507), (722, 474), (757, 445), (788, 412), (815, 389), (870, 377), (940, 380), (1005, 381), (1060, 370), (1150, 367), (1230, 379), (1262, 382), (1306, 392), (1309, 424), (1338, 434), (1372, 448), (1400, 476), (1420, 508), (1520, 556), (1544, 640), (1549, 684), (1522, 704), (1474, 714), (1430, 714), (1398, 706),
        (1342, 728), (1318, 752), (1321, 785), (1322, 813), (1312, 838), (1286, 860), (1256, 874), (1240, 892), (1206, 912), (1150, 929), (1060, 927), (985, 923), (918, 951), (878, 960), (800, 945), (740, 938), (734, 925), (778, 910), (803, 893), (777, 876), (726, 874), (690, 838),
        (640, 798), (588, 743), (531, 694), (561, 656), (600, 634), (690, 630), (735, 590)]
g = np.array([cam.ground(*p) for p in poly])[:, [0, 2]]
SPAN, N = 18.0, 2048
c0 = np.array([0.7, -1.2])
im = Image.new('L', (N, N), 0)
dr = ImageDraw.Draw(im)
dr.polygon([tuple(p) for p in ((g - c0) / SPAN + 0.5) * N], fill=255)
# bare earth in front of the doorway, and no grass on the floor of the tent
dr.polygon([tuple(((cam.ground(*q)[[0, 2]] - c0) / SPAN + 0.5) * N) for q in ((562, 585), (652, 585), (690, 634), (600, 664), (563, 661))], fill=255)
tent = next(i for i in items if i['asset'] == 'tent')
ca, sa = math.cos(math.radians(tent['yaw'])) * tent['scale'], math.sin(math.radians(tent['yaw'])) * tent['scale']
dr.polygon([tuple(((np.array([tent['pos'][0] + x * ca + z * sa, tent['pos'][2] - x * sa + z * ca]) - c0) / SPAN + 0.5) * N) for x, z in ((-0.62, -0.40), (0.62, -0.40), (0.62, 0.36), (-0.62, 0.36))], fill=255)
m = np.asarray(im.filter(ImageFilter.GaussianBlur(N / SPAN * 0.13))).astype(float) / 255


# nothing else grows where the flower mound stands
near = lambda i: (395 < cam.project(i['pos'])[0] < 645 and 960 < cam.project(i['pos'])[1] < 1100) or (930 < cam.project(i['pos'])[0] < 1210 and cam.project(i['pos'])[1] > 1190)
items = [i for i in items if not (i['asset'] in ('posies', 'understory_us001') and near(i))]


def noise(cells, seed):
    r = np.random.default_rng(seed)
    n = Image.fromarray((r.random((cells, cells)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)
    return np.asarray(n).astype(float) / 255 - 0.5


xs = (np.arange(N) + 0.5) / N - 0.5
wx, wz = np.meshgrid(xs * SPAN + c0[0], xs * SPAN + c0[1])
e = m + 0.42 * noise(56, 1) + 0.34 * noise(150, 2) + 0.30 * noise(380, 3) + 0.22 * noise(820, 4)      # the grass wears off in patches, no hard line
# tongues and islands of thin grass on the earth, as painted: middle, half width, half height in pixels of the painting, how dense
ISLES = [(1268, 402, 26, 11, 0.62), (1292, 413, 18, 10, 0.66), (1206, 806, 12, 5, 0.75), (1299, 843, 22, 5, 0.70), (1262, 866, 26, 5, 0.45), (782, 893, 30, 5, 0.70), (752, 880, 26, 7, 0.60), (770, 876, 30, 4, 0.45), (989, 874, 10, 3, 0.45), (1001, 881, 7, 2.5, 0.45), (1238, 716, 16, 5, 0.5), (1318, 772, 14, 9, 0.4), (560, 690, 20, 8, 0.3)]
for px, py, w, h, k in ISLES:
    q = cam.ground(px, py)
    a = float(np.linalg.norm(cam.ground(px + 1, py) - q))
    e -= k * np.exp(-(((wx - q[0]) / (w * a)) ** 2 + ((wz - q[2]) / (h * a / math.sin(math.radians(38)))) ** 2) ** 1.5)
soil = np.clip((e - 0.5) / 0.42 + 0.5, 0, 1)
soil = soil * soil * (3 - 2 * soil)
soft = np.asarray(im.filter(ImageFilter.GaussianBlur(N / SPAN * 0.36))).astype(float) / 255
macro = 0.16 * (0.9 * noise(18, 5) + 0.7 * noise(50, 6)) * 2
# how light the turf is, on a coarse table over the picture: read off the painting, then corrected by tonefit.py where the ground is visible
tg = np.array(json.load(open('tone_game.json' if GAME else 'tone.json'))) / 100
sg = np.array(json.load(open('sand_game.json' if GAME else 'sand.json'))) / 100                                                          # the same for the bare earth: 1 is the colour of the earth picture
ROWS, COLS = tg.shape
pic = np.array([[cam.project([x, 0.0, z]) for x in wx[0, 8::16]] for z in wz[8::16, 0]])                 # picture position of a net on the ground, in the middle of its squares
gx, gy = np.clip(pic[..., 0] / 2048 * COLS - 0.5, 0, COLS - 1.001), np.clip(pic[..., 1] / 1270 * ROWS - 0.5, 0, ROWS - 1.001)
ix, iy = gx.astype(int), gy.astype(int)
fx, fy = gx - ix, gy - iy


def spread(t, n):
    """The table over the picture, laid on the ground."""
    a = (t[iy, ix] * (1 - fx) + t[iy, ix + 1] * fx) * (1 - fy) + (t[iy + 1, ix] * (1 - fx) + t[iy + 1, ix + 1] * fx) * fy
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((n, n), Image.BICUBIC)).astype(float)


tone = spread(tg, N)
Image.fromarray((np.clip(spread(sg, 512) / 1.5, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT + 'assets/sand_tone.png')
hg = json.load(open('hue.json'))                                                                       # the hue of the turf against green, in logarithm, and how calm it is (tonefit.py --hue)
hg = np.stack([spread(np.clip(v, 0, 1), 512) for v in (np.array(hg['red']) / 200 + 0.5, np.array(hg['calm']) / 100, np.array(hg['blue']) / 200 + 0.5)], 2)
Image.fromarray((np.clip(hg, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB').save(OUT + 'assets/turf_hue.png')
if not GAME and os.path.exists('shade.json'):                                                           # the painted shade around a few things, in fields of 8 pixels (shadetable.py). In the game people walk, so there it is left out
    sh, own = np.zeros((160, 256, 3)), np.zeros((160, 256))
    for q in json.load(open('shade.json')).values():
        c0_, r0_, c1_, r1_ = [v // 8 for v in q['box']]
        lg = np.array(q['light']) / 100
        ry, rx = np.arange(r1_ - r0_), np.arange(c1_ - c0_)
        up, down, left, right = ry + 99 * (r0_ == 0), ry[::-1] + 99 * (r1_ >= 159), rx + 99 * (c0_ == 0), rx[::-1] + 99 * (c1_ >= 256)
        edge = np.clip((np.minimum(np.minimum(up, down)[:, None], np.minimum(left, right)[None]) + 0.5) / 2.5, 0, 1)                 # it fades out at the rim of its field, but not at the border of the picture
        new = edge > own[r0_:r1_, c0_:c1_]
        sh[r0_:r1_, c0_:c1_][new] = np.stack([lg + np.array(q['red']) / 100, lg, lg + np.array(q['blue']) / 100], 2)[new]
        own[r0_:r1_, c0_:c1_] = np.maximum(own[r0_:r1_, c0_:c1_], edge)
    big = [np.asarray(Image.fromarray(pic[..., k].astype(np.float32)).resize((1024, 1024), Image.BICUBIC)).astype(float) for k in (0, 1)]
    ux, uy = np.clip(big[0] / 8 - 0.5, 0, 254.99), np.clip(big[1] / 8 - 0.5, 0, 158.99)
    jx, jy = ux.astype(int), uy.astype(int)
    kx, ky = ux - jx, uy - jy
    at = lambda t: (t[jy, jx] * (1 - kx) + t[jy, jx + 1] * kx) * (1 - ky) + (t[jy + 1, jx] * (1 - kx) + t[jy + 1, jx + 1] * kx) * ky
    Image.fromarray((np.clip(np.stack([(at(sh[..., k]) + 3.2) / 3.6 for k in range(3)] + [at(own)], 2), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(OUT + 'assets/ground_shade.png')
macro = np.clip((tone * (1 + 1.08 * macro) - 0.06) / 2.10, 0, 1)                                           # turf.gdshaderinc turns 0 to 1 into 0.06 to 2.16
# small plants that stand in the painted shade of the trees are darker and a little cooler; trees throw no shade on the clearing here (see tree_sun in look.gd)
for i in items:
    if i['asset'] in ('posies', 'understory_us001', 'mound_a', 'mound_b', 'mound_lime', 'mound_dark', 'bush_left', 'bush_birch', 'bush_soft') and 'tone' not in i:
        px, py = cam.project(i['pos'])[:2]
        r, s = np.clip(py / 1270 * ROWS - 0.5, 0, ROWS - 1), np.clip(px / 2048 * COLS - 0.5, 0, COLS - 1)
        k = 1 - float(np.clip((tg[int(round(r)), int(round(s))] - 0.10) / 0.55, 0, 1))
        if k > 0.05:
            i['tone'] = [round(1 - 0.46 * k, 3), round(1 - 0.40 * k, 3), round(1 - 0.32 * k, 3)]
# contact shade under everything that stays where it is: half width, half depth, strength
FOOT = dict(bush_foot=(0.44, 0.38, 0.55), bush_buds=(0.44, 0.38, 0.55), edge_bush=(0.50, 0.36, 0.60), edge_sapling=(0.16, 0.12, 0.25), edge_shrub=(0.66, 0.30, 0.20), edge_glade=(0.56, 0.30, 0.60), edge_rock=(0.24, 0.20, 0.60), edge_mound=(0.24, 0.18, 0.30), edge_tuft=(0.30, 0.20, 0.30), edge_flowers=(0.12, 0.09, 0.25), oak=(0.72, 0.62, 0.62), oak_smith=(0.72, 0.62, 0.62), oak_front=(0.72, 0.62, 0.62), oak_low=(0.66, 0.58, 0.62), pine=(0.62, 0.52, 0.72), pine_tall=(0.62, 0.52, 0.72), pine_front=(0.62, 0.52, 0.72), pine_right=(0.62, 0.52, 0.72), pine_leina=(0.62, 0.52, 0.72), pine_back=(0.62, 0.52, 0.72), pine_left=(0.62, 0.52, 0.72), birch=(0.52, 0.40, 0.60), berry_bush=(0.78, 0.46, 0.97), berry_bush_b=(0.58, 0.44, 0.95), berry_small=(0.46, 0.30, 0.96), boulder=(0.60, 0.46, 0.66), tent=(0.80, 0.62, 0.62),
            mound_a=(0.52, 0.46, 0.55), mound_b=(0.44, 0.38, 0.55), mound_lime=(0.95, 0.46, 0.45), bush_left=(0.62, 0.48, 0.55), bush_birch=(0.85, 0.24, 0.45), bush_soft=(0.50, 0.38, 0.50), mound_dark=(0.50, 0.44, 0.60), flower_mound=(0.62, 0.50, 0.55))
light = np.ones((N, N), np.float32)
for i in items:
    if i['asset'] in FOOT:
        a, b, k = FOOT[i['asset']]
        a, b = a * i['scale'], b * i['scale']
        x, z = i['pos'][0] + 0.10 * a, i['pos'][2] + 0.04 * b                                              # a little away from the sun
        u, v = int(((x - c0[0]) / SPAN + 0.5) * N), int(((z - c0[1]) / SPAN + 0.5) * N)
        w = int(1.7 * a / SPAN * N) + 2
        if u + w < 0 or v + w < 0 or u - w >= N or v - w >= N:
            continue
        y0, y1, x0, x1 = max(v - w, 0), min(v + w, N), max(u - w, 0), min(u + w, N)
        d2 = ((wx[y0:y1, x0:x1] - x) / a) ** 2 + ((wz[y0:y1, x0:x1] - z) / b) ** 2
        light[y0:y1, x0:x1] *= 1 - k * np.exp(-1.6 * d2 ** 1.3)
# the closed dark space under the bench has straight edges: corners read off the painting
im = Image.new('L', (N, N), 0)
ImageDraw.Draw(im).polygon([tuple(((cam.ground(*q)[[0, 2]] - c0) / SPAN + 0.5) * N) for q in ((1003, 531), (1012, 566), (1062, 584), (1088, 596), (1136, 607), (1202, 604), (1238, 573), (1226, 538), (1200, 518), (1085, 495))], fill=255)
if GAME:                                     # in the painted scene shade.json has it, field by field
    light *= 1 - 0.86 * np.asarray(im.filter(ImageFilter.GaussianBlur(N / SPAN * 0.035))).astype(np.float32) / 255
light = np.clip(light + 0.06 * (1 - light) * (noise(150, 9) * 4), 0, 1)
rgba = np.stack([soil, soft, macro, light], 2)
Image.fromarray((rgba * 255).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(1.0)).save(OUT + 'assets/ground_mask.png')
# the soft light over the leaves of each plant, measured by lightfit.py. The wood keeps the tint that it has above
if os.path.exists('light.json') and '--plain' not in sys.argv:
    lit = json.load(open('light.json'))
    for i in items:
        new = lit.get('%s %.2f %.2f' % (i['asset'], i['pos'][0], i['pos'][2]))
        if new:
            i['bark'] = [round(a * b / c, 3) for a, b, c in zip(i.get('tone', [1, 1, 1]), i.get('bark', [1, 1, 1]), new['tone'])]
            i.update(new)
# The seams of the paving. Each one that the painting shows runs through two measured pixels; depth: how many of 255 it is darker than the slab beside it where it is deepest, divided by 17.
# How deep each piece of a seam is and how light each slab, says ground.gdshader (PIECE_X, PIECE_Z, SLAB)
seam_x = []
for (px0, py0), (px1, py1), far, near in (((677, 701), (674, 767), 0.41, 0.41), ((761, 510), (749, 840), 1.09, 1.09), ((848, 600), (837, 860), 1.00, 1.00), ((920, 480), (916, 860), 0.35, 0.35),
                                          ((990, 600), (983, 850), 0.27, 0.27), ((1067, 611), (1066, 875), 1.00, 1.00), ((1162, 633), (1165, 880), 1.08, 1.08)):
    a, b = cam.ground(px0, py0), cam.ground(px1, py1)
    m = (b[0] - a[0]) / (b[2] - a[2])
    seam_x.append([round(float(v), 4) for v in (a[0] - m * a[2], m, far, near)])
seam_z = [[round(float(cam.ground(1000, y)[2]), 4), d, d] for y, d in ((467.5, 0.29), (548.5, 0.88), (620.3, 0.99), (699.3, 1.06), (784, 1.24), (866.5, 1.00), (935, 0.71))]
json.dump(dict(camera=dict(pos=[float(v) for v in cam.C], pitch=cam.pitch, fov=cam.fov, focus=cam.D), mask=dict(center=c0.tolist(), span=SPAN, seam_x=seam_x, seam_z=seam_z), items=items, shade=shade), open(OUT + 'layout.json', 'w'), indent=1)
print(len(items), 'items', [(i['asset'], i['scale']) for i in items[:6]], 'seams', seam_x, seam_z)
