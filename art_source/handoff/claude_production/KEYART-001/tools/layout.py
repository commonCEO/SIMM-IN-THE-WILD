"""Places everything where the painting shows it. Writes layout.json (world metres) and the ground mask.
Upright things lean back from the camera (degrees), so they are seen from the side while the floor is seen from above, as painted."""
import json, math
import numpy as np
from campose import Cam
from PIL import Image, ImageDraw, ImageFilter

PPM = 192.0
cam = Cam(pitch=38.0, fov=22.0, ppm=PPM)
LEAN = dict(oak=21, pine=21, birch=19, simm=19, leina=20, bronkings=19, berry_bush=8, mound_a=6, mound_b=6, mound_lime=6, tent=6, bench=0, boulder=0)
H0 = dict(oak=3.47, pine=3.20, birch=3.30, simm=1.40, leina=1.50, bronkings=1.75, berry_bush=0.66, bench=0.50, boulder=0.66, tent=1.36)
items = []


def tip(g, h, lean):
    a = math.radians(lean)
    return np.asarray(g, float) + h * np.array([0, math.cos(a), -math.sin(a)])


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
    items.append(dict(asset=asset, part=part, pos=[round(float(v), 4) for v in g], yaw=yaw, scale=round(float(scale), 4), lean=L, **kw))


# characters: extra turns per bone on top of the untouched idle, in degrees about the character's own axes
put('simm', 893, 786, top=537, yaw=24, anim='idle', turn=[['head', -3, 7, 0], ['upper_arm_l', 6, 0, -7], ['upper_arm_r', 4, 0, 7], ['forearm_l', -10, 0, 0], ['forearm_r', -10, 0, 0]])
put('leina', 742, 436, top=148, yaw=22, anim='idle', hold=[['hand_l_socket', 'watering_can', [0, 0, 0], [0, 180, 0], 1.0], ['hand_r_socket', 'daisies', [0, 0, 0], [0, 0, 0], 1.0]],
    turn=[['head', -4, 8, 0], ['upper_arm_l', 4, 0, -14], ['forearm_l', -8, 0, -4], ['upper_arm_r', -8, 0, 22], ['forearm_r', -92, 18, 0]])
