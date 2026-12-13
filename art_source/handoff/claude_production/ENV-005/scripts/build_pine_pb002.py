"""ENV-005 pine PB002 (Fable). One reusable smaller framing pine: the revision of PB001 that Codex asked for at
aba0d66. Deterministic.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pb002.py -- <out_dir> [seed] [silhouette]

Writes <out_dir>/pine_pb002.blend and pine_pb002_build_info.json (with "silhouette": the same tree without the
painted light, as pine_pb002_silhouette.*). Export the saved .blend with export_glb_no_tangents.py. A PB002_<NAME>
variable in the environment replaces a default; the delivered build sets none.

This file is build_pine_pb001_comb_study.py (committed at 2147ce3) with the study's values as its defaults and the
changes below. The trunk, the foot, the palette, the bark, the two materials' values, the five tiers, the tuft,
the low boughs, the sprays, the hooks and the paint with no side key are PB001's.

What the study changed against PB001, and PB002 keeps:

  fingers    Every broad fan ends in fingers instead of lobes. comb_for() sets them across the flat fan's round
             end, and the grid's lines across the fan run along them, so the gaps between fingers are clean at
             the grid's cost. The pad ends at PALM_X of the round end, ribs run up the pad from each finger
             (RIBX), and the fingers fan out towards their ends (SPREAD). Fingers and pads have their own paint
             (the F_* values and PAD_RIB): lit fingers over mid-green pads.

What PB002 changes against the study (Codex at aba0d66: the study's ends still look square, especially on the
lowest boughs; taper and round them with unequal lengths, keep distinct gaps, avoid uniformly spaced prongs):

  round tips Five grid lines run along each finger instead of four. The middle one closes the tip, so a finger
             ends round and not on a flat stretch between its two inner lines. A finger narrows by TAPER (0.18)
             of its radius over its outer seven tenths.
  uneven     The fingers take uneven shares of the end's width (PITCH_VAR: up to 20 % either way) and uneven
             widths (-8 to +4 %), stay at least GAP_MIN (0.014 m) apart on the flat fan, and end at LEN_LO to
             LEN_HI (0.86 to 1.05) times the round end's reach past the fan's widest point, each at least
             LEN_STEP (0.06) of that reach longer or shorter than its neighbour.
  spread     The fingers fan out further towards their ends: SPREAD 0.35 (study: 0.15).
  budget     The fifth line costs about 6,800 triangles. Near the trunk, where the tier above covers the pad, a
             finger's lines join the line to their left (the right edge of the finger before it) from COARSE_GAP
             (0.05 m) short of where the finger or its rib begins, inwards. The merged cells' flat triangles are
             dropped and each fan stays one closed shell.
  slim ends  The seven slim ends are narrower (half width 0.32 of the bough's; PB001 and the study: 0.46) to
             suit the finger fans' widths, and are lifted 1.6 times as much in the paint (SLIM_LIGHTER).
  names      ENV005_Pine_PB002, its _Trunk and _Crown, materials and images pine_pb002_*.

The text below is PB001's builder's. It holds for PB002 except where the lines above say otherwise.

ENV-005 pine PB001 (Fable). One reusable smaller framing pine, asked by Codex at b27a33d. Deterministic.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pb001.py -- <out_dir> [seed] [silhouette]

Writes <out_dir>/pine_pb001.blend and pine_pb001_build_info.json (with "silhouette": the same tree without the
painted light, as pine_pb001_silhouette.*). Export the saved .blend with export_glb_no_tangents.py.

This file is build_pine_pp003.py with the changes below. The trunk, the foot, the palette, the bark and the two
materials' values are PP003's, value for value. A fan is built as in PP003: a flat outline of a palm and its lobes
as one distance field on a grid, raised into a cushion with ribs and bent along a spine; top and underside share
the rim, so each fan is a closed shell.

What changed against PP003:

  all sides  PP003 was built for one orientation: sprays on the boughs that face the cameras, a coarser grid on
             the far side, and a key light painted from the upper left. PB001 has no front. Sprays, slim ends,
             hooked ends and lifted boughs are spread round the tree, every bough of a kind has the same grid,
             and no side is painted lighter than another.
  budget     25,000 to 40,000 triangles are asked (PP003: 82,970). Five tiers of 8, 7, 6, 5 and 5 boughs: ten
             are sprays of two fans, seven end in a slim fan, fourteen are single palms. The grid is coarser:
             see GX_IN, GX_OUT, PALM_GRID and SPRAY_GRID; ribs are wider and grooves shallower to suit it.
  tiers      The tiers' ends follow the painted mid-right pine of the approved reference: a tuft over five
             tiers, the lowest ending near 0.6 m. PP003's crown started at 1.13 m to let the figure pass.
  no rings   Every other bough of a tier ends higher and shorter by 1.8 times PP003's stagger, and every bough's
             end is moved off its tier's line by its own random amount (LOOSE); the lowest tier upwards only.
  tuft       The top is a small bell: five small fans leave a pointed leader steeply and flare at their ends.
             PP003's top was a blunt leader with three sprays.
  slim ends  Seven boughs end in a slim fan of three fingers, which starts inside a broad fan that ends short
             and lies on it. Slim ends, the tuft and the leader are painted lighter.
  light      No key light. A place's light is how open it is to the sky all round, whether it faces up with
             nothing standing over it, the tier above (a soft dark band), where it lies along its fan (dark at
             the trunk, light at the end), local occlusion, and a rise from the lowest tier to the top. The
             engine's one sun gives the tree its lit side at any yaw.
  tangents   None are exported (see export_glb_no_tangents.py): the materials have no normal map.

Metres, Blender Z up, pivot on the ground on the trunk's axis. Blender -Y is Godot +Z; the tree has no front.
"""
import bpy, math, random, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 1
SIL = len(argv) > 2 and argv[2] == "silhouette"
VER = "PB002"
NAME = f"ENV005_Pine_{VER}"
STEM = "pine_pb002" + ("_silhouette" if SIL else "")
os.makedirs(OUT, exist_ok=True)


def env(name, default):
    """trial values: PB002_<NAME> in the environment replaces a default. The delivered build sets none."""
    v = os.environ.get("PB002_" + name)
    return default if v is None else type(default)(v)


rng = random.Random(SEED)
S = lambda t: np.clip(t, 0.0, 1.0) ** 2 * (3 - 2 * np.clip(t, 0.0, 1.0))      # smoothstep
COLLIDER_R = 0.32          # the camp's tree collider (Codex); the wood stays inside it

# ---------------------------------------------------------------- trunk
# (height, radius). Knee height is about 0.45 m. PP001's column was 0.14 m in radius there.
TRUNK_R = [(-0.048, 0.285), (0.00, 0.272), (0.05, 0.248), (0.12, 0.226), (0.22, 0.208), (0.34, 0.195),
           (0.45, 0.186), (0.60, 0.175), (0.78, 0.164), (0.95, 0.154), (1.15, 0.142), (1.40, 0.128),
           (1.70, 0.108), (2.00, 0.088), (2.30, 0.066), (2.55, 0.046), (2.72, 0.032)]
TRUNK_SIDES = 28
RIDGES = [(18, 1.00, 20), (92, 0.80, 24), (158, 0.95, 19), (236, 0.85, 23), (304, 0.90, 21)]   # azimuth, size, width (degrees)
RIDGE_A = env("RIDGE_A", 0.085)        # a ridge adds this share of the radius at the ground
RIDGE_TOP = 0.42                       # ridges are gone by this height
LEAN = (0.010, -0.006)                 # the axis moves by this much per metre of height


def trunk_radius(z):
    zs = [p[0] for p in TRUNK_R]
    rs = [p[1] for p in TRUNK_R]
    return float(np.interp(z, zs, rs))


def ridge(az_deg, z):
    k = max(0.0, 1.0 - max(z, -0.048) / RIDGE_TOP) ** 1.6
    a = 0.0
    for az, size, wd in RIDGES:
        d = (az_deg - az + 180) % 360 - 180
        a = max(a, size * math.exp(-(d / wd) ** 2))
    return 1.0 + RIDGE_A * k * a - 0.012 * k * math.cos(math.radians(3 * az_deg + 40))


def trunk_axis(z):
    zz = max(z, 0.0)
    return LEAN[0] * zz, LEAN[1] * zz


t_heights = [-0.048, 0.0, 0.03, 0.07, 0.12, 0.18, 0.26, 0.34, 0.45, 0.60, 0.78, 0.95, 1.15, 1.40, 1.70, 2.00, 2.30,
             2.55, 2.72]
t_verts, t_faces, t_uv = [], [], []
BARK_V_SPAN = 3.0      # metres of trunk the bark image spans
BARK_U_REPS = 2
for i, z in enumerate(t_heights):
    ax, ay = trunk_axis(z)
    for k in range(TRUNK_SIDES + 1):         # the last column repeats the first one for the seam of the bark
        az = 360.0 * k / TRUNK_SIDES
        r = trunk_radius(z) * ridge(az % 360, z)
        t_verts.append((ax + r * math.cos(math.radians(az)), ay + r * math.sin(math.radians(az)), z))
        t_uv.append((BARK_U_REPS * k / TRUNK_SIDES, (z + 0.05) / BARK_V_SPAN))
W1 = TRUNK_SIDES + 1
for i in range(len(t_heights) - 1):
    for k in range(TRUNK_SIDES):
        a, b, c, d = i * W1 + k, i * W1 + k + 1, (i + 1) * W1 + k + 1, (i + 1) * W1 + k
        t_faces.append((a, b, c, d))
