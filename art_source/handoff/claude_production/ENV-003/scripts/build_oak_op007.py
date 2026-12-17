"""ENV-003 oak builder, OP007 (Fable): OP006's oak with new leaves on OP004's crown.
Answers Codex's native review at 5431a4e: the oak left of the tent shows conspicuous rows of flat rounded scales,
most below the bright crests and on the lower outer lobes, where the painting's left tree has soft draping sprays.
OP006 and every earlier packet stay as they are; this is a new file.
Deterministic: the same seed and parameters give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_oak_op007.py -- <out_dir> <oak_op006.blend> [seed]
  blender -t 1 -b <out_dir>/oak_op007.blend --python-exit-code 1 -P ../../ENV-004/scripts/export_glb.py -- <out_dir>/oak_op007.glb

Kept, unchanged:
  wood       OP006's trunk object, appended from oak_op006.blend as it is (11,094 triangles, its bark material and
             bark image); only the names change to OP007.
  layout     OP002's skeleton and twelve leaf masses (code copied from build_oak_op004.py without a change, same
             seed): the same 81 lobes, so the same branch grouping and openings.
  volumes    OP003's supporting volumes (OP004's code and parameters, built first, so their triangles come out as
             OP006's).
  light      OP004's authored light function, palette image and encoding: column = authored light, row = place
             along the leaf (glTF v about 0 at the tip and 1 at the root); OP004's shading-normal convention.
  tests      OP004's tests for leaving a leaf out: inside another lobe, tucked in, unseen from every camera.
New, the leaves:
  shape      a tapering oval, widest at about 40 % of its length, narrowing to a rounded tip (W/L 0.50 to 0.62,
             OP004 0.64 to 0.80, widest at 52 % and nearly round). The midrib rises from the base, arches and turns
             its tip down (the curl); the sides cup down from the midrib; a small roll about the midrib. 20 triangles
             (OP004 18): 12 on top round two midrib points, 8 underneath.
  normals    each corner's shading normal mixes the leaf's own surface (cup and curl) into its form's normal, so a
             leaf reads as a cupped, curled form and not as a flat coin; the form still dominates, so a spray shades
             as one.
  groups     units are mostly sprays of 3 to 5 leaves alternating along a line that follows the bough's flow on a
             cushion's top and runs down it towards the rim, then pairs, then a few singles. Each unit takes one
             light value at its centre (a leaf mixes in a little of its own), so a spray carries one coherent
             highlight instead of a patchwork of leaf colours.
  spacing    units are placed by dart throwing (random points, each kept only if it lies clear of the units
             already placed by their footprints), not on a golden-angle spiral, so there are no spiral rows.
  stand-off  leaves lift off their cushion and curl back down, more towards the rim, so the lower edge of a cushion
             shows hanging tips instead of shingles.
  edge pairs on the outer lower rim of the outer clusters, a few pairs lean out and hang over the edge, breaking the
             scalloped outline. None goes past OP006's +X extent (the tent's side), below OP006's lowest leaf, or
             into the fork window.
  clearance  no leaf corner hangs lower than OP006's lowest foliage in the 3 by 3 plan cells of 0.25 m round it,
             so the curled tips do not lower the crown's underside anywhere. A leaf that would lies down on its
             cushion (lift x 0.3, curl x 0.5) or is left out, as at the bounds.
  fork       over the right fork and the arch under it (the box x -0.40 to 1.00, y -0.50 to 0.50, z 1.50 to 2.60 m,
             as it falls on screen), no leaf corner comes lower on screen than OP006's foliage in the same 2 cm
             screen column, in the front view (play size) and in the 31 degree view, so the hanging tips do not
             cover the fork's wood or narrow the arch. The same treatment as the clearance.
Colours are written into the images as sRGB values (see make_image).

Builds, in Blender Z-up metres, front towards -Y (Godot +Z), pivot on the ground under the trunk's foot:
  ENV003_Oak_OP007            identity root empty
    ENV003_Oak_OP007_Trunk     material oak_op007_bark     (OP006's wood)
    ENV003_Oak_OP007_Foliage   material oak_op007_foliage
Writes oak_op007.blend and oak_op007_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, random, sys, os, json, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
OP006_BLEND = os.path.abspath(argv[1])
SEED = int(argv[2]) if len(argv) > 2 else 1      # OP002's seed: the layout below depends on it
SIL = False      # OP002's silhouette mode is not used here; the name is kept for the copied code
VER = "OP007"
NAME = f"ENV003_Oak_{VER}"
STEM = "oak_op007"
os.makedirs(OUT, exist_ok=True)
rng = random.Random(SEED)
UP = Vector((0, 0, 1))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def unit(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


def perp(v):
    a = Vector((1, 0, 0)) if abs(v.x) < 0.9 else Vector((0, 1, 0))
    return v.cross(a).normalized()


def rotate(v, axis, ang):
    return Matrix.Rotation(ang, 3, axis) @ v


# ================================================================ copied from build_oak_op002.py without a change
# (from here to the twig check), so the skeleton and the leaf masses are OP002's
# ---------------------------------------------------------------- skeleton
nodes, edges = [], []


def add_node(p, r):
    nodes.append((Vector(p), r))
    return len(nodes) - 1


def chain(pts):
    ids = []
    for x, y, z, r in pts:
        i = add_node((x, y, z), r)
        if ids:
            edges.append((ids[-1], i))
        ids.append(i)
    return ids


def bezier_chain(start, ctrl, end, r0, r1, segs, jitter=0.012):
    p0 = nodes[start][0]
    ctrl, end = Vector(ctrl), Vector(end)
    ch, prev = [], start
    for k in range(1, segs + 1):
        t = k / segs
        q = p0 * (1 - t) ** 2 + ctrl * (2 * t * (1 - t)) + end * t * t
        q += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * jitter * math.sin(math.pi * t)
        i = add_node(q, r0 + (r1 - r0) * t)
        edges.append((prev, i))
        ch.append(i)
        prev = i
    return ch


# One trunk on the pivot. Foot, roots and knee width are OP001's; above the knee the trunk now rises to a fork at
# 1.44 m, so that all wood below 1.40 m stays near the axis and a 1.40 m player walks round it under the limbs
# (Codex's native review at e72c8a4: the player's centre is 0.579 m from the pivot at contact and the head is
# 0.27 m in radius, so wood must stay inside 0.309 m; the aim is 0.29 m from 0.9 to 1.40 m). The axis sways a
# few centimetres, which is all the room that limit leaves, and the trunk widens a little into the fork.
# (x, y, z, radius); x is screen right in the review views, -y is towards the camera.
# The radii are the skin's. The finished wood is thinner: about 1.7 radii across where the skin is left alone and
# about 1.45 where the foot is relaxed (below 0.5 m). check_op002.py measures the finished wood.
TRUNK = [(0.000, 0.000, 0.00, 0.392), (0.006, 0.000, 0.20, 0.362), (0.020, -0.004, 0.42, 0.335),
         (0.034, -0.012, 0.66, 0.262), (0.016, -0.006, 0.90, 0.252), (-0.022, 0.008, 1.14, 0.258),
         (-0.020, 0.010, 1.32, 0.330), (0.000, 0.008, 1.44, 0.340)]
lead = chain(TRUNK)
FEET = (lead[0],)
HUB = lead[-1]
ROOT_IDS = set()
ROOT_AZ = []
for az in (22, 80, 141, 201, 258, 318):      # six buttress roots, by turns from the foot and from the shin; each dives
    a_ = math.radians(az + rng.uniform(-9, 9))
    ROOT_AZ.append(a_)
    a = Vector((math.cos(a_), math.sin(a_), 0))
    ln = rng.uniform(0.58, 0.66)
    n1 = add_node(a * 0.29 + Vector((0, 0, 0.085)), rng.uniform(0.160, 0.176))
    n2 = add_node(a * 0.46 + Vector((0, 0, 0.005)), rng.uniform(0.100, 0.110))
    n3 = add_node(a * ln + Vector((0, 0, -0.130)), 0.066)     # the toe stays thick and dives: a rounded end in the soil
    edges += [(lead[len(ROOT_AZ) % 2], n1), (n1, n2), (n2, n3)]
    ROOT_IDS |= {n1, n2, n3}

# Limbs: the trunk divides at the fork into a left limb, a right limb and a leader that rises a little towards
# the back. Each leaves the fork at about 40 degrees from the vertical and bends over outwards, so the right limb
# shows as an arch under the crown. (start node, control point, end point, start radius, end radius, segments)
LIMB = {
    "limb_left":   (HUB, (-0.34, -0.04, 1.82), (-0.70, -0.10, 2.04), 0.150, 0.100, 3),
    "limb_right":  (HUB, (0.34, -0.04, 1.86), (0.74, -0.14, 2.06), 0.150, 0.100, 3),
    "limb_leader": (HUB, (0.02, 0.14, 1.90), (0.10, 0.22, 2.32), 0.160, 0.108, 3),
}
limb = {k: bezier_chain(s_, c, e, r0, r1, n, 0.006) for k, (s_, c, e, r0, r1, n) in LIMB.items()}
LL, LR, LC = limb["limb_left"][-1], limb["limb_right"][-1], limb["limb_leader"][-1]
# Boughs: (start node, control point, end point, start radius, end radius). Each arches out and up into the
# cluster it carries. They belong to the skinned mesh, so each splits out of its limb.
BRANCH = {
    "front_left": (LL, (-0.72, -0.38, 2.12), (-0.68, -0.62, 2.34), 0.070, 0.030),
    "left":       (LL, (-1.02, -0.12, 2.04), (-1.24, -0.14, 2.16), 0.072, 0.030),
    "left_back":  (limb["limb_left"][1], (-0.66, 0.26, 2.08), (-0.92, 0.54, 2.28), 0.068, 0.028),
    "upper_left": (limb["limb_left"][1], (-0.54, 0.06, 2.36), (-0.70, 0.14, 2.74), 0.072, 0.030),
    "right":      (LR, (0.80, -0.10, 2.28), (0.78, -0.06, 2.48), 0.072, 0.030),
    "right_back": (limb["limb_right"][1], (0.58, 0.22, 2.12), (0.66, 0.52, 2.40), 0.068, 0.028),
    "right_mid":  (LR, (0.66, -0.24, 2.50), (0.54, -0.28, 2.88), 0.066, 0.028),
    "back":       (LC, (0.04, 0.62, 2.32), (-0.04, 0.90, 2.34), 0.068, 0.028),
    "top":        (LC, (0.14, 0.26, 2.66), (0.18, 0.28, 3.00), 0.078, 0.030),
    "front_mid":  (LC, (0.04, -0.20, 2.60), (-0.06, -0.46, 2.84), 0.066, 0.028),
}
branch = {k: bezier_chain(s_, c, e, r0, r1, 4) for k, (s_, c, e, r0, r1) in BRANCH.items()}
skin_nodes = set(range(len(nodes)))

# ---------------------------------------------------------------- crown masses
# Ten clusters in two tiers on one broad dome, about 3.0 m wide, 2.5 m deep and 1.9 m tall, centred about 2.5 m
# over the pivot: the envelope Codex measured as closest in the native frame (39.8 degrees down along Godot -Z,
# 112.5 px per metre: crest 320 to 345 px and underside 95 to 115 px above the pivot, 2.9 to 3.1 m wide). A lower
# ring of six and an upper tier of four, unequal and overlapping, with the high point right of the middle.
# (centre, radius, height over width, puffs, tails, outer direction in plan, stretch across that direction,
# light offset). The front left cluster is the lowest thing the camera sees of the crown. The middle of the front
# is open up to the upper tier, so the fork shows, and the right clusters sit higher than the left ones, so the
# right limb shows as an arch under them. Two inner masses, heart and heart_right, hang inside the dome: they are
# what the eye meets through the gaps between the clusters, so a gap shows dark leaves and not the ground behind
# the tree. The light offsets: the inner masses are darker, the clusters on the side away from the native sun
# (front right) a little darker, the upper tier a little lighter.
MASS = {
    "front_left":  ((-0.68, -0.66, 2.36), 0.46, 0.66, 5, 0, (-0.4, -1.0), 1.10, 0.0),
    "left_low":    ((-1.26, -0.14, 2.16), 0.46, 0.68, 5, 0, (-1.0, -0.3), 1.0, 0.02),
    "left_back":   ((-0.94, 0.58, 2.28), 0.46, 0.68, 5, 0, (-0.8, 0.7), 1.0, 0.03),
    "back":        ((-0.04, 0.94, 2.32), 0.48, 0.68, 5, 0, (0.0, 1.0), 1.10, 0.0),
    "right_back":  ((0.66, 0.56, 2.40), 0.44, 0.68, 5, 0, (0.8, 0.6), 1.0, -0.06),
    "right_low":   ((0.78, -0.04, 2.50), 0.38, 0.68, 4, 0, (1.0, -0.4), 1.0, -0.10),
    "right_mid":   ((0.54, -0.28, 2.90), 0.46, 0.70, 5, 0, (0.6, -1.0), 1.0, -0.05),
    "front_mid":   ((-0.06, -0.50, 2.84), 0.44, 0.70, 5, 0, (-0.1, -1.0), 1.0, -0.03),
    "upper_left":  ((-0.70, 0.14, 2.70), 0.54, 0.72, 6, 0, (-1.0, 0.1), 1.0, 0.04),
    "top":         ((0.18, 0.28, 3.02), 0.56, 0.74, 6, 0, (0.2, -1.0), 1.10, 0.04),
    "heart":       ((-0.28, 0.12, 2.30), 0.40, 0.74, 3, 0, (-0.5, -1.0), 1.0, -0.20),
    "heart_right": ((0.32, 0.24, 2.38), 0.36, 0.74, 3, 0, (0.4, -1.0), 1.0, -0.20),
}
mrng = random.Random(SEED * 1000 + 17)
masses = []   # (key, centre, R, out, lobes[(centre, rx, rz)], light offset)


def hang(lobes, c, r, links):
    """a pendant chain: each link lower, smaller and a little aside; taller than wide"""
    for k in range(links):
        lobes.append((c, r, r * mrng.uniform(1.20, 1.45)))
        c = c - UP * (r * mrng.uniform(1.00, 1.25)) + Vector((mrng.uniform(-0.5, 0.5), mrng.uniform(-0.4, 0.4), 0)) * r
        r *= mrng.uniform(0.66, 0.80)


for key, (c, R, flat, n_puff, n_tail, o, wide, shade_off) in MASS.items():
    c = Vector(c)
    out = unit(Vector((o[0], o[1], 0)))
    across = Vector((-out.y, out.x, 0))
    lobes = [(c - UP * (0.12 * R * flat), 0.60 * R, 0.60 * R * flat)]      # the body that closes the middle
    a0 = mrng.uniform(0, 2 * math.pi)
    for k in range(n_puff):      # puffs all round the body, lower towards the rim
        ang = a0 + k * 2 * math.pi / n_puff + mrng.uniform(-0.30, 0.30)
        dist = mrng.uniform(0.50, 0.72)
        r = R * mrng.uniform(0.40, 0.54)
        dz = R * flat * (0.30 - 0.55 * (dist / 0.72) ** 2 + mrng.uniform(-0.14, 0.14))
        lobes.append((c + (out * math.cos(ang) + across * (math.sin(ang) * wide)) * (dist * R) + UP * dz, r,
                      r * mrng.uniform(0.80, 0.98)))
    r = R * mrng.uniform(0.42, 0.50)      # the crest puff
    lobes.append((c + Vector((mrng.uniform(-1, 1), mrng.uniform(-1, 1), 0)) * (0.14 * R)
                  + UP * (R * flat * mrng.uniform(0.40, 0.55)), r, r * mrng.uniform(0.80, 0.95)))
    for k in range(n_tail):      # tails: pendant chains from under the outer rim
        d = unit(rotate(out, UP, mrng.uniform(-1.3, 1.3)))
        r = R * mrng.uniform(0.30, 0.40)
        hang(lobes, c + d * (R * mrng.uniform(0.75, 0.95)) - UP * (R * flat * mrng.uniform(0.45, 0.70)), r,
             2)
    masses.append((key, c, R, out, lobes, shade_off))
all_lobes = [(mi, k, l) for mi, m in enumerate(masses) for k, l in enumerate(m[4])]
# Finer twigs (tubes): two off each bough, running on into the crown.
# A twig whose tip would stand outside every mass is left out.
def in_crown(q, lim=0.80):
    return any(((q - lc).x ** 2 + (q - lc).y ** 2) / rx ** 2 + (q - lc).z ** 2 / rz ** 2 < lim for _, _, (lc, rx, rz) in all_lobes)


twigs = []
for k, ch in branch.items():
    d = unit(nodes[ch[-1]][0] - nodes[ch[-2]][0])
    for j, s in enumerate((ch[1], ch[2])):
        sd = unit(rotate(d, UP, (1 if j else -1) * rng.uniform(0.55, 0.95)) + UP * rng.uniform(0.25, 0.60))
        ln = rng.uniform(0.26, 0.40)
        p0 = nodes[s][0]
        if in_crown(p0 + sd * ln):
            twigs.append(bezier_chain(s, p0 + sd * ln * 0.5 + UP * 0.03, p0 + sd * ln, 0.018, 0.009, 2, 0.006))
for key, ids in list(branch.items()) + [("twig", t) for t in twigs]:
    if not in_crown(nodes[ids[-1]][0], 0.90):
        raise SystemExit(f"wood '{key}' ends outside every crown mass at {tuple(round(v, 2) for v in nodes[ids[-1]][0])}")

# ================================================================ end of the code copied from build_oak_op002.py


def env(key, default):
    return float(os.environ.get("OP007_" + key, default))


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)




# ---------------------------------------------------------------- OP006's two objects, appended as they are
# The trunk is kept as it is. The foliage object gives OP006's foliage bounds (the limits below) and its material
# and palette image, which OP007's leaves take over; its mesh is then removed.
with bpy.data.libraries.load(OP006_BLEND, link=False) as (src_, dst):
    want = ["ENV003_Oak_OP006_Trunk", "ENV003_Oak_OP006_Foliage"]
    for w in want:
        if w not in src_.objects:
            raise SystemExit("oak_op006.blend has no %s" % w)
    dst.objects = want
trunk, old_fol = dst.objects
for o in list(bpy.data.objects):          # the old parent comes along with them; it is not wanted
    if o not in (trunk, old_fol) and o.name.startswith("ENV003_Oak_OP006"):
        bpy.data.objects.remove(o)
for o in (trunk, old_fol):
    o.parent = None
    if any(abs(o.matrix_world[i][j] - (1.0 if i == j else 0.0)) > 1e-9 for i in range(4) for j in range(4)):
        raise SystemExit("%s does not have an identity transform" % o.name)
if len(trunk.data.materials) != 1 or trunk.data.materials[0].name != "oak_op006_bark":
    raise SystemExit("OP006's trunk does not carry the single material oak_op006_bark")
if len(old_fol.data.materials) != 1 or old_fol.data.materials[0].name != "oak_op006_foliage":
    raise SystemExit("OP006's foliage does not carry the single material oak_op006_foliage")
bark_mat, fol_mat = trunk.data.materials[0], old_fol.data.materials[0]
for m_, old, new in ((bark_mat, "oak_op006_bark", "oak_op007_bark"), (fol_mat, "oak_op006_palette", "oak_op007_palette")):
    imgs = [n.image for n in m_.node_tree.nodes if n.type == "TEX_IMAGE"]
    if len(imgs) != 1 or imgs[0].name != old:
        raise SystemExit("%s does not carry the single image %s" % (m_.name, old))
    imgs[0].name = new
bark_mat.name = "oak_op007_bark"
fol_mat.name = "oak_op007_foliage"
scene.collection.objects.link(trunk)
trunk.name = f"{NAME}_Trunk"
trunk.data.name = f"{NAME}_Trunk"
trunk_tris = sum(len(q.vertices) - 2 for q in trunk.data.polygons)
old_co = [v.co.copy() for v in old_fol.data.vertices]
LIM_MIN = [min(v[i] for v in old_co) for i in range(3)]
LIM_MAX = [max(v[i] for v in old_co) for i in range(3)]
FLOOR_CELL = 0.25                   # metres: OP006's lowest foliage in each plan cell of this size
FLOOR = {}
for v in old_co:
    kc = (math.floor(v.x / FLOOR_CELL), math.floor(v.y / FLOOR_CELL))
    FLOOR[kc] = min(FLOOR.get(kc, 9.0), v.z)


def local_floor(p):
    """OP006's lowest foliage in the 3 by 3 plan cells round p: no OP007 leaf may hang lower (the clearance)"""
    a, b = math.floor(p.x / FLOOR_CELL), math.floor(p.y / FLOOR_CELL)
    vals = [FLOOR[(a + i, b + j)] for i in (-1, 0, 1) for j in (-1, 0, 1) if (a + i, b + j) in FLOOR]
    return min(vals) if vals else LIM_MIN[2]


