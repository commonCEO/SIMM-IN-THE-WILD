"""ENV-003 birch builder, B008 (Fable): B004's background birch with new bark UVs on its wood, nothing else changed.
Answers Codex's dispatch at 26989aa: in the native east oak close-up the background birch shows black nested triangle
patterns at the roots and on the trunk; in B004 the 622 wood triangles wholly below 1.10 m have a median V span of
5.452 tiles. B004, B005, B007 and every other packet stay as they are; this is a new file.
Deterministic: no random numbers; the same inputs give the same mesh.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P build_birch_b008.py -- <out_dir> <birch_b004_review.blend> <build_birch_b004.py>

The fault in B004. build_birch_b004.py worked out each wood vertex's (u, v) and stored it under the vertex's index,
then cut the mesh at -0.02 m with bmesh's bisect, which deletes the buried vertices and renumbers the rest, and only
then read the stored values back by index. Most corners therefore took the bark position of another vertex,
often far away on the tree: in the lowest wood one triangle spans five or six tiles of the bark image, which is
the image's black marks squeezed into thin nested triangles. (B005's builder already lays its bark after the cut,
face by face, which is why B005 does not show it.)

What B008 keeps from B004 (the GLB is exported from B004's own objects, appended from birch_b004_review.blend):
  every foliage attribute and index, both images and their bytes, both materials (names and settings), the node
  transforms, the pivot and the dimensions; on the wood, every triangle with its corner order, corner positions
  and corner normals. Only the wood's texture coordinates change. B004 carries no tangents and neither does B008
  (B004's own export settings are used; with no normal map nothing needs them).

The new bark mapping, laid face by face on B004's final wood mesh, after its cut:
  skeleton   B004's skeleton is rebuilt by running build_birch_b004.py's own skeleton section (seed 11, the lines
             before its foliage section; the script's sha256 is checked first) and scaled by B004's fit factors,
             so each piece of wood has its own axis: the trunk, the second stem, four roots, and each branch and
             twig tube.
  pieces     the wood mesh is split into its connected parts: the skinned trunk (trunk, second stem and roots) and
             one tube per branch or twig. A face only looks for its axis among the segments of its own part, so a
             twig face next to the trunk never takes the trunk's bark.
  u          the angle round the segment's axis, two tiles round the skinned wood and one round a tube. The angle
             is measured from a reference carried along each chain without twisting (a rotation-minimising frame),
             starting from straight down for roots, branches and twigs, and from the back (+Y) for the trunk; so u
             is continuous along a chain and the image's wrap falls where the tile repeats, with no seam.
  v          the length of wood along the chain from its foot, counted in tiles whose length equals the tile's
             width round the wood (the measured mean radius of the faces on that segment), so the image's marks
             keep their shape, wider than tall, on thick and thin wood alike and get smaller as the wood thins.
             Each branch and twig starts at its own offset in u and v so neighbouring twigs do not repeat.
  stagger    u then drifts by half a tile per tile of v, so each row of marks sits half a tile round from the
             row below (with one tile per tile width the same marks otherwise stack straight up like a ladder);
             a mark stays level, since v alone sets its height.
  faces      a face's corners are moved by whole tiles so the face never spans the wrap; a corner on the axis
             takes the mean u of the others. A face that looks along its axis (a tube's end cap) or lies close to
             it (under the trunk) is laid flat in its own plane at the same scale, marks running round the wood.
             A junction face (root collar, fork) whose wrapped bark is stretched more than 3 times in one
             direction than the other is laid flat the same way when that stretches it less. No face mixes two
             pieces of wood.

Builds, in Blender Z-up metres, the trunk base at the origin (B004's pivot):
  ENV003_Birch_B008            identity root empty
    ENV003_Birch_B008_Trunk     material birch_bark      (B004's wood, new UVs)
    ENV003_Birch_B008_Foliage   material birch_foliage   (B004's foliage)
Writes birch_b008.blend, birch_b008.glb and birch_b008_build_info.json into <out_dir>.
"""
import bpy, bmesh, math, sys, os, json, hashlib
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(argv) < 3:
    raise SystemExit("usage: -- <out_dir> <birch_b004_review.blend> <build_birch_b004.py>")
