"""ENV-003 BK001 builder (Fable): a painted bark on the held O008 oak. Answers Codex's BK001 dispatch (0c1cb0c).

Opens the O008 source blend and changes the trunk's UVs and material only:
  1. one unique UV atlas for the trunk: one island per limb, root or twig of the trunk's skeleton, cut once along its
     length, unwrapped by angle and packed;
  2. bakes of the trunk itself in that atlas (position, object normal, ambient occlusion of the trunk alone);
  3. one painted albedo: warm brown value groups, soft grooves that run along each limb and root, quiet fine grain,
     moss on the tops of the roots; and a height for the same grooves;
  4. a tangent-space normal map baked from that height;
  5. one material, oak_bark_painted, on every trunk face.
Not touched: every vertex position, the topology and the smooth shading of the trunk; the crown and twig objects,
their meshes, materials and images; the root empty, pivot and scale.

  blender -t 1 -b oak_o008.blend --python-exit-code 1 -P build_bark_bk001.py -- <bk001_skeleton.json> <out_dir>
  -t 1 matters for a repeatable file. Measured with -t 3: the tangent-space bake differs by one float step in
  about 7 % of texels from run to run (the height it is baked from is bit-identical), and one or two texels of the
  8-bit normal map then change by one level. With -t 1 the bake is bit-identical from run to run. The albedo, the
  atlas and the mesh came out the same at both thread counts.
  BK_STAGE=uv : stop after the atlas and write only bk001_uv_debug.png and the atlas figures (working aid).
"""
import bpy, bmesh, sys, os, json, math, heapq
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SKEL, OUT = argv[0], os.path.abspath(argv[1])
STAGE = os.environ.get("BK_STAGE", "")
os.makedirs(OUT, exist_ok=True)
N = 2048                     # atlas size, albedo and normal
PACK_MARGIN = 0.006          # island margin for the packer (fraction of the atlas)
DILATE = 16                  # texels the paint is spread beyond every island edge
OLD, NEW = "O008", "BK001"
LOG = {}


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- skeleton: chains, frames, owner of a point
doc = json.load(open(SKEL))
FIT = np.array(doc["fit"])
NP_ = np.array([n[:3] for n in doc["nodes"]]) * FIT
NR = np.array([n[3] for n in doc["nodes"]]) * 0.5 * (FIT[0] + FIT[1])
EDGES = doc["edges"]
chain_of, chains = [], []
for k, (i, j) in enumerate(EDGES):
    if k and EDGES[k - 1][1] == i:
        chains[-1].append(k)
    else:
        chains.append([k])
    chain_of.append(len(chains) - 1)
chain_of = np.array(chain_of)
SA = NP_[[e[0] for e in EDGES]]
SB = NP_[[e[1] for e in EDGES]]
RA = NR[[e[0] for e in EDGES]]
RB = NR[[e[1] for e in EDGES]]
SLEN = np.linalg.norm(SB - SA, axis=1)
AX = (SB - SA) / SLEN[:, None]
S0 = np.zeros(len(EDGES))
REF = np.zeros((len(EDGES), 3))
for c in chains:
    acc = 0.0
    for n_, k in enumerate(c):
        S0[k] = acc
        acc += SLEN[k]
        if n_ == 0:
            h = np.array([1.0, 0, 0]) if abs(AX[k][0]) < 0.9 else np.array([0, 1.0, 0])
            r = np.cross(AX[k], h)
        else:
            r = REF[c[n_ - 1]] - np.dot(REF[c[n_ - 1]], AX[k]) * AX[k]     # carried along the chain: no twist
        REF[k] = r / np.linalg.norm(r)
CLEN = np.array([sum(SLEN[k] for k in c) for c in chains])
CR0 = np.array([RB[c[0]] if len(c) > 1 else RA[c[0]] for c in chains])     # a chain's own radius near its base
VERTICAL = np.array([abs((NP_[EDGES[c[-1]][1]] - NP_[EDGES[c[0]][0]])[2]) / CLEN[ci] > 0.85 for ci, c in enumerate(chains)])


ROOT_CHAINS = [ci for ci, c in enumerate(chains) if EDGES[c[0]][0] in doc["root_starts"]]