cb = len(t_verts)
t_verts.append((0.0, 0.0, t_heights[0]))
t_uv.append((0.5, 0.0))
ct = len(t_verts)
axt = trunk_axis(t_heights[-1] + 0.03)
t_verts.append((axt[0], axt[1], t_heights[-1] + 0.03))
t_uv.append((0.5, (t_heights[-1] + 0.08) / BARK_V_SPAN))
top0 = (len(t_heights) - 1) * W1
for k in range(TRUNK_SIDES):
    t_faces.append((cb, k + 1, k))
    t_faces.append((ct, top0 + k, top0 + k + 1))

# ---------------------------------------------------------------- fans
GX_IN = env("GX_IN", 0.072)        # the flat grid's step along a fan near the trunk, where the tier above covers it (PP003: 0.042)
GX_OUT = env("GX_OUT", 0.033)      # and towards its end (PP003: 0.0255)
GY = env("GY", 0.031)              # the step across a fan
PALM_GRID = env("PALM_GRID", 1.25)     # a palm's grid step times this (PP003: 1.0, and 1.3 on its far side)
PALM_FLOOR = env("PALM_FLOOR", 0.66)   # a small palm's grid step is its size to the power 0.6, and never under this size
SPRAY_GRID = env("SPRAY_GRID", 1.14)   # a spray fan's grid step as a share of the full step (PP003: 0.80)
SLIM_GRID = env("SLIM_GRID", 0.90)     # a slim end's
TUFT_GRID = env("TUFT_GRID", 0.50)     # a tuft fan's (PP003's top sprays: 0.30)
TUFT_LIGHTER = env("TUFT_LIGHTER", 1.6) # the tuft and the leader are lifted this many times as much as the paint's "lighter"
# Tiers, from the lowest. tipz and reach: height and horizontal distance of the fans' ends. n: fans. w: half width
# of a fan at its widest. lobes: how many round lobes stand along its end, from one side round the tip to the
# other. th0, th1: pitch at the trunk and where the droop is steepest (degrees). lift: how far the end turns back
# up (degrees). hold: the share of its length a fan keeps its first pitch. sag: how far a fan's sides hang below
# its middle, as a factor. low: how far every other fan of the tier ends below tipz (the rest end 0.10 m above
# it, times the tier's size). The ends' heights follow the painted mid-right pine of the approved reference, which
# is a tuft over five tiers with rims near 2.52, 2.08, 1.57, 1.05 and 0.56 m. PP003's crown started at 1.13 m to
# let the figure pass under it; a framing pine has no such need, so its lowest tier comes down as the painted one.
TIERS = [
    dict(name="t1", tipz=0.60, reach=1.02, n=8, w=0.34, lobes=(8, 10), th0=-4, th1=-52, lift=32, hold=0.15, sag=0.8, low=-0.03),
    dict(name="t2", tipz=1.08, reach=0.92, n=7, w=0.32, lobes=(8, 10), th0=-8, th1=-50, lift=32, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t3", tipz=1.58, reach=0.74, n=6, w=0.29, lobes=(7, 9), th0=-10, th1=-50, lift=32, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t4", tipz=2.06, reach=0.54, n=5, w=0.24, lobes=(6, 8), th0=-14, th1=-52, lift=30, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t5", tipz=2.48, reach=0.33, n=5, w=0.172, lobes=(4, 6), th0=-38, th1=-58, lift=28, hold=0.0, sag=1.0, low=-0.05),
]
LIFT_FROM = env("LIFT_FROM", 0.64)  # a bough's end turns back up from this share of its length (PP003: 0.72)
REACH = env("REACH", 0.98)         # every tier's reach times this
LOOSE = env("LOOSE", 0.10)         # no rigid rings: a bough's end stands up to this far (metres, times the root of
#                                    the tier's size) off its tier's line; in the lowest tier upwards only
# Low fans that reach past the cone and lift at their ends: (tier, fan) -> (reach factor, lift in degrees, rise in m)
BREAKERS = {("t1", 2): (1.05, 40, 0.10), ("t1", 7): (1.05, 40, 0.09), ("t2", 3): (1.05, 34, 0.06)}
FIRST_AZ = {"t1": 246, "t2": 276, "t3": 258, "t4": 288, "t5": 250}
XC = env("XC", 0.52)                          # a fan is widest at this share of its length; a round end follows
BETA = env("BETA", 100.0)                       # lobes stand along the end from -BETA to +BETA degrees about its centre
PALM = env("PALM", 0.64)           # the palm fills this share of the end's size; the lobes stand out of it
LOBE_FILL = env("LOBE_FILL", 0.76) # a lobe's width as a share of the distance from lobe to lobe
STAGGER = env("STAGGER", 1.8)      # every other fan of a tier ends higher and shorter: times this (PP003: 1.0). With
#                                    it a tier's ends span more than half the distance to the next tier
RIM_MIN = env("RIM_MIN", 0.33)
RIB_W = env("RIB_W", 0.75)         # a lobe's rib is this share of the lobe's radius wide (PP003: 0.66). The grid is
GROOVE = env("GROOVE", 0.95)       # coarser here, so the ribs are wider and the grooves between them shallower (PP003: 1.0)
PINCH_D = 0.0006                   # the inside distance of an opened vertex: top and underside about a centimetre apart
R_ROOT = 0.06                      # a fan starts this far from the axis, inside the crown's sleeve
COMB = env("COMB", 1.0)            # 1: broad fans end in fingers, with grid lines laid along them (0: PB001's lobes)
PITCH = env("PITCH", 0.11)         # from finger to finger across the flat fan, metres, for a full-size fan
COMB_W = env("COMB_W", 0.88)       # the fingers span this share of the fan's width
PALM_X = env("PALM_X", 0.74)       # the pad ends at this share of the round end
PALM_W = env("PALM_W", 0.95)       # and is this share of the fan wide
RIBX = env("RIBX", 0.5)           # a finger's rib runs this share of the end's length up the pad
SPREAD = env("SPREAD", 0.35)        # the fingers fan out: the end is this share wider than the flat fan
FIN_FILL = env("FIN_FILL", 0.88)   # a finger's width as a share of the pitch
FIN_LINES = env("FIN_LINES", 5)    # grid lines across a finger: 5 (edge, inner, middle, inner, edge) or 4 (no middle)
FIN_IN = env("FIN_IN", 0.50)       # the inner lines stand this share of a finger's radius off its middle
TAPER = env("TAPER", 0.18)         # a finger narrows by this share of its radius over its outer seven tenths
PITCH_VAR = env("PITCH_VAR", 0.20) # a finger's share of the span varies by up to this share either way
GAP_MIN = env("GAP_MIN", 0.014)    # the least gap between two fingers' edges on the flat fan, metres
COARSE_GAP = env("COARSE_GAP", 0.05)  # see comb_for(); below zero: no coarse rows
LEN_LO = env("LEN_LO", 0.86)       # a finger ends at this to LEN_HI times the round end's reach
LEN_HI = env("LEN_HI", 1.05)
LEN_STEP = env("LEN_STEP", 0.06)   # and at least this share of it longer or shorter than its neighbour
FIN_DZ = env("FIN_DZ", 1.5)        # the fingers' ends stand off the pad's surface by a random height times this
PEXP = env("PEXP", 2.0)            # the end's outline: 2 round, more: squarer
WRAP = env("WRAP", 0.70)           # 1: a fan's width lies along a circle about the trunk; less: it opens wider
# Boughs built as a spray of two fans, and boughs that end in a slim fan: (tier, bough). They are spread round
# the tree; the others are single palms.
TWO = {("t1", 1), ("t1", 4), ("t1", 6), ("t2", 0), ("t2", 2), ("t2", 5), ("t3", 1), ("t3", 4), ("t4", 1), ("t4", 3)}
SLIM = {("t1", 0), ("t1", 3), ("t1", 5), ("t2", 1), ("t2", 4), ("t3", 0), ("t3", 3)}
SPRAY_PALM = env("SPRAY_PALM", 0.56)   # a spray fan's palm is smaller, so its lobes stand further out
SPRAY_GAP = env("SPRAY_GAP", 0.125)    # from lobe to lobe along a spray fan's end, metres
SPRAY_SC = 0.60                        # the least thickness scale of a spray fan
SPRAY_SPLAY = env("SPRAY_SPLAY", 38.0) # its outermost lobes stand this many degrees off its axis (a palm's: 58)
SLIM_W = env("SLIM_W", 0.32)           # a slim end's half width as a share of the bough's
SLIM_LIGHTER = env("SLIM_LIGHTER", 1.6) # a slim end is lifted this many times as much as the paint's "lighter"
SLIM_PALM = 0.62                       # its palm's share
SLIM_FROM = env("SLIM_FROM", 0.58)     # it starts at this share of the bough's line, inside the broad fan
SLIM_FINGER = env("SLIM_FINGER", 0.36) # a finger's radius as a share of the slim end's half width
SLIM_MAIN_W = 0.78                     # the broad fan under it: half width as a share of the bough's
SLIM_MAIN_SHARE = (0.80, 0.86)         # and where along the bough's line it ends
SLIM_RISE = env("SLIM_RISE", 0.045)    # the slim fan lies this far above the bough's line, metres: on the broad fan
# Hooked ends: (tier, bough) -> (pitch of the very end above level in degrees, where along the bough the turn
# starts, reach factor, rise of the end in metres)
HOOKS = {("t1", 1): (48, 0.70, 1.03, 0.05), ("t1", 4): (46, 0.70, 1.04, 0.06), ("t1", 6): (50, 0.70, 1.02, 0.04),
         ("t2", 2): (46, 0.70, 1.04, 0.05), ("t2", 5): (44, 0.70, 1.04, 0.05), ("t3", 1): (44, 0.70, 1.05, 0.04),
         ("t3", 4): (46, 0.70, 1.04, 0.04)}
# The tuft: small fans that leave the pointed leader steeply and flare at their ends, a bell. Direction, height
# and reach of the end, half width, lobes. Pitch at the leader, where the droop is steepest, how far the end
# turns back up (degrees) and from which share of the length.
TUFT = [dict(az=a, tipz=z, reach=r, w=w, lobes=n)
        for a, z, r, w, n in ((262.0, 2.700, 0.160, 0.088, 4), (336.0, 2.715, 0.150, 0.084, 4), (50.0, 2.725, 0.145, 0.082, 3),
                              (120.0, 2.720, 0.150, 0.084, 4), (192.0, 2.705, 0.158, 0.088, 4))]
TUFT_PITCH = dict(th0=-70, th1=-60, lift=40, lift_from=0.45)
TUFT_SPLAY = 26.0
TUFT_BETA = 80.0
TUFT_AXIS_Z = 2.80                 # the tuft's fans stand round the leader's axis at this height (the trunk leans)


def spine(reach, tipz, th0, th1, lift, hold, lift_from=0.72):
    """a fan's middle line in its vertical plane: length along it, horizontal distance, height (arrays)"""
    n = 240
    u = np.linspace(0.0, 1.0, n)
    th = np.radians(th0 + (th1 - th0) * S((u - hold) / (0.62 - 0.2 * hold)) + lift * S((u - lift_from) / (1.0 - lift_from)))
    cr = np.concatenate(([0.0], np.cumsum(0.5 * (np.cos(th[1:]) + np.cos(th[:-1])) / (n - 1))))
    cz = np.concatenate(([0.0], np.cumsum(0.5 * (np.sin(th[1:]) + np.sin(th[:-1])) / (n - 1))))
    Lt = (reach - R_ROOT) / cr[-1]                # the length that brings the end to the reach
    # straight runs before the root and past the end, for the grid's margins
    x = np.concatenate(([-0.08], u * Lt, [Lt * 1.25]))
    r = np.concatenate(([R_ROOT - 0.08 * math.cos(th[0])], R_ROOT + cr * Lt, [reach + 0.25 * Lt * math.cos(th[-1])]))
    z = np.concatenate(([-0.08 * math.sin(th[0])], cz * Lt, [cz[-1] * Lt + 0.25 * Lt * math.sin(th[-1])]))
    return x, r, z + (tipz - cz[-1] * Lt), Lt


def cut_spine(sx, sr, sz, Lt, share):
    """the same line cut at a share of its length, with a straight run past the new end"""
    L2 = share * Lt
    xs = np.linspace(0.0, L2, 200)
    r, z = np.interp(xs, sx, sr), np.interp(xs, sx, sz)
    dr, dz = r[-1] - r[-2], z[-1] - z[-2]
    n = math.hypot(dr, dz)
    x = np.concatenate(([sx[0]], xs, [L2 * 1.25]))
    r = np.concatenate(([sr[0]], r, [r[-1] + 0.25 * L2 * dr / n]))
    z = np.concatenate(([sz[0]], z, [z[-1] + 0.25 * L2 * dz / n]))
    return x, r, z, L2


def tail_spine(sx, sr, sz, Lt, share0):
    """the same line from a share of its length to its end, with straight runs before and past it"""
    L0 = share0 * Lt
    L2 = Lt - L0
    xs = np.linspace(L0, Lt, 200)
    r, z = np.interp(xs, sx, sr), np.interp(xs, sx, sz)
    d0, d1 = (r[1] - r[0], z[1] - z[0]), (r[-1] - r[-2], z[-1] - z[-2])
    n0, n1 = math.hypot(*d0), math.hypot(*d1)
    x = np.concatenate(([-0.08], xs - L0, [L2 * 1.25]))
    r = np.concatenate(([r[0] - 0.08 * d0[0] / n0], r, [r[-1] + 0.25 * L2 * d1[0] / n1]))
    z = np.concatenate(([z[0] - 0.08 * d0[1] / n0], z, [z[-1] + 0.25 * L2 * d1[1] / n1]))
    return x, r, z, L2


def volume(v, t):
    return float(np.einsum("ij,ij->i", v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)


def smax(a, b, k):
    return 0.5 * (a + b + np.sqrt((a - b) ** 2 + k * k))


def fan(P):
    """one fan: vertices, triangles, and per vertex (place along the fan 0 to 1, tip share 0 to 1, how much lighter)"""
    Lt, wm, lobes, sc = P["Lt"], P["w"], P["lobes"], P["scale"]
    palm = P.get("palm", PALM)
    comb = P.get("comb", False)
    palm_x, palm_w = (PALM_X, PALM_W) if comb else (palm, palm)
    lighter = P.get("lighter", 0.0)
    gs = P.get("grid") or max(sc, 0.55)          # the grid's step as a share of the full step
    xc = P["xc"]                                 # the fan is widest here; from here on its edge is a round end
    Rx = Lt - xc
    w0 = 0.34 * wm
    kweb = 0.022 * sc

    def dist(X, Y):
        """inside distance of the flat outline (positive inside), a ridge field 0 to 1, a height offset, a tip share"""
        Yc = Y - P["skew"] * X
        wx = palm_w * (w0 + (wm - w0) * S(X / xc))
        q = np.sqrt((np.maximum(X - xc, 0.0) / (palm_x * Rx)) ** 2 + (Yc / (palm_w * wm)) ** 2)
        D = np.minimum(np.minimum(wx - np.abs(Yc), (1.0 - q) * min(palm_x * Rx, palm_w * wm)), X + 0.03)
        rid = np.exp(-(Yc / (0.070 * sc + 0.012)) ** 2) * S((0.92 * Lt - X) / (0.25 * Lt))     # the middle rib
        num = np.zeros_like(X)
        den = np.full_like(X, 1e-6)
        tipw = np.zeros_like(X)
        ridge = np.zeros_like(X)
        fing = np.zeros_like(X)
        pad_d = D.copy()
        for t in lobes:
            ax, ay, bx, by = t["a"][0], t["a"][1], t["b"][0], t["b"][1]
            vx, vy = bx - ax, by - ay
            tt = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy), 0.0, 1.0)
            d = np.hypot(X - (ax + tt * vx), Y - (ay + tt * vy))
            r_eff = t["r"] * (1.0 - TAPER * S((tt - 0.30) / 0.70)) if comb else t["r"]
            D = smax(D, r_eff - d, kweb)
            if "ra" in t:                        # the rib runs further up the pad than the finger
                rx_, ry_ = bx - t["ra"][0], by - t["ra"][1]
                tr = np.clip(((X - t["ra"][0]) * rx_ + (Y - t["ra"][1]) * ry_) / (rx_ * rx_ + ry_ * ry_), 0.0, 1.0)
                dr_ = np.hypot(X - (t["ra"][0] + tr * rx_), Y - (t["ra"][1] + tr * ry_))
                rid = np.maximum(rid, np.exp(-(dr_ / (RIB_W * t["r"] + 0.006)) ** 2) * S(tr / 0.35))
            rid = np.maximum(rid, np.exp(-(d / (RIB_W * t["r"] + 0.006)) ** 2))     # a rib along every lobe
            wgt = np.exp(-(d / (0.9 * t["r"] + 0.008)) ** 2)
            num += wgt * t["dz"] * S(tt)
            den += wgt
            tipw = np.maximum(tipw, wgt * S((tt - 0.25) / 0.6))
            if comb:
                ridge = np.maximum(ridge, np.clip((1.0 - (d / r_eff) ** 2) / 0.78, 0.0, 1.0))
                fing = np.maximum(fing, (d < 1.25 * t["r"]) * 1.0)
        if comb:
            # on the pad the fingers fade in over a few centimetres from its edge
            fing = fing * (1.0 - S(pad_d / 0.035))
            dist.extra = (ridge, fing, rid)
        return D, rid, num / den, tipw

    gy = GY * gs
    xs = [-0.045]
    while xs[-1] < 1.06 * Lt + 0.09:
        k = float(S(np.array((xs[-1] - 0.38 * Lt) / (0.24 * Lt))))
        xs.append(xs[-1] + (GX_IN + (GX_OUT - GX_IN) * k) * gs)
    xs = np.array(xs)
    ny = int(math.ceil((1.08 * wm + 0.09) / gy))
    ys = np.arange(-ny, ny + 1) * gy
    if P.get("ys") is not None:
        ys = np.array(P["ys"])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    # a vertex counts as inside from a third of a grid step inwards; nearer ones go onto the outline with the rim,
    # so that no vertex of the top stands a hair inside the edge, where the fillet is steepest
    inside = dist(X, Y)[0] > RIM_MIN * min(gy, GX_OUT * gs)
    near = np.zeros_like(inside)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di or dj:
                sh = np.zeros_like(inside)
                a0, a1 = max(0, di), inside.shape[0] + min(0, di)
                b0, b1 = max(0, dj), inside.shape[1] + min(0, dj)
                sh[a0:a1, b0:b1] = inside[a0 - di:a1 - di, b0 - dj:b1 - dj]
                near |= sh
    rim = near & ~inside
    Xr, Yr = X[rim].copy(), Y[rim].copy()        # rim vertices move onto the outline, along the field's gradient
    e, lim = 0.002, 1.3 * max(gy, GX_IN)
    for _ in range(4):
        d0 = dist(Xr, Yr)[0]
        gx = (dist(Xr + e, Yr)[0] - dist(Xr - e, Yr)[0]) / (2 * e)
        gyy = (dist(Xr, Yr + e)[0] - dist(Xr, Yr - e)[0]) / (2 * e)
        g2 = np.maximum(gx * gx + gyy * gyy, 1e-4)
        step = -d0 / g2
        mv = np.hypot(gx * step, gyy * step)
        step = step * np.minimum(1.0, lim / np.maximum(mv, 1e-9))
        Xr += gx * step
        Yr += gyy * step
    X = X.copy()
    Y = Y.copy()
    X[rim], Y[rim] = Xr, Yr
    D, rid, tipdz, tipw = dist(X, Y)
    ridge_a, fing_a, rid_a = dist.extra if comb else (np.zeros_like(X), np.zeros_like(X), np.zeros_like(X))
    comb_f = 1.0 if comb else 0.0
    # The sheet is the cells with four usable corners of which one at least lies inside. A rim vertex on the edge
    # of the sheet is a seam: top and underside meet in it. A rim vertex with sheet all round it stands in the
    # notch between two lobes: there top and underside stay apart, as a thin web.
    valid = inside | rim
    cells = (valid[:-1, :-1] & valid[1:, :-1] & valid[1:, 1:] & valid[:-1, 1:]
             & (inside[:-1, :-1] | inside[1:, :-1] | inside[1:, 1:] | inside[:-1, 1:]))
    corners = ((slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(1, None), slice(1, None)),
               (slice(None, -1), slice(1, None)))
    round_v = np.zeros(X.shape, dtype=int)
    for a, b in corners:
        round_v[a, b] += cells
    seam = rim & (round_v < 4)
    web = rim & (round_v == 4)
    # An edge with sheet on both sides whose two ends are both seams would pinch top and underside together along
    # it (a hole in the sheet one grid step from a notch does this). One end of such an edge is opened: top and
    # underside stay about a centimetre apart there, and a low wall along the sheet's edge closes the gap.
    cpad = np.zeros((X.shape[0] + 1, X.shape[1] + 1), dtype=bool)
    cpad[1:-1, 1:-1] = cells
    c00, c10, c01, c11 = cpad[:-1, :-1], cpad[1:, :-1], cpad[:-1, 1:], cpad[1:, 1:]
    bow = (c00 & c11 & ~c10 & ~c01) | (c10 & c01 & ~c00 & ~c11)      # two cells meet corner to corner here
    opened = np.zeros(X.shape, dtype=bool)
    pinched = [((i, j + 1), (i + 1, j + 1)) for i, j in np.argwhere(cells[:, :-1] & cells[:, 1:] & seam[:-1, 1:-1] & seam[1:, 1:-1])]
    pinched += [((i + 1, j), (i + 1, j + 1)) for i, j in np.argwhere(cells[:-1, :] & cells[1:, :] & seam[1:-1, :-1] & seam[1:-1, 1:])]
    for a, b in pinched:
        if seam[a] and seam[b]:
            c = b if bow[a] else a
            assert not bow[c], "a pinched edge between two vertices where cells meet corner to corner"
            seam[c] = False
            opened[c] = True
    D = np.where(seam, 0.0, np.where(web, RIM_MIN * min(gy, GX_OUT * gs), np.where(opened, PINCH_D, np.maximum(D, 0.0))))

    along = S((X - 0.45 * Lt) / (0.55 * Lt))
    t_top = (0.078 + (0.046 - 0.078) * along) * sc
    t_bot = (0.042 + (0.028 - 0.042) * along) * sc
    fil = lambda q: np.sqrt(np.clip(1.0 - (1.0 - np.clip(q, 0.0, 1.0)) ** 2, 0.0, 1.0))
    groove = GROOVE * (0.22 + 0.36 * S((X - 0.25 * Lt) / (0.40 * Lt)))      # grooves between the ridges deepen outwards
    h_top = t_top * (1.0 - groove * (1.0 - rid)) * fil(D / (0.050 * sc)) + 0.10 * np.clip(D, 0, 0.16) * sc
    h_bot = t_bot * fil(D / (0.036 * sc))

    sx, sr, sz = P["spine"]
    c_sag, roll, az = P["sag"], P["roll"], P["az"]
    c0 = P.get("centre", (0.0, 0.0))          # the axis the fan stands round

    def mid(X, Y):
        r = np.interp(X, sx, sr)
        z = np.interp(X, sx, sz)
        edge = S(X / (0.45 * Lt))
        Yw = Y * (1.0 + SPREAD * S((X - xc) / Rx)) if comb else Y
        phi = az + WRAP * Yw / np.maximum(r, 0.30)
        zz = z - c_sag * Y * Y * edge + roll * Y * edge + dist(X, Y)[2]
        return np.stack([c0[0] + r * np.cos(phi), c0[1] + r * np.sin(phi), zz], axis=-1)

    M = mid(X, Y)
    e = 0.003
    N = np.cross((mid(X + e, Y) - mid(X - e, Y)) / (2 * e), (mid(X, Y + e) - mid(X, Y - e)) / (2 * e))
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    N = np.where((N[..., 2:3] < 0), -N, N)
    top = M + N * h_top[..., None]
    bot = M - N * h_bot[..., None]

    idx_top = -np.ones(X.shape, dtype=np.int64)
    idx_bot = -np.ones(X.shape, dtype=np.int64)
    order = np.argwhere(valid)
    verts, attr = [], []
    place = np.clip(X / Lt, 0.0, 1.0)
    if comb:
        place = np.clip(X / (xc + env("PLACE_X", 0.80) * Rx), 0.0, 1.0)
    for (i, j) in order:
        idx_top[i, j] = len(verts)
        verts.append(top[i, j])
        attr.append((place[i, j], tipw[i, j], lighter, ridge_a[i, j], fing_a[i, j], rid_a[i, j], comb_f))
    for (i, j) in order:
        if seam[i, j]:
            idx_bot[i, j] = idx_top[i, j]
        else:
            idx_bot[i, j] = len(verts)
            verts.append(bot[i, j])
            attr.append((place[i, j], tipw[i, j], lighter, ridge_a[i, j], fing_a[i, j], rid_a[i, j], comb_f))
    ni, nj = X.shape
    mg = P.get("merge")
    if mg is not None:
        keep_l, xfrom = mg
        for i in range(ni):
            last = -1
            for j in range(nj):
                if (not keep_l[j]) and xs[i] < xfrom[j] and inside[i, j] and last >= 0 and inside[i, last]:
                    idx_top[i, j], idx_bot[i, j] = idx_top[i, last], idx_bot[i, last]
                else:
                    last = j
    tris = []
    core = inside
    for i in range(ni - 1):
        for j in range(nj - 1):
            cs = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            if not cells[i, j]:
                continue
            k = [bool(core[c]) for c in cs]
            # the diagonal is the one that leaves no triangle with all three corners on the rim, where one exists
            if (k[0] or k[2]) and not (k[1] or k[3]):
                split = ((0, 1, 2), (0, 2, 3))
            elif (k[1] or k[3]) and not (k[0] or k[2]):
                split = ((0, 1, 3), (1, 2, 3))
            else:
                split = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 == 0 else ((0, 1, 3), (1, 2, 3))
            if split[0] == (0, 1, 2) and seam[cs[0]] and seam[cs[2]]:       # a diagonal between two seam vertices pinches too
                split = ((0, 1, 3), (1, 2, 3))
            elif split[0] == (0, 1, 3) and seam[cs[1]] and seam[cs[3]]:
                split = ((0, 1, 2), (0, 2, 3))
            for q in split:
                a, b, c = (idx_top[cs[c_]] for c_ in q)
                tris.append((a, b, c))
                a, b, c = (idx_bot[cs[c_]] for c_ in q)
                tris.append((a, c, b))
            # a wall along each side of the cell that is the sheet's edge and has an opened end
            for a_, b_, (ci, cj) in ((0, 1, (i, j - 1)), (1, 2, (i + 1, j)), (2, 3, (i, j + 1)), (3, 0, (i - 1, j))):
                if 0 <= ci < ni - 1 and 0 <= cj < nj - 1 and cells[ci, cj]:
                    continue
                at, bt, ab, bb = idx_top[cs[a_]], idx_top[cs[b_]], idx_bot[cs[a_]], idx_bot[cs[b_]]
                if at != ab:
                    tris.append((bt, at, ab))
                if bt != bb:
                    tris.append((bt, ab, bb))
    verts, tris, attr = np.array(verts), np.array(tris, dtype=np.int64), np.array(attr)
    tris = tris[(tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 0] != tris[:, 2])]   # merged cells
    used = np.zeros(len(verts), dtype=bool)          # rim vertices that no triangle kept are left out
    used[tris.ravel()] = True
    renum = np.cumsum(used) - 1
    return verts[used], renum[tris], attr[used]


