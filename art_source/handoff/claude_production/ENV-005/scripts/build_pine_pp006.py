"""ENV-005 pine PP006 (Fable). One revision of PP005, asked by Codex at e5d5585 after its review of PP005 in Godot.
Deterministic.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pp006.py -- <out_dir> [seed] [silhouette]

Writes <out_dir>/pine_pp006.blend and pine_pp006_build_info.json (with "silhouette": the same tree without the
painted light, as pine_pp006_silhouette.*). Export the saved .blend with export_glb_no_tangents.py.

This file is build_pine_pp005.py with the changes below (PP005's own changes against PP004 are listed in that
file). The trunk, the foot, the palette, the bark, the key light's direction, the light's weights and the two
materials are PP005's, value for value. Every random number is drawn as PP005 drew it, and the new parts draw from
generators of their own, so every bough leaves the trunk where it left it in PP005, with PP005's pitch and reach,
and every fan not named below is PP005's fan. The defaults below are the delivered build; PP006_<NAME> in the
environment replaces one for a trial.

What changed against PP005 (Codex at e5d5585: two sightline gaps to the trunk in the +X and reverse views; the
lower central branches read as broad three-toed feet with a long middle toe):

  swing       Three fans next to the gaps turn their outer part sideways, into the sightlines (SWING: tier, bough,
              degrees, and the radii over which the turn ramps in). Tier 1 bough 3 and tier 1 bough 5 turn only
              beyond the figure's ring (from 0.84 m), so their ring is PP005's; tier 2 bough 2 lies above 1.47 m
              everywhere over the ring, above both figures' heads, and turns from 0.62 m. Beyond 0.885 m tier 1
              bough 5's turned part is held at azimuth 93.5 degrees or more, and inside 1.120 m towards +Y (three
              more fields), so it reaches no further into the sector from 75 to 90 degrees than PP003 did and
              PP003's plan box (1.127 m towards +Y) holds; its two outer lobes then lie along that line in plan.
  sweep       The central front sprays of tiers 1 to 3 (tier 1 boughs 0 and 1, tier 2 bough 0, tier 3 bough 0:
              12 fans) keep PP005's tips in place and change their lengths: from the tip on the side towards the
              tree's middle in the native view to the one on the far side each is longer and turns less towards
              the fan's axis, so the ends form one diagonal row leaning out from the trunk and the longest tip is
              an outer one. No tip reaches further along the fan than PP005's furthest, so the end is no lower.
              In the tier 2 and 3 fans beside the trunk notches are cut into the palm between the tips (in tier 1
              they parted the lowest tips into thin separate strands in the silhouette), and in the fans well
              to the side a tip that reaches further along the steep end than the others is lifted, which takes
              out PP005's long middle toe on the lowest left fan. The three fans straight over the trunk keep
              PP005's palm whole, as notches there show the trunk. Beyond the palm's edge the sides do not sag
              further. Their random numbers come from a generator of their own.
  keep        PP005's crown as delivered (its GLB, sha256 in the build info) is the clearance: every fan, backing
              and liner is raised over the figure's ring until it is nowhere lower in any sector of 15 degrees and
              reaches nowhere deeper into either figure (1.35 and 1.40 m) at any of the 72 places. The floor is
              PP005's lowest foliage.

Everything else is PP005's (and PP004's before it): metres, Blender Z up, front towards -Y (Godot +Z), pivot on the ground on the trunk's
axis; a fan is a flat outline of a palm and its lobes as one distance field on a grid, raised into a cushion with
ribs and bent along a spine; top and underside share the rim, so each fan is a closed shell; the bell, the half
tiers, the sleeve; light authored per vertex from rays cast against the tree and stored as a place in the palette
image. The light is fixed to the tree: it is right for the delivered orientation only.
"""
import bpy, math, random, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
SEED = int(argv[1]) if len(argv) > 1 else 1
SIL = len(argv) > 2 and argv[2] == "silhouette"
VER = "PP006"
NAME = f"ENV005_Pine_{VER}"
STEM = "pine_pp006" + ("_silhouette" if SIL else "")
# PP006 is measured against PP005 as delivered: its crown is the clearance the new fans keep (see KEEP)
PP005_GLB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pine_pp005", "pine_pp005.glb"))
os.makedirs(OUT, exist_ok=True)