def screen_basis(down_deg, yaw_deg):
    """render_oak_op007.py's orthographic camera: screen right and up vectors (Godot to Blender (x, y, z) -> (x, -z, y))"""
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    d = Vector((math.cos(a) * math.sin(y), -math.cos(a) * math.cos(y), math.sin(a))).normalized()
    r = (-d).cross(UP).normalized()
    return r, r.cross(-d)


FORK_BOX = ((-0.40, 1.00), (-0.50, 0.50), (1.50, 2.60))   # x, y, z (Blender): the right fork and the arch under it
SCREEN_BIN = 0.02                   # metres on screen
SCREEN_FLOOR = []
for down_, yaw_ in ((39.8, 0.0), (35.0, 31.0)):         # the front view (play size) and the 31 degree view
    r_, u_ = screen_basis(down_, yaw_)
    box = [Vector((x_, y_, z_)) for x_ in FORK_BOX[0] for y_ in FORK_BOX[1] for z_ in FORK_BOX[2]]
    span = (min(p.dot(r_) for p in box), max(p.dot(r_) for p in box))
    low = {}
    for v in old_co:
        s_ = v.dot(r_)
        if span[0] - SCREEN_BIN <= s_ <= span[1] + SCREEN_BIN:
            k_ = math.floor(s_ / SCREEN_BIN)
            low[k_] = min(low.get(k_, 99.0), v.dot(u_))
    SCREEN_FLOOR.append((r_, u_, span, low))