def owner(P, chain=None, allowed=None):
    """For points P (n, 3): owning segment, place along it, distance to its axis, local radius, how clearly it wins
    over the best segment of another chain (m), and the unit direction from the axis to the point. A segment owns a
    point when the point lies furthest out on it (distance to the axis minus the radius there is smallest). chain:
    the chain every point is known to belong to (then only its segments compete); allowed: chains that may compete."""
    n = len(P)
    seg = np.zeros(n, np.int64)
    best = np.full(n, 1e9)
    per_chain = np.full((n, len(chains)), 1e9, np.float32)
    T = np.zeros(n)
    D = np.zeros(n)
    for k in range(len(EDGES)):
        rel = P - SA[k]
        t = np.clip(rel @ AX[k] / SLEN[k], 0, 1)
        d = np.linalg.norm(rel - np.outer(t * SLEN[k], AX[k]), axis=1)
        score = d - (RA[k] + (RB[k] - RA[k]) * t)
        per_chain[:, chain_of[k]] = np.minimum(per_chain[:, chain_of[k]], score)
        if allowed is not None and chain_of[k] not in allowed:
            continue
        m = score < best
        if chain is not None:
            m &= chain == chain_of[k]
        best[m], seg[m], T[m], D[m] = score[m], k, t[m], d[m]
    own_chain = chain_of[seg]
    pc = per_chain.copy()
    pc[np.arange(n), own_chain] = 1e9
    margin = pc.min(axis=1) - best
    rel = P - (SA[seg] + AX[seg] * (T * SLEN[seg])[:, None])
    rel -= AX[seg] * np.sum(rel * AX[seg], axis=1)[:, None]
    radial = rel / np.maximum(np.linalg.norm(rel, axis=1), 1e-9)[:, None]
    return seg, T, D, RA[seg] + (RB[seg] - RA[seg]) * T, margin, radial


# ---------------------------------------------------------------- source scene
names = {o.name for o in bpy.data.objects}
assert {f"ENV003_Oak_{OLD}", f"ENV003_Oak_{OLD}_Foliage", f"ENV003_Oak_{OLD}_Trunk", f"ENV003_Oak_{OLD}_Twigs"} <= names
for o in bpy.data.objects:
    o.name = o.name.replace(OLD, NEW)
trunk = bpy.data.objects[f"ENV003_Oak_{NEW}_Trunk"]
me = trunk.data
me.name = "trunk_bk001"
scene = bpy.context.scene
co0 = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get("co", co0)
no0 = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get("normal", no0)
poly0 = [tuple(p.vertices) for p in me.polygons]

# ---------------------------------------------------------------- 1. atlas: one island per chain
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()
fc = np.array([f.calc_center_median()[:] for f in bm.faces])
# The trunk mesh is several closed shells: the trunk with its limbs, and one shell per root, set into the trunk.
shell = np.full(len(bm.faces), -1)
shells = []
for f in bm.faces:
    if shell[f.index] >= 0:
        continue
    comp, stack = [], [f]
    shell[f.index] = len(shells)
    while stack:
        g = stack.pop()
        comp.append(g.index)
        for v in g.verts:
            for h in v.link_faces:
                if shell[h.index] < 0:
                    shell[h.index] = len(shells)
                    stack.append(h)
    shells.append(comp)
main = max(range(len(shells)), key=lambda i: len(shells[i]))
fch = np.zeros(len(bm.faces), np.int64)
others = [ci for ci in range(len(chains)) if ci not in ROOT_CHAINS]
fch[shells[main]] = chain_of[owner(fc[shells[main]], allowed=others)[0]]
taken = {}
for si, comp in enumerate(shells):
    if si == main:
        continue
    # a root shell belongs to the root whose axis its faces are nearest to
    dmean = []
    for ci in ROOT_CHAINS:
        dd = np.full(len(comp), 1e9)
        for k in chains[ci]:
            rel = fc[comp] - SA[k]
            t = np.clip(rel @ AX[k] / SLEN[k], 0, 1)
            dd = np.minimum(dd, np.linalg.norm(rel - np.outer(t * SLEN[k], AX[k]), axis=1))
        dmean.append(float(dd.mean()))
    ci = ROOT_CHAINS[int(np.argmin(dmean))]
    assert ci not in taken, "two shells claim one root"
    taken[ci] = si
    fch[comp] = ci
LOG["shells"] = {"count": len(shells), "faces": [len(c) for c in shells]}
for _ in range(3):                                         # majority vote among edge neighbours: no speckle
    new = fch.copy()
    for f in bm.faces:
        if shell[f.index] != main:
            continue
        nb = [fch[g.index] for e in f.edges for g in e.link_faces if g is not f]
        if nb and nb.count(fch[f.index]) * 2 < len(nb):
            new[f.index] = max(set(nb), key=nb.count)
    fch = new