def env(name, default):
    """trial values: PP006_<NAME> in the environment replaces a default. The delivered build sets none."""
    v = os.environ.get("PP006_" + name)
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
GX_IN = env("GX_IN", 0.042)        # the flat grid's step along a fan near the trunk, where the tier above covers it
GX_OUT = env("GX_OUT", 0.0255)      # and towards its end
GY = env("GY", 0.031)              # the step across a fan
KEY_DIR = np.array([-0.46, -0.40, 0.79])
KEY_DIR /= np.linalg.norm(KEY_DIR)
# Tiers, from the lowest. tipz and reach: height and horizontal distance of the fans' ends. n: fans. w: half width
# of a fan at its widest. lobes: how many round lobes stand along its end, from one side round the tip to the
# other. th0, th1: pitch at the trunk and where the droop is steepest (degrees). lift: how far the end turns back
# up (degrees). hold: the share of its length a fan keeps its first pitch. sag: how far a fan's sides hang below
# its middle, as a factor. low: how far every other fan of the tier ends below tipz (the rest end 0.10 m above
# it, times the tier's size). The lowest tier holds its pitch, sags less and staggers less, so that it passes
# over a figure standing at the collider before it droops.
TIERS = [
    dict(name="t1", tipz=1.20, reach=1.03, n=8, w=0.32, lobes=(8, 10), th0=4, th1=-56, lift=14, hold=0.36, sag=0.6, low=-0.02),
    dict(name="t2", tipz=1.55, reach=0.88, n=7, w=0.30, lobes=(8, 10), th0=-8, th1=-42, lift=20, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t3", tipz=1.90, reach=0.645, n=6, w=0.262, lobes=(7, 9), th0=-10, th1=-44, lift=20, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t4", tipz=2.21, reach=0.455, n=5, w=0.225, lobes=(6, 8), th0=-12, th1=-46, lift=20, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t5", tipz=2.41, reach=0.31, n=5, w=0.168, lobes=(5, 7), th0=-18, th1=-48, lift=18, hold=0.0, sag=1.0, low=-0.05),
    dict(name="t6", tipz=2.57, reach=0.20, n=4, w=0.112, lobes=(5, 5), th0=-26, th1=-52, lift=14, hold=0.0, sag=1.0, low=-0.05),
]
REACH = env("REACH", 1.0)          # trial: every tier's reach times this
# Low fans that reach past the cone and lift at their ends: (tier, fan) -> (reach factor, lift in degrees, rise in m)
BREAKERS = {("t1", 2): (1.05, 40, 0.10), ("t1", 5): (1.05, 40, 0.09), ("t2", 4): (1.05, 34, 0.06)}
FIRST_AZ = {"t1": 246, "t2": 276, "t3": 258, "t4": 288, "t5": 250, "t6": 296}
XC = 0.52                          # a fan is widest at this share of its length; a round end follows
BETA = 100.0                       # lobes stand along the end from -BETA to +BETA degrees about its centre
PALM = env("PALM", 0.64)                       # the palm fills this share of the end's size; the lobes stand out of it
LOBE_FILL = env("LOBE_FILL", 0.76) # a lobe's width as a share of the distance from lobe to lobe
STAGGER = env("STAGGER", 1.0)      # every other fan of a tier ends higher and shorter: times this
RIM_MIN = env("RIM_MIN", 0.33)
PINCH_D = 0.0006                 # the inside distance of an opened vertex: top and underside about a centimetre apart
R_ROOT = 0.06                      # a fan starts this far from the axis, inside the crown's sleeve
WRAP = env("WRAP", 0.70)           # 1: a fan's width lies along a circle about the trunk; less: it opens wider
# PP003. Boughs built as sprays of three fans and of two: (tier, bough). They are the largest palms whose ends
# point towards the cameras (Blender -Y).
SPRAYS3 = {("t1", 0), ("t1", 1), ("t1", 2), ("t1", 7), ("t2", 0), ("t2", 1), ("t2", 6), ("t3", 0), ("t3", 1), ("t3", 5),
           ("t1", 6)}         # PP005: t1 bough 6, the flat raised paddle at screen left, is a spray of three
SPRAYS2 = {("t4", 0), ("t4", 4)}
SPRAY_SC = 0.60                        # the least thickness scale of a spray fan (PP004: its lobes are FINGER's)
# PP003's values, kept only to build each changed fan once more as PP003 built it (see KEEP below)
PP003_SPRAY = dict(grid=0.80, palm=0.56, gap=0.125, splay=38.0)
PP003_BACK_GRID = 1.30
# PP004. Every fan that differs from PP003's is also built as PP003 built it, and is raised until it is nowhere
# lower than that over the ring a figure at the collider stands on and reaches nowhere deeper into a figure
# (see raise_to_keep): the clearance stays PP003's fan by fan. The figure is the check's: it stands FIG_D from the
# axis, a body of BODY_R with a head of HEAD_R on it, FIG_HS tall. Below KEEP_TOP only.
FIG_D, BODY_R, HEAD_R, FIG_HS, KEEP_TOP = 0.579, 0.259, 0.27, (1.35, 1.40), 1.46
KEEP_FADE = (0.86, 0.98)     # the lift is whole inside 0.86 m (the ring ends at 0.838, a head at 0.849) and gone beyond 0.98 m
# A finger's tip hangs fully beyond HANG_R[1] metres from the axis or where the bough is above HANG_Z[1] metres,
# and not at all inside HANG_R[0] below HANG_Z[0]: over the figure's ring (to 0.838 m) the fans keep PP003's height.
HANG_R, HANG_Z = (env("HANG_R0", 0.84), env("HANG_R1", 0.96)), (1.46, 1.54)
# The narrower fingers leave a thinner outline, and more trunk showed under the crown. The fingered fans of these
# tiers bend down beyond the figure's ring by up to TIP_DROP metres at their ends (none at HANG_R[0]).
TIP_DROP, TIP_TIERS = env("TIP_DROP", 0.06), ("t1", "t2")
# PP005: the fans that face the cameras (within FRONT_HALF degrees of the front, Blender azimuth 270) bend down by
# TIP_DROP_FRONT, so that their tips and not a dark backing form the crown's lower edge over the trunk; the ramp
# between the two is FRONT_SOFT degrees wide. Fans seen edge on keep PP004's drop, or they hang as thin strands.
TIP_DROP_FRONT, FRONT_HALF, FRONT_SOFT = env("TIP_DROP_FRONT", 0.13), env("FRONT_HALF", 50.0), env("FRONT_SOFT", 30.0)
DROP_AZ = tuple(float(a) for a in env("DROP_AZ", "270,0,90").split(","))     # the azimuths (Blender degrees) the drop faces


def drop_at(az_deg):
    d = min(abs((az_deg - a0 + 180.0) % 360.0 - 180.0) for a0 in DROP_AZ)
    k = min(1.0, max(0.0, (FRONT_HALF + 0.5 * FRONT_SOFT - d) / FRONT_SOFT))
    return TIP_DROP + (TIP_DROP_FRONT - TIP_DROP) * k
# Backing: under the end of every fingered fan of these tiers lies a shell with PP003's palm and lobes, the lobes
# drawn in towards the palm to BACK_SHRINK of their size, from BACK_CLIP of the fan's length on, BACK_DROP metres
# lower, on a grid BACK_COARSE times coarser. It is lit as a fan is, without the tip light; under the fingers it is
# in their shade. Between the fingers it shows as darker foliage where the trunk or the ground would otherwise show.
# Trials with a plain round end of BACK_PALM of the end's size (BACK_LOBES 0) left more trunk in view than PP003.
BACKING_TIERS = ("t1", "t2")
BACK_PALM, BACK_CLIP, BACK_DROP, BACK_COARSE = env("BACK_PALM", 0.74), env("BACK_CLIP", 0.60), env("BACK_DROP", 0.015), env("BACK_COARSE", 2.8)
BACKING = env("BACKING", 1)
BACK_LOBES = env("BACK_LOBES", 1)                # 1: the backing keeps PP003's lobes, drawn in towards the palm by BACK_SHRINK
BACK_SHRINK = env("BACK_SHRINK", 0.96)
BACK_GRID = env("BACK_GRID", 1.60)     # boughs that face away from both cameras: the grid step times this
# PP005. Backings move inward: a backing is the fan's own outline without its tips, drawn in to BACK5["palm"] of
# its size, from BACK5["from"] to BACK5["end"] of the fan's length, BACK_DROP lower; it ends well before the lit
# tips, so the tips form the outer edge. Only on the fans of BACK5["tiers"] whose azimuth (Blender degrees) lies in
# one of BACK5["az"]: those in front of the trunk from a camera.
BACK_MODE = env("BACK_MODE", "inward")
BACK5 = dict(palm=env("B5_PALM", 0.80), start=env("B5_FROM", 0.10), end=env("B5_END", 0.55), wide=env("B5_WIDE", 2.2), all=env("B5_ALL", 0),
             tiers=tuple(env("B5_TIERS", "t1,t2").split(",")), az=tuple(tuple(float(q) for q in p.split("-")) for p in env("B5_AZ", "320-360,0-40").split(",")))
# PP005. Liners: a liner reaches this share of its tier's reach (PP004 0.56)
LINER_OUT = env("LINER_OUT", 0.40)
# Hooked ends: (tier, bough) -> (pitch of the very end above level in degrees, where along the bough the turn
# starts, reach factor, rise of the end in metres)
HOOKS = {("t1", 2): (50, 0.70, 1.00, 0.02), ("t1", 7): (46, 0.70, 1.04, 0.06), ("t2", 6): (48, 0.70, 1.04, 0.05),
         ("t3", 1): (44, 0.70, 1.05, 0.04), ("t1", 6): (env("H16_PITCH", 34), 0.70, 1.02, env("H16_RISE", 0.03)), ("t2", 2): (44, 0.70, 1.04, 0.05)}
# PP005: t1 bough 6 turns up less (PP004 46 degrees and 0.06 m)
# PP004. The top is a bell (see "bell" below), not fans: PP003's three sprays beside a blunt leader, and
# trials with small fans of hanging lobes, read as separate strands from the game camera.
# PP004. Fingers: the lobes of every fan that faces the cameras, and of the half tiers and the top, are longer,
# narrower fingers of unequal length, bent once, whose tips hang. palm: the palm's share (the fingers are the rest);
# length: the free part's length as a share of what PP003's lobe had; reach: a finger's greatest length as a share
# of the fan's; fill: its width as a share of the distance between fingers; taper: how much narrower at the tip;
# bend: the bend's offset as a share of its length; droop: how far its tip hangs, metres times the fan's scale.
FINGER = dict(palm=env("F_PALM", 0.44), length=(env("F_LEN_LO", 0.72), 1.0), reach=env("F_REACH", 0.42),
              fill=env("F_FILL", 0.66), taper=env("F_TAPER", 0.10), bend=env("F_BEND", 0.05),
              droop=(env("F_DROOP_LO", 0.020), env("F_DROOP_HI", 0.045)))
FINGER_SPLAY = env("F_SPLAY", 30.0)     # the outermost finger's direction off the fan's axis (PP003's spray lobes 38)
FINGER_GAP = env("F_GAP", 0.105)        # from finger to finger along a spray fan's end, metres (PP003 0.125)
FINGER_PALM_PALMS = env("F_PALM_PALMS", 0.50)   # the palm's share on a whole palm that faces the cameras (PP003 0.64)
FINGER_GRID = env("F_GRID", 0.9)      # a spray fan's grid step as a share of the full step (PP003 0.80)
# The lowest tier frames the trunk from every side: its fingers are fuller, so that no more trunk shows under it
FINGER_T1 = dict(fill=env("T1_FILL", 0.66), palm=env("T1_PALM", 0.44), palm_palms=env("T1_PALM_PALMS", 0.50))
NO_FINGERS = ("t6",)                    # the top tier keeps PP003's short lobes: with fingers it hung in strands
# PP004. Half tiers: a few small boughs between the main tiers on the side the cameras see, each in a gap of the
# tier above, so that more layers show. tipz and reach of the end, half width, azimuths.
HALF = [dict(name="h23", tipz=1.735, reach=0.70, w=0.20, az=(229.0, 293.0, 354.0), th0=-10, th1=-46, lift=18, lobes=(6, 7)),
        dict(name="h34", tipz=2.055, reach=0.52, w=0.17, az=(252.0, 331.0, 118.0), th0=-12, th1=-46, lift=18, lobes=(5, 6)),
        dict(name="h45", tipz=2.315, reach=0.37, w=0.13, az=(211.0, 291.0, 20.0), th0=-16, th1=-48, lift=16, lobes=(4, 5))]
HALF_ON = env("HALF_ON", 1)
HALF_GRID = env("HALF_GRID", 0.66)      # the least grid step of a half tier's fan as a share of the full step
# PP005. Tips: every fan that had fingers in PP004 ends instead in three to five short rounded tips, set on the
# rim of a broad palm across its end within TIP["beta"] degrees (of the end's outline, measured as an ellipse's
# parameter; PP004's fingers stood round the end to 100 degrees). A tip points out of the rim, turned towards the
# fan's axis by TIP["turn"], so that it hangs with the fan. palm and palm_palms: the palm's share on a spray fan
# and on a whole palm; gap: from tip to tip along the rim, metres (sets how many); length: how far a tip's middle
# line stands out of the rim, as a share of its radius; rmax: a tip's greatest radius, metres; fill: its width as
# a share of the distance between tips; taper: how much narrower at the end; rib: how far back into the palm its
# middle line runs, as a share of the fan's length (a rib along it, as in the painting); droop: how far its end
# hangs, metres times the fan's scale.
TIP = dict(beta=env("T_BETA", 70.0), palm=env("T_PALM", 0.81), palm_palms=env("T_PALM_PALMS", 0.81), gap=env("T_GAP", 0.15),
           length=(env("T_LEN_LO", 0.2), env("T_LEN_HI", 0.45)), rmax=env("T_RMAX", 0.075), fill=env("T_FILL", 1.0),
           taper=env("T_TAPER", 0.0), turn=env("T_TURN", 0.45), rib=env("T_RIB", 0.22),
           droop=(env("T_DROOP_LO", 0.004), env("T_DROOP_HI", 0.010)))
TIP_N = (3, 5)
TIP_FROM = env("T_FROM", 0.55)           # a tip's light starts this far along its middle line (PP004 0.25)
# PP005. Hero fans: the tips of tiers 1 to 4 that face the front and the left (azimuth in Blender degrees), listed
# in the build info
HERO_TIERS, HERO_AZ = ("t1", "t2", "t3", "t4"), (150.0, 300.0)
# PP006. Swing: (tier, bough) -> (degrees of azimuth the fan's outer part turns by, radius where the turn starts, radius
# where it is whole[, radius beyond which the turned azimuth is held, the azimuth it is held at or above[, the +Y
# extent it is held inside]]).
# Negative turns towards Blender azimuth 0 (the +X view's front). Spray fans are named by
# (tier, bough, fan of the bough). Tier 1 bough 3 and tier 2 bough 2 close the +X view's gap, tier 1 bough 5 the
# reverse view's.
def _swing(s):
    out = {}
    for p in s.split(";"):
        q = p.split(":")
        out[(q[0], int(q[1]))] = tuple(float(v) for v in q[2:])
    return out


def _swing_row(v):
    row = {"deg": v[0], "from_radius_m": v[1], "whole_from_radius_m": v[2]}
    if len(v) >= 5:
        row.update(held_beyond_radius_m=v[3], held_at_or_above_azimuth_deg=v[4])
    if len(v) == 6:
        row.update(held_within_plus_y_m=v[5])
    return row


SWING = _swing(env("SWING", "t1:3:-9:0.84:0.90;t2:2:-10:0.62:0.80;t1:5:-7:0.84:0.92:0.885:93.5:1.120"))
# PP006. Sweep: the central front sprays of tiers 1 to 3 (SWEEP_BOUGHS) keep PP005's tips, each on PP005's rim point
# with PP005's radius and rib, and get new lengths and directions. side: a fan's tips get longer towards its +Y side
# (its higher azimuth; screen right in the native view) when the fan lies right of the front (azimuth 270) or less
# than SIDE_DEAD degrees left of it, else towards its -Y side. free: a tip's free length beyond the rim as a share of its
# radius, from the inner to the outer tip (PP005 1.2 to 1.45 for all, at random). turn: how far a tip turns from the
# rim's normal towards the fan's axis, inner to outer (PP005 0.45 for all). xclamp: no tip ends further along the
# fan's axis than PP005's furthest did, so the end, which pitches down steeply there, is no lower. notch: how deep a
# notch is cut into the palm between two tips, metres, with radius notch_r; none in a fan within notch_skip degrees
# of the front, which lies straight over the trunk in the native view. level: a tip whose end reaches further along
# the axis than the mean of the fan's tips is lifted by this many metres per metre (none within level_skip degrees
# of the front). flat: beyond the palm's edge the side does not sag further (1) or does as PP005 (0).
# Tried and dropped: a pinch where each tip leaves the palm made the tips into drops hanging on stems; a row of new
# tips placed along the rim instead of PP005's made long strands and left more trunk in view.
SWEEP_BOUGHS = tuple((q.split(":")[0], int(q.split(":")[1])) for q in env("SWEEP_BOUGHS", "t1:0,t1:1,t2:0,t3:0").split(","))
SWEEP = dict(free=(env("SW_FREE_IN", 1.2), env("SW_FREE_OUT", 1.9)), turn=(env("SW_TURN_IN", 0.45), env("SW_TURN_OUT", 0.05)),
             xclamp=env("SW_XCLAMP", 1), notch=env("SW_NOTCH", 0.015), notch_r=env("SW_NOTCH_R", 0.024),
             notch_skip=env("SW_NOTCH_SKIP", 11.0), notch_tiers=tuple(env("SW_NOTCH_TIERS", "t2,t3").split(",")), level=env("SW_LEVEL", 1.0), level_skip=env("SW_LEVEL_SKIP", 20.0),
             flat=env("SW_FLAT", 1))
SIDE_DEAD = 3.0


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


def volume(v, t):
    return float(np.einsum("ij,ij->i", v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)


def smax(a, b, k):
    return 0.5 * (a + b + np.sqrt((a - b) ** 2 + k * k))


def seg_dist(X, Y, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    tt = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy), 0.0, 1.0)
    return np.hypot(X - (a[0] + tt * vx), Y - (a[1] + tt * vy)), tt


def lobe_dist(X, Y, t):
    """distance to a lobe's middle line and the share along it: a straight lobe, or a finger bent once at m"""
    if "m" not in t:
        return seg_dist(X, Y, t["a"], t["b"])
    d1, t1 = seg_dist(X, Y, t["a"], t["m"])
    d2, t2 = seg_dist(X, Y, t["m"], t["b"])
    l1, l2 = math.dist(t["a"], t["m"]), math.dist(t["m"], t["b"])
    return np.minimum(d1, d2), np.where(d1 < d2, t1 * l1, l1 + t2 * l2) / (l1 + l2)


def fan(P):
    """one fan: vertices, triangles, and per vertex (place along the fan 0 to 1, tip share 0 to 1, 1 on the top)"""
    Lt, wm, lobes, sc = P["Lt"], P["w"], P["lobes"], P["scale"]
    palm = P.get("palm", PALM)
    gs = P.get("grid") or max(sc, 0.55)          # the grid's step as a share of the full step
    xc = P["xc"]                                 # the fan is widest here; from here on its edge is a round end
    Rx = Lt - xc
    w0 = 0.34 * wm
    kweb = 0.022 * sc

    def dist(X, Y):
        """inside distance of the flat outline (positive inside), a ridge field 0 to 1, a height offset, a tip share"""
        Yc = Y - P["skew"] * X
        wx = palm * (w0 + (wm - w0) * S(X / xc))
        q = np.sqrt((np.maximum(X - xc, 0.0) / (palm * Rx)) ** 2 + (Yc / (palm * wm)) ** 2)
        D = np.minimum(np.minimum(wx - np.abs(Yc), (1.0 - q) * palm * min(Rx, wm)), X + 0.03)
        rid = np.exp(-(Yc / (0.070 * sc + 0.012)) ** 2) * S((0.92 * Lt - X) / (0.25 * Lt))     # the middle rib
        num = np.zeros_like(X)
        den = np.full_like(X, 1e-6)
        tipw = np.zeros_like(X)
        for t in lobes:
            d, tt = lobe_dist(X, Y, t)
            rad = t["r"] * (1.0 - t.get("taper", 0.0) * tt)
            D = smax(D, rad - d, kweb)
            rid = np.maximum(rid, np.exp(-(d / (0.66 * t["r"] + 0.006)) ** 2))      # a rib along every lobe
            wgt = np.exp(-(d / (0.9 * t["r"] + 0.008)) ** 2)
            num += wgt * t["dz"] * S(tt)
            den += wgt
            t0 = t.get("tip_from", 0.25)
            tipw = np.maximum(tipw, wgt * S((tt - t0) / (0.85 - t0)))
        for (ca, cb, cr) in P.get("cuts", ()):  # PP006: notches cut into the palm between two tips
            d, _ = seg_dist(X, Y, ca, cb)
            D = -smax(-D, cr - d, 0.5 * kweb)
        if P.get("clip_x"):                      # PP004: a backing is the end only
            D = np.minimum(D, X - P["clip_x"] * Lt)
        if P.get("clip_end"):                    # PP005: a backing ends this share of the fan's length out
            D = np.minimum(D, P["clip_end"] * Lt - X)
        return D, rid, num / den, tipw

    gy = GY * gs
    xs = [-0.045]
    while xs[-1] < 1.06 * Lt + 0.09:
        k = float(S(np.array((xs[-1] - 0.38 * Lt) / (0.24 * Lt))))
        xs.append(xs[-1] + (GX_IN + (GX_OUT - GX_IN) * k) * gs)
    xs = np.array(xs)
    ny = int(math.ceil((1.08 * wm + 0.09) / gy))
    ys = np.arange(-ny, ny + 1) * gy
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
    if not P.get("pp003_form"):
        # PP004: two rim vertices drawn onto one point of a notch would be two vertices in one place, and the
        # fan's edges there would look shared by four triangles. The second of such a pair goes back halfway.
        X0r, Y0r = X[rim], Y[rim]
        for i in range(len(Xr)):
            d = np.hypot(Xr[:i] - Xr[i], Yr[:i] - Yr[i])
            if len(d) and d.min() < 1e-3:
                Xr[i], Yr[i] = X0r[i] + 0.5 * (Xr[i] - X0r[i]), Y0r[i] + 0.5 * (Yr[i] - Y0r[i])
    X = X.copy()
    Y = Y.copy()
    X[rim], Y[rim] = Xr, Yr
    D, rid, tipdz, tipw = dist(X, Y)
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
    groove = 0.22 + 0.36 * S((X - 0.25 * Lt) / (0.40 * Lt))         # grooves between the ridges deepen outwards
    h_top = t_top * (1.0 - groove * (1.0 - rid)) * fil(D / (0.050 * sc)) + 0.10 * np.clip(D, 0, 0.16) * sc
    h_bot = t_bot * fil(D / (0.036 * sc))

    sx, sr, sz = P["spine"]
    c_sag, roll, az = P["sag"], P["roll"], P["az"]
    r_end = float(np.interp(Lt, sx, sr))

    def mid(X, Y):
        r = np.interp(X, sx, sr)
        z = np.interp(X, sx, sz)
        edge = S(X / (0.45 * Lt))
        phi = az + WRAP * Y / np.maximum(r, 0.30)
        dz = dist(X, Y)[2]
        if P.get("hang_clear"):                  # PP004: fingers hang only beyond the figure's ring or above its head
            dz = dz * np.maximum(S((r - HANG_R[0]) / (HANG_R[1] - HANG_R[0])), S((z - HANG_Z[0]) / (HANG_Z[1] - HANG_Z[0])))
        Ys = np.clip(Y, -P["flat_y"], P["flat_y"]) if P.get("flat_y") else Y      # PP006: no further sag beyond the palm
        zz = z - c_sag * Ys * Ys * edge + roll * Ys * edge + dz
        if P.get("tip_drop"):                   # PP004: the end beyond the figure's ring bends down
            zz = zz - P["tip_drop"] * S((r - HANG_R[0]) / max(r_end - HANG_R[0], 0.05))
        if P.get("swing"):                       # PP006: the outer part turns sideways
            sw_deg, sw0, sw1 = P["swing"][:3]
            phi = phi + math.radians(sw_deg) * S((r - sw0) / (sw1 - sw0))
            if len(P["swing"]) >= 5:             # PP006: beyond a radius the turn stops at an azimuth (PP003's plan reach)
                rf, af, k = P["swing"][3], math.radians(P["swing"][4]), math.radians(2.0)
                if len(P["swing"]) == 6:         # and where the turned part would pass a +Y extent, at the azimuth of that extent
                    af = np.maximum(af, math.pi - np.arcsin(np.clip(P["swing"][5] / np.maximum(r, 1e-6), 0.0, 1.0)))
                af = af + 2 * math.pi * round((az - P["swing"][4] * math.pi / 180) / (2 * math.pi))   # the fan's azimuth runs past 360
                held = 0.5 * (phi + af + np.sqrt((phi - af) ** 2 + k * k))     # soft maximum, never below af
                phi = phi + (held - phi) * S((r - (rf - 0.02)) / 0.02)
        return np.stack([r * np.cos(phi), r * np.sin(phi), zz], axis=-1)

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
    for (i, j) in order:
        idx_top[i, j] = len(verts)
        verts.append(top[i, j])
        attr.append((place[i, j], tipw[i, j], 1.0))
    for (i, j) in order:
        if seam[i, j]:
            idx_bot[i, j] = idx_top[i, j]
        else:
            idx_bot[i, j] = len(verts)
            verts.append(bot[i, j])
            attr.append((place[i, j], tipw[i, j], 0.0))
    tris = []
    ni, nj = X.shape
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
    used = np.zeros(len(verts), dtype=bool)          # rim vertices that no triangle kept are left out
    used[tris.ravel()] = True
    renum = np.cumsum(used) - 1
    return verts[used], renum[tris], attr[used]


fans, fan_rows, fan_refs = [], [], []
backings, backing_rows = [], []


def end_arc(Lt, w):
    xc = XC * Lt
    Rx = Lt - xc
    arc = [(xc + Rx * math.cos(math.radians(b)), w * math.sin(math.radians(b))) for b in np.linspace(-BETA, BETA, 81)]
    return xc, Rx, sum(math.dist(arc[i], arc[i + 1]) for i in range(80))


def lobes_for(Lt, w, nlobe, sc, r_, splay=58.0, finger=None, rf=None):
    """the lobes along a fan's round end; the random numbers of r_ are drawn in PP002's order. With finger (PP004)
    a lobe is a finger: longer and narrower, of its own length, bent once, its tip hanging; the extra random numbers
    come from rf, so r_ draws what it drew in PP003"""
    xc, Rx, arc = end_arc(Lt, w)
    gap = arc / nlobe                                                                 # from lobe to lobe along the end
    lobes = []
    for i in range(nlobe):
        be = math.radians(-BETA + 2 * BETA * (i + 0.5 + r_.uniform(-0.18, 0.18)) / nlobe)
        out = r_.uniform(0.90, 1.05)
        if finger:          # the free part of the finger, beyond the palm, takes its own length
            pm = finger["palm"]
            out = pm + (out - pm) * rf.uniform(*finger["length"])
        bx, by = xc + Rx * out * math.cos(be), w * out * math.sin(be)
        phi = math.copysign(math.radians(splay) * abs(math.sin(be)) ** 0.8, be)   # a lobe's direction off the fan's axis
        lmax = finger["reach"] if finger else 0.34
        ll = (lmax - 0.04) * Lt if abs(math.sin(phi)) < 0.2 else min(abs(by) / abs(math.sin(phi)), lmax * Lt)
        rr_, dz_ = r_.uniform(0.92, 1.08), r_.uniform(-0.028, 0.018)
        a = (bx - ll * math.cos(phi), by - ll * math.sin(phi))
        if not finger:
            lobes.append(dict(a=a, b=(bx, by), r=max(0.020, LOBE_FILL * 0.5 * gap * rr_), dz=dz_ * sc))
            continue
        # bent once at 0.55 of its length: the tip turns outwards, away from the fan's axis
        side = math.copysign(1.0, be) if abs(be) > 0.15 else (1.0 if rf.random() < 0.5 else -1.0)
        bend = finger["bend"] * ll * rf.uniform(0.5, 1.0) * side
        mx, my = a[0] + 0.55 * (bx - a[0]), a[1] + 0.55 * (by - a[1])
        nx, ny = -math.sin(phi), math.cos(phi)
        lobes.append(dict(a=a, m=(mx - nx * bend, my - ny * bend), b=(bx, by), taper=finger["taper"],
                          r=max(0.018, finger["fill"] * 0.5 * gap * rr_), dz=-rf.uniform(*finger["droop"]) * sc))
    return xc, lobes


def tips_for(Lt, w, sc, rt, palm, rims=None):
    """PP005: three to five short rounded tips on the rim of a fan's palm across its end, from rt's random numbers.
    PP006: with rims (a list), each tip's rim point, outward direction and rim angle are appended to it"""
    xc, Rx, _ = end_arc(Lt, w)
    pa, pb = palm * Rx, palm * w
    beta = math.radians(TIP["beta"])
    ts = np.linspace(-beta, beta, 121)
    rim = np.stack([xc + pa * np.cos(ts), pb * np.sin(ts)], 1)
    arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))])
    n = int(min(TIP_N[1], max(TIP_N[0], round(arc[-1] / TIP["gap"]))))
    s = arc[-1] / n
    lobes = []
    for i in range(n):
        at = (i + 0.5 + rt.uniform(-0.12, 0.12)) * s
        be = float(np.interp(at, arc, ts))
        px, py = xc + pa * math.cos(be), pb * math.sin(be)
        nx, ny = math.cos(be) / pa, math.sin(be) / pb
        k = math.hypot(nx, ny)
        nx, ny = (1.0 - TIP["turn"]) * nx / k + TIP["turn"], (1.0 - TIP["turn"]) * ny / k
        k = math.hypot(nx, ny)
        nx, ny = nx / k, ny / k
        r = min(TIP["rmax"] * rt.uniform(0.90, 1.08), TIP["fill"] * 0.5 * s * rt.uniform(0.94, 1.06))
        r = max(r, 0.020)
        out = r * rt.uniform(*TIP["length"])
        back = TIP["rib"] * Lt
        b = (px + nx * out, py + ny * out)
        a = (px - nx * back, py - ny * back)
        m = (px - nx * 0.3 * back, py - ny * 0.3 * back)
        lobes.append(dict(a=a, m=m, b=b, taper=TIP["taper"] * back / (back + out), tip_from=TIP_FROM,
                          r=r, dz=-rt.uniform(*TIP["droop"]) * sc))
        if rims is not None:
            rims.append((px, py, nx, ny, be, out))
    return xc, lobes