def under_screen_floor(p):
    """over the right fork, a leaf may not come lower on screen than OP006's foliage in the front or 31 degree view"""
    for r_, u_, span, low in SCREEN_FLOOR:
        s_ = p.dot(r_)
        if span[0] <= s_ <= span[1] and p.dot(u_) < low.get(math.floor(s_ / SCREEN_BIN), 99.0):
            return True
    return False


OP006_FOLIAGE_TRIS = sum(len(q.vertices) - 2 for q in old_fol.data.polygons)
OP006_TOTAL_TRIS = OP006_FOLIAGE_TRIS + trunk_tris
old_me = old_fol.data
bpy.data.objects.remove(old_fol)
bpy.data.meshes.remove(old_me)


# ---------------------------------------------------------------- foliage: supporting volumes and cushions of leaves
PAL_W, PAL_H = 16, 8
fbm = bmesh.new()
fuv = fbm.loops.layers.uv.new("UVMap")
fsn = fbm.verts.layers.float_vector.new("shade_n")     # shading normal of every vertex, applied after meshing


def pal_uv(col, row):
    """the palette's encoding, as OP002's: column = authored light (1 to 15), row = place along the leaf"""
    col = max(0, min(PAL_W - 1, int(col)))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((col + 0.5) / PAL_W, (row + 0.5) / PAL_H)


def pal_uv_smooth(colf, row):
    """the same encoding, with the column left fractional, so the light runs across a face as a gradient"""
    colf = max(1.0, min(15.0, colf))
    row = max(0, min(PAL_H - 1, int(row)))
    return ((colf + 0.5) / PAL_W, (row + 0.5) / PAL_H)