put('bronkings', 1452, 676, top=402, yaw=-6, anim='idle', turn=[['head', -4, 4, 0], ['upper_arm_l', 6, 0, -14], ['forearm_l', -12, 0, 2], ['upper_arm_r', 8, 0, 20], ['forearm_r', -62, 14, 0]])
# props
put('tent', 592, 598, scale=0.98, yaw=-34)
put('bench', 1108, 518, scale=1.0, yaw=-40)
put('boulder', 1310, 676, scale=0.97, yaw=0)
# trees seen in the painting
put('oak', 235, 645, top=128, yaw=20)
put('oak', 1490, 352, top=-85, yaw=150)
put('oak', 780, 196, top=-215, yaw=70)
put('oak', 100, 1205, top=630, yaw=250)
put('oak', 425, 160, top=-330, yaw=310)
put('pine', 1785, 590, top=85, yaw=0)
put('pine', 975, 240, top=-160, yaw=40)
put('pine', 2030, 950, top=280, yaw=70)
put('pine', 1840, 330, top=-170, yaw=120)
put('pine', 415, 1310, top=1000, yaw=90)
put('pine', 1330, 1105, top=858, yaw=200)
put('pine', 1960, 1310, top=800, yaw=20)
put('birch', 1640, 1238, top=672, yaw=0)
# leaf mounds and berry bushes
put('berry_bush', 452, 822, scale=1.10, yaw=0)
put('berry_bush', 643, 890, scale=0.92, yaw=130)
put('berry_bush', 1752, 655, scale=0.62, yaw=200)
put('mound_lime', 500, 1040, scale=1.05, yaw=10)
put('mound_a', 30, 620, scale=1.10, yaw=30)
put('mound_b', 300, 600, scale=0.70, yaw=80)
put('mound_lime', 1880, 1235, scale=1.35, yaw=160)
put('mound_lime', 1735, 1290, scale=1.10, yaw=60)
put('mound_a', 1540, 1185, scale=0.80, yaw=220)
put('mound_b', 1360, 300, scale=0.72, yaw=0)
put('mound_b', 560, 545, scale=0.45, yaw=140)
put('mound_a', 1215, 1275, scale=0.80, yaw=100)
put('mound_a', 640, 1300, scale=0.90, yaw=10)
put('mound_b', 1960, 700, scale=0.9, yaw=60)
put('mound_a', 60, 330, scale=1.0, yaw=0)
put('mound_a', 150, 130, scale=1.4, yaw=90)
put('mound_lime', 1210, 40, scale=1.2, yaw=200)
put('mound_a', 660, 90, scale=0.9, yaw=30)
# loose wood and stones
put('log_a', 582, 690, scale=1.0)
put('log_b', 1183, 880, scale=0.95)
put('log_c', 1030, 962, scale=0.98)
put('stone_a', 1215, 782, scale=1.08, yaw=20)
put('stone_c', 1168, 800, scale=1.0, yaw=60)
put('stone_b', 803, 962, scale=1.05, yaw=0)
put('stone_c', 1250, 745, scale=1.2, yaw=130)
put('stone_c', 1395, 742, scale=0.9, yaw=210)
put('stone_b', 560, 1075, scale=0.8, yaw=70)
# flowers
for px, py, part, sc in [(560, 205, 'Blush', 1.5), (585, 292, 'Cream', 1.4), (472, 240, 'Blush', 1.4), (1292, 245, 'Cream', 1.5), (1205, 290, 'Gold', 1.6), (1552, 420, 'Gold', 1.7), (1600, 455, 'Cream', 1.4),
                         (372, 600, 'Gold', 1.4), (352, 532, 'Blue', 1.5), (1040, 1050, 'Cream', 1.4), (455, 1000, 'Blush', 1.4), (700, 1010, 'Cream', 1.2), (1500, 1000, 'Cream', 1.1), (1400, 370, 'Gold', 1.3),
                         (1960, 180, 'Blush', 1.6), (1890, 500, 'Gold', 1.2), (820, 1120, 'Gold', 1.2), (260, 800, 'Cream', 1.1), (170, 730, 'Gold', 1.1), (1690, 720, 'Gold', 1.0), (930, 1190, 'Blush', 1.2), (420, 380, 'Gold', 1.2),
                         (900, 320, 'Gold', 1.1), (1090, 340, 'Cream', 1.1), (520, 340, 'Gold', 1.2), (330, 690, 'Gold', 1.0), (520, 860, 'Blush', 1.0), (1660, 560, 'Cream', 1.0), (1450, 880, 'Gold', 1.0), (660, 1090, 'Blush', 1.1), (230, 1010, 'Cream', 1.1)]:
    put('wildflowers_wf001', px, py, scale=sc, yaw=(px * 7) % 360, part='WF001_' + part)
# forest behind, around and in front, outside the painted spots (picture position of the foot, size)
rng = np.random.default_rng(12)
for px, py, a, s in [(-60, 330, 'pine', 1.15), (120, 40, 'pine', 1.15), (270, -60, 'oak', 1.1), (560, -40, 'pine', 1.1), (700, -150, 'oak', 1.1), (930, -130, 'pine', 1.2), (1130, -60, 'oak', 1.05), (1330, -160, 'pine', 1.15), (1620, -40, 'pine', 1.15),
                     (1700, 160, 'oak', 1.05), (2000, 60, 'pine', 1.15), (2130, 300, 'oak', 1.05), (2200, 620, 'pine', 1.1), (-120, 760, 'pine', 1.0), (-180, 520, 'oak', 1.0), (400, -260, 'oak', 1.1), (1500, -260, 'oak', 1.1), (1850, -200, 'oak', 1.1), (20, -180, 'oak', 1.1), (2200, 1150, 'oak', 1.0)]:
    put(a, px, py, scale=s, yaw=float(rng.uniform(0, 360)))
