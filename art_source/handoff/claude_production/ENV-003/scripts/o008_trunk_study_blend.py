"""ENV-003 oak trunk proportion study (Fable): a designed trunk in a scratch blend, for a preview render only.

Opens the O008 source blend, edits a copy of the trunk's skeleton (bk001_skeleton.json) and builds a new trunk mesh
from it with the method of build_oak_o006.py (skin modifier, one subdivision level, shallow ridges along each limb,
ground cut at -0.02 m, the same envelope factors). The new mesh replaces the trunk mesh in memory and the scene is
saved to a scratch blend; the edited skeleton is written beside it. Nothing in the repository is written.
The scratch blend and skeleton can then be given to build_bark_bk001.py unchanged, which paints the new trunk.

  blender -t 1 -b oak_o008.blend --python-exit-code 1 -P o008_trunk_study_blend.py -- \
      <bk001_skeleton.json> <scratch_skeleton.json> <scratch.blend> [drop] [flat] [girth] [reach] [fork] [round] [toes]

The crown is meant to be moved by z' = ZU + (z - ZU) * flat - drop (delivered frame, ZU = 1.8 m, about the crown's
underside); o008_trunk_study_preview_glb.py does that to the foliage and the twigs. Here the same map moves the limb
ends and the twigs of the skeleton, so the crown still meets its limbs.
  drop  (0.50): metres the crown comes down
  flat  (0.80): vertical scale of the crown
  girth (1.14): factor on the study's bole radii (0.35 m at the fork before the factor; O008 has 0.34 m there);
                the bole is a bell at the ground and a column above 0.3 m
  reach (1.12): with toes 0 only: factor on each root's length. Each root keeps its own shell, gets one more node
                and becomes a ridge that leaves the bell at about 0.35 m and runs down to the ground.
  fork  (1.05): height of the fork in metres, delivered frame (1.40 in O008). Each limb is compressed in height
                between its start and its moved end; its plan position is unchanged.
  round (1.0):  0 leaves the skin modifier's rounded-square sections; 1 moves every vertex to one radius around its
                limb's axis, away from the joints.
  toes  (0.32): above 0 the seven root shells are left out and the bole's own bell is drawn out into seven toes,
                one where each root was; the value is the longest toe's reach beyond the bole in metres. The bole
                below the fork is subdivided for it. The roots then leave the skeleton, so the bark builder sees
                one shell.
"""
import bpy, bmesh, sys, json, math
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:]
SKEL_IN, SKEL_OUT, BLEND_OUT = argv[:3]
opt = [float(v) for v in argv[3:]]
DROP, FLAT, GIRTH, REACH, FORK, ROUND, TOES = (opt + [0.50, 0.80, 1.14, 1.12, 1.05, 1.0, 0.32][len(opt):])[:7]
ZU = 1.8

doc = json.load(open(SKEL_IN))
FIT = doc["fit"]
nodes = [list(n) for n in doc["nodes"]]
edges = [tuple(e) for e in doc["edges"]]
n_base, n_fork, ROOT_STARTS = doc["trunk_base"], doc["fork"], list(doc["root_starts"])
assert len(nodes) == 72 and (n_base, n_fork) == (0, 4) and ROOT_STARTS == [5, 8, 11, 14, 17, 20, 23]
old_z = [n[2] for n in nodes]


def crown_map(z):                                      # the skeleton is stored before the envelope fit
    return (ZU + (z * FIT[2] - ZU) * FLAT - DROP) / FIT[2]


# ---------------------------------------------------------------- bole: lower fork, nearly cylindrical, flare kept low
z_fork = FORK / FIT[2]
BOLE_Z = [0.0, 0.12, 0.30, 0.66 * z_fork, z_fork]
BOLE_R = [0.52 * GIRTH, 0.44 * GIRTH, 0.37 * GIRTH, 0.345 * GIRTH, 0.35 * GIRTH]   # a bell at the ground, then a column
if TOES > 0:
    BOLE_Z[0] = -0.15                                  # the bole goes on under the ground and is cut at -0.02 m
    BOLE_R = [0.41 * GIRTH, 0.395 * GIRTH, 0.365 * GIRTH, 0.345 * GIRTH, 0.35 * GIRTH]   # the toes make the flare
for i in range(5):
    nodes[i][2], nodes[i][3] = BOLE_Z[i], BOLE_R[i]

# ---------------------------------------------------------------- limbs and twigs: ends follow the crown
chains = []
for k, (i, j) in enumerate(edges):
    if k and edges[k - 1][1] == i:
        chains[-1].append(j)
    else:
        chains.append([i, j])
for ch in chains:
    s, last = ch[0], ch[-1]
    if s < 26 and s != n_fork:
        continue                                       # the bole and the roots
    if s == n_base:
        continue
    z_end = crown_map(old_z[last])
    k_ = (z_end - nodes[s][2]) / (old_z[last] - old_z[s])
    for n in ch[1:]:
        nodes[n][2] = nodes[s][2] + (old_z[n] - old_z[s]) * k_
for i in range(26, 41):                                # the three limbs from the fork follow the bole's girth
    nodes[i][3] *= GIRTH