# Authored light: OP002's function and stops, with the cushion's own height weighing a little more (bright tops, darker
# rims) and less random spread from leaf to leaf, so a cushion reads as one soft form.
LOOK_MID, LOOK_UP, LOOK_DN = 0.45, 0.55, 0.42
LOOK_CLUSTER = env("LOOK_CLUSTER", 0.36)   # height on its cluster
LOOK_PUFF = env("LOOK_PUFF", 0.48)         # height on its own lobe (cushion)
LOOK_FACE = 0.04
CREST_POW = 1.05
SIDE_GAIN = 0.14          # lighter towards the crown's left, as OP002 and the reference's oak
TUCK = env("TUCK", 0.34)  # darker where tucked between lobes or under an overhang
CROWN_RISE = 0.12
JITTER = env("JITTER", 0.03)   # OP002: 0.05
NRM_MASS = 0.30           # a form's normal: this share of its whole cluster's normal, the rest its lobe's (as OP002)
NRM_FORM = env("NRM_FORM", 0.82)   # a leaf's shading normal: this share of its form's normal (OP002: 0.66)

# The supporting volume of each cluster
VOL_DEPTH = env("VOL_DEPTH", 0.92)  # the volume lies at this share of each lobe's radius, just under the leaves
VOL_K = env("VOL_K", 0.03)          # blend distance of the smooth union in metres: how far a crease is filled
VOL_SUB = int(env("VOL_SUB", 4))    # sphere subdivisions per cluster: 642 points, 1,280 triangles
VOL_DARK = env("VOL_DARK", 0.07)    # the volume's light sits this far under a leaf's at the same place
CREASE_DARK = env("CREASE_DARK", 0.16)  # and this much further where two lobes meet: the contact shadow
VOL_ROW = 2               # palette row of the volume (OP002's cores used row 2)

# Leaves (OP007)
LEAF_L = (env("L_LO", 0.130), env("L_HI", 0.200))   # metres, before the size gain (OP004: 0.115 to 0.165)
LEAF_W = (env("W_LO", 0.50), env("W_HI", 0.62))     # width over length (OP004: 0.64 to 0.80)
SIZE_CREST, SIZE_RIM = env("SIZE_CREST", 0.90), env("SIZE_RIM", 1.10)   # smaller at a cushion's top, larger at its rim
STEP = 0.52                   # OP004's footprint of a leaf: STEP x SPACE of its length and width
SPACE = 0.78
TH_MAX = env("TH_MAX", 2.25)  # leaves go this far from a cushion's top (radians); below, the volume alone
LIFT_CREST = (env("LIFT_C0", 6.0), env("LIFT_C1", 16.0))   # degrees a leaf's base rises off its cushion, at the top
LIFT_RIM = (env("LIFT_R0", 14.0), env("LIFT_R1", 28.0))     # and at the rim
CURL_CREST = (env("CURL_C0", 28.0), env("CURL_C1", 55.0))   # degrees the midrib turns down from base to tip
CURL_RIM = (env("CURL_R0", 50.0), env("CURL_R1", 85.0))
CURL_POW = 1.6                # the turn gathers towards the tip
CUP = (env("CUP_LO", 0.16), env("CUP_HI", 0.28))            # the sides lie this share of the width under the midrib
RIB_RAISE = 0.04              # the midrib points stand this share of the width over the centre line
ROLL = env("ROLL", 12.0)      # degrees a leaf may roll about its midrib
NRM_LEAF = env("NRM_LEAF", 0.50)   # share of a corner's shading normal taken from the leaf's own surface
GRAV = env("GRAV", 0.32)      # at the rim a leaf's direction bends this far towards straight down (OP004)
TUCK_SKIP = env("TUCK_SKIP", 0.75)   # a leaf this tucked in is left out: the volume's shade stands in for it
INNER_SPACE = 1.45            # the two inner masses: rings and leaves this much further apart
POLE_OUT = 0.35               # a cushion's top leans this far from straight up towards the outside of its cluster
SEEN_SHRINK = env("SEEN_SHRINK", 1.05)   # lobes block the view test at this share of their radius (their leaves
# stand out beyond it)
# Directions from the tree towards the cameras that may look at it (Blender axes, -Y is towards the native camera):
# native, composition, reverse, low, both sides at 30 degrees down, and straight down. A leaf that none of them
# can see past the other lobes is left out: the volume's shade stands in for it.
SEEN_DIRS = [Vector(v).normalized() for v in ((0, -0.768, 0.640), (0.170, -0.794, 0.584), (0, 0.768, 0.640),
                                              (0.443, -0.885, 0.142), (-0.866, 0, 0.5), (0.866, 0, 0.5), (0, 0, 1))]
srng = random.Random(SEED * 1000 + 41)


def inside_other(q, mi, k, lim=0.92):
    """is q inside any other lobe of the crown (this mass's or another's)"""
    for mj, j, (lc, rx, rz) in all_lobes:
        if mj == mi and j == k:
            continue
        rel = q - lc
        if (rel.x ** 2 + rel.y ** 2) / rx ** 2 + rel.z ** 2 / rz ** 2 < lim:
            return True
    return False


def lobe_pt(lc, rx, rz, out, u, depth=1.0):
    outw = Vector((u.x, u.y, 0)).dot(out)
    droop = 0.30 * rx * max(0.0, outw) * (0.6 - 0.4 * u.z)
    return lc + Vector((u.x * rx, u.y * rx, u.z * rz)) * depth - UP * droop


def tucked(q, nn, mi, k):
    """0 to 1: how far a point is tucked in between other lobes or under them (OP002's measure)"""
    pts = (q + nn * 0.10, q + nn * 0.22, q + UP * 0.16, q + UP * 0.32 + nn * 0.10)
    return sum(1 for p_ in pts if inside_other(p_, mi, k, 1.0)) / 4.0


def leaf_light(q, lc, rz, zb, zt, facing, off=0.0, tuck=0.0):
    """authored light, 0 to 1 (OP002's function with OP003's weights)"""
    z = q.z
    hm = 2 * (z - zb) / (zt - zb) - 1
    hl = max(-1.0, min(1.0, (z - lc.z) / rz))
    hc = (z - zmin_c) / (zmax_c - zmin_c)
    side = max(-1.0, min(1.0, -(q.x - xmid_c) / xhalf_c))
    s_ = 1.45 * (LOOK_CLUSTER * hm + LOOK_PUFF * (hl - 0.15) + LOOK_FACE * facing)
    s_ += 2 * CROWN_RISE * (hc - 0.5) + SIDE_GAIN * side + off - TUCK * tuck
    s_ = max(-1.0, min(1.0, s_))
    return LOOK_MID + (LOOK_UP * s_ ** CREST_POW if s_ > 0 else LOOK_DN * s_)


allz = [lc.z + s * rz for m in masses for lc, rx, rz in m[4] for s in (-1, 1)]
zmin_c, zmax_c = min(allz), max(allz)
allx = [lc.x + s * rx for m in masses for lc, rx, rz in m[4] for s in (-1, 1)]
xmid_c, xhalf_c = 0.5 * (min(allx) + max(allx)), 0.5 * (max(allx) - min(allx))


def ray_hits_lobe(o, d, lobe, shrink):
    """does the ray o + t d (t > 0) meet the lobe's ellipsoid at the given share of its radius"""
    lc, rx, rz = lobe
    ox, oy, oz = (o.x - lc.x) / (rx * shrink), (o.y - lc.y) / (rx * shrink), (o.z - lc.z) / (rz * shrink)
    dx, dy, dz = d.x / (rx * shrink), d.y / (rx * shrink), d.z / (rz * shrink)
    a = dx * dx + dy * dy + dz * dz
    b = 2 * (ox * dx + oy * dy + oz * dz)
    c_ = ox * ox + oy * oy + oz * oz - 1
    disc = b * b - 4 * a * c_
    if disc < 0:
        return False
    s = math.sqrt(disc)
    return (-b + s) / (2 * a) > 0 and (c_ < 0 or -b - s > 0)


def seen(q, mi, k):
    """can any of the camera directions see q past every other lobe of the crown"""
    for d in SEEN_DIRS:
        if not any(ray_hits_lobe(q, d, l, SEEN_SHRINK) for mj, j, l in all_lobes if not (mj == mi and j == k)):
            return True
    return False


def lobe_d(p, lobe, out, depth):
    """about the distance from p to a lobe's surface at the given depth (negative inside), droop included"""
    lc, rx, rz = lobe
    rx_, ry_, rz_ = p.x - lc.x, p.y - lc.y, p.z - lc.z
    ex, ey, ez = rx_ / rx, ry_ / rx, rz_ / rz
    l0 = math.sqrt(ex * ex + ey * ey + ez * ez)
    if l0 < 1e-9:
        return -depth * min(rx, rz)
    ux, uy, uz = ex / l0, ey / l0, ez / l0
    droop = 0.30 * rx * max(0.0, ux * out.x + uy * out.y) * (0.6 - 0.4 * uz)
    rz2 = rz_ + droop
    return (math.sqrt(ex * ex + ey * ey + (rz2 / rz) ** 2) - depth) * min(rx, rz)