changed = True
while changed:                                             # every chain one connected patch: strays join a neighbour
    changed = False
    seen = np.zeros(len(bm.faces), bool)
    comps = {}
    for f in bm.faces:
        if seen[f.index]:
            continue
        comp, stack = [], [f]
        seen[f.index] = True
        while stack:
            g = stack.pop()
            comp.append(g.index)
            for e in g.edges:
                for h in e.link_faces:
                    if not seen[h.index] and fch[h.index] == fch[f.index]:
                        seen[h.index] = True
                        stack.append(h)
        comps.setdefault(int(fch[f.index]), []).append(comp)
    for c, lst in comps.items():
        lst.sort(key=len, reverse=True)
        for comp in lst[1:]:
            nb = [fch[h.index] for i in comp for e in bm.faces[i].edges for h in e.link_faces if fch[h.index] != c]
            if nb:
                fch[comp] = max(set(nb), key=nb.count)
                changed = True
for e in bm.edges:
    e.seam = False
border = set()
for e in bm.edges:
    lf = e.link_faces
    if len(lf) != 2 or fch[lf[0].index] != fch[lf[1].index]:
        border.add(e.index)
        e.seam = len(lf) >= 2
vco = np.array([v.co[:] for v in bm.verts])
vseg, vt, vd, vr, vmar, vrad = owner(vco)
cuts = {}
for c in sorted(set(fch.tolist())):
    faces = [f for f in bm.faces if fch[f.index] == c]
    verts = {v.index for f in faces for v in f.verts}
    inner = {e.index for f in faces for e in f.edges if e.index not in border}
    bedges = {e.index for f in faces for e in f.edges if e.index in border}
    # place of every vertex along this chain (its own nearest segment may belong to a neighbour chain at the border)
    s_of = {}
    for vi in verts:
        best = (1e9, 0.0)
        for k in chains[c]:
            rel = vco[vi] - SA[k]
            t = min(1.0, max(0.0, float(rel @ AX[k]) / SLEN[k]))
            d = float(np.linalg.norm(rel - AX[k] * t * SLEN[k]))
            if d < best[0]:
                best = (d, S0[k] + t * SLEN[k])
        s_of[vi] = best[1]
    # boundary loops of the patch
    adj = {}
    for ei in bedges:
        a, b = (v.index for v in bm.edges[ei].verts)
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    loops, seen = [], set()
    for v0 in adj:
        if v0 in seen:
            continue
        comp, stack = [], [v0]
        seen.add(v0)
        while stack:
            a = stack.pop()
            comp.append(a)
            for b in adj[a]:
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        loops.append(comp)
    if not loops:
        continue
    mean_s = lambda L: sum(s_of[v] for v in L) / len(L)
    loops.sort(key=mean_s)
    start = loops[0]
    if len(loops) >= 2:                                    # a tube: cut from its first rim to its furthest rim
        goal = set(loops[-1])
    else:                                                  # a sock: cut from its rim to its closed end
        tip = max(verts, key=lambda v: abs(s_of[v] - mean_s(start)))
        if tip in adj or abs(s_of[tip] - mean_s(start)) < 0.12:
            continue
        goal = {tip}
    # cheapest path along inner edges; cheaper on the underside of a leaning limb (on the +Y side of the upright trunk)
    def weight(vi):
        return (1.0 - vrad[vi][1]) if VERTICAL[c] else (1.0 + vrad[vi][2])
    nbr = {}
    for ei in inner:
        a, b = (v.index for v in bm.edges[ei].verts)
        w = bm.edges[ei].calc_length() * (1.0 + 2.0 * (weight(a) + weight(b)))
        nbr.setdefault(a, []).append((b, w, ei))
        nbr.setdefault(b, []).append((a, w, ei))
    dist = {v: 0.0 for v in start}
    prev = {}
    heap = [(0.0, v) for v in start]
    heapq.heapify(heap)
    end = None
    while heap:
        d, a = heapq.heappop(heap)
        if d > dist.get(a, 1e18):
            continue
        if a in goal:
            end = a
            break
        for b, w, ei in nbr.get(a, ()):
            if d + w < dist.get(b, 1e18):
                dist[b] = d + w
                prev[b] = (a, ei)
                heapq.heappush(heap, (d + w, b))
    n_cut = 0
    while end in prev:
        end, ei = prev[end]
        bm.edges[ei].seam = True
        n_cut += 1
    cuts[c] = {"faces": len(faces), "boundary_loops": len(loops), "cut_edges": n_cut}
bm.to_mesh(me)
bm.free()
FCH = fch
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="bark_atlas")
for o in bpy.data.objects:
    o.select_set(False)
trunk.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=True, margin=0.001)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=PACK_MARGIN)
bpy.ops.object.mode_set(mode="OBJECT")