fans, fan_rows = [], []


def end_arc(Lt, w, beta=BETA):
    xc = XC * Lt
    Rx = Lt - xc
    arc = [(xc + Rx * math.cos(math.radians(b)), w * math.sin(math.radians(b))) for b in np.linspace(-beta, beta, 81)]
    return xc, Rx, sum(math.dist(arc[i], arc[i + 1]) for i in range(80))


def lobes_for(Lt, w, nlobe, sc, r_, splay=None, beta=BETA):
    """the lobes along a fan's round end"""
    if splay is None:
        splay = env("SPLAY", 58.0)
    nlobe = max(3, int(round(nlobe * env("LOBES_K", 1.0))))
    xc, Rx, arc = end_arc(Lt, w, beta)
    gap = arc / nlobe                                                                 # from lobe to lobe along the end
    lobes = []
    for i in range(nlobe):
        be = math.radians(-beta + 2 * beta * (i + 0.5 + r_.uniform(-0.18, 0.18)) / nlobe)
        out = r_.uniform(0.90, 1.05)
        bx, by = xc + Rx * out * math.cos(be), w * out * math.sin(be)
        phi = math.copysign(math.radians(splay) * abs(math.sin(be)) ** 0.8, be)   # a lobe's direction off the fan's axis
        ll = env("LOBE_LEN", 1.0) * (0.30 * Lt if abs(math.sin(phi)) < 0.2 else min(abs(by) / abs(math.sin(phi)), 0.34 * Lt))
        lobes.append(dict(a=(bx - ll * math.cos(phi), by - ll * math.sin(phi)), b=(bx, by),
                          r=max(0.020, LOBE_FILL * 0.5 * gap * r_.uniform(0.92, 1.08)), dz=r_.uniform(-0.028, 0.018) * sc))
    return xc, lobes