def field(p, mi, depth=VOL_DEPTH):
    """the cluster's supporting volume: a smooth union of its lobes (negative inside). Also returns the plain
    union's value and the lobe that is nearest"""
    out, lobes = masses[mi][3], masses[mi][4]
    ds = [lobe_d(p, l, out, depth) for l in lobes]
    m = min(ds)
    s = sum(math.exp(-(d - m) / VOL_K) for d in ds)
    return m - VOL_K * math.log(s), m, ds.index(m)


def form_n_of(mi, nn, q):
    """the normal a leaf is shaded with before its own facing is mixed in: its lobe's normal leaning towards its
    whole cluster's (OP002's form normal)"""
    key, c, R, out, lobes, shade_off = masses[mi]
    d = q - c
    flat_m = MASS[key][2]
    return unit(nn * (1 - NRM_MASS) + unit(Vector((d.x / R, d.y / R, d.z / (R * flat_m)))) * NRM_MASS)


# Leaf (OP007): a tapering oval with a rounded tip. Outline corners on each side at these shares of the length, with
# these half widths as shares of the full width; a point at the base and one at the tip. Two midrib points. Top: 6
# triangles each side between the outline and the midrib; underside: 8 triangles across the leaf, wound to face away.
OUTLINE7 = [(0.12, 0.30), (0.38, 0.50), (0.68, 0.42), (0.89, 0.21)]
RIB = (0.32, 0.68)
LEAF_TRIS = 20


def leaf_geom(base, axis, nrm, L, W, lift, curl, cup, roll):
    """the leaf's corners: list of (position, own surface normal, share of length, 'rib'/'edge'/'end', side sign)
    in the order base, L1..L4, tip, R1..R4, M1, M2"""
    axis = unit(axis)
    nrm = unit(nrm - axis * nrm.dot(axis))
    side = axis.cross(nrm).normalized()
    if roll:
        side = rotate(side, axis, roll)
        nrm = rotate(nrm, axis, roll)
    xs = sorted({0.0, 1.0, *RIB, *(x for x, _ in OUTLINE7)})
    cen, upn, fwd = {}, {}, {}
    pos = Vector(base)
    prev = 0.0
    for x in xs:       # the midrib's centre line: its angle runs from lift at the base to lift - curl at the tip
        n_sub = max(1, int(round((x - prev) * 40)))
        for i in range(n_sub):
            xm = prev + (x - prev) * (i + 0.5) / n_sub
            th = lift - curl * xm ** CURL_POW
            pos = pos + (axis * math.cos(th) + nrm * math.sin(th)) * (L * (x - prev) / n_sub)
        th = lift - curl * x ** CURL_POW
        cen[x] = Vector(pos) if x > 0 else Vector(base)
        upn[x] = unit(nrm * math.cos(th) - axis * math.sin(th))
        fwd[x] = unit(axis * math.cos(th) + nrm * math.sin(th))
        prev = x
    out = [(cen[0.0], upn[0.0], 0.0, "end", 0)]
    for s in (1, -1):
        for x, w in OUTLINE7:
            drop = cup * W * (w / 0.5) ** 1.3
            p = cen[x] + side * (s * w * W) - upn[x] * drop
            k = min(1.0, 2.6 * cup * (w / 0.5) ** 0.3)
            out.append((p, unit(upn[x] + side * (s * k)), x, "edge", s))
        if s == 1:
            out.append((cen[1.0], unit(upn[1.0] + fwd[1.0] * 0.3), 1.0, "end", 0))
    for x in RIB:
        out.append((cen[x] + upn[x] * (RIB_RAISE * W), upn[x], x, "rib", 0))
    return out


# corner indices: 0 base, 1-4 left side, 5 tip, 6-9 right side, 10 M1, 11 M2
LEAF_TOP = [(0, 1, 10), (1, 2, 10), (2, 11, 10), (2, 3, 11), (3, 4, 11), (4, 5, 11),
            (0, 10, 6), (6, 10, 7), (7, 10, 11), (7, 11, 8), (8, 11, 9), (9, 11, 5)]
LEAF_UNDER = [(0, 6, 1), (1, 6, 7), (1, 7, 2), (2, 7, 8), (2, 8, 3), (3, 8, 9), (3, 9, 4), (4, 9, 5)]


def add_leaf(corners, col, under_col, form):
    """make the leaf's faces; col and under_col are fractional palette columns (the authored light)"""
    vs = []
    for p, gn, x, kind, s in corners:
        v = fbm.verts.new(p)
        v[fsn] = unit(form * (1 - NRM_LEAF) + gn * NRM_LEAF)
        vs.append(v)
    mid_n = corners[10][1] + corners[11][1]
    for tris, c_, face_up in ((LEAF_TOP, col, True), (LEAF_UNDER, under_col, False)):
        for tri in tris:
            a, b, c3 = (corners[t][0] for t in tri)
            fn = (b - a).cross(c3 - a)
            if (fn.dot(mid_n) > 0) != face_up:
                tri = (tri[0], tri[2], tri[1])
            f = fbm.faces.new([vs[t] for t in tri])
            f.smooth = True
            for lp, t in zip(f.loops, tri):
                lp[fuv].uv = pal_uv_smooth(c_, corners[t][2] * (PAL_H - 1) + 0.2)



# ---- 1. the supporting volumes
ico = bmesh.new()
bmesh.ops.create_icosphere(ico, subdivisions=VOL_SUB, radius=1.0)
ico.verts.ensure_lookup_table()
DIRS_V = [unit(v.co) for v in ico.verts]
TRIS_V = [[v.index for v in f.verts] for f in ico.faces]
ico.free()
vol_rows, vol_tris, vol_dropped = [], 0, 0
mass_reach = []
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    c0 = lobes[0][0]
    mass_reach.append((c0, max((lc - c0).length + max(rx, rz) * 1.35 for lc, rx, rz in lobes) + 0.05))
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    c0, T = mass_reach[mi]
    zt = max(lc.z + rz for lc, rx, rz in lobes)
    zb = min(lc.z - rz for lc, rx, rz in lobes)
    pts = []
    for w in DIRS_V:
        t, step = T, 0.015
        while t > 0 and field(c0 + w * t, mi)[0] > 0:
            t -= step
        lo, hi = max(t, 0.0), t + step
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            if field(c0 + w * mid, mi)[0] > 0:
                hi = mid
            else:
                lo = mid
        pts.append(c0 + w * (0.5 * (lo + hi)))
    # which other clusters' volumes hold each point
    near_m = [mj for mj in range(len(masses)) if mj != mi and
              (mass_reach[mj][0] - c0).length < mass_reach[mj][1] + T]
    holders = [{mj for mj in near_m if field(p, mj)[0] < -0.005} for p in pts]
    vmap = {}
    for tri in TRIS_V:
        if set.intersection(*(holders[i] for i in tri)):
            vol_dropped += 1
            continue
        for i in tri:
            if i not in vmap:
                p = pts[i]
                h = 0.004
                g = Vector(((field(p + Vector((h, 0, 0)), mi)[0] - field(p - Vector((h, 0, 0)), mi)[0]),
                            (field(p + Vector((0, h, 0)), mi)[0] - field(p - Vector((0, h, 0)), mi)[0]),
                            (field(p + Vector((0, 0, h)), mi)[0] - field(p - Vector((0, 0, h)), mi)[0])))
                gn = unit(g)
                f_, m_, kk = field(p, mi)
                crease = max(0.0, min(1.0, (m_ - f_) / (VOL_K * math.log(2.0))))
                lc, rx, rz = lobes[kk]
                light = leaf_light(p, lc, rz, zb, zt, gn.z, shade_off, tucked(p, gn, mi, kk)) - VOL_DARK \
                    - CREASE_DARK * crease
                v = fbm.verts.new(p)
                v[fsn] = form_n_of(mi, gn, p)
                vmap[i] = (v, 1 + max(0.0, min(1.0, light)) * 14)
        f = fbm.faces.new([vmap[i][0] for i in tri])
        f.smooth = True
        for lp, i in zip(f.loops, tri):
            lp[fuv].uv = pal_uv_smooth(vmap[i][1], VOL_ROW)
        vol_tris += 1
    vol_rows.append({"mass": key, "points": len(vmap), "reach_m": round(T, 3)})