# ---------------------------------------------------------------- roots
TOE = []                                               # where each root pointed, and how long it was
for hub in ROOT_STARTS:
    e_ = nodes[hub + 2]
    TOE.append((math.atan2(e_[1], e_[0]), math.hypot(e_[0], e_[1])))
if TOES > 0:
    # the roots leave the skeleton: nodes 5 to 25 go, the limbs and twigs are renumbered
    keep = [i for i in range(len(nodes)) if not 5 <= i <= 25]
    remap = {i: n for n, i in enumerate(keep)}
    nodes = [nodes[i] for i in keep]
    edges = [(remap[i], remap[j]) for i, j in edges if i in remap and j in remap]
    ROOT_STARTS = []
else:
    # one more node per root, lower: a ridge on the bell
    BEND = [0.07, -0.05, 0.06, -0.08, 0.05, -0.06, 0.08]   # sideways bow, as a fraction of the root's length
    new_edges = list(edges)
    for k, hub in enumerate(ROOT_STARTS):
        mid, end = hub + 1, hub + 2
        a = Vector((nodes[end][0], nodes[end][1], 0.0))
        L = a.length * REACH
        a.normalize()
        side = Vector((-a.y, a.x, 0.0))
        r = nodes[hub][3] / 1.05 * (GIRTH / 1.07) ** 0.5
        b = BEND[k] * L
        extra = len(nodes)
        # a ridge that leaves the bole's bell at about 0.35 m and runs down to the ground: wide at the bole, thin at the tip
        for i, (along, sway, z, rr) in ((hub, (0.12 / L, 0.0, 0.30 if k % 2 == 0 else 0.24, r * 1.00)),
                                        (mid, (0.50, 0.4, 0.12, r * 0.78)),
                                        (extra, (0.78, 1.0, 0.03, r * 0.48)),
                                        (end, (1.00, 0.7, -0.08, r * 0.22))):
            p = a * (along * L) + side * (sway * b)
            row = [round(p.x, 6), round(p.y, 6), z, round(rr, 6)]
            if i == extra:
                nodes.append(row)
            else:
                nodes[i] = row
        j = new_edges.index((mid, end))
        new_edges[j:j + 1] = [(mid, extra), (extra, end)]   # kept consecutive: the bark builder reads chains from the order
    edges = new_edges

out = dict(doc)
out["source"] = ("trunk proportion study: bk001_skeleton.json edited by o008_trunk_study_blend.py "
                 "(drop %.2f, flat %.2f, girth %.2f, reach %.2f, fork %.2f, round %.1f, toes %.2f)"
                 % (DROP, FLAT, GIRTH, REACH, FORK, ROUND, TOES))
out["root_starts"] = list(ROOT_STARTS)
out["nodes"] = [[round(c, 6) for c in n] for n in nodes]
out["edges"] = [list(e) for e in edges]
with open(SKEL_OUT, "w") as fh:
    json.dump(out, fh, indent=1)

# ---------------------------------------------------------------- trunk mesh, as build_oak_o006.py makes it
scene = bpy.context.scene
nv = [(Vector(n[:3]), n[3]) for n in nodes]
me = bpy.data.meshes.new("trunk_skel_study")
me.from_pydata([q[0] for q in nv], edges, [])
tmp = bpy.data.objects.new("trunk_study_tmp", me)
scene.collection.objects.link(tmp)
skin = tmp.modifiers.new("skin", "SKIN")
skin.use_smooth_shade = True
for i, (pp, r) in enumerate(nv):
    sv = me.skin_vertices[0].data[i]
    sv.radius = (r, r)
    sv.use_root = (i == n_base) or (i in ROOT_STARTS)
sub = tmp.modifiers.new("sub", "SUBSURF")
sub.levels = 1
sub.render_levels = 1
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = tmp
tmp.select_set(True)
for m in list(tmp.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)