def comb_for(Lt, w, sc, r_):
    """fingers along a fan's round end, and the grid lines across the fan that carry them. The fingers stand at
    uneven distances, are of uneven width and length, and taper to a round tip: five grid lines run along each
    finger (edge, inner, middle, inner, edge), and the middle one closes the tip"""
    xc = XC * Lt
    Rx = Lt - xc
    pitch0 = PITCH * max(sc, 0.5) ** 0.5
    span = 2 * w * COMB_W
    n = max(3, int(round(span / pitch0)))
    share = [r_.uniform(1.0 - PITCH_VAR, 1.0 + PITCH_VAR) for _ in range(n)]
    ps = [span * s / sum(share) for s in share]                  # each finger's own share of the span
    yc = [-span / 2 + sum(ps[:i]) + ps[i] / 2 for i in range(n)]
    rs = [FIN_FILL * 0.5 * p * r_.uniform(0.92, 1.04) for p in ps]
    for i in range(n - 1):                                       # neighbours keep a gap of at least GAP_MIN
        room = yc[i + 1] - yc[i] - GAP_MIN
        if rs[i] + rs[i + 1] > room:
            k = room / (rs[i] + rs[i + 1])
            rs[i], rs[i + 1] = rs[i] * k, rs[i + 1] * k
    outs = []
    for i in range(n):                                           # neighbours end at different lengths
        o = r_.uniform(LEN_LO, LEN_HI)
        if outs and abs(o - outs[-1]) < LEN_STEP:
            o = outs[-1] - LEN_STEP if outs[-1] - LEN_STEP >= LEN_LO else outs[-1] + LEN_STEP
        outs.append(o)
    lobes, lines, keep, xfrom = [], [], [], []
    for f, (y, r, out) in enumerate(zip(yc, rs, outs)):
        s = abs(y) / w
        shape = (1.0 - s ** PEXP) ** (1.0 / PEXP)
        bx = xc + Rx * shape * out
        xp = xc + PALM_X * Rx * math.sqrt(max(0.0, 1.0 - (y / (PALM_W * w)) ** 2))       # the pad ends here
        vis = max(bx - xp, 0.03)
        lobes.append(dict(a=(xp - 0.35 * vis - 0.02, y), b=(bx, y), ra=(xp - RIBX * Rx, y), r=r,
                          dz=FIN_DZ * r_.uniform(-0.030, 0.016) * sc))
        e = r + 0.004
        new = [y - e, y - FIN_IN * r, y + FIN_IN * r, y + e] if FIN_LINES < 5 \
            else [y - e, y - FIN_IN * r, y, y + FIN_IN * r, y + e]
        # Near the trunk a pad needs no finger lines: there a finger's left edge and inner lines join the line to
        # their left (the right edge of the finger before it), from COARSE_GAP short of where the finger or its
        # rib begins inwards. Every finger's right edge, the first finger's left edge and the side lines stay.
        x0 = min(lobes[-1]["a"][0], lobes[-1]["ra"][0]) - COARSE_GAP
        lines += new
        keep += [f == 0] + [False] * (len(new) - 2) + [True]
        xfrom += [min(x0, xfrom_prev) if f else -1.0] + [x0] * (len(new) - 2) + [-1.0]
        xfrom_prev = x0
    assert all(b > a for a, b in zip(lines, lines[1:])), "grid lines out of order"
    side = max(PALM_W * w, lines[-1]) + 0.022
    ys = [-side - 0.03, -side] + lines + [side, side + 0.03]
    keep = [True, True] + keep + [True, True]
    xfrom = [-1.0, -1.0] + xfrom + [-1.0, -1.0]
    return xc, lobes, ys, (np.array(keep) | (COARSE_GAP < 0), np.array(xfrom))