OUT, B004_BLEND, B004_SCRIPT = (os.path.abspath(a) for a in argv[:3])
os.makedirs(OUT, exist_ok=True)
VER = "B008"
NAME = f"ENV003_Birch_{VER}"
SRC = "ENV003_Birch_B004"
STEM = "birch_b008"
SHA_B004_SCRIPT = "9fb49a1d0de6e65079787de192fade6879a75095f313e16a4dbbf6e537711149"
SHA_B004_BLEND = "092fffd7de6abcc980415df0748d4f710c9b75d6cab8f09d9c4826daf4075d1a"
SXY, SZ = 0.8567986217041825, 0.9948599308382897     # B004's fit factors (build_birch_b004.py, held from B003)
REPS_SKIN, REPS_TUBE = 2, 1                           # bark tiles round the skinned wood and round a tube
BACK, DOWN = Vector((0, 1, 0)), Vector((0, 0, -1))
GOLD = 0.6180339887498949
STAGGER = 0.5            # u added per tile of v: each row of marks sits half a tile round from the row below


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


for p, want in ((B004_SCRIPT, SHA_B004_SCRIPT), (B004_BLEND, SHA_B004_BLEND)):
    if sha(p) != want:
        raise SystemExit("%s is not the B004 file this builder was written for" % p)

# ---------------------------------------------------------------- B004's skeleton, by B004's own code
src = open(B004_SCRIPT).read()
cut = src.index("# ---------------------------------------------------------------- foliage\n")
saved_argv = sys.argv
sys.argv = [saved_argv[0], "--", OUT, "B004", "11"]
ns = {"__name__": "b004_skeleton"}
exec(compile(src[:cut], B004_SCRIPT, "exec"), ns)
sys.argv = saved_argv
nodes, edges = ns["nodes"], ns["edges"]
n_base, trunk_ids, stem2 = ns["n_base"], ns["trunk_ids"], ns["stem2"]
stem_nodes, branches, twigs = ns["stem_nodes"], ns["branches"], ns["twigs"]
par_of = {j: i for i, j in edges}


def fit(p):
    return Vector((p.x * SXY, p.y * SXY, p.z * SZ))


def unit(v):
    v = Vector(v)
    return v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))


def perp(v):
    a = Vector((1, 0, 0)) if abs(v.x) < 0.9 else Vector((0, 1, 0))
    return v.cross(a).normalized()


P = [fit(p) for p, r in nodes]
R = [r * SXY for p, r in nodes]

# chains: lists of node ids from a foot (or a parent node) outwards
skin_edges = [e for e in edges if e[0] in stem_nodes and e[1] in stem_nodes]
roots = [[i, j] for i, j in skin_edges if i in (n_base, trunk_ids[1]) and j not in trunk_ids]
roots = [[i, j, next(b for a, b in skin_edges if a == j)] for i, j in roots]
CHAINS = [("trunk", list(trunk_ids), "skin"), ("stem_2", [trunk_ids[4]] + list(stem2), "skin")]
CHAINS += [("root_%d" % (k + 1), c, "skin") for k, c in enumerate(roots)]
CHAINS += [("branch_%02d" % (k + 1), [par_of[ch[0]]] + ch, "tube") for k, (ch, L, d) in enumerate(branches)]
CHAINS += [("twig_%02d" % (k + 1), [par_of[ch[0]]] + ch, "tube") for k, (ch, tl, sd) in enumerate(twigs)]
covered = {(c[k], c[k + 1]) for _, c, _ in CHAINS for k in range(len(c) - 1)}
if covered != set(edges):
    raise SystemExit("the chains do not cover B004's skeleton: %d of %d edges" % (len(covered & set(edges)), len(edges)))

# ---------------------------------------------------------------- B004's objects
with bpy.data.libraries.load(B004_BLEND, link=False) as (src_data, dst):
    dst.objects = [n for n in src_data.objects if n in (SRC, SRC + "_Trunk", SRC + "_Foliage")]
root = next(o for o in dst.objects if o.name == SRC)
trunk = next(o for o in dst.objects if o.name == SRC + "_Trunk")
foliage = next(o for o in dst.objects if o.name == SRC + "_Foliage")
for o in (root, trunk, foliage):
    bpy.context.scene.collection.objects.link(o)