def tips_swept(Lt, lobes, rims, rs, side, xc, w, palm, notch=True, level=True):
    """PP006: PP005's tips of a fan, each on PP005's rim point and with PP005's radius and rib, given a new length
    and direction: from the tip on the fan's inner side to the one on its outer side (side +1: the +Y side) each
    is longer and turns less towards the fan's axis, so the longest is the outer one and the ends lean outwards.
    No tip ends further along the axis than PP005's furthest. With level, a tip that ends further along the axis
    than the fan's mean is lifted; with notch, a notch is cut into the palm between two tips. Returns the tips, the
    notches and a row per tip."""
    order = sorted(range(len(lobes)), key=lambda i: side * rims[i][4])        # inner side first
    n = len(order)
    new, rows = [None] * n, [None] * n
    xmax = max(q["b"][0] + q["r"] for q in lobes)          # PP005's furthest tip end along the fan's axis
    for rank, i in enumerate(order):
        f = rank / (n - 1)
        px, py, nx, ny, be, _ = rims[i]
        t = lobes[i]
        r = t["r"]
        turn = SWEEP["turn"][0] + (SWEEP["turn"][1] - SWEEP["turn"][0]) * f
        dx, dy = (1.0 - turn) * nx + turn, (1.0 - turn) * ny
        q = math.hypot(dx, dy)
        dx, dy = dx / q, dy / q
        free = (SWEEP["free"][0] + (SWEEP["free"][1] - SWEEP["free"][0]) * f) * rs.uniform(0.97, 1.03)
        out = (free - 1.0) * r
        if SWEEP["xclamp"] and dx > 1e-6:                    # no tip ends further along the axis than PP005's did
            out = max(0.0, min(out, (xmax - r - px) / dx))
        b = (px + dx * out, py + dy * out)
        new[i] = dict(t, b=b, taper=0.0)
        rows[i] = {"rim_deg": round(math.degrees(be), 1), "radius_m": round(r, 4), "free_length_m": round(out + r, 4),
                   "turn": round(turn, 3), "pp005_free_length_m": round(rims[i][5] + r, 4)}
    if level and SWEEP["level"] > 0:                         # the ends that reach furthest along the steep end are lifted
        ends = [new[i]["b"][0] + new[i]["r"] for i in range(n)]
        xm = sum(ends) / n
        for i in range(n):
            lift = SWEEP["level"] * max(0.0, ends[i] - xm)
            new[i] = dict(new[i], dz=new[i]["dz"] + lift)
            rows[i]["lifted_m"] = round(lift, 4)
    cuts = []
    pa, pb = palm * (Lt - xc), palm * w
    for k in range(n - 1):
        i, j = order[k], order[k + 1]
        be = 0.5 * (rims[i][4] + rims[j][4])
        px, py = xc + pa * math.cos(be), pb * math.sin(be)
        nx, ny = math.cos(be) / pa, math.sin(be) / pb
        q = math.hypot(nx, ny)
        nx, ny = nx / q, ny / q
        fk = (k + 0.5) / (n - 1)
        dep = SWEEP["notch"] * (0.7 + 0.6 * fk)
        if dep > 0 and notch:
            cuts.append(((px + nx * 0.06, py + ny * 0.06), (px - nx * dep, py - ny * dep), SWEEP["notch_r"]))
    return new, cuts, [rows[i] for i in order]