def slim_lobes(Lt, ws, sc, r_):
    """a slim end's three fingers: the middle one ends the bough, one on each side stands a little back and off the axis"""
    r0 = SLIM_FINGER * ws * r_.uniform(0.96, 1.06)
    ll = min(0.20, 0.45 * Lt)
    lobes = [dict(a=(Lt - ll, 0.0), b=(Lt, 0.0), r=r0, dz=0.0)]
    for sgn in (1.0, -1.0):
        back = r_.uniform(0.045, 0.085)
        phi = sgn * math.radians(r_.uniform(15, 24))
        bx, by = Lt - back, sgn * 0.68 * ws
        lobes.append(dict(a=(bx - ll * math.cos(phi), by - ll * math.sin(phi)), b=(bx, by), r=r0 * r_.uniform(0.86, 0.96),
                          dz=r_.uniform(-0.020, 0.006) * sc))
    return XC * Lt, lobes


def add_fan(row, P):
    v, t, a = fan(P)
    fans.append((v, t, a))
    sx, sr, sz = P["spine"]
    row.update({"azimuth_deg": round(math.degrees(P["az"]) % 360, 1), "attach_m": round(float(np.interp(0.0, sx, sz)), 3),
                "reach_m": round(float(np.interp(P["Lt"], sx, sr)), 3), "tip_height_m": round(float(np.interp(P["Lt"], sx, sz)), 3),
                "length_m": round(P["Lt"], 3), "half_width_m": round(P["w"], 3), "lobes": len(P["lobes"]),
                "lobe_radius_m": round(float(np.mean([q["r"] for q in P["lobes"]])), 3), "triangles": int(len(t))})
    fan_rows.append(row)