for px, py, a, s in [(330, 90, 'mound_b', 1.3), (520, 60, 'mound_a', 1.2), (860, 60, 'mound_b', 1.2), (1050, 110, 'mound_b', 0.9), (1420, 60, 'mound_a', 1.2), (1700, 300, 'mound_b', 1.0), (1950, 330, 'mound_a', 1.2), (2020, 520, 'mound_b', 1.1),
                     (90, 480, 'mound_b', 1.1), (30, 900, 'mound_a', 1.1), (1880, 860, 'mound_b', 0.9), (250, 330, 'mound_b', 0.8), (1100, -20, 'mound_a', 1.2), (760, 20, 'mound_a', 1.0)]:
    put(a, px, py, scale=s, yaw=float(rng.uniform(0, 360)))

# crowns outside the picture that only throw shade: picture position of the middle of the shadow, size
shade = []
for px, py, s in [(150, 420, 1.3), (430, 420, 0.9), (640, 120, 1.4), (1090, 180, 1.2), (1300, 110, 1.3), (1700, 460, 1.0), (1880, 780, 1.1), (190, 900, 1.1), (560, 1180, 1.0), (1000, 1230, 1.1), (1440, 1090, 0.9), (330, 740, 0.7), (1950, 240, 1.3), (330, 250, 1.1), (1640, 800, 0.8), (740, 1080, 0.55)]:
    g = cam.ground(px, py)
    shade.append([round(float(g[0]), 3), round(float(g[2]), 3), s])

poly = [(690, 470), (745, 405), (860, 383), (1010, 372), (1150, 378), (1300, 395), (1330, 455), (1400, 520), (1520, 560), (1545, 640), (1500, 700), (1420, 745), (1330, 790), (1330, 850), (1240, 900), (1130, 925),
        (1010, 935), (890, 945), (800, 935), (760, 880), (720, 820), (640, 790), (590, 740), (545, 690), (600, 655), (690, 640), (740, 590), (735, 540)]
g = np.array([cam.ground(*p) for p in poly])[:, [0, 2]]
SPAN, N = 18.0, 2048
c0 = np.array([0.7, -1.2])
im = Image.new('L', (N, N), 0)
ImageDraw.Draw(im).polygon([tuple(p) for p in ((g - c0) / SPAN + 0.5) * N], fill=255)
m = np.asarray(im.filter(ImageFilter.GaussianBlur(N / SPAN * 0.13))).astype(float) / 255


def noise(cells, seed):
    r = np.random.default_rng(seed)
    n = Image.fromarray((r.random((cells, cells)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)
    return np.asarray(n).astype(float) / 255 - 0.5


e = m + 0.42 * noise(56, 1) + 0.30 * noise(150, 2) + 0.16 * noise(380, 3)
soil = np.clip((e - 0.5) / 0.30 + 0.5, 0, 1)
soft = np.asarray(im.filter(ImageFilter.GaussianBlur(N / SPAN * 0.36))).astype(float) / 255
macro = np.clip(0.5 + 0.9 * noise(18, 5) + 0.5 * noise(50, 6), 0, 1)
rgb = np.stack([soil, soft, macro], 2)
Image.fromarray((rgb * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)).save('../assets/ground_mask.png')
json.dump(dict(camera=dict(pos=[float(v) for v in cam.C], pitch=cam.pitch, fov=cam.fov, focus=cam.D), mask=dict(center=c0.tolist(), span=SPAN), items=items, shade=shade), open('../layout.json', 'w'), indent=1)
print(len(items), 'items', [(i['asset'], i['scale']) for i in items[:6]], 'tile x', [round(float(cam.ground(x, 620)[0]), 3) for x in (757, 843, 920)], 'z', [round(float(cam.ground(1000, y)[2]), 3) for y in (620, 700, 783)])