def clear_marks(v, t):
    """what the clearance check measures, for one fan: over the figure's ring the lowest height per sector of 15
    degrees (inf where it has none), and how deep it reaches into a figure of each height at 72 places round the
    tree. Vertices and the middles of triangles count, as in the check."""
    pts = np.vstack([v, v[t].mean(1)])
    r = np.hypot(pts[:, 0], pts[:, 1])
    ring = (r >= FIG_D - BODY_R) & (r <= FIG_D + BODY_R)
    low = np.full(24, np.inf)
    if ring.any():
        np.minimum.at(low, (np.degrees(np.arctan2(pts[ring, 1], pts[ring, 0])) % 360 // 15).astype(int) % 24, pts[ring, 2])
    near = pts[(r >= FIG_D - HEAD_R - 0.01) & (r <= FIG_D + HEAD_R + 0.01) & (pts[:, 2] <= max(FIG_HS) + 0.01)]
    deep = np.zeros((len(FIG_HS), 72))
    for i, fh in enumerate(FIG_HS):
        for k in range(72):
            if not len(near):
                break
            ang = math.radians(5.0 * k)
            d = np.hypot(near[:, 0] - FIG_D * math.cos(ang), near[:, 1] - FIG_D * math.sin(ang))
            body = np.where(near[:, 2] <= fh - HEAD_R, np.minimum(BODY_R - d, fh - near[:, 2]), -1.0)
            hd = HEAD_R - np.sqrt(d * d + (near[:, 2] - (fh - HEAD_R)) ** 2)
            deep[i, k] = max(body.max(), hd.max(), 0.0)
    return low, deep


def lifted(v, lift):
    """a fan lifted by lift over the figure's ring; the lift fades out between KEEP_FADE metres from the axis, so
    the fan's end stays where it was"""
    r = np.hypot(v[:, 0], v[:, 1])
    return v + np.stack([np.zeros(len(v)), np.zeros(len(v)), lift * (1.0 - S((r - KEEP_FADE[0]) / (KEEP_FADE[1] - KEEP_FADE[0])))], 1)


def raise_to_keep(v, t, low0, deep0):
    """how far a fan must rise over the ring to be nowhere lower than the PP003 crown's lowest foliage there, in
    each sector of 15 degrees, and to reach nowhere deeper into either figure than the PP003 crown at any of the
    72 places"""
    low, _ = clear_marks(v, t)
    ok = np.isfinite(low) & np.isfinite(low0)
    lift = max(0.0, float((low0[ok] - low[ok]).max())) if ok.any() else 0.0
    for _ in range(80):                          # then step up until no place is deeper
        if (clear_marks(lifted(v, lift), t)[1] <= deep0 + 1e-5).all():
            break
        lift += 0.001
    return lift


def add_fan(row, P, ref=None):
    """builds a fan, and with ref the same fan as PP003 built it (for KEEP, after all fans are built)"""
    v, t, a = fan(P)
    fans.append((v, t, a))
    fan_refs.append(None if ref is None else fan(ref)[:2])
    azd = math.degrees(P["az"]) % 360
    if (BACKING and BACK_MODE == "inward" and (P.get("hang_clear") or BACK5["all"]) and P["tier"] in BACK5["tiers"]
            and any(a0 <= azd <= a1 for a0, a1 in BACK5["az"])):
        sx_, sr_, sz_ = P["spine"]
        vb, tb, ab = fan(dict(P, lobes=[], palm=BACK5["palm"], clip_x=BACK5["start"], clip_end=BACK5["end"], tip_drop=0.0, cuts=(), flat_y=None,
                              w=P["w"] * BACK5["wide"], sag=P["sag"] / BACK5["wide"] ** 2,
                              hang_clear=False, grid=P["grid"] * BACK_COARSE, spine=(sx_, sr_, sz_ - BACK_DROP)))
        ab[:, 1] = 0.0                           # no tip light
        backings.append((vb, tb, ab))
        backing_rows.append({"tier": P["tier"], "azimuth_deg": round(azd, 1), "triangles": int(len(tb))})
    elif BACKING and BACK_MODE == "pp004" and ref is not None and P.get("hang_clear") and P["tier"] in BACKING_TIERS:
        sx_, sr_, sz_ = ref["spine"]
        if BACK_LOBES:
            xr = ref["xc"]
            shr = lambda p: (xr + (p[0] - xr) * BACK_SHRINK, p[1] * BACK_SHRINK)
            blobes = [dict(q, a=shr(q["a"]), b=shr(q["b"]), r=q["r"] * BACK_SHRINK) for q in ref["lobes"]]
            bpalm = ref["palm"]
        else:
            blobes, bpalm = [], BACK_PALM
        vb, tb, ab = fan(dict(ref, pp003_form=False, clip_x=BACK_CLIP, grid=ref["grid"] * BACK_COARSE, lobes=blobes, palm=bpalm,
                              tip_drop=0.0, spine=(sx_, sr_, sz_ - BACK_DROP)))
        ab[:, 1] = 0.0                           # no tip light
        backings.append((vb, tb, ab))
        backing_rows.append({"tier": P["tier"], "azimuth_deg": round(math.degrees(P["az"]) % 360, 1), "triangles": int(len(tb))})
    sx, sr, sz = P["spine"]
    row.update({"azimuth_deg": round(math.degrees(P["az"]) % 360, 1), "attach_m": round(float(np.interp(0.0, sx, sz)), 3),
                "reach_m": round(float(np.interp(P["Lt"], sx, sr)), 3), "tip_height_m": round(float(np.interp(P["Lt"], sx, sz)), 3),
                "length_m": round(P["Lt"], 3), "half_width_m": round(P["w"], 3), "lobes": len(P["lobes"]),
                "lobe_radius_m": round(float(np.mean([q["r"] for q in P["lobes"]])), 3), "triangles": int(len(t))})
    if row.get("fingers"):
        row["tips"] = len(P["lobes"])
        row["hero"] = P["tier"] in HERO_TIERS and HERO_AZ[0] <= math.degrees(P["az"]) % 360 <= HERO_AZ[1]
    fan_rows.append(row)


hook_rows = []
rf = random.Random(1000 * SEED + 4242)          # PP004: the fingers' own random numbers
rt = random.Random(1000 * SEED + 5151)          # PP005: the tips' own random numbers
rs = random.Random(1000 * SEED + 6262)          # PP006: the swept tips' own random numbers
FINGER_PALMS = dict(FINGER, palm=FINGER_PALM_PALMS)
FINGER_1 = dict(FINGER, fill=FINGER_T1["fill"], palm=FINGER_T1["palm"])
FINGER_PALMS_1 = dict(FINGER, fill=FINGER_T1["fill"], palm=FINGER_T1["palm_palms"])
for ti, T in enumerate(TIERS):
    n = T["n"]
    for k in range(n):
        az = FIRST_AZ[T["name"]] + 360.0 * k / n + rng.uniform(-0.20, 0.20) * 360.0 / n
        size = T["reach"] / 1.03
        odd = (k % 2 == 1) and not (n % 2 == 1 and k == n - 1)      # in a tier of odd count the last fan stays low
        tipz = T["tipz"] + rng.uniform(-0.05, 0.05) * size ** 0.5 + STAGGER * (0.10 if odd else T["low"]) * size
        reach = T["reach"] * REACH * rng.uniform(0.95, 1.05) * (1.0 - STAGGER * (0.08 if odd else -0.03))
        lift = T["lift"] + rng.uniform(-6, 9)
        th1 = T["th1"] + rng.uniform(-7, 7)
        lift_from = 0.72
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
            # of that bough's reach: the clearance under the tree stays PP002's.
            rr = np.linspace(0.30, 0.90 * float(plain[1][-2]), 60)
            raised = max(0.0, float(np.max(np.interp(rr, plain[1], plain[2]) - np.interp(rr, sr, sz))))
            sz = sz + raised
            hook_rows.append({"tier": T["name"], "bough": k, "end_pitch_deg": hook[0], "turn_from_share": hook[1],
                              "reach_factor": hook[2], "rise_m": hook[3], "raised_to_keep_the_clearance_m": round(raised, 3),
                              "end_height_m": round(float(np.interp(Lt, sx, sz)), 3),
                              "end_height_without_hook_m": round(float(np.interp(plain[3], plain[0], plain[2])), 3)})
        sc = max(0.42, min(1.0, w / 0.34))
        key_ = (T["name"], k)
        nsub = 3 if key_ in SPRAYS3 else 2 if key_ in SPRAYS2 else 1
        away = math.sin(math.radians(az)) > 0.5                       # the end points away from both cameras
        fingered = nsub == 1 and not away and T["name"] not in NO_FINGERS
        st = rng.getstate()
        fp = FINGER_PALMS_1 if T["name"] == "t1" else FINGER_PALMS
        xc, lobes = lobes_for(Lt, w, nlobe, sc, rng, finger=fp if fingered else None, rf=rf)
        if fingered:                             # PP003's lobes for the same fan, from the same random numbers
            st_after = rng.getstate()
            rng.setstate(st)
            xc0, lobes0 = lobes_for(Lt, w, nlobe, sc, rng)
            assert rng.getstate() == st_after
        else:
            xc0, lobes0 = xc, lobes
        if fingered:                             # PP005: tips in place of PP004's fingers
            xc, lobes = tips_for(Lt, w, sc, rt, TIP["palm_palms"])
        sag, roll, skew = rng.uniform(0.09, 0.12) * T["sag"], rng.uniform(-0.10, 0.10), rng.uniform(-0.05, 0.05)
        base = {"tier": T["name"], "bough": k, "lifted": bool(brk), "hooked": bool(hook)}
        if nsub == 1:
            P = dict(tier=T["name"], az=math.radians(az), Lt=Lt, xc=xc, w=w, lobes=lobes, scale=sc, spine=(sx, sr, sz),
                     sag=sag * sc / (w * w), roll=roll, skew=skew, grid=max(sc, 0.55) * (BACK_GRID if away else 1.0),
                     palm=TIP["palm_palms"] if fingered else PALM, hang_clear=fingered,
                     tip_drop=drop_at(az) if fingered and T["name"] in TIP_TIERS else 0.0, swing=SWING.get(key_))
            if key_ in SWING:
                base = dict(base, swing=_swing_row(SWING[key_]))
            add_fan(dict(base, kind="palm", fingers=fingered), P,
                    ref=dict(P, pp003_form=True, hang_clear=False, tip_drop=0.0, xc=xc0, lobes=lobes0, palm=PALM, grid=max(sc, 0.55) * (PP003_BACK_GRID if away else 1.0)))
            continue
        # a spray: the fans share the bough's line; a shorter one is that line cut short
        r2 = random.Random(1000 * SEED + 37 * ti + k + 5)
        side = 1.0 if r2.random() < 0.5 else -1.0
        low = T["name"] != "t1"                   # the lowest tier keeps its underside where PP002 had it
        if nsub == 3:
            plan = [(0.0, 1.0, r2.uniform(0.50, 0.54), 0.0 if low else 0.02),
                    (side * r2.uniform(0.58, 0.68), r2.uniform(0.80, 0.86), r2.uniform(0.44, 0.50), -0.03 if low else 0.0),
                    (-side * r2.uniform(0.54, 0.64), r2.uniform(0.88, 0.94), r2.uniform(0.42, 0.48), -0.02 if low else 0.0)]
        else:
            plan = [(side * 0.28, 1.0, r2.uniform(0.56, 0.60), 0.0),
                    (-side * r2.uniform(0.46, 0.54), r2.uniform(0.82, 0.90), r2.uniform(0.48, 0.54), -0.025)]
        # PP004: from here r2p draws what PP003's r2 drew (lobes, then sag, roll and skew of each fan), and r2 draws
        # the fingers. Each spray fan keeps PP003's sag, roll and skew.
        r2p = random.Random()
        r2p.setstate(r2.getstate())
        for si, (off, share, wf, dz) in enumerate(plan):
            ws = w * wf
            x2, rr2, z2, L2 = (sx, sr, sz, Lt) if share > 0.999 else cut_spine(sx, sr, sz, Lt, share)
            azs = az + math.degrees(off * w / max(float(np.interp(L2, x2, rr2)), 0.30))
            scs = max(SPRAY_SC, min(1.0, ws / 0.34))
            nl = max(4, int(round(end_arc(L2, ws)[2] / FINGER_GAP)))
            fs = FINGER_1 if T["name"] == "t1" else FINGER
            xcs, lobes_s = lobes_for(L2, ws, nl, scs, r2, FINGER_SPLAY, finger=fs, rf=rf)
            rims_s = []
            xcs, lobes_s = tips_for(L2, ws, scs, rt, TIP["palm"], rims_s)  # PP005: tips in place of PP004's fingers
            cuts_s, sweep_row, flat_y = (), None, None
            if key_ in SWEEP_BOUGHS:                                       # PP006: swept tips
                dev = (azs - 270.0 + 180.0) % 360.0 - 180.0
                sside = 1.0 if dev >= -SIDE_DEAD else -1.0
                lobes_s, cuts_s, trows = tips_swept(L2, lobes_s, rims_s, rs, sside, xcs, ws, TIP["palm"],
                                                     notch=abs(dev) >= SWEEP["notch_skip"] and T["name"] in SWEEP["notch_tiers"], level=abs(dev) >= SWEEP["level_skip"])
                flat_y = TIP["palm"] * ws if SWEEP["flat"] else None
                sweep_row = {"side": "+Y" if sside > 0 else "-Y", "tips": trows, "notches": len(cuts_s)}
            nl0 = max(4, int(round(end_arc(L2, ws)[2] / PP003_SPRAY["gap"])))
            xc0, lobes0 = lobes_for(L2, ws, nl0, scs, r2p, PP003_SPRAY["splay"])     # PP003's lobes for the same fan
            P = dict(tier=T["name"], az=math.radians(azs), Lt=L2, xc=xcs, w=ws, lobes=lobes_s, scale=scs,
                     spine=(x2, rr2, z2 + dz), sag=r2p.uniform(0.09, 0.12) * T["sag"] * scs / (ws * ws),
                     roll=roll + r2p.uniform(-0.06, 0.06), skew=r2p.uniform(-0.04, 0.04), grid=FINGER_GRID, palm=TIP["palm"], hang_clear=True,
                     tip_drop=drop_at(azs) if T["name"] in TIP_TIERS else 0.0, cuts=cuts_s, flat_y=flat_y)
            srow = dict(base, kind="spray fan", fan_of_bough=si, share_of_bough_length=round(share, 3), hooked=bool(hook) and si == 0, fingers=True)
            if sweep_row:
                srow["sweep"] = sweep_row
            add_fan(srow, P,
                    ref=dict(P, pp003_form=True, hang_clear=False, tip_drop=0.0, xc=xc0, lobes=lobes0, grid=PP003_SPRAY["grid"], palm=PP003_SPRAY["palm"]))

r4 = random.Random(1000 * SEED + 613)            # PP004: the half tiers
half_rows = []
for H in (HALF if HALF_ON else []):
    for k, az0 in enumerate(H["az"]):
        az = az0 + r4.uniform(-6, 6)
        reach = H["reach"] * r4.uniform(0.94, 1.04)
        tipz = H["tipz"] + r4.uniform(-0.03, 0.03)
        th1, lift = H["th1"] + r4.uniform(-6, 6), H["lift"] + r4.uniform(-5, 6)
        w = H["w"] * r4.uniform(0.92, 1.06)
        sx, sr, sz, Lt = spine(reach, tipz, H["th0"], th1, lift, 0.0)
        sc = max(0.42, min(1.0, w / 0.34))
        xc, lobes = lobes_for(Lt, w, r4.randint(*H["lobes"]), sc, r4, FINGER_SPLAY + 8, finger=FINGER_PALMS, rf=rf)
        xc, lobes = tips_for(Lt, w, sc, rt, TIP["palm"])              # PP005: tips in place of PP004's fingers
        add_fan({"tier": H["name"], "bough": k, "lifted": False, "hooked": False, "kind": "half tier", "fingers": True},
                dict(tier=H["name"], az=math.radians(az), Lt=Lt, xc=xc, w=w, lobes=lobes, scale=sc, spine=(sx, sr, sz),
                     sag=r4.uniform(0.09, 0.12) * sc / (w * w), roll=r4.uniform(-0.08, 0.08), skew=r4.uniform(-0.04, 0.04),
                     grid=max(sc, HALF_GRID), palm=TIP["palm"], hang_clear=True))

# ---------------------------------------------------------------- liners, sleeve and leader
# Under every tier a dark cone closes the gaps between its fans, so that a gap shows deep green and not the
# ground behind the tree. A dark sleeve hides the trunk inside the crown, and a short leader ends the top.
L_SIDES = 18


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
for T in TIERS[:5]:
    sx, sr, sz, Lt = spine(T["reach"] * REACH, T["tipz"], T["th0"], T["th1"], T["lift"], T["hold"])
    sc = max(0.42, min(1.0, T["w"] / 0.34))
    r_out = LINER_OUT * T["reach"] * REACH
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

# PP004. KEEP: the PP003 crown below the figures' heads is every fan as PP003 built it and the liners (the sleeve is
# inside the collider). Each fan of PP004 that is not PP003's own (a changed fan, a half tier) is raised over the
# ring until it is nowhere lower and reaches nowhere deeper than that crown. A fan that is PP003's own is no lower
# and no deeper than the crown it belongs to.
# PP005. KEEP is PP004's crown as delivered, read from its GLB: every fan, backing and liner of PP005 is raised over
# the ring until it is nowhere lower than that crown in any sector of 15 degrees and reaches nowhere deeper into
# either figure at any of the 72 places.
def pp005_crown():
    raw = open(PP005_GLB, "rb").read()
    jl = int.from_bytes(raw[12:16], "little")
    gj = json.loads(raw[20:20 + jl])
    bl = int.from_bytes(raw[20 + jl:24 + jl], "little")
    blob = raw[28 + jl:28 + jl + bl]

    def acc(i):
        a = gj["accessors"][i]
        bv = gj["bufferViews"][a["bufferView"]]
        n = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]])
        return np.frombuffer(blob, dtype=dt, count=a["count"] * n, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)
    node = next(n for n in gj["nodes"] if n.get("name") == "ENV005_Pine_PP005_Crown")
    vs, ts, base = [], [], 0
    for prim in gj["meshes"][node["mesh"]]["primitives"]:
        p = acc(prim["attributes"]["POSITION"]).astype(float)
        vs.append(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1))          # glTF Y up to Blender Z up
        ts.append(acc(prim["indices"]).reshape(-1, 3).astype(np.int64) + base)
        base += len(p)
    return np.concatenate(vs), np.concatenate(ts)