# geometry untouched by the unwrap
co1 = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get("co", co1)
no1 = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get("normal", no1)
assert np.array_equal(co0, co1) and np.allclose(no0, no1, atol=1e-6) and poly0 == [tuple(p.vertices) for p in me.polygons]

# atlas figures: triangles in UV, coverage, overlap, texel density, gap between islands
uv = np.zeros(len(me.loops) * 2)
me.uv_layers[0].data.foreach_get("uv", uv)
uv = uv.reshape(-1, 2)
me.calc_loop_triangles()
LT = np.array([lt.loops[:] for lt in me.loop_triangles])
LTP = np.array([lt.polygon_index for lt in me.loop_triangles])
LTV = np.array([lt.vertices[:] for lt in me.loop_triangles])
CO = co1.reshape(-1, 3)
tri_uv = uv[LT]                                            # (t, 3, 2)
a2 = 0.5 * np.abs((tri_uv[:, 1, 0] - tri_uv[:, 0, 0]) * (tri_uv[:, 2, 1] - tri_uv[:, 0, 1])
                  - (tri_uv[:, 1, 1] - tri_uv[:, 0, 1]) * (tri_uv[:, 2, 0] - tri_uv[:, 0, 0]))
a3 = 0.5 * np.linalg.norm(np.cross(CO[LTV[:, 1]] - CO[LTV[:, 0]], CO[LTV[:, 2]] - CO[LTV[:, 0]]), axis=1)
dens = N * np.sqrt(a2 / np.maximum(a3, 1e-12))
count = np.zeros((N, N), np.int32)
isl = np.full((N, N), -1, np.int32)
for ti in range(len(LT)):
    p = tri_uv[ti] * N - 0.5
    x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(N - 1, math.ceil(p[:, 0].max())))
    y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(N - 1, math.ceil(p[:, 1].max())))
    if x1 < x0 or y1 < y0:
        continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
    if abs(d) < 1e-12:
        continue
    w0 = ((p[1, 1] - p[2, 1]) * (X - p[2, 0]) + (p[2, 0] - p[1, 0]) * (Y - p[2, 1])) / d
    w1 = ((p[2, 1] - p[0, 1]) * (X - p[2, 0]) + (p[0, 0] - p[2, 0]) * (Y - p[2, 1])) / d
    inside = (w0 > 1e-4) & (w1 > 1e-4) & (1 - w0 - w1 > 1e-4)
    count[Y[inside], X[inside]] += 1
    isl[Y[inside], X[inside]] = FCH[LTP[ti]]
gap = None
cov_isl = isl >= 0
for r in range(1, 40):                                     # smallest distance between two islands, in texels
    grown = np.full((N, N), -1, np.int32)
    clash = False
    for dy in range(-r, r + 1):
        for dx in (-r, r) if abs(dy) != r else range(-r, r + 1):
            sh = np.roll(np.roll(isl, dy, 0), dx, 1)
            clash |= bool(np.any((sh >= 0) & cov_isl & (sh != isl)))
        if clash:
            break
    if clash:
        gap = r
        break
LOG["atlas"] = {"size": N, "islands": len(set(FCH.tolist())), "chains": len(chains),
                "coverage_by_area": round(float(a2.sum()), 4), "coverage_by_texel": round(float(cov_isl.mean()), 4),
                "overlap_texels": int((count > 1).sum()),
                "texel_density_px_per_m": [round(float(v), 1) for v in np.percentile(dens, [5, 50, 95])],
                "trunk_area_m2": round(float(a3.sum()), 3),
                "smallest_gap_between_islands_texels": gap, "cuts": cuts,
                "seam_edges": int(sum(e.use_seam for e in me.edges))}
print("ATLAS", json.dumps({k: v for k, v in LOG["atlas"].items() if k != "cuts"}))
print("CUTS", json.dumps(cuts))
if STAGE == "uv":
    rs = np.random.RandomState(3).uniform(0.25, 1.0, (len(chains) + 1, 3))
    img = np.where(isl[..., None] >= 0, rs[isl], 0.08)
    img[count > 1] = (1, 0, 0)
    im = bpy.data.images.new("uvdbg", N, N, alpha=False)
    im.pixels.foreach_set(np.concatenate([img, np.ones((N, N, 1))], axis=2).astype(np.float32).ravel())
    im.filepath_raw = os.path.join(OUT, "bk001_uv_debug.png")
    im.file_format = "PNG"
    im.save()
    sys.exit(0)