def unit(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


def perp(v):
    a = Vector((1, 0, 0)) if abs(v.x) < 0.9 else Vector((0, 1, 0))
    return v.cross(a).normalized()


bm = bmesh.new()
bm.from_mesh(tmp.data)
if TOES > 0:
    # the lower bole needs more vertices around than the skin modifier's eight to carry seven toes
    low = [f for f in bm.faces if f.calc_center_median().z < 0.85 * z_fork]
    ed = list({e for f in low for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=ed, cuts=3, use_grid_fill=True)
    bm.verts.ensure_lookup_table()
seg_a = [nv[i][0] for i, j in edges]
seg_b = [nv[j][0] for i, j in edges]
seg_ra = [nv[i][1] for i, j in edges]
seg_rb = [nv[j][1] for i, j in edges]
seg_chain, seg_s0, chain_len, chain_kind = [], [], [], []
for k, (i, j) in enumerate(edges):
    if k and edges[k - 1][1] == i:
        seg_chain.append(seg_chain[-1])
        seg_s0.append(chain_len[-1])
        chain_len[-1] += (seg_b[k] - seg_a[k]).length
    else:
        seg_chain.append(len(chain_len))
        seg_s0.append(0.0)
        chain_len.append((seg_b[k] - seg_a[k]).length)
        chain_kind.append("bole" if i == n_base else "root" if i in ROOT_STARTS else "limb")


def sstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# Pass 1: which segment a vertex lies around, and how far out it is against the skeleton's radius there.
info = {}
ratio = [[] for _ in chain_len]
for v in bm.verts:
    best = (1e9, 0, 0.0)
    for k in range(len(edges)):
        a, b = seg_a[k], seg_b[k]
        ab = b - a
        t = max(0.0, min(1.0, (v.co - a).dot(ab) / max(ab.length_squared, 1e-12)))
        dd = (a + ab * t - v.co).length
        if dd < best[0]:
            best = (dd, k, t)
    dd, k, t = best
    a, b = seg_a[k], seg_b[k]
    axis = unit(b - a)
    rel = v.co - (a + (b - a) * t)
    rel_p = rel - axis * rel.dot(axis)
    R = seg_ra[k] + (seg_rb[k] - seg_ra[k]) * t
    c = seg_chain[k]
    sl = seg_s0[k] + t * (b - a).length
    info[v.index] = (k, t, axis, rel_p, R, c, sl)
    if 0.15 * chain_len[c] < sl < 0.85 * chain_len[c]:
        ratio[c].append(rel_p.length / R)
med = [sorted(r_)[len(r_) // 2] if r_ else 0.8 for r_ in ratio]
print("SECTION radius over skeleton radius, bole %.3f, roots %s" % (
    med[0], " ".join("%.2f" % med[c] for c in range(len(med)) if chain_kind[c] == "root")))
TOE_Z0, TOE_MAX = 0.60, max(ln for az, ln in TOE)        # the toes start 0.60 m up the bole and steepen downward
# Pass 2: round each section. The skin modifier gives a rounded square around every limb; here every vertex is
# moved to one radius around its limb's axis (the limb's own median), so the bole and the roots read as round.
# The weight fades where a limb leaves its parent and where the bole meets the fork, so the joints keep the
# skin modifier's blend. Then the shallow ridges of build_oak_o006.py.
for v in bm.verts:
    k, t, axis, rel_p, R, c, sl = info[v.index]
    L_ = chain_len[c]
    if rel_p.length < 1e-6:
        continue
    kind = chain_kind[c]
    if kind == "bole":
        w = 1.0 - sstep(0.78 * L_, L_, sl)
    elif kind == "root":
        w = 0.0 if sl <= 0.0 else 1.0 - sstep(0.80 * L_, L_, sl)      # the tip keeps the skin modifier's cap
    else:
        w = 0.0 if sl >= L_ else sstep(0.10 * L_, 0.35 * L_, sl)
    d0 = rel_p.length
    d1 = d0 + (med[c] * R - d0) * w * ROUND
    if TOES > 0 and kind == "bole" and v.co.z < TOE_Z0:
        th = math.atan2(rel_p.y, rel_p.x)
        lobe = max((ln / TOE_MAX) ** 1.3 * math.exp(-(((th - az + math.pi) % (2 * math.pi) - math.pi) / 0.30) ** 2)
                   for az, ln in TOE)
        d1 += TOES * lobe * (1.0 - max(0.0, v.co.z) / TOE_Z0) ** 2.2
    ref = perp(axis)
    ang = math.atan2(rel_p.dot(axis.cross(ref)), rel_p.dot(ref))
    r = 0.5 * (seg_ra[k] + seg_rb[k])
    reps = max(1, round(2 * math.pi * r / 0.42))
    ridge = math.sin(ang * reps * 3 + noise.noise(Vector((v.co.x, v.co.y, v.co.z * 0.25)) * 3.0) * 1.2) * 0.5 + 0.5
    amp = min(0.014, r * 0.07)
    v.co += rel_p.normalized() * ((d1 - d0) + (ridge - 0.5) * amp)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.02),
                       plane_no=(0, 0, 1), clear_inner=True)
bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    f.smooth = True
    f.material_index = 0
bmesh.ops.transform(bm, matrix=Matrix.Diagonal((FIT[0], FIT[1], FIT[2], 1.0)), verts=bm.verts[:])
bm.normal_update()

trunk = next(o for o in bpy.data.objects if o.name.endswith("_Trunk") and o.type == "MESH")
assert trunk.matrix_world.is_identity or all(abs(trunk.matrix_world[i][j] - (1.0 if i == j else 0.0)) < 1e-6
                                             for i in range(4) for j in range(4)), "trunk object is not at identity"
bm.to_mesh(trunk.data)
bm.free()
trunk.data.update()
bpy.data.objects.remove(tmp, do_unlink=True)
co = [v.co for v in trunk.data.vertices]
rad = [math.hypot(c.x, c.y) for c in co]
print("TRUNK_STUDY verts %d faces %d tris %d z %.2f..%.2f widest radius %.2f fork z %.2f" % (
    len(trunk.data.vertices), len(trunk.data.polygons), sum(len(p.vertices) - 2 for p in trunk.data.polygons),
    min(c.z for c in co), max(c.z for c in co), max(r for r, c in zip(rad, co) if c.z < 0.6), FORK))
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT, compress=True)
print("SAVED", BLEND_OUT)