hook_rows = []
r_loose = random.Random(1000 * SEED + 311)
for ti, T in enumerate(TIERS):
    n = T["n"]
    for k in range(n):
        az = FIRST_AZ[T["name"]] + 360.0 * k / n + rng.uniform(-0.20, 0.20) * 360.0 / n
        size = T["reach"] / 1.03
        odd = (k % 2 == 1) and not (n % 2 == 1 and k == n - 1)      # in a tier of odd count the last fan stays low
        loose = r_loose.uniform(0.0 if ti == 0 else -1.0, 1.0) * LOOSE * size ** 0.5
        tipz = T["tipz"] + rng.uniform(-0.05, 0.05) * size ** 0.5 + STAGGER * (0.10 if odd else T["low"]) * size + loose
        reach = T["reach"] * REACH * rng.uniform(0.95, 1.05) * (1.0 - STAGGER * (0.08 if odd else -0.03)) * r_loose.uniform(0.96, 1.04)
        lift = T["lift"] + rng.uniform(-6, 9)
        th1 = T["th1"] + rng.uniform(-7, 7)
        lift_from = LIFT_FROM
        brk = BREAKERS.get((T["name"], k))
        if brk:
            reach, lift, tipz = T["reach"] * REACH * brk[0], brk[1], T["tipz"] + brk[2]
            th1 = T["th1"] + 12
        hook = HOOKS.get((T["name"], k))
        if hook:                                  # the end turns up past level
            plain = spine(reach, tipz, T["th0"], th1, lift, T["hold"], lift_from)       # the bough without its hook
            lift, lift_from = hook[0] - th1, hook[1]
            reach, tipz = reach * hook[2], tipz + hook[3]
        w = T["w"] * rng.uniform(0.90, 1.08)
        nlobe = rng.randint(*T["lobes"])
        sx, sr, sz, Lt = spine(reach, tipz, T["th0"], th1, lift, T["hold"], lift_from)
        if hook:
            # A line that turns up at its end and ends at the same height hangs lower along its middle. It is
            # raised until it is nowhere lower than the bough without its hook, from 0.30 m from the axis to 0.90
            # of that bough's reach, so that a hook does not lower the crown's underside.
            rr = np.linspace(0.30, 0.90 * float(plain[1][-2]), 60)
            raised = max(0.0, float(np.max(np.interp(rr, plain[1], plain[2]) - np.interp(rr, sr, sz))))
            sz = sz + raised
            hook_rows.append({"tier": T["name"], "bough": k, "end_pitch_deg": hook[0], "turn_from_share": hook[1],
                              "reach_factor": hook[2], "rise_m": hook[3], "raised_m": round(raised, 3),
                              "end_height_m": round(float(np.interp(Lt, sx, sz)), 3),
                              "end_height_without_hook_m": round(float(np.interp(plain[3], plain[0], plain[2])), 3)})
        sc = max(0.42, min(1.0, w / 0.34))
        xc, lobes = lobes_for(Lt, w, nlobe, sc, rng)
        ys_c, mg_c = None, None
        if COMB:
            xc, lobes, ys_c, mg_c = comb_for(Lt, w, sc, random.Random(1000 * SEED + 53 * ti + k + 71))
        sag, roll, skew = rng.uniform(0.09, 0.12) * T["sag"], rng.uniform(-0.10, 0.10), rng.uniform(-0.05, 0.05)
        key_ = (T["name"], k)
        kind = "two" if key_ in TWO else "slim" if key_ in SLIM else "palm"
        base = {"tier": T["name"], "bough": k, "bough_kind": kind, "lifted": bool(brk), "hooked": bool(hook)}
        if kind == "palm":
            add_fan(dict(base, kind="palm"),
                    dict(tier=T["name"], az=math.radians(az), Lt=Lt, xc=xc, w=w, lobes=lobes, scale=sc, spine=(sx, sr, sz),
                         sag=sag * sc / (w * w), roll=roll, skew=0.0 if COMB else skew, grid=max(sc, PALM_FLOOR) ** 0.6 * PALM_GRID,
                         comb=bool(COMB), ys=ys_c, merge=mg_c))
            continue
        # a spray: the fans share the bough's line; a shorter one is that line cut short
        r2 = random.Random(1000 * SEED + 37 * ti + k + 5)
        side = 1.0 if r2.random() < 0.5 else -1.0
        low = ti > 0                              # the lowest tier keeps its underside on the bough's line
        if kind == "two":
            plan = [("spray fan", side * 0.28, 1.0, r2.uniform(0.56, 0.60), 0.0),
                    ("spray fan", -side * r2.uniform(0.46, 0.54), r2.uniform(0.82, 0.90), r2.uniform(0.48, 0.54), -0.025 if low else 0.0)]
        else:
            # a slim end: a narrow fan of three fingers on the last part of the bough's line, painted lighter, over a
            # broad fan that ends short
            plan = [("slim end", side * 0.06, 1.0, SLIM_W, SLIM_RISE),
                    ("spray fan", -side * r2.uniform(0.16, 0.24), r2.uniform(*SLIM_MAIN_SHARE), SLIM_MAIN_W, -0.012 if low else 0.0)]
        for si, (fkind, off, share, wf, dz) in enumerate(plan):
            ws = w * wf
            if fkind == "slim end":
                x2, rr2, z2, L2 = tail_spine(sx, sr, sz, Lt, SLIM_FROM)
            else:
                x2, rr2, z2, L2 = (sx, sr, sz, Lt) if share > 0.999 else cut_spine(sx, sr, sz, Lt, share)
            azs = az + math.degrees(off * w / max(float(np.interp(L2, x2, rr2)), 0.30))
            scs = max(SPRAY_SC, min(1.0, ws / 0.34))
            if fkind == "slim end":
                xcs, lobes_s = slim_lobes(L2, ws, scs, r2)
                grid, palm, lighter = SLIM_GRID, SLIM_PALM, SLIM_LIGHTER
            else:
                nl = max(4, int(round(end_arc(L2, ws)[2] / SPRAY_GAP)))
                xcs, lobes_s = lobes_for(L2, ws, nl, scs, r2, SPRAY_SPLAY)
                grid, palm, lighter = SPRAY_GRID, SPRAY_PALM, 0.0
                ys_s, mg_s = None, None
                if COMB:
                    xcs, lobes_s, ys_s, mg_s = comb_for(L2, ws, scs, random.Random(1000 * SEED + 53 * ti + k + 7 * si + 113))
            add_fan(dict(base, kind=fkind, fan_of_bough=si, share_of_bough_length=round(share, 3),
                         hooked=bool(hook) and si == 0),
                    dict(tier=T["name"], az=math.radians(azs), Lt=L2, xc=xcs, w=ws, lobes=lobes_s, scale=scs,
                         spine=(x2, rr2, z2 + dz), sag=r2.uniform(0.09, 0.12) * T["sag"] * scs / (ws * ws),
                         roll=roll + r2.uniform(-0.06, 0.06), skew=r2.uniform(-0.04, 0.04) if not (COMB and fkind != "slim end") else 0.0,
                         grid=grid, palm=palm, lighter=lighter, comb=bool(COMB) and fkind != "slim end",
                         ys=ys_s if fkind != "slim end" else None, merge=mg_s if fkind != "slim end" else None))

r3 = random.Random(1000 * SEED + 977)
for k, Q in enumerate(TUFT):                     # the bell at the top
    sx, sr, sz, Lt = spine(Q["reach"], Q["tipz"], TUFT_PITCH["th0"], TUFT_PITCH["th1"], TUFT_PITCH["lift"], 0.0, TUFT_PITCH["lift_from"])
    sc = max(0.42, min(1.0, Q["w"] / 0.34))
    xc, lobes = lobes_for(Lt, Q["w"], Q["lobes"], sc, r3, TUFT_SPLAY, TUFT_BETA)
    add_fan({"tier": "tuft", "bough": k, "bough_kind": "tuft", "lifted": False, "hooked": False, "kind": "tuft fan"},
            dict(tier="tuft", az=math.radians(Q["az"]), Lt=Lt, xc=xc, w=Q["w"], lobes=lobes, scale=sc, spine=(sx, sr, sz),
                 sag=r3.uniform(0.09, 0.12) * sc / (Q["w"] * Q["w"]), roll=r3.uniform(-0.05, 0.05), skew=r3.uniform(-0.04, 0.04),
                 grid=TUFT_GRID, lighter=TUFT_LIGHTER, centre=trunk_axis(TUFT_AXIS_Z)))

# ---------------------------------------------------------------- liners, sleeve and leader
# Under every tier a dark cone closes the gaps between its fans, so that a gap shows deep green and not the
# ground behind the tree. A dark sleeve hides the trunk inside the crown, and a pointed leader ends the top.
L_SIDES = 12


def lathe(profile, sides, lump=0.0):
    """a closed profile of (radius, height) turned about the trunk's axis, as a shell that faces outwards"""
    vs, ts = [], []
    m = len(profile)
    for i, (r, z) in enumerate(profile):
        ax, ay = trunk_axis(z)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            rr = max(r, 0.0) * (1.0 + lump * math.sin(3 * a + 1.7 * i) + 0.6 * lump * math.sin(5 * a - 0.9 * i))
            vs.append((ax + rr * math.cos(a), ay + rr * math.sin(a), z))
    for i in range(m):
        j = (i + 1) % m
        if profile[i][0] <= 1e-6 and profile[j][0] <= 1e-6:
            continue
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            c, d = j * sides + (k + 1) % sides, j * sides + k
            if profile[i][0] > 1e-6:
                ts.append((a, b, c))
            if profile[j][0] > 1e-6:
                ts.append((a, c, d))
    vs, ts = np.array(vs), np.array(ts, dtype=np.int64)
    if volume(vs, ts) < 0.0:                      # the profile ran the other way round
        ts = ts[:, ::-1].copy()
    return vs, ts


liners, liner_rows = [], []
for T in TIERS:
    sx, sr, sz, Lt = spine(T["reach"] * REACH, T["tipz"], T["th0"], T["th1"], T["lift"], T["hold"])
    sc = max(0.42, min(1.0, T["w"] / 0.34))
    r_out = 0.56 * T["reach"] * REACH
    rs = np.linspace(R_ROOT, r_out, 7)
    zs = np.interp(rs, sr, sz)
    top = [(float(r), float(z) - 0.085 * sc) for r, z in zip(rs, zs)]
    bot = [(float(r), float(z) - 0.135 * sc) for r, z in zip(rs, zs)]
    prof = [(0.0, top[0][1])] + top + bot[::-1] + [(0.0, bot[0][1])]
    v, t = lathe(prof, L_SIDES, 0.04)
    liners.append((v, t))
    liner_rows.append({"tier": T["name"], "outer_radius_m": round(r_out, 3), "top_at_trunk_m": round(top[0][1], 3),
                       "top_at_edge_m": round(top[-1][1], 3)})
SLEEVE_Z0 = liner_rows[0]["top_at_trunk_m"] - 0.16
SLEEVE = [(SLEEVE_Z0, -0.012), (SLEEVE_Z0 + 0.05, 0.030), (1.50, 0.032), (1.80, 0.034), (2.20, 0.038), (2.45, 0.044), (2.58, 0.052)]
LEADER = [(2.66, 0.062), (2.76, 0.060), (2.83, 0.052), (2.88, 0.038), (2.92, 0.022), (2.944, 0.007)]      # pointed
LEADER_FROM = 2.62
sprof = [(0.0, SLEEVE_Z0)] + [(trunk_radius(z) + d, z) for z, d in SLEEVE] + [(r, z) for z, r in LEADER] + [(0.0, 2.95)]
sleeve_v, sleeve_t = lathe(sprof, L_SIDES, 0.03)

# ---------------------------------------------------------------- assemble the crown
dark = lambda v: np.concatenate([np.full((len(v), 1), 0.15), np.zeros((len(v), 6))], axis=1)
parts = fans + [(v, t, dark(v)) for v, t in liners] + [(sleeve_v, sleeve_t, dark(sleeve_v))]
off, V, Tt, A, part_id = 0, [], [], [], []
for pi, (v, t, a) in enumerate(parts):
    V.append(v)
    Tt.append(t + off)
    A.append(a)
    part_id.append(np.full(len(v), pi))
    off += len(v)
V = np.concatenate(V)
Tt = np.concatenate(Tt)
A = np.concatenate(A)
part_id = np.concatenate(part_id)
is_body = (part_id >= len(fans)) & (V[:, 2] < LEADER_FROM)
is_leader = (part_id >= len(fans)) & (V[:, 2] >= LEADER_FROM)
A[is_leader, 2] = TUFT_LIGHTER                  # the leader is painted lighter with the tuft