PP005_SHA = __import__("hashlib").sha256(open(PP005_GLB, "rb").read()).hexdigest()
_v4, _t4 = pp005_crown()
LOW0, DEEP0 = clear_marks(_v4, _t4)
# PP005. FLOOR: no fan reaches lower than PP004's lowest foliage; a fan whose deeper tip drop takes it lower is lifted
# whole by the difference.
FLOOR_ON = env("FLOOR", 1)
FLOOR_Z = float(min(_v4[:, 2].min(), _v4[_t4].mean(1)[:, 2].min()))     # PP006: PP005's lowest, no margin
for i, f in enumerate(fans):
    lift = raise_to_keep(f[0], f[1], LOW0, DEEP0)
    vv = lifted(f[0], lift)
    low_ = float(min(vv[:, 2].min(), vv[f[1]].mean(1)[:, 2].min()))
    up_ = max(0.0, FLOOR_Z - low_) if FLOOR_ON else 0.0
    vv = vv + np.array([0.0, 0.0, up_])
    fans[i] = (vv, f[1], f[2])
    fan_rows[i]["raised_to_keep_pp005_clearance_m"] = round(lift, 4)
    fan_rows[i]["raised_to_pp005_lowest_m"] = round(up_, 4)
for i, (vb, tb, ab) in enumerate(backings):
    lift = raise_to_keep(vb, tb, LOW0, DEEP0)
    backings[i] = (lifted(vb, lift), tb, ab)
    backing_rows[i]["raised_to_keep_pp005_clearance_m"] = round(lift, 4)