# ---- 2. the leaves (OP007): sprays, pairs and singles by dart throwing over each cushion's exposed surface
DENS = env("DENS", 1.45)                    # area a unit takes, as a share of its leaves' footprint (OP004's measure)
FOOT_W = 0.72                               # the footprint uses OP004's mean width, so the unit density starts from OP004's
DART_K = env("DART_K", 0.60)                # two units stay this share of their two footprint radii apart (sum)
DART_TRIES = int(env("DART_TRIES", 50))     # a cushion is full after this many misses in a row
P_PAIR, P_SPRAY = env("P_PAIR", 0.30), env("P_SPRAY", 0.50)   # the rest are single leaves
SPRAY_N = (3, 3, 4, 4, 5)                   # leaves in a spray
SPRAY_STEP = env("SPRAY_STEP", 0.40)        # a spray's leaves follow each other this share of a leaf length apart
SPRAY_TURN = (env("SPRAY_T0", 20.0), env("SPRAY_T1", 36.0))   # and turn this far (degrees) to alternate sides
PAIR_TURN = (16.0, 30.0)
FLOW_YAW = 22.0          # degrees a cushion's flow turns from its bough's direction (OP004)
UNIT_YAW = 14.0          # and a unit's from its cushion's
LEAF_YAW = 6.0           # and a leaf's from its unit's
RIM_TURN = (0.55, 1.75)  # from this angle off a cushion's top leaves turn from the flow to run down it (OP004)
UNIT_LIGHT = env("UNIT_LIGHT", 0.70)     # a leaf's light: this share is its unit's, the rest its own
FILL_PER = env("FILL_PER", 1.8)     # fill points per leaf footprint (OP004 1.6)
FILL_COVER = 0.9                    # a fill point counts as covered inside this share of a leaf's outline
OVERLAP_P = 0.35                    # share of the leaves at a crease kept although their base is just inside a
OVERLAP_LIM = 0.72                  # neighbouring lobe (but not deeper than this): the clumps overlap there (OP004)
FORK_WIN = (-0.32, 0.48, 0.05, 2.62)   # x from, x to, y under, z under (Blender): no overlap or edge leaf here
EDGE_PER = (0, 0, 1, 1, 2)          # edge pairs tried on an outer lobe
EDGE_TH = (1.45, 1.95)              # how far from straight up an edge pair sits (radians)
EDGE_LIFT = (34.0, 48.0)            # degrees an edge pair's leaves rise from the rim
EDGE_CURL = (70.0, 95.0)            # and turn back down
EDGE_GROW = 0.03                    # metres the crown may grow past OP006's foliage, but never on +X or downwards
BOUGH_OF = {"left_low": "left", "right_low": "right"}   # the mass each bough of BRANCH carries, where the names differ


def bough_dir(key, c):
    """the direction of the bough that carries a cluster, level; the inner masses: outward from the leader"""
    b = BRANCH.get(BOUGH_OF.get(key, key))
    d = (c - Vector((0.05, 0.10, 1.90))) if b is None else (Vector(b[2]) - nodes[b[0]][0])
    d = Vector((d.x, d.y, 0.0))
    return unit(d) if d.length > 1e-6 else Vector((0, -1, 0))


def tangent(v, nn):
    t = v - nn * v.dot(nn)
    return unit(t) if t.length > 1e-6 else perp(nn)


def signed_angle(a, b, n):
    return math.atan2(n.dot(a.cross(b)), a.dot(b))


def u_of(lc, rx, rz, p):
    d = p - lc
    return unit(Vector((d.x / rx, d.y / rx, d.z / rz)))


def in_fork_win(q):
    return FORK_WIN[0] < q.x < FORK_WIN[1] and q.y < FORK_WIN[2] and q.z < FORK_WIN[3]