for pi, (v, t, a) in enumerate(parts):          # every part is a closed shell that faces outwards
    assert volume(v, t) > 0.0, ("part %d faces inwards" % pi, volume(v, t))
fn = np.cross(V[Tt[:, 1]] - V[Tt[:, 0]], V[Tt[:, 2]] - V[Tt[:, 0]])
VN = np.zeros_like(V)
for c in range(3):
    np.add.at(VN, Tt[:, c], fn)
VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)

# ---------------------------------------------------------------- authored light
# No side of the tree is painted lighter than another. Every term below is the same after a turn about the
# trunk: openness to the sky all round, facing up with nothing overhead, the tier above, occlusion, height.
tv = np.array(t_verts)
tt_tris = []
for f in t_faces:
    if len(f) == 3:
        tt_tris.append(f)
    else:
        tt_tris += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
allv = [Vector(p) for p in V] + [Vector(p) for p in tv]
allt = [tuple(int(i) for i in t) for t in Tt] + [tuple(int(i) + len(V) for i in t) for t in tt_tris]
bvh = BVHTree.FromPolygons(allv, allt, epsilon=0.0)

NRAY = 28
ga = math.pi * (3 - math.sqrt(5))
hemi = []
for i in range(NRAY):                     # cosine-weighted directions about +Z
    u = (i + 0.5) / NRAY
    r = math.sqrt(u)
    hemi.append((r * math.cos(ga * i), r * math.sin(ga * i), math.sqrt(1 - u)))
hemi = np.array(hemi)
sky_dirs = []
for i in range(20):                       # the sky: directions within 62 degrees of straight up
    u = (i + 0.5) / 20
    c = 1 - u * (1 - math.cos(math.radians(62)))
    s = math.sqrt(1 - c * c)
    sky_dirs.append(Vector((s * math.cos(ga * i), s * math.sin(ga * i), c)))
zen_dirs = [Vector((0, 0, 1))]
for off, cnt in ((20.0, 6), (40.0, 10)):  # straight up, six directions 20 degrees off it and ten 40 degrees off it:
    for i in range(cnt):                  # a wide cone, so that the shade of the tier above ends softly
        a = 2 * math.pi * (i + (0.5 if cnt == 10 else 0.0)) / cnt
        zen_dirs.append(Vector((math.sin(math.radians(off)) * math.cos(a), math.sin(math.radians(off)) * math.sin(a),
                                math.cos(math.radians(off)))))
AO_DIST = 0.50
nV = len(V)
ao = np.ones(nV)
sky = np.ones(nV)
zen = np.ones(nV)
if not SIL:
    for i in range(nV):
        n = VN[i]
        o = Vector(V[i] + n * 0.006)
        # a frame about the normal
        a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.8 else np.array([0, 1.0, 0])
        tx = np.cross(n, a)
        tx /= np.linalg.norm(tx)
        ty = np.cross(n, tx)
        hit = 0
        for h in hemi:
            d = tx * h[0] + ty * h[1] + n * h[2]
            if bvh.ray_cast(o, Vector(d), AO_DIST)[0] is not None:
                hit += 1
        ao[i] = 1.0 - hit / NRAY
        s_open, s_all = 0.0, 0.0
        for d in sky_dirs:
            w = max(0.0, n[0] * d.x + n[1] * d.y + n[2] * d.z)
            s_all += d.z
            if w > 0 and bvh.ray_cast(o, d, 3.5)[0] is None:
                s_open += d.z * min(1.0, w * 1.6)
        sky[i] = s_open / s_all
        zen[i] = sum(1 for d in zen_dirs if bvh.ray_cast(o, d, 3.5)[0] is None) / len(zen_dirs)
up = zen * np.clip(VN[:, 2] * 1.25, 0.0, 1.0) ** 0.8          # faces up, and nothing stands over it


# one pass of smoothing over the mesh takes the ray noise out
def smooth(val, rounds=2):
    for _ in range(rounds):
        acc = np.zeros(nV)
        cnt = np.zeros(nV)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.add.at(acc, Tt[:, a], val[Tt[:, b]])
            np.add.at(acc, Tt[:, b], val[Tt[:, a]])
            np.add.at(cnt, Tt[:, a], 1)
            np.add.at(cnt, Tt[:, b], 1)
        val = 0.5 * val + 0.5 * acc / np.maximum(cnt, 1)
    return val


ao, sky, up, zen = smooth(ao), smooth(sky), smooth(up), smooth(zen, 3)
LOOK = dict(base=env("BASE", 0.06), sky=env("SKY", 0.85), up=env("UP", 0.60), tip=env("TIP", 0.14), band=env("BAND", 0.48),
            inner=env("INNER", 0.45), ao=env("AO", 0.20), rise=env("RISE", 0.20), lighter=env("LIGHTER", 0.08),
            warm_up=env("WARM_UP", 1.30), warm_sky=env("WARM_SKY", 0.30), warm_lighter=env("WARM_LIGHTER", 0.35),
            knee=env("KNEE", 0.68), over=env("OVER", 0.12), body=env("BODY", 0.06))
place, tipw, lighter = A[:, 0], A[:, 1], A[:, 2]
is_tuft = lighter > 1.2                          # the tuft's fans and the leader count as ends over their whole length
place = np.where(is_tuft, 0.70 + 0.30 * place, place)
hrel = np.clip((V[:, 2] - 0.45) / 2.50, 0, 1)
band = LOOK["band"] + (1.0 - LOOK["band"]) * zen          # under the tier above, the light falls to this share
end = lighter * S((place - 0.30) / 0.45) * (0.30 + 0.70 * sky)       # slim ends towards their tips, the tuft and the leader
# a fan is dark towards the trunk and light towards its end, whatever stands over it: the light it takes from the
# sky falls to the share "inner" at its root. This is what lets a tier read under the one above it.
out = LOOK["inner"] + (1.0 - LOOK["inner"]) * S((place - 0.30) / 0.52)
lit = LOOK["base"] + band * out * (LOOK["sky"] * sky + LOOK["up"] * up + LOOK["tip"] * tipw * (0.35 + 0.65 * sky))
# above the knee the light rises at the share "over": the open tops of the fans come out as one even light green
# and do not bleach towards their ends. Slim ends, the tuft and the leader are lifted after it.
lit = np.where(lit > LOOK["knee"], LOOK["knee"] + (lit - LOOK["knee"]) * LOOK["over"], lit)
value = lit + band * LOOK["lighter"] * end + LOOK["ao"] * (ao - 0.5) + LOOK["rise"] * (hrel - 0.5) + env("TIP2", 0.0) * band * tipw * (0.30 + 0.70 * sky) * np.clip(VN[:, 2] * 1.25 + 0.25, 0.0, 1.0)
warm = band * (out * LOOK["warm_up"] * up + LOOK["warm_sky"] * sky + LOOK["warm_lighter"] * end) - 0.08
if COMB:
    ridge_v, fing_v = A[:, 3], A[:, 4]
    upf = np.clip(VN[:, 2] * env("F_UPK", 1.2) + env("F_UP0", 0.6), 0.0, 1.0)              # a finger's flanks face sideways: count them half up
    band_f = env("F_BAND", 0.85) + (1.0 - env("F_BAND", 0.85)) * zen
    f_top = env("F_ROOT", 0.85) + (env("F_RIDGE", 1.2) - env("F_ROOT", 0.85)) * np.clip(tipw, 0.0, 1.0)
    f_val = band_f * (env("F_EDGE", 0.45) + (f_top - env("F_EDGE", 0.45)) * ridge_v * upf) \
        + LOOK["rise"] * (hrel - 0.5) + env("F_AO", 0.10) * (ao - 0.5)
    pad_rib = env("PAD_RIB", 0.12) * (A[:, 5] - 0.5) * S((place - 0.30) / 0.40) * A[:, 6] * np.clip(VN[:, 2] * 2.0, 0.0, 1.0)
    value = (value + pad_rib) * (1.0 - fing_v) + f_val * fing_v
    warm = warm * (1.0 - fing_v) + np.clip(band * (env("F_WARM", 1.2) * ridge_v * upf) - 0.05, 0.0, 1.0) * fing_v
value = np.where(is_body, LOOK["body"] + 0.10 * sky, value)
warm = np.where(is_body, 0.0, warm)
if SIL:
    value = np.full(nV, 0.5)
    warm = np.full(nV, 0.3)
value = np.clip(value, 0.0, 1.0)
warm = np.clip(warm, 0.0, 1.0)

# ---------------------------------------------------------------- images
PAL_W, PAL_H = 32, 8
hexc = lambda h: [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
hex8 = lambda c: "%02X%02X%02X" % tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c)
# value along the image, warmth up it: cool row (deep petrol to cool green) and warm row (to golden sage)
COOL = [(0.0, "0B2627"), (0.22, "0F3632"), (0.45, "174B43"), (0.68, "236451"), (0.86, "3A7E5E"), (1.0, "5A976E")]
WARM = [(0.0, "0D2824"), (0.22, "133A30"), (0.45, "1C5040"), (0.68, "35744E"), (0.86, "80AD6A"), (1.0, "BCD698")]


def ramp(stops, t):
    for k in range(len(stops) - 1):
        if stops[k][0] <= t <= stops[k + 1][0]:
            a, b = stops[k], stops[k + 1]
            f = (t - a[0]) / (b[0] - a[0])
            ca, cb = hexc(a[1]), hexc(b[1])
            return [ca[i] * (1 - f) + cb[i] * f for i in range(3)]
    return hexc(stops[-1][1])