# ---------------------------------------------------------------- 2. bakes of the trunk itself
AO_DIST = 0.45
mat = bpy.data.materials.new("oak_bark_painted")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
out = nt.nodes["Material Output"]
tex = nt.nodes.new("ShaderNodeTexImage")
old_mats = list(me.materials)
me.materials.clear()
me.materials.append(mat)
me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
me.update()
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.world = bpy.data.worlds.new("bk001_bake_world")
scene.world.light_settings.distance = AO_DIST
others_ob = [o for o in bpy.data.objects if o.type == "MESH" and o is not trunk]
for o in others_ob:
    o.hide_render = True                                  # the crown is not in any bake: no leaf shapes on the bark
gm = bpy.data.meshes.new("bk001_tmp_ground")
zg = float(co1.reshape(-1, 3)[:, 2].min())
gm.from_pydata([(-8, -8, zg), (8, -8, zg), (8, 8, zg), (-8, 8, zg)], [], [(0, 1, 2, 3)])
ground = bpy.data.objects.new("bk001_tmp_ground", gm)
scene.collection.objects.link(ground)
nt.nodes.active = tex
tex.select = True
for o in bpy.data.objects:
    o.select_set(False)
trunk.select_set(True)
bpy.context.view_layer.objects.active = trunk


def bake(kind, samples, **kw):
    img = bpy.data.images.new("bk001_bake_tmp", N, N, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    tex.image = img
    scene.cycles.samples = samples
    bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw)
    r = np.array(img.pixels[:], dtype=np.float32).reshape(N, N, 4)[..., :3]
    tex.image = None
    bpy.data.images.remove(img)
    return r


def dilate(a, cov, steps):
    """Grow covered texels into uncovered ones, one ring per step (mean of covered 4-neighbours)."""
    a, cov = a.copy(), cov.copy()
    flat = a.ndim == 2
    if flat:
        a = a[..., None]
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return (a[..., 0] if flat else a), cov


CACHE = os.environ.get("BK_BAKES")                        # working aid: reuse the bakes while tuning the paint
if CACHE and os.path.exists(CACHE):
    z = np.load(CACHE)
    ao, nobj, pos = z["ao"], z["nobj"], z["pos"]