for i, (vl, tl) in enumerate(liners):
    lift = raise_to_keep(vl, tl, LOW0, DEEP0)
    liners[i] = (lifted(vl, lift), tl)
    liner_rows[i]["raised_to_keep_pp005_clearance_m"] = round(lift, 4)
SLEEVE = [(SLEEVE_Z0, -0.012), (SLEEVE_Z0 + 0.05, 0.030), (1.80, 0.034), (2.20, 0.038), (2.45, 0.044), (2.58, 0.052)]
LEADER = [(2.66, 0.058), (2.72, 0.050), (2.78, 0.040), (2.82, 0.030)]      # ends inside the bell (PP003 0.070 at 2.66 m)
LEADER_FROM = 2.62
sprof = [(0.0, SLEEVE_Z0)] + [(trunk_radius(z) + d, z) for z, d in SLEEVE] + [(r, z) for z, r in LEADER] + [(0.0, 2.835)]
sleeve_v, sleeve_t = lathe(sprof, L_SIDES, 0.03)

# PP004. The bell: the leader's tip as one closed shell turned about the axis, a small tapered cone over two short
# skirts whose rims break into hanging lobes of unequal size, as the painted pine's tip. A profile point carries
# (radius, height, skirt weight, skirt): the weight scales how much a lobe swells and hangs there.
BELL_PROFILE = [(0.0, 2.952, 0.0, 0), (0.010, 2.940, 0.0, 0), (0.021, 2.917, 0.1, 0), (0.036, 2.890, 0.4, 0),
                (0.053, 2.868, 0.8, 0), (0.066, 2.853, 1.0, 0), (0.057, 2.846, 1.0, 0), (0.036, 2.851, 0.3, 0),
                (0.030, 2.841, 0.0, 0), (0.043, 2.826, 0.3, 1), (0.065, 2.803, 0.6, 1), (0.088, 2.781, 0.85, 1),
                (0.106, 2.763, 1.0, 1), (0.094, 2.755, 1.0, 1), (0.059, 2.762, 0.3, 1), (0.047, 2.748, 0.0, 1),
                (0.060, 2.730, 0.3, 2), (0.090, 2.705, 0.6, 2), (0.122, 2.682, 0.85, 2), (0.142, 2.664, 1.0, 2),
                (0.128, 2.656, 1.0, 2), (0.080, 2.664, 0.3, 2), (0.062, 2.650, 0.0, 2), (0.062, 2.600, 0.0, 2),
                (0.0, 2.600, 0.0, 2)]