def lerp_range(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def in_limits(corners):
    for p, *_ in corners:
        if p.x > LIM_MAX[0] or p.z < LIM_MIN[2] or p.z < local_floor(p) or under_screen_floor(p):
            return False
        if p.x < LIM_MIN[0] - EDGE_GROW or p.y < LIM_MIN[1] - EDGE_GROW or p.y > LIM_MAX[1] + EDGE_GROW \
                or p.z > LIM_MAX[2] + EDGE_GROW:
            return False
    return True


leaf_count = skip_inside = skip_tucked = skip_unseen = skip_beyond = skip_limits = 0
overlap_count = fill_count = edge_count = softened = 0
unit_count = {"single": 0, "pair": 0, "spray": 0, "edge_pair": 0}
mass_rows = []
for mi, (key, c, R, out, lobes, shade_off) in enumerate(masses):
    inner = key.startswith("heart")
    zt = max(lc.z + rz for lc, rx, rz in lobes)
    zb = min(lc.z - rz for lc, rx, rz in lobes)
    bdir = bough_dir(key, c)
    m_leaves = 0
    for k, (lc, rx, rz) in enumerate(lobes):
        rm = 0.5 * (rx + rz)
        hz = Vector((lc.x - c.x, lc.y - c.y, 0))
        pole = unit(UP + unit(hz) * POLE_OUT) if hz.length > 0.02 else UP.copy()
        e1 = perp(pole)
        e2 = pole.cross(e1).normalized()
        lscale = srng.uniform(0.86, 1.14)      # cushions differ in leaf size
        space = INNER_SPACE if inner else 1.0
        flow = unit(bdir + unit(hz) * 0.6) if hz.length > 0.02 else bdir
        flow = unit(rotate(flow, UP, math.radians(srng.uniform(-FLOW_YAW, FLOW_YAW))))

        def u_at(th, ph):
            return unit(pole * math.cos(th) + (e1 * math.cos(ph) + e2 * math.sin(ph)) * math.sin(th))

        def size_at(th):
            return lscale * (SIZE_CREST + (SIZE_RIM - SIZE_CREST) * min(1.0, th / TH_MAX))

        def foot(th):
            Lr = 0.5 * (LEAF_L[0] + LEAF_L[1]) * size_at(th)
            return STEP * Lr * SPACE * Lr * FOOT_W * space * DENS

        placed = []      # this cushion's leaves: (centre, axis, side, length, width), for the fill

        def main_dir(u, th, nn, yaw):
            """the bough's flow (turned by up to yaw degrees), turning towards straight down the cushion near its rim"""
            fl = tangent(rotate(flow, UP, math.radians(srng.uniform(-yaw, yaw))), nn)
            axr = pole.cross(u)
            if axr.length < 1e-6:
                return fl
            axr.normalize()
            ua, ub = rotate(u, axr, -0.04), rotate(u, axr, 0.04)
            if ub.dot(pole) > ua.dot(pole):
                ua, ub = ub, ua
            dh = tangent(lobe_pt(lc, rx, rz, out, ub) - lobe_pt(lc, rx, rz, out, ua), nn)
            w = smoothstep((th - RIM_TURN[0]) / (RIM_TURN[1] - RIM_TURN[0]))
            return unit(rotate(fl, nn, signed_angle(fl, dh, nn) * w))

        def unit_light(q, nn):
            """one light value for a whole unit, taken at its centre, with one draw of jitter"""
            gz = unit(nn * 0.8 + UP * 0.2).z
            return leaf_light(q, lc, rz, zb, zt, gz, shade_off, tucked(q, nn, mi, k)) + srng.uniform(-JITTER, JITTER)

        def emit(p, d_, L, turn, j, ulight, fill=False, edge=None):
            """one leaf with its base over p, pointing along d_ turned by turn degrees; OP004's tests"""
            global leaf_count, m_leaves, overlap_count, fill_count, edge_count, softened
            global skip_inside, skip_tucked, skip_unseen, skip_beyond, skip_limits
            ul = u_of(lc, rx, rz, p)
            tj = math.acos(max(-1.0, min(1.0, ul.dot(pole))))
            if tj > TH_MAX + 0.15 and edge is None:
                skip_beyond += 1
                return False
            q0 = lobe_pt(lc, rx, rz, out, ul)
            nl = unit(Vector((ul.x / rx, ul.y / rx, ul.z / rz)))
            W = L * srng.uniform(*LEAF_W)
            rim = smoothstep((tj - 1.2) / 1.0)
            lift = math.radians(srng.uniform(*(lerp_range(LIFT_CREST, LIFT_RIM, rim) if edge is None else EDGE_LIFT)))
            curl = math.radians(srng.uniform(*(lerp_range(CURL_CREST, CURL_RIM, rim) if edge is None else EDGE_CURL)))
            cup = srng.uniform(*CUP)
            roll = math.radians(srng.uniform(-ROLL, ROLL))
            ov_draw = srng.random()
            lean = math.radians(turn + srng.uniform(-LEAF_YAW, LEAF_YAW))
            overlap = False
            if inside_other(q0, mi, k):
                if (not inner and not fill and edge is None and ov_draw < OVERLAP_P and not in_fork_win(q0)
                        and not inside_other(q0, mi, k, OVERLAP_LIM)):
                    overlap = True
                else:
                    skip_inside += 1
                    return False
            tk = tucked(q0, nl, mi, k)
            if not overlap and tk >= TUCK_SKIP:
                skip_tucked += 1
                return False
            ax0 = rotate(tangent(d_, nl), nl, lean)
            ax = unit(ax0 - UP * (GRAV * rim))
            if not seen((q0 + ax * L + nl * 0.03) if (overlap or edge is not None) else (q0 + nl * 0.03), mi, k):
                skip_unseen += 1
                return False
            geo_n = unit(nl * 0.8 + UP * 0.2)
            swell = 1.0 + 0.035 * (1 - min(1.0, tj / TH_MAX)) + 0.006 * j + (0.02 if overlap else 0.0)
            base = lobe_pt(lc, rx, rz, out, ul, swell)
            corners = leaf_geom(base, ax, geo_n, L, W, lift, curl, cup, roll)
            if not in_limits(corners):     # near the limits a leaf lies down on its cushion, or is left out
                corners = leaf_geom(base, ax, geo_n, L, W, 0.3 * lift, 0.5 * curl, cup, roll)
                if edge is not None or not in_limits(corners):
                    skip_limits += 1
                    return False
                softened += 1
            mid = 0.5 * (corners[10][0] + corners[11][0])
            own = leaf_light(mid, lc, rz, zb, zt, geo_n.z, shade_off, tk * (0.5 if overlap else 1.0))
            light = UNIT_LIGHT * ulight + (1 - UNIT_LIGHT) * own
            col = 1 + max(0.0, min(1.0, light)) * 14
            add_leaf(corners, col, max(1.0, col - 0.5), form_n_of(mi, nl, q0))
            placed.append((q0 + ax0 * (0.5 * L), ax0, unit(nl.cross(ax0)), L, W))
            leaf_count += 1
            m_leaves += 1
            overlap_count += overlap
            fill_count += fill
            edge_count += edge is not None
            return True

        # the units: random points over the band, each kept only if it lies clear of the units kept before it
        S = 2 * math.pi * rm * rm
        A_max = S * (1 - math.cos(TH_MAX))
        units, misses = [], 0
        while misses < DART_TRIES:
            th = math.acos(max(-1.0, min(1.0, 1 - srng.random() * A_max / S)))
            ph = srng.uniform(0, 2 * math.pi)
            r_ = srng.random()
            kind = "spray" if r_ < P_SPRAY else ("pair" if r_ < P_SPRAY + P_PAIR else "single")
            n_ = {"single": 1, "pair": 2}.get(kind) or srng.choice(SPRAY_N)
            u = u_at(th, ph)
            q = lobe_pt(lc, rx, rz, out, u)
            rad = DART_K * math.sqrt(foot(th) * n_ / math.pi)
            if any((q - q2).length < rad + r2 for q2, r2, *_ in units):
                misses += 1
                continue
            misses = 0
            units.append((q, rad, th, u, kind, n_))
        units.sort(key=lambda t: t[2])
        for q, rad, th, u, kind, n_ in units:
            size = size_at(th)
            L0 = srng.uniform(*LEAF_L) * size
            W0 = L0 * 0.5 * (LEAF_W[0] + LEAF_W[1])
            if kind == "single":
                parts = [(0.0, 0.0, 0.0, 1.0)]
            elif kind == "pair":
                s = srng.choice((-1, 1))
                a = srng.uniform(*PAIR_TURN)
                parts = [(-0.12 * L0, 0.22 * W0 * s, a * s, 1.0),
                         (0.08 * L0, -0.22 * W0 * s, -a * s * srng.uniform(0.7, 1.2), srng.uniform(0.80, 0.96))]
            else:
                s = srng.choice((-1, 1))
                parts = []
                for j in range(n_ - 1):
                    parts.append((-0.55 * L0 + j * SPRAY_STEP * L0, 0.16 * W0 * s, s * srng.uniform(*SPRAY_TURN),
                                  0.80 + 0.22 * j / (n_ - 1) + srng.uniform(-0.04, 0.04)))
                    s = -s
                parts.append((-0.55 * L0 + (n_ - 1) * SPRAY_STEP * L0, 0.0, srng.uniform(-8.0, 8.0),
                              srng.uniform(1.00, 1.10)))
            unit_count[kind] += 1
            nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
            d_ = main_dir(u, th, nn, UNIT_YAW)
            across = unit(nn.cross(d_))
            ul_ = unit_light(q, nn)
            for j, (along, acr, turn, smul) in enumerate(parts):
                emit(q + d_ * along + across * acr, d_, L0 * smul * srng.uniform(0.94, 1.06), turn, j, ul_)
        # the fill: random points over the band; where no leaf of this cushion covers one, a single leaf is laid
        # with its middle over it, so the volume does not show bare between the units
        n_fill = int(FILL_PER * A_max / (foot(0.5 * TH_MAX) / DENS))
        for i in range(n_fill):
            th = math.acos(max(-1.0, min(1.0, 1 - srng.random() * A_max / S)))
            u = u_at(th, srng.uniform(0, 2 * math.pi))
            q = lobe_pt(lc, rx, rz, out, u)
            if inside_other(q, mi, k):
                continue
            hit = False
            for cen, ax0, sd, L_, W_ in placed:
                v = q - cen
                if v.length < 0.6 * L_ and (v.dot(ax0) / (0.5 * L_ * FILL_COVER)) ** 2 + (v.dot(sd) / (0.5 * W_ * FILL_COVER)) ** 2 < 1:
                    hit = True
                    break
            if hit:
                continue
            nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
            d_ = main_dir(u, th, nn, UNIT_YAW)
            L = srng.uniform(*LEAF_L) * size_at(th)
            emit(q - d_ * (0.5 * L), d_, L, 0.0, 0, unit_light(q, nn), True)
        # edge pairs: on an outer lobe of an outer cluster, a few pairs lean out over the lower rim and hang
        if not inner:
            lo_ = unit(hz) if hz.length > 0.02 else out
            for e in range(srng.choice(EDGE_PER)):
                hd = unit(rotate(lo_, UP, srng.uniform(-1.1, 1.1)))
                th = srng.uniform(*EDGE_TH)
                u = unit(UP * math.cos(th) + hd * math.sin(th))
                q = lobe_pt(lc, rx, rz, out, u)
                if hd.dot(out) < 0.2 or in_fork_win(q):
                    continue
                nn = unit(Vector((u.x / rx, u.y / rx, u.z / rz)))
                d_ = tangent(hd - UP * 0.6, nn)
                across = unit(nn.cross(d_))
                L0 = srng.uniform(*LEAF_L) * size_at(th) * srng.uniform(1.00, 1.15)
                s = srng.choice((-1, 1))
                a = srng.uniform(14.0, 26.0)
                ul_ = unit_light(q, nn)
                unit_count["edge_pair"] += 1
                emit(q + across * (0.12 * L0 * s), d_, L0, a * s, 0, ul_, edge=True)
                emit(q - across * (0.12 * L0 * s) + d_ * (0.10 * L0), d_, L0 * srng.uniform(0.82, 0.95), -a * s, 1,
                     ul_, edge=True)
    mass_rows.append({"mass": key, "radius_m": R, "lobes": len(lobes), "leaves": m_leaves,
                      "bough_direction_xy": [round(bdir.x, 3), round(bdir.y, 3)],
                      "top_m": round(zt, 3), "bottom_m": round(zb, 3)})

fme = bpy.data.meshes.new(f"{NAME}_Foliage")
fbm.to_mesh(fme)
fbm.free()
sn_attr = fme.attributes["shade_n"]
shade_n = [tuple(d.vector) for d in sn_attr.data]
fme.attributes.remove(sn_attr)
fme.use_auto_smooth = True
fme.normals_split_custom_set_from_vertices(shade_n)
foliage = bpy.data.objects.new(f"{NAME}_Foliage", fme)
scene.collection.objects.link(foliage)
# ---------------------------------------------------------------- palette and foliage material: OP006's, taken over
STOPS = [(0.0, "1A3A1F"), (0.27, "254F27"), (0.54, "386924"), (0.76, "588622"), (0.88, "8FB02A"), (0.95, "BCD03A"),
         (1.0, "D6E450")]
foliage.data.materials.append(fol_mat)
pal_img = [n.image for n in fol_mat.node_tree.nodes if n.type == "TEX_IMAGE"][0]
if tuple(pal_img.size) != (PAL_W, PAL_H):
    raise SystemExit("OP006's palette is not %d by %d" % (PAL_W, PAL_H))
px = list(pal_img.pixels)
hex8 = lambda c: "%02X%02X%02X" % tuple(int(round(max(0.0, min(1.0, v)) * 255)) for v in c)
PAL_ROWS = [[hex8(px[(y * PAL_W + x) * 4:(y * PAL_W + x) * 4 + 3]) for x in range(PAL_W)] for y in range(PAL_H)]

root = bpy.data.objects.new(NAME, None)
scene.collection.objects.link(root)
for o in (trunk, foliage):
    o.parent = root

tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
if tri(trunk) + tri(foliage) > OP006_TOTAL_TRIS:
    raise SystemExit("OVER BUDGET: %d triangles against OP006's %d (leaves %d, volume %d, units %s, fill %d, edge %d, "
                     "left out %s)" % (tri(trunk) + tri(foliage), OP006_TOTAL_TRIS, leaf_count, vol_tris, unit_count,
                                       fill_count, edge_count, (skip_inside, skip_tucked, skip_unseen, skip_beyond,
                                                                skip_limits)))
# ---------------------------------------------------------------- save
bpy.context.preferences.filepaths.save_version = 0      # no .blend1 beside the file
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, STEM + ".blend"), compress=True)