else:
    ao = bake("AO", 96)[..., 0]
    nobj = bake("NORMAL", 1, normal_space="OBJECT") * 2.0 - 1.0
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    add.inputs[1].default_value = (10.0, 10.0, 10.0)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(geo.outputs["Position"], add.inputs[0])
    nt.links.new(add.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    pos = bake("EMIT", 1)
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    for n_ in (geo, add, em):
        nt.nodes.remove(n_)
    if CACHE:
        np.savez(CACHE, ao=ao, nobj=nobj, pos=pos)
bpy.data.objects.remove(ground)
bpy.data.meshes.remove(gm)
cov = pos[..., 2] > 1.0
LOG["atlas"]["coverage_baked"] = round(float(cov.mean()), 4)
ids = isl.copy()                                          # the chain of every baked texel (edge texels from the raster)
for _ in range(4):
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(ids, (dy, dx), (0, 1))
        ids = np.where((ids < 0) & (sh >= 0), sh, ids)
assert not np.any(cov & (ids < 0)), "a baked texel has no island"
for _ in range(2):                                        # soften the sampled occlusion a little, inside islands only
    acc = np.zeros_like(ao)
    w = np.zeros_like(ao)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            c_ = np.roll(cov, (dy, dx), (0, 1)) & (np.roll(ids, (dy, dx), (0, 1)) == ids)
            acc += np.where(c_, np.roll(ao, (dy, dx), (0, 1)), 0)
            w += c_
    ao = np.where(cov, acc / np.maximum(w, 1), ao)

# ---------------------------------------------------------------- 3. paint
LAT = 32


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def vnoise(p, freq, seed):
    """Smooth value noise in space, -1..1, repeating every LAT cells."""
    L = np.random.RandomState(seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    q = p * freq + 17.3
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    i %= LAT
    j = (i + 1) % LAT
    o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                o = o + L[(j if dx else i)[:, 0], (j if dy else i)[:, 1], (j if dz else i)[:, 2]] * w
    return o


def n1(x, seed):
    """Smooth value noise along a line, -1..1."""
    L = np.random.RandomState(seed).uniform(-1, 1, 512).astype(np.float32)
    i = np.floor(x).astype(np.int64)
    f = x - i
    f = f * f * (3 - 2 * f)
    return L[i % 512] * (1 - f) + L[(i + 1) % 512] * f


def pnoise2(x, y, nx, seed):
    """Smooth value noise on a cylinder: x in cells around (repeats every nx cells), y in cells along."""
    L = np.random.RandomState(seed).uniform(-1, 1, (nx, 128)).astype(np.float32)
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = ix % nx, (ix + 1) % nx
    c_, d = iy % 128, (iy + 1) % 128
    return (L[a, c_] * (1 - fx) + L[b, c_] * fx) * (1 - fy) + (L[a, d] * (1 - fx) + L[b, d] * fx) * fy


# paint constants (albedo in linear light before the ramp; lengths in metres)
GROOVE_SPACING = 0.21        # arc between two grooves on a limb of the chain's mean radius
GROOVE_W = 0.018             # half-width of a groove's dark middle
GROOVE_DARK, SHOULDER_DARK, CREST_LIGHT = 0.28, 0.18, 0.10
GROOVE_DEPTH, SHOULDER_DEPTH = 0.0045, 0.0035      # height field, metres
FINE_VALUE, FINE_DEPTH = 0.035, 0.0005
BASE_LIGHT = 0.63
STOPS = (0.0, 0.28, 0.46, 0.60, 0.74, 0.88, 1.0)
RAMP = np.array([lin(c) for c in ("2E1A0C", "4C2C16", "684022", "7C5330", "986A3A", "B4844E", "C89A62")])
MOSS = (lin("4E5A24"), lin("5E6A2A"), lin("78802E"))
MOSS_COVER = 0.88            # how much of the bark's colour the densest moss replaces
CROWN_SHADE = 0.12           # the limbs darken by this much from 1.55 m to 2.7 m: an even shade under the crown

idx = np.nonzero(cov.ravel())[0]
P = (pos.reshape(-1, 3)[idx] - 10.0).astype(np.float64)
Nn = nobj.reshape(-1, 3)[idx]
Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1), 1e-9)[:, None]
A = np.clip(ao.ravel()[idx], 0, 1)
CH = ids.ravel()[idx]
seg, T, D, RL, MARGIN, RADIAL = owner(P, chain=CH)
assert np.array_equal(chain_of[seg], CH)
BIN = np.cross(AX[seg], REF[seg])
TURN = (np.arctan2(np.sum(RADIAL * BIN, axis=1), np.sum(RADIAL * REF[seg], axis=1)) / (2 * math.pi)) % 1.0
SALONG = S0[seg] + T * SLEN[seg]
CIRC = 2 * math.pi * np.maximum(D, 0.02)
g_n = np.zeros(len(P))
g_b = np.zeros(len(P))
fine = np.zeros(len(P))
grooves = {}
for c in sorted(set(CH.tolist())):
    m = CH == c
    rmean = float(np.mean([RB[k] for k in chains[c]]))
    ng = int(min(15, max(3, round(2 * math.pi * rmean / GROOVE_SPACING))))
    rs = np.random.RandomState(1000 + c)
    x0 = (np.arange(ng) + 0.5 + rs.uniform(-0.28, 0.28, ng)) / ng
    strength = rs.uniform(0.60, 1.0, ng)
    width = GROOVE_W * rs.uniform(0.80, 1.30, ng)
    s_, x_, circ = SALONG[m], TURN[m], CIRC[m]
    gn, gb = np.zeros(m.sum()), np.zeros(m.sum())
    for j in range(ng):
        xj = x0[j] + (0.20 / ng) * n1(s_ * 1.3 + 17.1 * j, 2000 + c)          # the groove wanders a little
        dj = sstep(0.25, 0.75, 0.56 + 0.5 * n1(s_ * 0.9 + 31.7 * j + 5.0, 3000 + c)) * strength[j]   # and comes and goes
        arc = np.abs((x_ - xj + 0.5) % 1.0 - 0.5) * circ
        w = np.minimum(width[j], 0.20 * circ / ng)
        gn = np.maximum(gn, dj * np.exp(-(arc / w) ** 2))
        gb = np.maximum(gb, dj * np.exp(-(arc / (3.2 * w)) ** 2))
    g_n[m], g_b[m] = gn, gb
    nf = max(6, int(round(2 * math.pi * rmean / 0.035)))
    fine[m] = pnoise2(x_ * nf, s_ * 2.6, nf, 4000 + c)
    grooves[c] = ng
