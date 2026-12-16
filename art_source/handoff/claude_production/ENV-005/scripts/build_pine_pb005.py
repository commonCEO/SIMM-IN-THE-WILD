"""ENV-005 pine PB005 (Fable). The colour study of PB004 that Codex asked for at 3974e03: the same tree with
soft light on some upward-facing outer shoulders of the second, third and fourth tiers. Deterministic.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pb005.py -- <out_dir> [seed] [silhouette]

Writes <out_dir>/pine_pb005.blend and pine_pb005_build_info.json. Export the saved .blend with
export_glb_no_tangents.py. A PB005_<NAME> variable in the environment replaces a default; the delivered build sets
none. PB005_LIGHT_CACHE=<dir> keeps the ray-cast light arrays between trial runs (they are checked against a hash
of the crown's vertices and faces); the delivered build does not set it.

This file is build_pine_pb004.py with the changes below. Every vertex, face, normal, random draw, the trunk, the
two images and both materials' values are PB004's. check_pb005.py proves it on the exported GLB.

  shoulders  After PB004's paint is worked out, some sprays of t2, t3 and t4 (the boughs and strengths are drawn
             with their own random generator, so the geometry's draws stay PB004's) take a broad soft light: their
             place on the palette moves towards SH_TOP and their warmth towards SH_WARM, by a weight that is the
             spray's strength times four soft factors: the vertex lies on the outer part of its bough (place from
             SH_PLACE), faces up (normal's height from SH_UP), has nothing over it (the overhead share "zen" from
             SH_ZEN) and is not on a tapered tip (tip weight, SH_TIP). The weight is smoothed over each spray's
             mesh (SH_SMOOTH rounds), so the light has no edge. A tier has boughs without it, and no two unlit
             boughs of a tier stand side by side, so the light breaks round the tier and is not a ring. Nothing
             depends on the side of the tree: the tree has no lit side to bake.
  names      ENV005_Pine_PB005, its _Trunk and _Crown, materials and images pine_pb005_*.

The text below is PB004's builder's. It holds for PB005 except where the lines above say otherwise.

ENV-005 pine PB004 (Fable). One reusable smaller framing pine: the revision of PB003 that Codex asked for at
7c3f0d5. Deterministic.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pb004.py -- <out_dir> [seed] [silhouette]

Writes <out_dir>/pine_pb004.blend and pine_pb004_build_info.json (with "silhouette": the same tree without the
painted light, as pine_pb004_silhouette.*). Export the saved .blend with export_glb_no_tangents.py. A PB004_<NAME>
variable in the environment replaces a default; the delivered build sets none.

This file is build_pine_pb003.py with the changes below. The trunk, the foot, the leader, the tuft, the sleeve
(the dark core), the palette, the bark, the two materials' values, the paint formula with no side key and the five
tiers' boughs are PB003's. Every PB003 spray keeps its row, line, width and random draws except where the lines
below say otherwise.

What PB004 changes against PB003 (Codex at 7c3f0d5: the uncovered smooth core shows as a dark cone under the tuft,
as upper sprays standing apart from the tip and as black hollows between the lower tiers; some ends read as
squared, scalloped pads; the tiers blend into each other):

  tuck       The upper sprays start at the leader. A middle or outer spray of the fourth tier has its root at 0.25
             of where PB003's stood along its bough, one of the fifth tier at 0.30 (TUCK). The third tier and every
             inner row are unchanged. (At 0.08 the fifth tier's sprays widened the tuft's rim to 0.24 m.)
  interior   Interior sprays: in each gap between two neighbouring boughs of the first four tiers, two sprays (one
             under the first tier) leave the core at the height of the two boughs' roots (INTERIOR "under": 0.03 to
             0.04 m above their mean, less a random 0 to 0.04 m), run out at a start pitch of -16 to -4 degrees and
             droop, curving, to 0.36 to 0.68 of the tier's reach, 0.18 to 0.30 m lower. They stand inside the tier,
             under its sprays, on a grid 1.6 times as coarse (IN_GS), with tips(). They take the plain paint
             (IN_KNOB 0): the tier above shades them, so they read as the dark inside of the tier and not as lit
             ends. They cast no shade in the paint (IN_SHADE 0): the rays of the authored light pass through them,
             so the tier under them keeps PB003's light. Without them the core showed between the boughs at every
             tier's root height in the low views. The fifth tier has none (IN5 0): there the core is the leader,
             painted light, and sprays there darkened the tuft.
  tips       A spray's knobs are replaced with tips(): three to five soft tips, about TIP_GAP apart along its round
             end. One of the middle tips leads: it reaches 1.04 to 1.16 of the round end, is 1.25 times as long
             and hangs 1.35 times as far as the others. The others reach 0.84 to 1.00, each at least 0.06 longer
             or shorter than its neighbour. A tip is 1.4 to 2.2 radii long, narrows by 0.15 to 0.35 of its radius,
             points 0.60 to 0.85 of its place's angle off the spray's axis and hangs 0.015 to 0.035 m (times the
             spray's thickness scale) below the pad. knobs() is still called first, so every later random draw is
             PB003's.
  rhythm     Middle and outer sprays end 0.03 m higher than PB003's (RIM_LIFT), and fewer tips turn up 18 to 30
             degrees: the random share is 0.08 (TURN_UP; PB003: 0.16) and every outer spray of a hooked bough still
             turns up, so 26 of the 126 sprays do (PB003: 33). A tier's rim reads as a lit, gently drooping edge over
             the darker interior sprays under it.
  grid       A spray's flat grid reaches 1.16 of its length (PB003: 1.06), so the lead tip lies inside it.
  names      ENV005_Pine_PB004, its _Trunk and _Crown, materials and images pine_pb004_*.

The text below is PB003's builder's. It holds for PB004 except where the lines above say otherwise.

ENV-005 pine PB003 (Fable). One reusable smaller framing pine: the revision of PB002 that Codex asked for at
86aea9c. Deterministic.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_pine_pb003.py -- <out_dir> [seed] [silhouette]

Writes <out_dir>/pine_pb003.blend and pine_pb003_build_info.json (with "silhouette": the same tree without the
painted light, as pine_pb003_silhouette.*). Export the saved .blend with export_glb_no_tangents.py. A PB003_<NAME>
variable in the environment replaces a default; the delivered build sets none.

This file is build_pine_pb002.py with the changes below. The trunk, the foot, the leader, the tuft,
the palette, the bark, the two materials' values, the paint with no side key, the five tiers' boughs (azimuth,
end height, reach, pitch, lift, hooks and lifted low boughs, from the same random draws) are PB002's.

What PB003 changes against PB002 (Codex at 86aea9c: at low and three-quarter views PB002's sprays read like wide
paddles ending in a comb of equal fingers, and smooth dark solid shelves show under the tiers):

  sprays     A bough is no longer one broad fan or two. It is a staggered group of small drooping sprays in up to
             three rows along the bough's line: inner sprays from the trunk to about 0.6 of the bough's reach,
             middle ones from about 0.3 to 0.8, and outer ones from about 0.5 to the bough's end. Each row's
             sprays stand side by side across the bough at uneven offsets, and each spray runs in its own vertical
             plane from its root on the bough's line to its own end, so the sprays of a group fan out and change
             direction. A spray's root lies a few centimetres under the line and under the spray before it, so
             each spray's end overlaps the root of the next, like shingles.
  shape      A spray is a fan of the same kind as PB001's palms, small: a narrow root (SPRAY_W0), widest at 0.54
             to 0.62 of its length (SPRAY_XC), a round end, and three to six short soft knobs along that end
             (knobs(): KNOB_GAP apart, of uneven reach KNOB_OUT and taper KNOB_TAPER, joined by a wide web
             SPRAY_WEB: no comb of equal fingers). Its sides hang below its middle (SAG_DROP of its half width),
             so its top is rounded across, and its line keeps its first pitch a little higher than the bough's
             before it bends down (SHOULDER, HOLD), so it has a rounded shoulder.
  droop      A spray's line is the bough's pitch curve with its own start pitch, hold and lift; the pitch where
             it droops most is solved so the spray ends at its planned end. Most end tips turn up a few degrees;
             about one in six turns up 18 to 30 degrees, and every outer spray of a hooked bough does.
  no shelves The dark liner cones under the tiers are gone. The undersides of the sprays close the tier from
             below. The sleeve's start height is still worked out from where PB002's lowest liner stood.
  core       Without the liners, the gaps between sprays showed the ground behind the tree (about ten times
             PB002's see-through area at the native view). The sleeve is now a dark upright core round the trunk
             inside the crown: no more than 0.05 m out of the trunk under the first tier's boughs, CORE_OUT
             (0.16 m) out of it at 1.6 m, narrowing to the leader, with lumps of CORE_LUMP. It reaches no tier's
             rim and has no shelf; a gap between sprays now shows deep green.
  counts     ROWS and COUNTS: up to three rows a bough; the first tier has two middle sprays a bough, as the
             first tier's gaps were the widest.
  paint      The paint is PB002's formula. A spray's knobs take PB002's finger paint (knob_paint), so its end is
             lit as PB002's fingers were; without it the crown was about 14 levels of luma darker than PB002's.
             A spray's "place" runs from its root's share of the bough's reach to its end's share, so a tier is
             dark towards the trunk and light at its rim as before, not dark at every spray's root.
  names      ENV005_Pine_PB003, its _Trunk and _Crown, materials and images pine_pb003_*, with PB002's pixels.

The text below is PB002's builder's. It holds for PB003 except where the lines above say otherwise.

ENV-005 pine PB002 (Fable). One reusable smaller framing pine: the revision of PB001 that Codex asked for at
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
VER = "PB005"
NAME = f"ENV005_Pine_{VER}"
STEM = "pine_pb005" + ("_silhouette" if SIL else "")
os.makedirs(OUT, exist_ok=True)


def env(name, default):
    """trial values: PB005_<NAME> in the environment replaces a default. The delivered build sets none."""
    v = os.environ.get("PB005_" + name)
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


def volume(v, t):
    return float(np.einsum("ij,ij->i", v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]])).sum() / 6.0)


def smax(a, b, k):
    return 0.5 * (a + b + np.sqrt((a - b) ** 2 + k * k))


def fan(P):
    """one fan: vertices, triangles, and per vertex (place along the fan 0 to 1, tip share 0 to 1, how much lighter)"""
    Lt, wm, lobes, sc = P["Lt"], P["w"], P["lobes"], P["scale"]
    palm = P.get("palm", PALM)
    comb = P.get("comb", False)
    fpaint = comb or P.get("knob_paint", False)   # a spray's knobs take PB002's finger paint
    palm_x, palm_w = (PALM_X, PALM_W) if comb else (palm, palm)
    lighter = P.get("lighter", 0.0)
    gs = P.get("grid") or max(sc, 0.55)          # the grid's step as a share of the full step
    xc = P["xc"]                                 # the fan is widest here; from here on its edge is a round end
    Rx = Lt - xc
    w0 = P.get("w0", 0.34) * wm                # half width at the root
    kweb = P.get("kweb", 0.022 * sc)          # how round the web between lobes and palm is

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
            tp = t.get("taper", TAPER if comb else 0.0)       # a spray's lobes taper by their own share
            r_eff = t["r"] * (1.0 - tp * S((tt - 0.30) / 0.70)) if tp else t["r"]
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
            if fpaint:
                ridge = np.maximum(ridge, np.clip((1.0 - (d / r_eff) ** 2) / 0.78, 0.0, 1.0))
                fing = np.maximum(fing, (d < 1.25 * t["r"]) * 1.0)
        if fpaint:
            # on the pad the fingers fade in over a few centimetres from its edge
            fing = fing * (1.0 - S(pad_d / 0.035))
            dist.extra = (ridge, fing, rid)
        return D, rid, num / den, tipw

    gy = GY * gs
    xs = [-0.045]
    while xs[-1] < 1.16 * Lt + 0.09:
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
    ridge_a, fing_a, rid_a = dist.extra if fpaint else (np.zeros_like(X), np.zeros_like(X), np.zeros_like(X))
    comb_f = 1.0 if fpaint else 0.0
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
    if P.get("place_map") is not None:          # a spray: from its root's share of the bough's reach to its end's
        p0, p1 = P["place_map"]
        place = p0 + (p1 - p0) * place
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


def add_fan(row, P):
    v, t, a = fan(P)
    fans.append((v, t, a))
    sx, sr, sz = P["spine"]
    row.update({"azimuth_deg": round(math.degrees(P["az"]) % 360, 1), "attach_m": round(float(np.interp(0.0, sx, sz)), 3),
                "reach_m": round(float(np.interp(P["Lt"], sx, sr)), 3), "tip_height_m": round(float(np.interp(P["Lt"], sx, sz)), 3),
                "length_m": round(P["Lt"], 3), "half_width_m": round(P["w"], 3), "lobes": len(P["lobes"]),
                "lobe_radius_m": round(float(np.mean([q["r"] for q in P["lobes"]])), 3), "triangles": int(len(t))})
    fan_rows.append(row)


# ---------------------------------------------------------------- sprays
# A bough is a staggered group of small drooping sprays in up to three rows along its line. Per row: the share of
# the bough's length where a root stands, the share of the bough's reach where an end stands, the half width as a
# share of the bough's, how far across the bough the ends spread (as a share of its half width; the roots spread a
# third as far), the end's height off the bough's line and the root's (metres).
RIM_LIFT = env("RIM_LIFT", 0.03)        # PB004: mid and outer sprays end this much higher than PB003's (metres), so they droop less
ROWS = dict(
    inner=dict(u0=(0.00, 0.06), end=(0.56, 0.66), ws=(0.60, 0.70), spread=0.70, dz_end=(-0.03, 0.01), dz_root=0.0),
    mid=dict(u0=(0.24, 0.34), end=(0.76, 0.86), ws=(0.66, 0.76), spread=0.95, dz_end=(-0.01 + RIM_LIFT, 0.04 + RIM_LIFT), dz_root=-0.03),
    outer=dict(u0=(0.46, 0.56), end=(0.92, 0.99), ws=(0.62, 0.72), spread=env("OUTER_SPREAD", 1.10), dz_end=(-0.03 + RIM_LIFT, 0.02 + RIM_LIFT), dz_root=-0.035),
)
BASE_CLEAR = env("BASE_CLEAR", 0.60)   # no spray's line, less its sides' drop, comes lower than this (metres)
LOW_RISE = env("LOW_RISE", 0.045)      # the lowest tier's sprays end this much higher, so their hems keep the base clear
ROW_NAMES = ("inner", "mid", "outer")
COUNTS = {"t1": (env("C1I", 1), env("C1M", 2), env("C1O", 2)), "t2": (env("C2I", 1), env("C2M", 1), env("C2O", 2)),
          "t3": (env("C3I", 1), env("C3M", 1), env("C3O", 2)), "t4": (env("C4I", 1), env("C4M", 0), env("C4O", 2)),
          "t5": (env("C5I", 0), env("C5M", 0), env("C5O", 2))}   # sprays per row
SHOULDER = (env("SHOULDER_LO", 3.0), env("SHOULDER_HI", 10.0))   # a spray starts this much steeper upwards than the bough's line (degrees)
HOLD = (env("HOLD_LO", 0.30), env("HOLD_HI", 0.45))                  # and keeps that pitch for this share of its length
HEADING = env("HEADING", 12.0)         # a spray turns off the line from its root to its planned end by up to this (degrees)
TURN_UP = env("TURN_UP", 0.08)         # the share of sprays whose tips turn up 18 to 30 degrees; the rest 4 to 14
SAG_DROP = (env("SAG_LO", 0.30), env("SAG_HI", 0.42))   # a spray's sides hang this share of its half width below its middle
SPRAY_PALM3 = env("SPRAY_PALM3", 0.76)  # a spray's pad ends at this share of its round end, and is this share of it wide
SPRAY_XC = (0.54, 0.62)                # a spray is widest at this share of its length; a round end follows
KNOB_GAP = env("KNOB_GAP", 0.085)      # from knob to knob along the round end, metres, for a full-size spray
KNOB_BETA = 72.0                       # knobs stand along the end from -KNOB_BETA to +KNOB_BETA degrees
KNOB_OUT = (0.90, 1.05)                # a knob's tip stands this share of the round end out, neighbours 0.04 apart at least
KNOB_TAPER = (0.12, 0.30)              # a knob narrows by this share of its radius towards its round tip
SPRAY_WEB = env("SPRAY_WEB", 0.12)     # the round between knobs and pad: this share of the spray's half width
SPRAY_SC_LO, SPRAY_SC_HI, SPRAY_SC_W = 0.45, 0.80, 0.30     # thickness scale: half width / SPRAY_SC_W, within these
SPRAY_GS = (env("SPRAY_GS_LO", 1.0), env("SPRAY_GS_HI", 1.25), env("SPRAY_GS_W", 0.17))   # grid step share: half width / the last, within the first two
INNER_GS = env("INNER_GS", 1.30)       # inner sprays, under the tier above, on a coarser grid: times this
SPRAY_W0 = env("SPRAY_W0", 0.55)       # a spray's half width at its root as a share of its widest
# PB004: a spray ends in 3 to 5 soft tapered tips of unequal length in place of PB003's 3 to 6 round knobs. One
# tip leads: it stands furthest out and hangs a little. The others are shorter, each at least TIP_STEP of the
# round end shorter or longer than its neighbour, so no two read as equal fingers. The tips point less far off the
# spray's axis than PB003's knobs, so an end narrows to its lead tip and does not read as a squared pad.
TIPS = env("TIPS", 1.0)                # 0: PB003's knobs
TIP_GAP = env("TIP_GAP", 0.095)        # from tip to tip along the round end, metres, for a full-size spray
TIP_BETA = env("TIP_BETA", 66.0)       # tips stand along the end from -TIP_BETA to +TIP_BETA degrees
TIP_LEAD = (env("TIP_LEAD_LO", 1.04), env("TIP_LEAD_HI", 1.16))   # the lead tip's point: this share of the round end out
TIP_REST = (env("TIP_REST_LO", 0.84), env("TIP_REST_HI", 1.00))   # the other tips'
TIP_STEP = env("TIP_STEP", 0.06)
TIP_N = (int(env("TIP_N_LO", 3)), int(env("TIP_N_HI", 5)))   # tips per spray
TIP_LEAD_HANG = env("TIP_LEAD_HANG", 1.35)   # the lead tip hangs this many times as far as the others
TIP_R = env("TIP_R", 0.44)             # a tip's radius as a share of the gap between tips, at most TIP_R_MAX of the half width
TIP_R_MAX = env("TIP_R_MAX", 0.28)
TIP_LEN = (env("TIP_LEN_LO", 1.4), env("TIP_LEN_HI", 2.2))        # a tip is this many radii long
TIP_TAPER = (env("TIP_TAPER_LO", 0.15), env("TIP_TAPER_HI", 0.35))   # and narrows by this share of its radius to its point
TIP_AIM = (env("TIP_AIM_LO", 0.60), env("TIP_AIM_HI", 0.85))                 # it points this share of its place's angle off the spray's axis
TIP_HANG = (env("TIP_HANG_LO", 0.015), env("TIP_HANG_HI", 0.035))   # the lead tip hangs this far below the pad (times the thickness scale)
# PB004: the top tiers' sprays start at the leader. A mid or outer spray's root stands at this share of where
# PB003's stood along its bough; the inner rows are unchanged.
TUCK = {"t3": env("TUCK3", 1.0), "t4": env("TUCK4", 0.25), "t5": env("TUCK5", 0.30)}
# PB004: interior sprays. In every gap between two boughs of a tier, under that tier, a short spray leaves the core
# and runs down and out, curving, so that the core does not show between the tiers. Per tier: sprays per gap, the
# root's height under the mean of the two boughs' roots (metres; below zero: above it), the end's share of the
# tier's reach, the drop from root to end (metres), the half width as a share of the tier's.
INTERIOR = {"t1": dict(n=env("IN1", 1), under=env("UN1", -0.03), end=(0.36, 0.46), drop=(0.18, 0.24), ws=(0.52, 0.62)),
            "t2": dict(n=env("IN2", 2), under=env("UN2", -0.03), end=(0.42, 0.52), drop=(0.22, 0.30), ws=(0.55, 0.66)),
            "t3": dict(n=env("IN3", 2), under=env("UN3", -0.03), end=(0.48, 0.58), drop=(0.20, 0.28), ws=(0.58, 0.68)),
            "t4": dict(n=env("IN4", 2), under=env("UN4", -0.04), end=(0.55, 0.68), drop=(0.18, 0.24), ws=(0.62, 0.72)),
            "t5": dict(n=env("IN5", 0), under=env("UN5", -0.04), end=(0.60, 0.80), drop=(0.12, 0.18), ws=(0.70, 0.80))}
IN_PITCH = (env("IN_PITCH_LO", -16.0), env("IN_PITCH_HI", -4.0))   # an interior spray leaves the core at this pitch
IN_GS = env("IN_GS", 1.6)             # on a coarser grid, like the inner rows
IN_PLACE = (env("IN_PLACE_LO", 0.0), env("IN_PLACE_HI", 0.0))   # their "place" in the paint, root to end (0, 0: their reach's share)
IN_WS = env("IN_WS", 1.0)              # their half widths times this
IN_SHADE = env("IN_SHADE", 0)          # 0: they cast no shade on the paint of other pieces (see the authored light)
IN_KNOB = env("IN_KNOB", 0)            # 1: their tips take the sprays' finger paint; 0: the plain paint, which the tier above shades


def pitch_curve(th0, th1, lift, hold, lift_from, n=160):
    u = np.linspace(0.0, 1.0, n)
    th = np.radians(th0 + (th1 - th0) * S((u - hold) / (0.62 - 0.2 * hold)) + lift * S((u - lift_from) / (1.0 - lift_from)))
    cr = np.concatenate(([0.0], np.cumsum(0.5 * (np.cos(th[1:]) + np.cos(th[:-1])) / (n - 1))))
    cz = np.concatenate(([0.0], np.cumsum(0.5 * (np.sin(th[1:]) + np.sin(th[:-1])) / (n - 1))))
    return u, th, cr, cz


def spray_line(r0, z0, d, dz, th0, hold, lift, lift_from):
    """a spray's middle line in its vertical plane, from its root (r0 from its centre, height z0) to an end d
    further out and dz higher. The pitch where it droops most (th1) is solved so that it ends there."""
    ratio = lambda th1: (lambda c: c[3][-1] / c[2][-1])(pitch_curve(th0, th1, lift, hold, lift_from))
    target = dz / d
    lo, hi = -84.0, th0 + 30.0
    if target >= ratio(hi):
        th1 = hi
    elif target <= ratio(lo):
        th1 = lo
    else:
        for _ in range(40):
            mid_ = 0.5 * (lo + hi)
            if ratio(mid_) > target:
                hi = mid_
            else:
                lo = mid_
        th1 = 0.5 * (lo + hi)
    u, th, cr, cz = pitch_curve(th0, th1, lift, hold, lift_from)
    Lt = d / cr[-1]
    x = np.concatenate(([-0.08], u * Lt, [Lt * 1.25]))
    r = np.concatenate(([r0 - 0.08 * math.cos(th[0])], r0 + cr * Lt, [r0 + cr[-1] * Lt + 0.25 * Lt * math.cos(th[-1])]))
    z = np.concatenate(([z0 - 0.08 * math.sin(th[0])], z0 + cz * Lt, [z0 + cz[-1] * Lt + 0.25 * Lt * math.sin(th[-1])]))
    return x, r, z, Lt, th1, float(z0 + cz[-1] * Lt - (z0 + dz))


def knobs(L, ws, sc, r_):
    """short soft knobs along a spray's round end: uneven in spacing, length and width, with round tips"""
    xc = r_.uniform(*SPRAY_XC) * L
    Rx = L - xc
    arc = end_arc(L, ws, KNOB_BETA)[2] * (Rx / (L - XC * L))
    n = max(3, min(6, int(round(arc / (KNOB_GAP * max(ws / 0.18, 0.6) ** 0.5)))))
    gap = arc / n
    lobes, outs = [], []
    for i in range(n):
        be = math.radians(-KNOB_BETA + 2 * KNOB_BETA * (i + 0.5 + r_.uniform(-0.20, 0.20)) / n)
        o = r_.uniform(*KNOB_OUT)
        if outs and abs(o - outs[-1]) < 0.04:
            o = outs[-1] - 0.04 if outs[-1] - 0.04 >= KNOB_OUT[0] else outs[-1] + 0.04
        outs.append(o)
        bx, by = xc + Rx * o * math.cos(be), ws * o * math.sin(be)
        r = 0.46 * gap * r_.uniform(0.86, 1.10)
        ll = r * r_.uniform(1.4, 2.4)                    # short: a knob is about as long as it is wide
        phi = be * r_.uniform(0.75, 0.95)                # it points out of the round end, a little towards the axis
        lobes.append(dict(a=(bx - ll * math.cos(phi), by - ll * math.sin(phi)), b=(bx, by), r=r,
                          taper=r_.uniform(*KNOB_TAPER), dz=r_.uniform(-0.020, 0.008) * sc))
    return xc, lobes