BELL_SKIRTS = [dict(lobes=5, phase=12.0, swell=0.22, hang=0.020), dict(lobes=6, phase=40.0, swell=0.24, hang=0.030),
               dict(lobes=7, phase=25.0, swell=0.24, hang=0.036)]
BELL_SIDES = 48


def bell():
    """the bell's vertices, triangles and per vertex the share of a lobe's tip (for the light)"""
    rb = random.Random(1000 * SEED + 311)
    size = [[rb.uniform(0.72, 1.0) for _ in range(S_["lobes"])] for S_ in BELL_SKIRTS]
    vs, tipv, ts = [], [], []
    m = len(BELL_PROFILE)
    for i, (r, z, wgt, sk) in enumerate(BELL_PROFILE):
        S_ = BELL_SKIRTS[sk]
        ax, ay = trunk_axis(z)
        for k in range(BELL_SIDES):
            a = 2 * math.pi * k / BELL_SIDES
            u = S_["lobes"] * (a - math.radians(S_["phase"])) / (2 * math.pi)
            j = int(math.floor(u + 0.5)) % S_["lobes"]
            lob = max(0.0, math.cos(2 * math.pi * u)) ** 1.5 * size[sk][j]
            rr = r * (1.0 + S_["swell"] * wgt * (lob - 0.35))
            vs.append((ax + rr * math.cos(a), ay + rr * math.sin(a), z - S_["hang"] * wgt * lob))
            tipv.append(wgt * lob)
    for i in range(m - 1):
        for k in range(BELL_SIDES):
            p, q = i * BELL_SIDES + k, i * BELL_SIDES + (k + 1) % BELL_SIDES
            c, d = (i + 1) * BELL_SIDES + (k + 1) % BELL_SIDES, (i + 1) * BELL_SIDES + k
            if BELL_PROFILE[i][0] > 1e-6:
                ts.append((p, q, c))
            if BELL_PROFILE[i + 1][0] > 1e-6:
                ts.append((p, c, d))
    vs, ts = np.array(vs), np.array(ts, dtype=np.int64)
    # the two poles are rings of one point each: weld them
    keep = np.arange(len(vs))
    for i in (0, m - 1):
        keep[i * BELL_SIDES:(i + 1) * BELL_SIDES] = i * BELL_SIDES
    ts = keep[ts]
    ts = ts[(ts[:, 0] != ts[:, 1]) & (ts[:, 1] != ts[:, 2]) & (ts[:, 0] != ts[:, 2])]
    used = np.zeros(len(vs), dtype=bool)
    used[ts.ravel()] = True
    renum = np.cumsum(used) - 1
    vs, ts, tipv = vs[used], renum[ts], np.array(tipv)[used]
    if volume(vs, ts) < 0.0:
        ts = ts[:, ::-1].copy()
    return vs, ts, tipv


bell_v, bell_t, bell_tip = bell()
bell_a = np.stack([np.full(len(bell_v), 0.9), bell_tip, np.ones(len(bell_v))], axis=1)

# ---------------------------------------------------------------- assemble the crown
dark = lambda v: np.concatenate([np.full((len(v), 1), 0.15), np.zeros((len(v), 1)), np.ones((len(v), 1))], axis=1)
parts = (fans + backings + [(bell_v, bell_t, bell_a)] + [(v, t, dark(v)) for v, t in liners]
         + [(sleeve_v, sleeve_t, dark(sleeve_v))])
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
is_body = (part_id >= len(fans) + len(backings)) & (V[:, 2] < LEADER_FROM)
# PP005: the crown's triangles by kind, in the order they are stored, for the check's ID renders
kinds = ["fan"] * len(fans) + ["backing"] * len(backings) + ["bell"] + ["liner"] * len(liners) + ["sleeve"]
part_ranges, t0_ = [], 0
for kd, (v_, t_, a_) in zip(kinds, parts):
    if part_ranges and part_ranges[-1]["kind"] == kd:
        part_ranges[-1]["to"] += len(t_)
    else:
        part_ranges.append({"kind": kd, "from": t0_, "to": t0_ + len(t_),
                            "first_triangle_middle_m": [round(float(c), 4) for c in v_[t_[0]].mean(0)]})
    t0_ += len(t_)

for pi, (v, t, a) in enumerate(parts):          # every part is a closed shell that faces outwards
    assert volume(v, t) > 0.0, ("part %d faces inwards" % pi, volume(v, t))
fn = np.cross(V[Tt[:, 1]] - V[Tt[:, 0]], V[Tt[:, 2]] - V[Tt[:, 0]])
VN = np.zeros_like(V)
for c in range(3):
    np.add.at(VN, Tt[:, c], fn)
VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)

# ---------------------------------------------------------------- authored light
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
key_dirs = []
kx = np.cross(KEY_DIR, [0, 0, 1.0])
kx /= np.linalg.norm(kx)
ky = np.cross(KEY_DIR, kx)
for i in range(7):                        # the key light: a cone 9 degrees wide
    a, rr = ga * i, math.tan(math.radians(9)) * math.sqrt((i + 0.5) / 7)
    d = KEY_DIR + kx * rr * math.cos(a) + ky * rr * math.sin(a)
    key_dirs.append(Vector(d / np.linalg.norm(d)))

zen_dirs = [Vector((0, 0, 1))]
for i in range(6):                        # straight up and six directions 18 degrees off it
    a = 2 * math.pi * i / 6
    zen_dirs.append(Vector((math.sin(math.radians(18)) * math.cos(a), math.sin(math.radians(18)) * math.sin(a), math.cos(math.radians(18)))))
AO_DIST = 0.50
nV = len(V)
ao = np.ones(nV)
sky = np.ones(nV)
key = np.ones(nV)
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
        nk = float(n @ KEY_DIR)
        if nk > 0.02:
            k_open = sum(1 for d in key_dirs if bvh.ray_cast(o, d, 4.0)[0] is None)
            key[i] = (k_open / len(key_dirs)) * min(1.0, nk * 1.25) ** 0.8
        else:
            key[i] = 0.0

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


ao, sky, key, zen = smooth(ao), smooth(sky), smooth(key), smooth(zen, 3)
LOOK = dict(base=env("BASE", 0.04), sky=env("SKY", 0.42), key=env("KEY", 0.56), tip=env("TIP", 0.10), band=env("BAND", 0.48),
            ao=env("AO", 0.16), rise=env("RISE", 0.05), warm_key=env("WARM_KEY", 1.15), warm_sky=env("WARM_SKY", 0.15),
            body=env("BODY", 0.06), tip_key=env("TIP_KEY", 0.20), warm_tip=env("WARM_TIP", 0.35), notch=env("NOTCH", 0.06))