allv = [v.co for o in (trunk, foliage) for v in o.data.vertices]
mn = [min(v[i] for v in allv) for i in range(3)]
mx = [max(v[i] for v in allv) for i in range(3)]
fv = [v.co for v in foliage.data.vertices]
A_NAT = math.radians(39.8)
nat = [(v.z * math.cos(A_NAT) + v.y * math.sin(A_NAT)) * 112.5 for v in fv]
with open(OP006_BLEND, "rb") as fh:
    blend_sha = hashlib.sha256(fh.read()).hexdigest()
info = {"version": VER, "seed": SEED, "from": {"file": os.path.basename(OP006_BLEND), "sha256": blend_sha,
                                               "trunk_object": "ENV003_Oak_OP006_Trunk", "trunk_triangles": trunk_tris,
                                               "foliage_triangles": OP006_FOLIAGE_TRIS, "total_triangles": OP006_TOTAL_TRIS,
                                               "foliage_bounds_min_m": [round(v, 4) for v in LIM_MIN],
                                               "foliage_bounds_max_m": [round(v, 4) for v in LIM_MAX]},
        "native_px_above_pivot": [round(min(nat), 1), round(max(nat), 1)],
        "foliage_bounds_min_m": [round(min(v[i] for v in fv), 4) for i in range(3)],
        "foliage_bounds_max_m": [round(max(v[i] for v in fv), 4) for i in range(3)],
        "foliage_lowest_m": round(min(v.z for v in fv), 4),
        "leaves": leaf_count, "units": unit_count, "fill_leaves": fill_count, "overlap_leaves": overlap_count,
        "edge_leaves": edge_count, "leaves_laid_down_near_the_limits": softened, "leaf_tris": LEAF_TRIS,
        "leaves_left_out": {"inside_another_lobe": skip_inside, "tucked_in": skip_tucked, "unseen": skip_unseen,
                            "beyond_the_band": skip_beyond, "past_the_limits": skip_limits},
        "volume_tris": vol_tris, "volume_tris_dropped_inside_other_clusters": vol_dropped, "volumes": vol_rows,
        "masses": mass_rows, "lobes": len(all_lobes), "twigs": len(twigs),
        "trunk_tris": tri(trunk), "foliage_tris": tri(foliage), "triangles": tri(trunk) + tri(foliage),
        "bounds_min_m": [round(v, 4) for v in mn], "bounds_max_m": [round(v, 4) for v in mx],
        "size_m": [round(b - a, 4) for a, b in zip(mn, mx)],
        "params": {"leaf_len_m": LEAF_L, "leaf_width_over_length": LEAF_W, "outline": OUTLINE7, "midrib": RIB,
                   "size_crest": SIZE_CREST, "size_rim": SIZE_RIM, "theta_max": TH_MAX,
                   "lift_crest_deg": LIFT_CREST, "lift_rim_deg": LIFT_RIM, "curl_crest_deg": CURL_CREST,
                   "curl_rim_deg": CURL_RIM, "curl_power": CURL_POW, "cup": CUP, "rib_raise": RIB_RAISE,
                   "roll_deg": ROLL, "normal_leaf": NRM_LEAF, "gravity": GRAV,
                   "density": DENS, "footprint_width": FOOT_W, "dart_k": DART_K, "dart_tries": DART_TRIES,
                   "p_pair": P_PAIR, "p_spray": P_SPRAY, "spray_leaves": SPRAY_N, "spray_step": SPRAY_STEP,
                   "spray_turn_deg": SPRAY_TURN, "pair_turn_deg": PAIR_TURN, "flow_yaw_deg": FLOW_YAW,
                   "unit_yaw_deg": UNIT_YAW, "leaf_yaw_deg": LEAF_YAW, "rim_turn": RIM_TURN, "unit_light": UNIT_LIGHT,
                   "fill_per_footprint": FILL_PER, "fill_cover": FILL_COVER, "overlap_p": OVERLAP_P,
                   "overlap_lim": OVERLAP_LIM, "fork_window_blender": FORK_WIN, "edge_per_lobe": EDGE_PER,
                   "edge_theta": EDGE_TH, "edge_lift_deg": EDGE_LIFT, "edge_curl_deg": EDGE_CURL,
                   "edge_grow_m": EDGE_GROW, "clearance_floor_cell_m": FLOOR_CELL, "fork_box_blender": FORK_BOX,
                   "screen_bin_m": SCREEN_BIN, "tuck_skip": TUCK_SKIP, "inner_space": INNER_SPACE,
                   "pole_out": POLE_OUT, "seen_shrink": SEEN_SHRINK,
                   "seen_dirs": [[round(c, 3) for c in d] for d in SEEN_DIRS], "volume_depth": VOL_DEPTH,
                   "volume_blend_m": VOL_K, "volume_subdivisions": VOL_SUB, "volume_dark": VOL_DARK,
                   "crease_dark": CREASE_DARK, "volume_row": VOL_ROW},
        "palette_stops": STOPS, "palette_rows_hex": PAL_ROWS,
        "look": {"mid": LOOK_MID, "up": LOOK_UP, "down": LOOK_DN, "cluster": LOOK_CLUSTER, "puff": LOOK_PUFF,
                 "face": LOOK_FACE, "crest_pow": CREST_POW, "side_gain": SIDE_GAIN, "tuck": TUCK,
                 "crown_rise": CROWN_RISE, "jitter": JITTER, "normal_form": NRM_FORM, "normal_mass": NRM_MASS}}
print("BUILD_INFO", json.dumps({k: v for k, v in info.items() if k not in ("palette_rows_hex", "masses", "volumes")}))
with open(os.path.join(OUT, STEM + "_build_info.json"), "w") as fh:
    json.dump(info, fh, indent=1)