def tips(L, ws, sc, xc, r_):
    """PB004: 3 to 5 soft tapered tips of unequal length along a spray's round end; one leads and hangs"""
    Rx = L - xc
    arc = end_arc(L, ws, TIP_BETA)[2] * (Rx / (L - XC * L))
    n = max(TIP_N[0], min(TIP_N[1], int(round(arc / (TIP_GAP * max(ws / 0.18, 0.6) ** 0.5)))))
    gap = arc / n
    lead = r_.choice([(n - 1) // 2, n // 2])                 # one of the middle tips leads
    outs = [0.0] * n
    outs[lead] = r_.uniform(*TIP_LEAD)
    for i in list(range(lead - 1, -1, -1)) + list(range(lead + 1, n)):
        nb = outs[i + 1] if i < lead else outs[i - 1]
        o = r_.uniform(*TIP_REST)
        if abs(o - nb) < TIP_STEP:
            o = nb - TIP_STEP if nb - TIP_STEP >= TIP_REST[0] else min(nb + TIP_STEP, TIP_LEAD[0] - TIP_STEP)
        outs[i] = o
    lobes = []
    for i in range(n):
        be = math.radians(-TIP_BETA + 2 * TIP_BETA * (i + 0.5 + r_.uniform(-0.15, 0.15)) / n)
        o = outs[i]
        bx, by = xc + Rx * o * math.cos(be), ws * min(o, 1.0) * math.sin(be)
        r = min(TIP_R * gap, TIP_R_MAX * ws) * r_.uniform(0.88, 1.08) * (1.0 if i == lead else 0.92)
        ll = r * r_.uniform(*TIP_LEN) * (1.25 if i == lead else 1.0)
        phi = be * r_.uniform(*TIP_AIM)
        dz = -r_.uniform(*TIP_HANG) * sc * (TIP_LEAD_HANG if i == lead else 1.0)      # every tip hangs; the lead one most
        lobes.append(dict(a=(bx - ll * math.cos(phi), by - ll * math.sin(phi)), b=(bx, by), r=r,
                          taper=r_.uniform(*TIP_TAPER), dz=dz, lead=i == lead))
    return lobes


bough_rows, hook_rows = [], []
r_loose = random.Random(1000 * SEED + 311)
for ti, T in enumerate(TIERS):
    n = T["n"]
    for k in range(n):
        # the bough: PB002's draws, in PB002's order, so every bough stands where PB002's stood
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
            rr = np.linspace(0.30, 0.90 * float(plain[1][-2]), 60)
            raised = max(0.0, float(np.max(np.interp(rr, plain[1], plain[2]) - np.interp(rr, sr, sz))))
            sz = sz + raised
            hook_rows.append({"tier": T["name"], "bough": k, "end_pitch_deg": hook[0], "turn_from_share": hook[1],
                              "reach_factor": hook[2], "rise_m": hook[3], "raised_m": round(raised, 3),
                              "end_height_m": round(float(np.interp(Lt, sx, sz)), 3),
                              "end_height_without_hook_m": round(float(np.interp(plain[3], plain[0], plain[2])), 3)})
        sc = max(0.42, min(1.0, w / 0.34))
        lobes_for(Lt, w, nlobe, sc, rng)          # PB002's lobes are not used; drawn so the next boughs' draws stay PB002's
        rng.uniform(0.09, 0.12), rng.uniform(-0.10, 0.10), rng.uniform(-0.05, 0.05)       # PB002's sag, roll and skew
        # the bough's line, without its straight runs: horizontal distance and height along its length
        bx, br, bz = sx[1:-1], sr[1:-1], sz[1:-1]
        b_reach = float(br[-1])
        bough_rows.append({"tier": T["name"], "bough": k, "azimuth_deg": round(az % 360, 1), "reach_m": round(b_reach, 3),
                           "tip_height_m": round(float(bz[-1]), 3), "root_height_m": round(float(bz[0]), 3),
                           "half_width_m": round(w, 3), "lifted": bool(brk), "hooked": bool(hook)})
        pitch_at = lambda xx: math.degrees(math.atan2(np.interp(xx + 0.01, bx, bz) - np.interp(xx - 0.01, bx, bz),
                                                      np.interp(xx + 0.01, bx, br) - np.interp(xx - 0.01, bx, br)))
        rs = random.Random(1000 * SEED + 59 * ti + k + 401)
        base_counts = COUNTS[T["name"]]
        counts = [base_counts[0], base_counts[1], base_counts[2] + (1 if rs.random() < 0.25 else 0)]
        for row_name, m in zip(ROW_NAMES, counts):
            R = ROWS[row_name]
            for j in range(m):
                slot = (2.0 * (j + 0.5) / m - 1.0) + rs.uniform(-0.22, 0.22) / m
                u0 = rs.uniform(*R["u0"]) * (TUCK.get(T["name"], 1.0) if row_name != "inner" else 1.0)
                re = b_reach * rs.uniform(*R["end"])
                Ye = slot * w * R["spread"]
                Yq = slot * w * R["spread"] / 3.0
                rq = float(np.interp(u0 * Lt, bx, br))
                zq = float(np.interp(u0 * Lt, bx, bz)) + R["dz_root"]
                ze = float(np.interp(re, br, bz)) + rs.uniform(*R["dz_end"]) + (LOW_RISE if ti == 0 else 0.0)
                aq = math.radians(az) + Yq / max(rq, 0.15)
                ae = math.radians(az) + Ye / re
                Q2 = np.array((rq * math.cos(aq), rq * math.sin(aq)))
                E2 = np.array((re * math.cos(ae), re * math.sin(ae)))
                yaw = math.radians(rs.uniform(-HEADING, HEADING))    # each spray turns off its line by its own amount
                E2 = Q2 + np.array(((E2 - Q2)[0] * math.cos(yaw) - (E2 - Q2)[1] * math.sin(yaw),
                                    (E2 - Q2)[0] * math.sin(yaw) + (E2 - Q2)[1] * math.cos(yaw)))
                E2 = E2 * (re / float(np.linalg.norm(E2)))           # the end stays at its planned distance from the axis
                ws = w * rs.uniform(*R["ws"])
                # a spray that turns off the radial direction turns its width outwards: its end comes in by that much
                for _ in range(2):
                    h = (E2 - Q2) / float(np.linalg.norm(E2 - Q2))
                    off = abs(h[0] * E2[1] - h[1] * E2[0]) / float(np.linalg.norm(E2))      # sine of the turn at the end
                    E2 = E2 * ((re - 0.9 * ws * off) / float(np.linalg.norm(E2)))
                d = float(np.linalg.norm(E2 - Q2))
                h = (E2 - Q2) / d
                c0 = Q2 - rq * h                  # the spray stands in the vertical plane through its root and end
                turn = (row_name == "outer" and bool(hook)) or rs.random() < TURN_UP
                s_lift = rs.uniform(18, 30) if turn else rs.uniform(4, 14)
                th0 = pitch_at(u0 * Lt) + rs.uniform(*SHOULDER)
                hold = rs.uniform(*HOLD)
                x2, r2, z2, L2, th1s, miss = spray_line(rq, zq, d, ze - zq, th0, hold, s_lift, rs.uniform(0.60, 0.70))
                scs = max(SPRAY_SC_LO, min(SPRAY_SC_HI, ws / SPRAY_SC_W))
                xcs, lobes_s = knobs(L2, ws, scs, rs)      # PB003's draws, so the next sprays stand where PB003's stood
                if TIPS:
                    lobes_s = tips(L2, ws, scs, xcs, random.Random(1000 * SEED + 7919 * ti + 97 * k + 13 * ROW_NAMES.index(row_name) + j + 50021))
                gs = max(SPRAY_GS[0], min(SPRAY_GS[1], ws / SPRAY_GS[2])) * (INNER_GS if row_name == "inner" else 1.0)
                drop = rs.uniform(*SAG_DROP) * ws
                # the base stays clear: a spray whose line, less its sides' drop, dips under BASE_CLEAR is raised
                raised = max(0.0, BASE_CLEAR - (float(z2[1:-1].min()) - drop))
                z2 = z2 + raised
                add_fan({"tier": T["name"], "bough": k, "kind": "spray", "row": row_name, "slot": round(slot, 3),
                         "root_share_of_bough": round(u0, 3), "end_share_of_reach": round(re / b_reach, 3),
                         "heading_off_bough_deg": round((math.degrees(math.atan2(h[1], h[0])) - az + 180) % 360 - 180, 1),
                         "start_pitch_deg": round(th0, 1), "droop_pitch_deg": round(th1s, 1), "tip_lift_deg": round(s_lift, 1),
                         "end_height_miss_m": round(miss, 3), "raised_for_base_m": round(raised, 3), "turned_up": turn, "hooked_bough": bool(hook), "lifted_bough": bool(brk)},
                        dict(tier=T["name"], az=math.atan2(h[1], h[0]), Lt=L2, xc=xcs, w=ws, lobes=lobes_s, scale=scs,
                             spine=(x2, r2, z2), sag=drop / (ws * ws), roll=rs.uniform(-0.12, 0.12), skew=rs.uniform(-0.05, 0.05),
                             grid=gs, palm=SPRAY_PALM3, kweb=SPRAY_WEB * ws, w0=SPRAY_W0, knob_paint=True, centre=(float(c0[0]), float(c0[1])),
                             place_map=(rq / b_reach, re / b_reach)))

r3 = random.Random(1000 * SEED + 977)
for k, Q in enumerate(TUFT):                     # the bell at the top
    sx, sr, sz, Lt = spine(Q["reach"], Q["tipz"], TUFT_PITCH["th0"], TUFT_PITCH["th1"], TUFT_PITCH["lift"], 0.0, TUFT_PITCH["lift_from"])
    sc = max(0.42, min(1.0, Q["w"] / 0.34))
    xc, lobes = lobes_for(Lt, Q["w"], Q["lobes"], sc, r3, TUFT_SPLAY, TUFT_BETA)
    add_fan({"tier": "tuft", "bough": k, "bough_kind": "tuft", "lifted": False, "hooked": False, "kind": "tuft fan"},
            dict(tier="tuft", az=math.radians(Q["az"]), Lt=Lt, xc=xc, w=Q["w"], lobes=lobes, scale=sc, spine=(sx, sr, sz),
                 sag=r3.uniform(0.09, 0.12) * sc / (Q["w"] * Q["w"]), roll=r3.uniform(-0.05, 0.05), skew=r3.uniform(-0.04, 0.04),
                 grid=TUFT_GRID, lighter=TUFT_LIGHTER, centre=trunk_axis(TUFT_AXIS_Z)))

# ---------------------------------------------------------------- sleeve and leader
# PB002's dark liner cones under the tiers are gone: the sprays' undersides close each tier from below. A dark
# sleeve hides the trunk inside the crown, and a pointed leader ends the top.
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


# The sleeve starts 0.16 m under where PB002's lowest liner met the trunk (that liner is gone; the height is kept)
T0 = TIERS[0]
_sx, _sr, _sz, _Lt = spine(T0["reach"] * REACH, T0["tipz"], T0["th0"], T0["th1"], T0["lift"], T0["hold"])
PB002_LINER0_TOP = round(float(np.interp(R_ROOT, _sr, _sz)) - 0.085 * max(0.42, min(1.0, T0["w"] / 0.34)), 3)
SLEEVE_Z0 = PB002_LINER0_TOP - 0.16
# PB002's sleeve hugged the trunk (0.03 to 0.05 m out of it). With the liners gone, the sleeve is a dark core
# inside the crown: up to CORE_OUT out of the trunk between the tiers, so that a gap between sprays shows deep
# green and not the ground behind the tree. It stands upright round the trunk and reaches no tier's rim.
CORE_OUT = env("CORE_OUT", 0.16)
CORE_LUMP = env("CORE_LUMP", 0.03)
SLEEVE = [(SLEEVE_Z0, -0.012), (SLEEVE_Z0 + 0.05, 0.030), (1.05, 0.55 * CORE_OUT), (1.30, 0.95 * CORE_OUT), (1.60, CORE_OUT),
          (1.90, 0.90 * CORE_OUT), (2.20, 0.65 * CORE_OUT), (2.45, 0.40 * CORE_OUT), (2.58, max(0.052, 0.30 * CORE_OUT))]
LEADER = [(2.66, 0.062), (2.76, 0.060), (2.83, 0.052), (2.88, 0.038), (2.92, 0.022), (2.944, 0.007)]      # pointed
LEADER_FROM = 2.62
sprof = [(0.0, SLEEVE_Z0)] + [(trunk_radius(z) + d, z) for z, d in SLEEVE] + [(r, z) for z, r in LEADER] + [(0.0, 2.95)]
sleeve_v, sleeve_t = lathe(sprof, L_SIDES, CORE_LUMP)

# ---------------------------------------------------------------- interior sprays (PB004)
r_in = random.Random(1000 * SEED + 6007)
core_r = lambda z: trunk_radius(z) + float(np.interp(z, [p[0] for p in SLEEVE], [p[1] for p in SLEEVE]))
interior_rows = []
IN_FANS = [len(fans)]                  # the interior sprays' places in fans: from, to
for ti, T in enumerate(TIERS):
    I = INTERIOR.get(T["name"])
    if not I or not int(I["n"]):
        continue
    bl = sorted([b for b in bough_rows if b["tier"] == T["name"]], key=lambda b: b["azimuth_deg"])
    t_reach = float(np.mean([b["reach_m"] for b in bl]))
    for gi in range(len(bl)):
        b0, b1 = bl[gi], bl[(gi + 1) % len(bl)]
        span = (b1["azimuth_deg"] - b0["azimuth_deg"]) % 360
        for j in range(int(I["n"])):
            azd = b0["azimuth_deg"] + span * (j + 0.5 + r_in.uniform(-0.12, 0.12)) / int(I["n"])
            az = math.radians(azd)
            zq = 0.5 * (b0["root_height_m"] + b1["root_height_m"]) - I["under"] - r_in.uniform(0.0, 0.04)
            rq = max(0.04, core_r(zq) - 0.03)                 # the root stands inside the core
            re = t_reach * r_in.uniform(*I["end"])
            ze = max(zq - r_in.uniform(*I["drop"]), BASE_CLEAR + 0.12)
            ws = T["w"] * r_in.uniform(*I["ws"]) * IN_WS
            ax_, ay_ = trunk_axis(zq)
            yaw = math.radians(r_in.uniform(-HEADING, HEADING))
            Q2 = np.array((ax_ + rq * math.cos(az), ay_ + rq * math.sin(az)))
            E2 = np.array((ax_ + re * math.cos(az + yaw), ay_ + re * math.sin(az + yaw)))
            d = float(np.linalg.norm(E2 - Q2))
            h = (E2 - Q2) / d
            c0 = Q2 - rq * h
            th0 = r_in.uniform(*IN_PITCH)
            s_lift = r_in.uniform(6, 16)
            x2, r2, z2, L2, th1s, miss = spray_line(rq, zq, d, ze - zq, th0, r_in.uniform(0.20, 0.35), s_lift, r_in.uniform(0.60, 0.70))
            scs = max(SPRAY_SC_LO, min(SPRAY_SC_HI, ws / SPRAY_SC_W))
            xcs = r_in.uniform(*SPRAY_XC) * L2
            lobes_s = tips(L2, ws, scs, xcs, r_in)
            gs = max(SPRAY_GS[0], min(SPRAY_GS[1], ws / SPRAY_GS[2])) * IN_GS
            drop = r_in.uniform(*SAG_DROP) * ws
            row = {"tier": T["name"], "bough": "gap %d-%d" % (b0["bough"], b1["bough"]), "kind": "spray", "row": "interior",
                   "slot": j, "root_height_m": round(zq, 3), "end_share_of_reach": round(re / t_reach, 3),
                   "start_pitch_deg": round(th0, 1), "droop_pitch_deg": round(th1s, 1), "tip_lift_deg": round(s_lift, 1),
                   "end_height_miss_m": round(miss, 3), "raised_for_base_m": 0.0, "turned_up": False,
                   "hooked_bough": False, "lifted_bough": False}
            add_fan(row, dict(tier=T["name"], az=math.atan2(h[1], h[0]), Lt=L2, xc=xcs, w=ws, lobes=lobes_s, scale=scs,
                              spine=(x2, r2, z2), sag=drop / (ws * ws), roll=r_in.uniform(-0.12, 0.12), skew=r_in.uniform(-0.05, 0.05),
                              grid=gs, palm=SPRAY_PALM3, kweb=SPRAY_WEB * ws, w0=SPRAY_W0, knob_paint=bool(IN_KNOB),
                              centre=(float(c0[0]), float(c0[1])), place_map=IN_PLACE if IN_PLACE[1] > 0 else (rq / t_reach, re / t_reach)))
            interior_rows.append(row)

IN_FANS.append(len(fans))

# ---------------------------------------------------------------- assemble the crown
dark = lambda v: np.concatenate([np.full((len(v), 1), 0.15), np.zeros((len(v), 6))], axis=1)
parts = fans + [(sleeve_v, sleeve_t, dark(sleeve_v))]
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
# PB004: the interior sprays take the shade of the tier above but cast none: they are left out of the surfaces the
# rays below can hit, so the tier under them keeps PB003's light (IN_SHADE 0). With them in, every upward face
# under an interior spray lost sky, and the crown's upward faces came out 0.06 darker on the paint's scale.
cast = np.ones(len(Tt), dtype=bool)
if not IN_SHADE:
    tp = part_id[Tt[:, 0]]
    cast = ~((tp >= IN_FANS[0]) & (tp < IN_FANS[1]))
allt = [tuple(int(i) for i in t) for t, c in zip(Tt, cast) if c] + [tuple(int(i) + len(V) for i in t) for t in tt_tris]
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
LIGHT_CACHE = os.environ.get("PB005_LIGHT_CACHE")      # trial runs only; the delivered build does not set it
import hashlib
geo_hash = hashlib.sha256(np.ascontiguousarray(V).tobytes() + np.ascontiguousarray(Tt).tobytes()).hexdigest()
cache_f = os.path.join(LIGHT_CACHE, "light_%s_%d.npz" % (geo_hash[:16], SEED)) if LIGHT_CACHE else None
cached = bool(cache_f and os.path.exists(cache_f) and not SIL)
if cached:
    _z = np.load(cache_f)
    ao, sky, zen = _z["ao"].copy(), _z["sky"].copy(), _z["zen"].copy()
    print("LIGHT_CACHE read", cache_f)
if not SIL and not cached:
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
    if cache_f:
        os.makedirs(LIGHT_CACHE, exist_ok=True)
        np.savez(cache_f, ao=ao, sky=sky, zen=zen)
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
# PB002's finger paint, on the sprays' knobs: lit knobs over mid-green pads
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

# ---------------------------------------------------------------- PB005: soft light on the middle tiers' shoulders
# Codex at 3974e03: the middle tiers still merge, and the crown is darker than the painted pine's. Only the crown's
# place on the palette changes below; no vertex, face or normal does. Some sprays of t2, t3 and t4 take a broad soft
# light where they lie on the outer part of their bough, face up and have nothing over them. Their own random
# generator draws which boughs and how strongly, so every draw of the geometry stays PB004's.
value_pb004, warm_pb004 = value.copy(), warm.copy()
SH_TIERS = ("t2", "t3", "t4")
# Trials (render_pine_pb005.py frames, pb005_colour_compare.py's window): gain 0.62 with gates of place 0.42 to
# 0.70, normal's height 0.30 to 0.85 and zen 0.40 to 0.85 moved the window's median by 0.5 and its p90 by 2.6 levels:
# the open, upward faces already sit at PB004's knee, and the shoulders the painting lights are tilted and partly
# under the tier above. Top 0.92 and warmth 0.95 with the gates below put the window's p90 7 levels over the
# painting's. The values below put it within a level of the painting's. With a tip share of 0.40 a lit spray's
# outermost 12 % gained 0.645 times what its 40 to 85 % gained (check_pb005.py: at most 0.6); 0.75 gives 0.528 and
# moves the window's figures by at most 0.3 levels.
SH = dict(top=env("SH_TOP", 0.86), warm=env("SH_WARM", 0.86), gain=env("SH_GAIN", 0.90), warm_gain=env("SH_WARM_GAIN", 0.80),
          place=(env("SH_PLACE0", 0.36), env("SH_PLACE1", 0.62)), up=(env("SH_UP0", 0.00), env("SH_UP1", 0.55)),
          zen=(env("SH_ZEN0", 0.00), env("SH_ZEN1", 0.35)), tip=env("SH_TIP", 0.75), smooth=int(env("SH_SMOOTH", 3)),
          unlit=env("SH_UNLIT", 0.30), strength=(env("SH_LO", 0.45), env("SH_HI", 1.00)),
          spray=(env("SH_SPRAY_LO", 0.80), env("SH_SPRAY_HI", 1.10)), inner=env("SH_INNER", 0.5), seed_offset=5005)
sh_rng = random.Random(SEED + SH["seed_offset"])
bough_strength = {}
for T in TIERS:
    if T["name"] not in SH_TIERS:
        continue
    n = int(T["n"])
    k = max(1, int(round(SH["unlit"] * n)))          # unlit boughs in this tier: never two side by side
    while True:
        dark_b = sorted(sh_rng.sample(range(n), k))
        if all((b + 1) % n not in dark_b for b in dark_b):
            break
    for b in range(n):
        bough_strength[(T["name"], b)] = 0.0 if b in dark_b else round(sh_rng.uniform(*SH["strength"]), 3)
spray_strength = np.zeros(len(fans))
for fi, r in enumerate(fan_rows):
    if r["kind"] != "spray" or r["tier"] not in SH_TIERS or r["row"] == "interior":
        continue
    s = bough_strength[(r["tier"], int(r["bough"]))] * sh_rng.uniform(*SH["spray"])
    spray_strength[fi] = s * (SH["inner"] if r["row"] == "inner" else 1.0)
if SIL:
    spray_strength[:] = 0.0
fan_of = np.where(part_id < len(fans), part_id, 0)
w_sh = np.where(part_id < len(fans), spray_strength[fan_of], 0.0)
w_sh = w_sh * S((place - SH["place"][0]) / (SH["place"][1] - SH["place"][0])) \
    * S((VN[:, 2] - SH["up"][0]) / (SH["up"][1] - SH["up"][0])) \
    * S((zen - SH["zen"][0]) / (SH["zen"][1] - SH["zen"][0])) \
    * (1.0 - SH["tip"] * np.clip(tipw, 0.0, 1.0))
w_sh = np.clip(smooth(w_sh, SH["smooth"]), 0.0, 1.0)     # soft: the light has no edge on the spray
value = np.clip(value + w_sh * SH["gain"] * np.maximum(0.0, SH["top"] - value), 0.0, 1.0)
warm = np.clip(warm + w_sh * SH["warm_gain"] * np.maximum(0.0, SH["warm"] - warm), 0.0, 1.0)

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
img_pal = make_image("pine_pb005_palette", PAL_W, PAL_H, pal_fn)
img_bark = make_image("pine_pb005_bark", BW, BH, bark_fn)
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
crown = mesh_object(NAME + "_Crown", V, Tt, pal_uv, make_mat("pine_pb005_foliage", img_pal, 0.80, 0.25))
trunk = mesh_object(NAME + "_Trunk", t_verts, t_faces, t_uv, make_mat("pine_pb005_bark", img_bark, 0.86, 0.15))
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
sp = [r for r in fan_rows if r["kind"] == "spray"]
info = {"version": VER, "seed": SEED, "silhouette_only": SIL,
        "triangles": tri(trunk) + tri(crown), "trunk_tris": tri(trunk), "crown_tris": tri(crown),
        "fan_tris": int(sum(len(f[1]) for f in fans)), "spray_tris": int(sum(r["triangles"] for r in sp)),
        "tuft_tris": int(sum(r["triangles"] for r in fan_rows if r["kind"] == "tuft fan")), "liner_tris": 0,
        "sleeve_tris": int(len(sleeve_t)),
        "bounds_min_m": [round(v, 3) for v in mn], "bounds_max_m": [round(v, 3) for v in mx],
        "size_m": [round(b - a, 3) for a, b in zip(mn, mx)],
        "crown_size_m": [round(float(V[:, i].max() - V[:, i].min()), 3) for i in range(3)],
        "crown_lowest_m": round(float(V[:, 2].min()), 3),
        "fans": fan_rows, "fan_count": len(fans), "lobes": int(sum(r["lobes"] for r in fan_rows)),
        "boughs": sum(T["n"] for T in TIERS), "sprays": len(sp), "tuft_fans": kinds("tuft fan"),
        "sprays_per_tier": {T["name"]: sum(1 for r in sp if r["tier"] == T["name"]) for T in TIERS},
        "sprays_per_row": {n_: sum(1 for r in sp if r["row"] == n_) for n_ in ROW_NAMES + ("interior",)},
        "sprays_by_tips": {str(q): sum(1 for r in sp if r["lobes"] == q) for q in (2, 3, 4, 5, 6)},
        "interior_sprays": len(interior_rows), "interior_tris": int(sum(r["triangles"] for r in interior_rows)),
        "interior_plan": {"per_tier": INTERIOR, "start_pitch_deg": IN_PITCH, "grid_factor": IN_GS},
        "tuck": TUCK,
        "tips_plan": {"on": bool(TIPS), "gap_m": TIP_GAP, "from_to_deg": TIP_BETA, "lead_out_share": TIP_LEAD,
                      "rest_out_share": TIP_REST, "step_share": TIP_STEP, "radius_share_of_gap": TIP_R,
                      "radius_max_share_of_half_width": TIP_R_MAX, "length_radii": TIP_LEN, "taper": TIP_TAPER,
                      "aim_share": TIP_AIM, "lead_hang_m": TIP_HANG},
        "sprays_turned_up": sum(1 for r in sp if r["turned_up"]),
        "spray_plan": {"rows": ROWS, "counts_per_row": COUNTS, "lowest_tier_rise_m": LOW_RISE, "base_clear_m": BASE_CLEAR, "shoulder_deg": SHOULDER, "hold_share": HOLD, "heading_jitter_deg": HEADING,
                       "turn_up_share": TURN_UP, "sag_drop_share": SAG_DROP, "palm_share": SPRAY_PALM3,
                       "widest_at_share": SPRAY_XC, "knob_gap_m": KNOB_GAP, "knobs_from_to_deg": KNOB_BETA,
                       "knob_out_share": KNOB_OUT, "knob_taper": KNOB_TAPER, "web_share": SPRAY_WEB,
                       "thickness_scale": [SPRAY_SC_LO, SPRAY_SC_HI, SPRAY_SC_W], "grid_share": SPRAY_GS,
                       "inner_grid_factor": INNER_GS, "root_half_width_share": SPRAY_W0},
        "bough_lines": bough_rows, "hooks": hook_rows,
        "tuft": TUFT, "tuft_pitch_deg": TUFT_PITCH, "tuft_lobe_splay_deg": TUFT_SPLAY, "tuft_grid_share": TUFT_GRID,
        "loose_m": LOOSE,
        "tiers": [{k: T[k] for k in ("name", "tipz", "reach", "n", "w", "lobes", "th0", "th1", "lift", "hold", "sag", "low")} for T in TIERS],
        "breakers": [{"tier": k[0], "fan": k[1], "reach_factor": v[0], "lift_deg": v[1], "rise_m": v[2]} for k, v in BREAKERS.items()],
        "grid_m": {"along_near_trunk": GX_IN, "along_at_end": GX_OUT, "across": GY}, "wrap": WRAP,
        "liners": "none (PB002 had five)", "pb002_lowest_liner_top_at_trunk_m": PB002_LINER0_TOP,
        "collider_radius_m": COLLIDER_R,
        "trunk": {"sides": TRUNK_SIDES, "profile_m": TRUNK_R, "ridges": RIDGES, "ridge_share": RIDGE_A,
                  "radius_m": {("%.2f" % z): {"least": round(min(ring(z)), 3), "greatest": round(max(ring(z)), 3)}
                               for z in (0.0, 0.15, 0.30, 0.45, 0.60, 0.90, 1.20)},
                  "lean_m_per_m": LEAN},
        "sleeve_m": {"from": round(SLEEVE_Z0, 3), "over_trunk": SLEEVE},
        "core": {"out_m": CORE_OUT, "lump_m": CORE_LUMP, "note": "the sleeve is the dark upright core: "
                 "over_trunk is its distance out of the trunk's radius by height"}, "leader_profile_m": LEADER,
        "light": dict(LOOK, side_key="none", ao_distance_m=AO_DIST,
                      rays={"ambient": NRAY, "sky": len(sky_dirs), "overhead": len(zen_dirs)}),
        "palette_cool": COOL, "palette_warm": WARM, "palette_rows_hex": PAL_ROWS,
        "bark": {"colours": BARK, "grain": GRAIN, "v_span_m": BARK_V_SPAN, "u_repeats": BARK_U_REPS,
                 "image": [BW, BH]}, "bark_mean_hex_8px_grid": hex8(bark_mean)}
pc = lambda a: [round(float(np.percentile(a[~is_body], q)), 3) for q in (5, 25, 50, 75, 90, 97, 100)]
info["light"]["value_percentiles_5_25_50_75_90_97_100"] = pc(value)
info["light"]["warmth_percentiles_5_25_50_75_90_97_100"] = pc(warm)
lit_v = w_sh > 0.02
info["shoulders"] = {
    "note": "PB005: the only change against PB004. Place and warmth on the palette move towards top and warm by the "
            "weight w: the spray's strength times smoothstep factors of place, the normal's height and the overhead "
            "share zen, times 1 - tip * tip weight, smoothed over the spray's mesh",
    "tiers": list(SH_TIERS), "params": {k: (list(v) if isinstance(v, tuple) else v) for k, v in SH.items()},
    "bough_strength": {"%s/%d" % k: v for k, v in sorted(bough_strength.items())},
    "spray_strength": [{"fan": fi, "tier": fan_rows[fi]["tier"], "bough": fan_rows[fi]["bough"], "row": fan_rows[fi]["row"],
                        "slot": fan_rows[fi]["slot"], "strength": round(float(spray_strength[fi]), 3)}
                       for fi in range(len(fans)) if spray_strength[fi] > 0],
    "sprays_lit": int((spray_strength > 0).sum()),
    "vertices_over_0_02": int(lit_v.sum()), "crown_vertices": int(nV),
    "weight_percentiles_50_90_99_100_of_those": [round(float(np.percentile(w_sh[lit_v], q)), 3) for q in (50, 90, 99, 100)] if lit_v.any() else [],
    "value_change_percentiles_50_90_99_100_of_those": [round(float(np.percentile((value - value_pb004)[lit_v], q)), 3) for q in (50, 90, 99, 100)] if lit_v.any() else [],
    "value_pb004_percentiles_5_25_50_75_90_97_100": pc(value_pb004),
    "warmth_pb004_percentiles_5_25_50_75_90_97_100": pc(warm_pb004),
    "light_cache_used": bool(cached)}
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
print("VALUE", pc(value), "WARM", pc(warm))
print("BUILD_PB005", STEM, "sprays_lit", info["shoulders"]["sprays_lit"], "verts", info["shoulders"]["vertices_over_0_02"], "tris", info["triangles"], "crown", info["crown_tris"], "fans", len(fans), "size", info["size_m"],
      "lowest", info["crown_lowest_m"])