root.name, trunk.name, foliage.name = NAME, NAME + "_Trunk", NAME + "_Foliage"
trunk.data.name = NAME + "_Trunk"
me = trunk.data

# ---------------------------------------------------------------- the wood's parts and their segments
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.verts.ensure_lookup_table()
part_of = [-1] * len(bm.faces)
parts = []
for f0 in bm.faces:
    if part_of[f0.index] >= 0:
        continue
    stack, members = [f0], []
    part_of[f0.index] = len(parts)
    while stack:
        f = stack.pop()
        members.append(f.index)
        for e in f.edges:
            for g in e.link_faces:
                if part_of[g.index] < 0:
                    part_of[g.index] = len(parts)
                    stack.append(g)
    parts.append(members)

SEGS = []          # (chain index, k along the chain, a, b)
for ci, (nm, c, kind) in enumerate(CHAINS):
    for k in range(len(c) - 1):
        SEGS.append((ci, k, P[c[k]], P[c[k + 1]]))


def seg_dist(p, s):
    a, b = s[2], s[3]
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (a + ab * t - p).length


# each part belongs to the chain(s) most of its faces lie closest to: the skin to the skinned chains, a tube to one
skin_chains = {ci for ci, (nm, c, kind) in enumerate(CHAINS) if kind == "skin"}
part_chains = []
for members in parts:
    votes = {}
    for fi in members[:: max(1, len(members) // 40)]:
        cen = bm.faces[fi].calc_center_median()
        s = min(SEGS, key=lambda s: seg_dist(cen, s))
        votes[s[0]] = votes.get(s[0], 0) + 1
    best = max(votes, key=lambda c: (votes[c], -c))
    part_chains.append(skin_chains if best in skin_chains else {best})
tube_parts = [i for i, pc in enumerate(part_chains) if pc is not skin_chains]
used = [next(iter(part_chains[i])) for i in tube_parts]
n_tubes = len(branches) + len(twigs)
if len(set(used)) != len(used) or len(tube_parts) != n_tubes:
    raise SystemExit("the wood's parts do not match B004's tubes one to one: %d parts for %d tubes"
                     % (len(tube_parts), n_tubes))

cand_of_part = [[q for q, s in enumerate(SEGS) if s[0] in pc] for pc in part_chains]
face_seg = []
for f in bm.faces:
    cen = f.calc_center_median()
    face_seg.append(min(cand_of_part[part_of[f.index]], key=lambda q: seg_dist(cen, SEGS[q])))

# frames carried along each chain without twisting, and the measured radius on each segment
frame = {}
for ci, (nm, c, kind) in enumerate(CHAINS):
    ks = [q for q, s in enumerate(SEGS) if s[0] == ci]
    ax0 = unit(SEGS[ks[0]][3] - SEGS[ks[0]][2])
    start = BACK if nm in ("trunk", "stem_2") else DOWN
    if nm == "stem_2":          # the second stem carries on the trunk's frame where it leaves it
        tq = [q for q, s in enumerate(SEGS) if s[0] == 0 and CHAINS[0][1][s[1] + 1] == c[0]][0]
        start = frame[tq][1]
    ref = start - ax0 * start.dot(ax0)
    ref = unit(ref) if ref.length > 0.2 else perp(ax0)
    for q in ks:
        ax = unit(SEGS[q][3] - SEGS[q][2])
        ref = unit(ref - ax * ref.dot(ax))
        frame[q] = (ax, ref)
rad_sum, rad_n = [0.0] * len(SEGS), [0] * len(SEGS)
for f in bm.faces:
    q = face_seg[f.index]
    a, b = SEGS[q][2], SEGS[q][3]
    ax = frame[q][0]
    for v in f.verts:
        rel = v.co - a
        rp = rel - ax * rel.dot(ax)
        rad_sum[q] += rp.length
        rad_n[q] += 1
seg_rad = []
for q, s in enumerate(SEGS):
    c = CHAINS[s[0]][1]
    node_r = 0.5 * (R[c[s[1]]] + R[c[s[1] + 1]])
    seg_rad.append(rad_sum[q] / rad_n[q] if rad_n[q] >= 6 else node_r)
# smooth the measured radius along each chain (a joint's hull makes single segments read thick)
sm_rad = list(seg_rad)
for ci in range(len(CHAINS)):
    ks = [q for q, s in enumerate(SEGS) if s[0] == ci]
    for n, q in enumerate(ks):
        nb = [seg_rad[ks[m]] for m in (n - 1, n, n + 1) if 0 <= m < len(ks)]
        sm_rad[q] = sum(nb) / len(nb)

# v at each segment's start: wood length along the chain in tiles of the tile's own width round the wood
reps_of = [REPS_SKIN if CHAINS[s[0]][2] == "skin" else REPS_TUBE for s in SEGS]
tile_len = [2 * math.pi * sm_rad[q] / reps_of[q] for q in range(len(SEGS))]
v0 = [0.0] * len(SEGS)
chain_off = {}
for ci, (nm, c, kind) in enumerate(CHAINS):
    ks = [q for q, s in enumerate(SEGS) if s[0] == ci]
    if nm == "stem_2":           # the second stem carries on the trunk's v where it leaves it
        tq = [q for q, s in enumerate(SEGS) if s[0] == 0 and CHAINS[0][1][s[1] + 1] == c[0]][0]
        acc = v0[tq] + (SEGS[tq][3] - SEGS[tq][2]).length / tile_len[tq]
        uo = 0.0
    elif kind == "skin":
        acc, uo = 0.0, 0.0
    else:
        acc, uo = (ci * GOLD) % 1.0 * 3.0, (ci * GOLD * 2.0) % 1.0
    chain_off[ci] = uo
    for q in ks:
        v0[q] = acc
        acc += (SEGS[q][3] - SEGS[q][2]).length / tile_len[q]


def bark_uv(p, q):
    ci, k, a, b = SEGS[q]
    ax, ref = frame[q]
    ab = b - a
    t = max(-1.0, min(2.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    rel = p - (a + ab * t)
    rp = rel - ax * rel.dot(ax)
    ang = math.atan2(rp.dot(ax.cross(ref)), rp.dot(ref))
    u = ((ang / (2 * math.pi)) % 1.0 + chain_off[ci]) % 1.0 * reps_of[q]
    v = v0[q] + t * ab.length / tile_len[q]
    return [u, v, rp.length]


def stretch(f, uv):
    """the largest ratio of the bark's two stretch directions over the face's fan triangles (inf when flat in UV)"""
    worst = 1.0
    co = [lp.vert.co for lp in f.loops]
    for i in range(1, len(co) - 1):
        e1, e2 = co[i] - co[0], co[i + 1] - co[0]
        n = e1.cross(e2)
        if n.length < 1e-12:
            continue
        x = unit(e1)
        y = unit(n).cross(x)
        a11, a12, a21, a22 = e1.dot(x), e1.dot(y), e2.dot(x), e2.dot(y)
        det = a11 * a22 - a12 * a21
        d1 = (uv[i][0] - uv[0][0], uv[i][1] - uv[0][1])
        d2 = (uv[i + 1][0] - uv[0][0], uv[i + 1][1] - uv[0][1])
        # J maps the local 2D frame to UV: J @ [a11, a12] = d1, J @ [a21, a22] = d2
        j11 = (d1[0] * a22 - d2[0] * a12) / det
        j12 = (d2[0] * a11 - d1[0] * a21) / det
        j21 = (d1[1] * a22 - d2[1] * a12) / det
        j22 = (d2[1] * a11 - d1[1] * a21) / det
        fro = j11 * j11 + j12 * j12 + j21 * j21 + j22 * j22
        dj = abs(j11 * j22 - j12 * j21)
        disc = math.sqrt(max(fro * fro - 4 * dj * dj, 0.0))
        smax, smin = math.sqrt((fro + disc) / 2), math.sqrt(max((fro - disc) / 2, 0.0))
        worst = max(worst, smax / smin if smin > 1e-9 else float("inf"))
    return worst


def flat_map(f, us, q):
    """the face laid flat in its own plane at the bark's scale, marks running round the wood"""
    ax, ref = frame[q]
    n = f.normal
    e1 = ax.cross(n)
    if e1.length < 0.3:
        e1 = ref - n * n.dot(ref)
    e1 = unit(e1)
    e2 = n.cross(e1)
    cen = f.calc_center_median()
    uc = sum(x[0] for x in us) / len(us)
    vc = sum(x[1] for x in us) / len(us)
    uc += STAGGER * vc                               # the stagger at the face's centre, without shearing the face
    return [[uc + (lp.vert.co - cen).dot(e1) / tile_len[q], vc + (lp.vert.co - cen).dot(e2) / tile_len[q]]
            for lp in f.loops]


uvl = bm.loops.layers.uv["UVMap"]
caps = on_axis = flat_better = 0
for f in bm.faces:
    q = face_seg[f.index]
    reps = reps_of[q]
    us = [bark_uv(lp.vert.co, q) for lp in f.loops]
    mx = max(x[0] for x in us)
    for x in us:
        if mx - x[0] > 0.5 * reps:
            x[0] += reps
    if abs(f.normal.dot(frame[q][0])) > 0.9 or max(x[2] for x in us) < 0.5 * sm_rad[q]:
        # looks along its axis (a tube's end cap) or lies near the axis: mapped flat
        uv = flat_map(f, us, q)
        caps += 1
    else:
        far = max(x[2] for x in us)
        off = [x[0] for x in us if x[2] >= 0.35 * far]
        for x in us:
            if x[2] < 0.35 * far:
                x[0] = sum(off) / len(off)
                on_axis += 1
        uv = [[x[0] + STAGGER * x[1], x[1]] for x in us]   # stagger: u drifts with v, marks keep level, rows alternate
        s_wrap = stretch(f, uv)
        if s_wrap > 3.0:                                   # a junction face: keep whichever stretches the bark less
            alt = flat_map(f, us, q)
            if stretch(f, alt) < s_wrap:
                uv = alt
                flat_better += 1
    for lp, x in zip(f.loops, uv):
        lp[uvl].uv = (x[0], x[1])
bm.to_mesh(me)
bm.free()
me.update()

# ---------------------------------------------------------------- save and export with B004's own settings
blend = os.path.join(OUT, STEM + ".blend")
glb = os.path.join(OUT, STEM + ".glb")
bpy.ops.object.select_all(action="DESELECT")
for o in (root, trunk, foliage):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_extras=False, export_materials="EXPORT", export_texcoords=True,
                          export_normals=True, export_colors=False, export_skins=False, export_morph=False)
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
info = {
    "version": VER,
    "from": {"blend": os.path.basename(B004_BLEND), "blend_sha256": SHA_B004_BLEND,
             "skeleton_script": os.path.basename(B004_SCRIPT), "skeleton_script_sha256": SHA_B004_SCRIPT,
             "seed": 11, "fit_factors": [SXY, SXY, SZ]},
    "changed": "the wood's texture coordinates only",
    "wood_triangles": tri(trunk), "foliage_triangles": tri(foliage),
    "wood_parts": {"total": len(parts), "skinned": len(parts) - len(tube_parts), "tubes": len(tube_parts)},
    "chains": [{"name": nm, "kind": kind, "nodes": len(c),
                "segments": [{"tile_m": round(tile_len[q], 4), "radius_m": round(sm_rad[q], 4), "v0": round(v0[q], 4)}
                             for q, s in enumerate(SEGS) if s[0] == ci]}
               for ci, (nm, c, kind) in enumerate(CHAINS)],
    "faces": len(face_seg), "faces_mapped_flat": caps, "junction_faces_flat_by_lower_stretch": flat_better,
    "corners_on_axis_mean_u": on_axis,
    "params": {"tiles_round_skinned_wood": REPS_SKIN, "tiles_round_a_tube": REPS_TUBE,
               "reference_trunk": "back (+Y)", "reference_roots_branches_twigs": "down (-Z)",
               "v_tile": "the tile's own width round the wood, from the measured mean radius of each segment's faces, "
                         "averaged with its neighbours along the chain",
               "tube_offsets": "u and v offsets by the golden ratio times the chain's index",
               "stagger_u_per_v_tile": STAGGER},
}
json.dump(info, open(os.path.join(OUT, STEM + "_build_info.json"), "w"), indent=1)
print("BUILD_INFO", json.dumps({k: info[k] for k in ("wood_triangles", "foliage_triangles", "wood_parts", "faces",
                                                     "faces_mapped_flat", "junction_faces_flat_by_lower_stretch",
                                                     "corners_on_axis_mean_u")}))