# PP005: a tip that faces the key light is lighter and warmer by tip_key and warm_tip times its tip share and its key
# light; the end of a fan between its tips is darker by notch (fans only). The far side has no key light and keeps
# PP004's values.
tipw = A[:, 1]
hrel = np.clip((V[:, 2] - 0.9) / 2.05, 0, 1)
band = LOOK["band"] + (1.0 - LOOK["band"]) * zen          # under the tier above, the light falls to this share
is_fan = part_id < len(fans)
end_zone = np.where(is_fan, S((A[:, 0] - 0.55) / 0.25), 0.0)
value = (LOOK["base"] + band * (LOOK["sky"] * sky + LOOK["key"] * key + LOOK["tip"] * tipw * (0.35 + 0.65 * sky)
                                + LOOK["tip_key"] * tipw * key)
         + LOOK["ao"] * (ao - 0.5) + LOOK["rise"] * (hrel - 0.5) - LOOK["notch"] * end_zone * (1.0 - tipw))
warm = (LOOK["warm_key"] * key * (0.55 + 0.45 * tipw) + LOOK["warm_sky"] * sky + LOOK["warm_tip"] * tipw * key) * band - 0.08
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
img_pal = make_image("pine_pp006_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("pine_pp006_bark", BW, BH, bark_fn)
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
crown = mesh_object(NAME + "_Crown", V, Tt, pal_uv, make_mat("pine_pp006_foliage", img_pal, 0.80, 0.25))
trunk = mesh_object(NAME + "_Trunk", t_verts, t_faces, t_uv, make_mat("pine_pp006_bark", img_bark, 0.86, 0.15))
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
info = {"version": VER, "seed": SEED, "silhouette_only": SIL,
        "triangles": tri(trunk) + tri(crown), "trunk_tris": tri(trunk), "crown_tris": tri(crown),
        "fan_tris": int(sum(len(f[1]) for f in fans)), "liner_tris": int(sum(len(t) for v, t in liners)),
        "sleeve_tris": int(len(sleeve_t)),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "crown_size_m": [round(float(V[:, i].max() - V[:, i].min()), 3) for i in range(3)],
        "crown_lowest_m": round(float(V[:, 2].min()), 3),
        "fans": fan_rows, "fan_count": len(fans), "lobes": int(sum(r["lobes"] for r in fan_rows)),
        "boughs": sum(T["n"] for T in TIERS), "palms": sum(1 for r in fan_rows if r["kind"] == "palm"),
        "spray_fans": sum(1 for r in fan_rows if r["kind"] == "spray fan"),
        "half_tier_fans": sum(1 for r in fan_rows if r["kind"] == "half tier"),
        "fingered_fans": sum(1 for r in fan_rows if r.get("fingers")),
        "tips": dict(TIP, count=TIP_N, light_from_share=TIP_FROM, grid_share_on_spray_fans=FINGER_GRID,
                     fans=sum(1 for r in fan_rows if "tips" in r), total=int(sum(r.get("tips", 0) for r in fan_rows))),
        "swing": [dict(tier=k[0], bough=k[1], **_swing_row(v)) for k, v in SWING.items()],
        "sweep": dict(SWEEP, boughs=[list(q) for q in SWEEP_BOUGHS], side_dead_deg=SIDE_DEAD,
                      fans=sum(1 for r in fan_rows if "sweep" in r)),
        "hero": {"tiers": list(HERO_TIERS), "azimuth_deg": list(HERO_AZ),
                 "fans": [{"tier": r["tier"], "bough": r["bough"], "kind": r["kind"], "azimuth_deg": r["azimuth_deg"], "tips": r["tips"]}
                          for r in fan_rows if r.get("hero")]},
        "pp004_fingers_drawn_for_the_random_numbers": dict(FINGER, splay_deg=FINGER_SPLAY, gap_m=FINGER_GAP),
        "half_tiers": HALF,
        "boughs_as_sprays": {"of_three": sorted(list(q) for q in SPRAYS3), "of_two": sorted(list(q) for q in SPRAYS2)},
        "spray": {"least_scale": SPRAY_SC, "lobes": "fingers"},
        "hooks": hook_rows,
        "bell": {"pieces": 1, "triangles": int(len(bell_t)), "sides": BELL_SIDES, "profile_r_z_weight_skirt": BELL_PROFILE,
                 "skirts": BELL_SKIRTS, "tip_m": BELL_PROFILE[0][1]},
        "back_grid_factor": BACK_GRID, "no_fingers": list(NO_FINGERS),
        "backing": {"pieces": len(backings), "triangles": int(sum(len(b[1]) for b in backings)), "mode": BACK_MODE,
                    "tiers": list(BACK5["tiers"]) if BACK_MODE == "inward" else list(BACKING_TIERS),
                    "azimuth_windows_deg": [list(p) for p in BACK5["az"]],
                    "outline": ("the fan's own outline without its tips, drawn in to %.2f of its size" % BACK5["palm"]) if BACK_MODE == "inward"
                    else "PP003's palm and lobes, the lobes drawn in to %.2f of their size" % BACK_SHRINK,
                    "from_share_of_length": BACK5["start"] if BACK_MODE == "inward" else BACK_CLIP,
                    "to_share_of_length": BACK5["end"] if BACK_MODE == "inward" else None,
                    "width_times_the_fan": BACK5["wide"] if BACK_MODE == "inward" else 1.0,
                    "also_under_fans_without_tips": bool(BACK5["all"]),
                    "lower_m": BACK_DROP, "grid_coarser": BACK_COARSE, "rows": backing_rows},
        "liner_out_share_of_reach": LINER_OUT,
        "tip_drop_m": TIP_DROP, "tip_drop_tiers": list(TIP_TIERS),
        "tip_drop_front": {"m": TIP_DROP_FRONT, "facing_azimuths_deg": list(DROP_AZ), "within_deg": FRONT_HALF, "ramp_deg": FRONT_SOFT}, "finger_t1": FINGER_T1,
        "hang_m": {"from_radius": HANG_R, "from_height": HANG_Z},
        "keep": {"figure_distance_m": FIG_D, "body_radius_m": BODY_R, "head_radius_m": HEAD_R, "figure_heights_m": FIG_HS,
                 "ring_sector_deg": 15, "places": 72, "below_m": KEEP_TOP, "lift_fades_m": KEEP_FADE, "pp003_spray": PP003_SPRAY,
                 "pp003_back_grid_factor": PP003_BACK_GRID,
                 "against": "pine_pp005.glb's crown", "pp005_glb_sha256": PP005_SHA,
                 "fans_raised": sum(1 for r in fan_rows if r.get("raised_to_keep_pp005_clearance_m", 0) > 0),
                 "greatest_raise_m": max([r.get("raised_to_keep_pp005_clearance_m", 0.0) for r in fan_rows]),
                 "backings_raised": sum(1 for r in backing_rows if r.get("raised_to_keep_pp005_clearance_m", 0) > 0),
                 "liners_raised": sum(1 for r in liner_rows if r.get("raised_to_keep_pp005_clearance_m", 0) > 0),
                 "floor_m": round(FLOOR_Z, 4) if FLOOR_ON else None,
                 "fans_raised_to_the_floor": sum(1 for r in fan_rows if r.get("raised_to_pp005_lowest_m", 0) > 0),
                 "greatest_raise_to_the_floor_m": max([r.get("raised_to_pp005_lowest_m", 0.0) for r in fan_rows])},
        "fan_shape": {"widest_at_share_of_length": XC, "lobes_from_to_deg": BETA, "palm_share": PALM, "lobe_fill": LOBE_FILL},
        "tiers": [{k: T[k] for k in ("name", "tipz", "reach", "n", "w", "lobes", "th0", "th1", "lift", "hold", "sag", "low")} for T in TIERS],
        "breakers": [{"tier": k[0], "fan": k[1], "reach_factor": v[0], "lift_deg": v[1], "rise_m": v[2]} for k, v in BREAKERS.items()],
        "grid_m": {"along_near_trunk": GX_IN, "along_at_end": GX_OUT, "across": GY}, "wrap": WRAP,
        "liners": liner_rows, "collider_radius_m": COLLIDER_R,
        "crown_triangle_ranges": part_ranges,
        "trunk": {"sides": TRUNK_SIDES, "profile_m": TRUNK_R, "ridges": RIDGES, "ridge_share": RIDGE_A,
                  "radius_m": {("%.2f" % z): {"least": round(min(ring(z)), 3), "greatest": round(max(ring(z)), 3)}
                               for z in (0.0, 0.15, 0.30, 0.45, 0.60, 0.90, 1.20)},
                  "lean_m_per_m": LEAN},
        "sleeve_m": {"from": round(SLEEVE_Z0, 3), "over_trunk": SLEEVE}, "leader_profile_m": LEADER,
        "light": dict(LOOK, key_direction_blender=[round(float(v), 4) for v in KEY_DIR], ao_distance_m=AO_DIST,
                      rays={"ambient": NRAY, "sky": len(sky_dirs), "key": len(key_dirs), "overhead": len(zen_dirs)}),
        "palette_cool": COOL, "palette_warm": WARM, "palette_rows_hex": PAL_ROWS,
        "bark": {"colours": BARK, "grain": GRAIN, "v_span_m": BARK_V_SPAN, "u_repeats": BARK_U_REPS,
                 "image": [BW, BH]}, "bark_mean_hex_8px_grid": hex8(bark_mean)}
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
pc = lambda a: [round(float(np.percentile(a[~is_body], q)), 3) for q in (5, 25, 50, 75, 90, 97, 100)]
info["light"]["value_percentiles_5_25_50_75_90_97_100"] = pc(value)
info["light"]["warmth_percentiles_5_25_50_75_90_97_100"] = pc(warm)
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
print("VALUE", pc(value), "WARM", pc(warm))
print("BUILD_PP006", STEM, "tris", info["triangles"], "crown", info["crown_tris"], "fans", len(fans), "size", info["size_m"],
      "lowest", info["crown_lowest_m"])