def pal_fn(x, y):
    t, w = x / (PAL_W - 1), y / (PAL_H - 1)
    a, b = ramp(COOL, t), ramp(WARM, t)
    return tuple(a[i] * (1 - w) + b[i] * w for i in range(3))


BW, BH = 256, 512
BARK = {"ridge": "73492B", "base": "5F3D24", "groove": "3A231A", "earth": "4E3F27"}
bark_rgb = {k: hexc(v) for k, v in BARK.items()}
GRAIN = env("GRAIN", 0.60)


def bark_fn(x, y):
    u, zm = x / BW, (y + 0.5) / BH * BARK_V_SPAN - 0.05          # zm: height on the trunk in metres
    w = 0.05 * math.sin(2 * math.pi * zm / 0.8) + 0.03 * math.sin(2 * math.pi * zm / 0.33 + 1.3)
    g = 0.55 * math.sin(2 * math.pi * 3 * (u + w)) + 0.30 * math.sin(2 * math.pi * 7 * (u + 0.6 * w) + 0.8) \
        + 0.15 * math.sin(2 * math.pi * (12 * u + 0.3 * math.sin(2 * math.pi * zm / 0.21)))
    a, b = (bark_rgb["ridge"], GRAIN * 0.50 * g ** 1.2) if g >= 0 else (bark_rgb["groove"], GRAIN * 0.60 * (-g) ** 1.2)
    c = [bark_rgb["base"][i] * (1 - b) + a[i] * b for i in range(3)]
    e = 0.50 * max(0.0, min(1.0, 1 - zm / 0.16))                 # earthier at the ground and under it
    k = 1.0 - 0.22 * max(0.0, min(1.0, (zm - 0.75) / 0.55))      # darker where the crown stands over the trunk
    c = [(c[i] * (1 - e) + bark_rgb["earth"][i] * e) * k for i in range(3)]
    return tuple(min(1.0, q) for q in c)


def make_image(name, w, h, fn):
    """fn gives sRGB encoded colour, 0 to 1. The image is a byte image in the sRGB colour space, and Blender
    stores what is written to such an image as it is, so the bytes in the GLB are the colours named here."""
    img = bpy.data.images.new(name, w, h, alpha=False)
    px = [0.0] * (w * h * 4)
    for y in range(h):
        for x in range(w):
            r, g, b = fn(x, y)
            i = (y * w + x) * 4
            px[i:i + 4] = (r, g, b, 1.0)
    img.pixels.foreach_set(px)
    img.update()
    img.pack()
    return img


# ---------------------------------------------------------------- Blender objects
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
img_pal = make_image("pine_pb002_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("pine_pb002_bark", BW, BH, bark_fn)
PAL_ROWS = [[hex8(pal_fn(x, y)) for x in range(PAL_W)] for y in range(PAL_H)]
bark_mean = [sum(bark_fn(x, y)[i] for y in range(0, BH, 8) for x in range(0, BW, 8)) / ((BH // 8) * (BW // 8)) for i in range(3)]


def make_mat(name, img, rough, spec):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular"].default_value = spec
    bsdf.inputs["Metallic"].default_value = 0.0
    return m


def mesh_object(name, verts, faces, uvs_per_vertex, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(float(c) for c in v) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for li, loop in enumerate(me.loops):
        uv.data[li].uv = uvs_per_vertex[loop.vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


pal_uv = [((0.5 + float(value[i]) * (PAL_W - 1)) / PAL_W, (0.5 + float(warm[i]) * (PAL_H - 1)) / PAL_H) for i in range(nV)]
crown = mesh_object(NAME + "_Crown", V, Tt, pal_uv, make_mat("pine_pb002_foliage", img_pal, 0.80, 0.25))
trunk = mesh_object(NAME + "_Trunk", t_verts, t_faces, t_uv, make_mat("pine_pb002_bark", img_bark, 0.86, 0.15))
root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, crown):
    o.parent = root

bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"), compress=True)

# ---------------------------------------------------------------- record
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
mn = [float(min(V[:, i].min(), tv[:, i].min())) for i in range(3)]
mx = [float(max(V[:, i].max(), tv[:, i].max())) for i in range(3)]
ring = lambda z: [trunk_radius(z) * ridge(a, z) for a in range(0, 360, 2)]
kinds = lambda name: sum(1 for r in fan_rows if r["kind"] == name)
info = {"version": VER, "seed": SEED, "silhouette_only": SIL,
        "triangles": tri(trunk) + tri(crown), "trunk_tris": tri(trunk), "crown_tris": tri(crown),
        "fan_tris": int(sum(len(f[1]) for f in fans)), "liner_tris": int(sum(len(t) for v, t in liners)),
        "sleeve_tris": int(len(sleeve_t)),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "crown_size_m": [round(float(V[:, i].max() - V[:, i].min()), 3) for i in range(3)],
        "crown_lowest_m": round(float(V[:, 2].min()), 3),
        "fans": fan_rows, "fan_count": len(fans), "lobes": int(sum(r["lobes"] for r in fan_rows)),
        "boughs": sum(T["n"] for T in TIERS), "palms": kinds("palm"), "spray_fans": kinds("spray fan"),
        "slim_ends": kinds("slim end"), "tuft_fans": kinds("tuft fan"),
        "boughs_as_sprays": {"of_two": sorted(list(q) for q in TWO), "with_a_slim_end": sorted(list(q) for q in SLIM)},
        "spray": {"grid_share": SPRAY_GRID, "palm_share": SPRAY_PALM, "lobe_gap_m": SPRAY_GAP, "least_scale": SPRAY_SC,
                  "lobe_splay_deg": SPRAY_SPLAY},
        "slim_end": {"grid_share": SLIM_GRID, "half_width_share_of_bough": SLIM_W, "palm_share": SLIM_PALM,
                     "broad_fan_half_width_share": SLIM_MAIN_W, "broad_fan_ends_at_share": list(SLIM_MAIN_SHARE),
                     "rise_m": SLIM_RISE},
        "fingers": {"on_broad_fans": bool(COMB), "pitch_m": PITCH, "pitch_variation": PITCH_VAR, "fill": FIN_FILL,
                    "span_share": COMB_W, "least_gap_m": GAP_MIN, "reach_share": [LEN_LO, LEN_HI], "neighbour_step": LEN_STEP,
                    "taper": TAPER, "lines_per_finger": FIN_LINES, "inner_lines_share_of_radius": FIN_IN,
                    "pad_end_share": PALM_X, "pad_width_share": PALM_W, "rib_share": RIBX, "spread": SPREAD,
                    "height_scatter": FIN_DZ, "end_shape_exponent": PEXP, "coarse_rows_from_m": COARSE_GAP,
                    "slim_end_lift": SLIM_LIGHTER,
                    "per_broad_fan": [r["lobes"] for r in fan_rows if r["kind"] in ("palm", "spray fan")]},
        "hooks": hook_rows,
        "tuft": TUFT, "tuft_pitch_deg": TUFT_PITCH, "tuft_lobe_splay_deg": TUFT_SPLAY, "tuft_grid_share": TUFT_GRID,
        "palm_grid_factor": PALM_GRID, "loose_m": LOOSE,
        "fan_shape": {"widest_at_share_of_length": XC, "lobes_from_to_deg": BETA, "palm_share": PALM, "lobe_fill": LOBE_FILL},
        "tiers": [{k: T[k] for k in ("name", "tipz", "reach", "n", "w", "lobes", "th0", "th1", "lift", "hold", "sag", "low")} for T in TIERS],
        "breakers": [{"tier": k[0], "fan": k[1], "reach_factor": v[0], "lift_deg": v[1], "rise_m": v[2]} for k, v in BREAKERS.items()],
        "grid_m": {"along_near_trunk": GX_IN, "along_at_end": GX_OUT, "across": GY}, "wrap": WRAP,
        "liners": liner_rows, "liner_sides": L_SIDES, "collider_radius_m": COLLIDER_R,
        "trunk": {"sides": TRUNK_SIDES, "profile_m": TRUNK_R, "ridges": RIDGES, "ridge_share": RIDGE_A,
                  "radius_m": {("%.2f" % z): {"least": round(min(ring(z)), 3), "greatest": round(max(ring(z)), 3)}
                               for z in (0.0, 0.15, 0.30, 0.45, 0.60, 0.90, 1.20)},
                  "lean_m_per_m": LEAN},
        "sleeve_m": {"from": round(SLEEVE_Z0, 3), "over_trunk": SLEEVE}, "leader_profile_m": LEADER,
        "light": dict(LOOK, side_key="none", ao_distance_m=AO_DIST,
                      rays={"ambient": NRAY, "sky": len(sky_dirs), "overhead": len(zen_dirs)}),
        "palette_cool": COOL, "palette_warm": WARM, "palette_rows_hex": PAL_ROWS,
        "bark": {"colours": BARK, "grain": GRAIN, "v_span_m": BARK_V_SPAN, "u_repeats": BARK_U_REPS,
                 "image": [BW, BH]}, "bark_mean_hex_8px_grid": hex8(bark_mean)}
pc = lambda a: [round(float(np.percentile(a[~is_body], q)), 3) for q in (5, 25, 50, 75, 90, 97, 100)]
info["light"]["value_percentiles_5_25_50_75_90_97_100"] = pc(value)
info["light"]["warmth_percentiles_5_25_50_75_90_97_100"] = pc(warm)
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
print("VALUE", pc(value), "WARM", pc(warm))
print("BUILD_PB002", STEM, "tris", info["triangles"], "crown", info["crown_tris"], "fans", len(fans), "size", info["size_m"],
      "lowest", info["crown_lowest_m"])