near = sstep(0.0, 0.05, MARGIN)                           # grooves fade where another limb or root comes close
thin = np.clip(D / 0.12, 0.25, 1.0)                       # and are shallower on thin limbs
g_n *= near
g_b *= near
z = P[:, 2]
sky = sstep(-0.6, 0.6, Nn[:, 2])
patch = vnoise(P, 1.5, 41) * 0.65 + vnoise(P, 3.4, 42) * 0.35
drift = vnoise(P, 1.1, 43)
# moss: on faces open to the sky, low on the roots and the foot of the trunk, in soft patches
up = sstep(0.05, 0.85, Nn[:, 2])
low = sstep(0.75, 0.15, z)
mn = vnoise(P, 2.2, 51) * 0.55 + vnoise(P, 6.0, 52) * 0.30 + vnoise(P, 15.0, 54) * 0.15
mfield = up * low * (0.62 + 0.75 * mn)
moss = sstep(0.26, 0.76, mfield)
halo = sstep(0.10, 0.60, mfield) * (1 - moss)
g_n *= 1 - 0.85 * moss
g_b *= 1 - 0.85 * moss
light = (BASE_LIGHT * (1 + 0.14 * patch)
         * (1 - GROOVE_DARK * g_n - SHOULDER_DARK * g_b + CREST_LIGHT * (1 - g_b))
         * (1 + FINE_VALUE * fine * (1 - moss))
         * (0.66 + 0.34 * A ** 1.2)
         * (0.90 + 0.10 * sky)
         * (1 - CROWN_SHADE * sstep(1.55, 2.7, z)))
lt = np.clip(light, 0, 1)
bark = np.stack([np.interp(lt, STOPS, RAMP[:, k]) for k in range(3)], axis=-1)
bark *= 1 + drift[:, None] * np.array([0.05, 0.0, -0.07])            # a calm warm and cool drift, about a metre wide
mv = vnoise(P, 16.0, 53)
mcol = np.where((moss * (0.75 + 0.25 * mv))[:, None] > 0.55,
                MOSS[1] + (MOSS[2] - MOSS[1]) * sstep(0.55, 1.0, moss * (0.75 + 0.25 * mv))[:, None],
                MOSS[0] + (MOSS[1] - MOSS[0]) * sstep(0.0, 0.55, moss * (0.75 + 0.25 * mv))[:, None])
mcol = mcol * (0.70 + 0.30 * A ** 1.2)[:, None]
col = bark * (1 - 0.30 * halo[:, None]) + (MOSS[0] * 0.9) * 0.30 * halo[:, None]
col = col * (1 - MOSS_COVER * moss[:, None]) + mcol * MOSS_COVER * moss[:, None]
height = (-(GROOVE_DEPTH * g_n + SHOULDER_DEPTH * g_b) * thin + FINE_DEPTH * fine * (1 - moss)
          + moss * (0.0025 + 0.0010 * mv))

albedo = np.zeros((N * N, 3), np.float32)
albedo[idx] = col
albedo, grown = dilate(albedo.reshape(N, N, 3), cov, DILATE)
mean_bark = col[moss < 0.05].mean(axis=0)
albedo = np.where(grown[..., None], albedo, mean_bark)
H = np.zeros(N * N, np.float32)
H[idx] = height
H, _ = dilate(H.reshape(N, N), cov, DILATE)
open_trunk = (CH == 0) & (z > 0.45) & (z < 1.25) & (A > 0.85) & (moss < 0.05)
LOG["paint"] = {
    "grooves_per_chain": grooves,
    "mean_srgb_all_bark": "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in to_srgb(mean_bark)),
    "mean_srgb_open_trunk": "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in to_srgb(col[open_trunk].mean(axis=0))),
    "darkest_srgb": "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in to_srgb(col[np.argmin(col.sum(axis=1))])),
    "lightest_srgb": "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in to_srgb(col[np.argmax(col.sum(axis=1))])),
    "moss_share_of_trunk_texels": round(float((moss > 0.5).mean()), 4),
    "moss_share_below_0p6m_facing_up": round(float((moss[(z < 0.6) & (Nn[:, 2] > 0.5)] > 0.5).mean()), 4),
    "height_range_mm": [round(float(height.min()) * 1000, 2), round(float(height.max()) * 1000, 2)],
    "ao": {"distance_m": AO_DIST, "samples": 96, "occluders": "the trunk mesh itself and a ground plane at its lowest point; the crown and twigs are hidden for the bake",
           "floor": "light x (0.66 + 0.34 x AO^1.2)"}}
print("PAINT", json.dumps(LOG["paint"]))

# ---------------------------------------------------------------- 4. normal map from the height
img_h = bpy.data.images.new("bk001_height_tmp", N, N, alpha=False, float_buffer=True)
img_h.colorspace_settings.name = "Non-Color"
img_h.pixels.foreach_set(np.concatenate([np.repeat(H[..., None], 3, axis=2), np.ones((N, N, 1), np.float32)], axis=2).ravel())
img_h.update()
th = nt.nodes.new("ShaderNodeTexImage")
th.image = img_h
th.interpolation = "Cubic"
bp = nt.nodes.new("ShaderNodeBump")
bp.inputs["Strength"].default_value = 1.0
bp.inputs["Distance"].default_value = 1.0                 # the height image is in metres
nt.links.new(th.outputs["Color"], bp.inputs["Height"])
nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
nt.nodes.active = tex
nrm = bake("NORMAL", 8, normal_space="TANGENT")
v_ = nrm * 2 - 1
bad = cov & (v_[..., 2] / np.maximum(np.linalg.norm(v_, axis=2), 1e-9) < math.cos(math.radians(40.0)))
LOG["normal_texels_flattened"] = int(bad.sum())
okn = cov & ~bad
nrm, _ = dilate(np.where(okn[..., None], nrm, 0), okn, 6)   # a bad texel takes its neighbours' normal
nrm = np.where((cov & ~_)[..., None], np.array([0.5, 0.5, 1.0], np.float32), nrm)
nrm, grown_n = dilate(nrm, cov, DILATE)
nrm = np.where(grown_n[..., None], nrm, np.array([0.5, 0.5, 1.0], np.float32))
nt.nodes.remove(th)
nt.nodes.remove(bp)
bpy.data.images.remove(img_h)
tilt = np.degrees(np.arccos(np.clip((nrm[cov][:, 2] * 2 - 1) / np.maximum(np.linalg.norm(nrm[cov] * 2 - 1, axis=1), 1e-9), -1, 1)))
LOG["normal"] = {"convention": "tangent space, OpenGL +Y (glTF)", "source": "baked from the height of the painted grooves, grain and moss (metres); no other detail",
                 "tilt_deg_p50_p95_max": [round(float(v), 2) for v in (np.percentile(tilt, 50), np.percentile(tilt, 95), tilt.max())]}
print("NORMAL", json.dumps(LOG["normal"]))

# ---------------------------------------------------------------- 5. material and files
img_a = bpy.data.images.new("oak_bark_bk001_albedo", N, N, alpha=False)
img_a.pixels.foreach_set(np.concatenate([to_srgb(albedo), np.ones((N, N, 1))], axis=2).astype(np.float32).ravel())
img_a.update()
img_a.pack()
img_n = bpy.data.images.new("oak_bark_bk001_normal", N, N, alpha=False)
img_n.colorspace_settings.name = "Non-Color"
img_n.pixels.foreach_set(np.concatenate([np.clip(nrm, 0, 1), np.ones((N, N, 1))], axis=2).astype(np.float32).ravel())
img_n.update()
img_n.pack()
tex.image = img_a
tex.name = "bark_albedo"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
tn = nt.nodes.new("ShaderNodeTexImage")
tn.name = "bark_normal"
tn.image = img_n
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = 0.90
bsdf.inputs["Specular"].default_value = 0.22
bsdf.inputs["Metallic"].default_value = 0.0
mat.use_backface_culling = True
for o in others_ob:
    o.hide_render = False
for m_ in old_mats:
    if m_.users == 0:
        bpy.data.materials.remove(m_)
for im in list(bpy.data.images):
    if im.users == 0:
        bpy.data.images.remove(im)
bpy.data.worlds.remove(scene.world)
co2 = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get("co", co2)
no2 = np.zeros(len(me.vertices) * 3)
me.vertices.foreach_get("normal", no2)
assert np.array_equal(co0, co2) and np.allclose(no0, no2, atol=1e-6) and poly0 == [tuple(p.vertices) for p in me.polygons]
LOG["held_in_blender"] = "trunk vertex positions identical, vertex normals equal to 1e-6, polygons identical, checked after the unwrap and at the end"
LOG["images"] = sorted(im.name for im in bpy.data.images)
LOG["materials"] = sorted(m_.name for m_ in bpy.data.materials)
with open(os.path.join(OUT, "oak_bark_bk001_build_info.json"), "w") as fh:
    json.dump(LOG, fh, indent=1)
if os.environ.get("BK_DEBUG"):
    for nm_, arr in (("albedo", to_srgb(albedo)), ("normal", nrm),
                     ("height", np.repeat(np.clip(0.5 + H / 0.02, 0, 1)[..., None], 3, axis=2))):
        im = bpy.data.images.new("dbg_" + nm_, N, N, alpha=False)
        im.pixels.foreach_set(np.concatenate([arr, np.ones((N, N, 1))], axis=2).astype(np.float32).ravel())
        im.filepath_raw = os.path.join(OUT, f"debug_{nm_}.png")
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "oak_bark_bk001.blend"), compress=True)
print("SAVED", os.path.join(OUT, "oak_bark_bk001.blend"))
