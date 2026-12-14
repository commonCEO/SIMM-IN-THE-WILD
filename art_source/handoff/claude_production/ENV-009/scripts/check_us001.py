"""ENV-009 US001 geometry checks (Fable), on the exported GLB as Blender imports it.

  blender -b --factory-startup --python-exit-code 1 -P check_us001.py -- <us001.glb> <report.json>

Per piece, the mesh is split into shells: connected pieces with vertices joined by position (1e-5 m). A shell with 66
or more vertex positions is a body; every other shell is a leaf or a blade.
  closed        every edge (joined positions) is used by exactly two faces
  volume        signed volume from the face winding; positive means the shell faces out
  self_crossing pairs of triangles of one shell that intersect and share no vertex position (Blender BVH overlap)
  inside a body a point is inside a body when it is above the ground and below the body's top surface over the same
                spot (a ray straight down from above; a body is a heightfield closed by a flat bottom at z = 0)
  crossings     pairs of triangles of two different shells that intersect. hidden: both triangle centres inside a
                body. Leaf to body crossings are where a leaf goes into its body (its root) and are reported apart.
  seen          a crossing is seen from a view when a ray from that view's camera direction reaches the midpoint of
                the two triangle centres within 3 mm (front 39.8 down, side 35 down yaw 31, back 25 down yaw 180,
                alt 25 down yaw 220, low 12 down)
  floating      a leaf with no vertex inside a body (not rooted)
  ground        lowest point of the piece; leaf vertices lower than 3 mm; body faces flat on the ground (the bottom)
  body_seen_from_above   share of the body's footprint (5 mm grid) where a ray straight down hits the body first
Fails (exit 1) on an open shell, a shell with negative volume, a self-crossing shell, a floating leaf, a visible
crossing seen from any view, a leaf vertex below 3 mm, or a piece whose lowest point is not at z = 0 (1 mm).
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)


def g2b(x, y, z):
    return Vector((x, -z, y))


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


VIEWS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0), "back": view_dir(25.0, 180.0),
         "alt": view_dir(25.0, 220.0), "low": view_dir(12.0, 0.0)}
report = {"glb": GLB.split("/")[-1], "definitions": __doc__.split("\n\n", 2)[2].strip(), "pieces": {}}
fails = []

for o in sorted([o for o in bpy.context.scene.objects if o.type == "MESH"], key=lambda o: o.name):
    me = o.data
    me.calc_loop_triangles()
    co = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
    key = np.round(co * 1e5).astype(np.int64)
    _, pid = np.unique(key, axis=0, return_inverse=True)
    pid = pid.ravel()
    npos = pid.max() + 1
    P = np.zeros((npos, 3))
    P[pid] = co
    PL = P.tolist()
    tris = np.array([[pid[i] for i in t.vertices] for t in me.loop_triangles])
    parent = np.arange(npos)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in tris:
        ra = find(a)
        for v in (b, c):
            rv = find(v)
            if rv != ra:
                parent[rv] = ra
    root = np.array([find(a) for a in range(npos)])
    shell_of_tri = root[tris[:, 0]]
    shells = {}
    for ti, s in enumerate(shell_of_tri):
        shells.setdefault(int(s), []).append(ti)
    sizes = {s: int((root == s).sum()) for s in shells}
    bodies = [s for s in shells if sizes[s] >= 66]
    leaves = [s for s in shells if sizes[s] < 66]

    body_bvh = [BVHTree.FromPolygons(PL, tris[shells[s]].tolist()) for s in bodies]

    def body_top(x, y):
        top = None
        for bv in body_bvh:
            hit = bv.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
            if hit[0] is not None and (top is None or hit[0].z > top):
                top = hit[0].z
        return top

    def inside(p, margin=0.0):
        if p[2] <= 0:
            return False
        t = body_top(p[0], p[1])
        return t is not None and p[2] < t - margin

    res = {"triangles": int(len(tris)), "vertex_positions": int(npos), "bodies": len(bodies), "leaves": len(leaves),
           "leaf_sizes": {}, "open_shells": 0, "negative_volume": 0, "self_crossing_shells": 0,
           "self_crossing_pairs": 0}
    for s in leaves:
        res["leaf_sizes"][str(sizes[s])] = res["leaf_sizes"].get(str(sizes[s]), 0) + 1
    vols = {}
    shell_bvh = {}
    for s, tl in shells.items():
        T = tris[tl]
        edges = {}
        for a, b, c in T:
            for e in ((a, b), (b, c), (c, a)):
                k = (min(e), max(e))
                edges[k] = edges.get(k, 0) + 1
        if any(v != 2 for v in edges.values()):
            res["open_shells"] += 1
        vol = float(np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum() / 6.0)
        vols[s] = vol
        if vol <= 0:
            res["negative_volume"] += 1
        bvh = BVHTree.FromPolygons(PL, T.tolist())
        shell_bvh[s] = (bvh, T)
        n = 0
        for i, j in bvh.overlap(bvh):
            if i < j and not (set(T[i]) & set(T[j])):
                n += 1
        if n:
            res["self_crossing_shells"] += 1
            res["self_crossing_pairs"] += n
    lv = np.array([vols[s] for s in leaves]) * 1e6
    res["leaf_volume_cm3"] = {"min": round(float(lv.min()), 3), "median": round(float(np.median(lv)), 3)}

    whole = BVHTree.FromPolygons(PL, tris.tolist())

    def seen(p):
        out = []
        for name, d in VIEWS.items():
            start = Vector(p) + d * 5.0
            hit = whole.ray_cast(start, -d)
            if hit[0] is not None and (hit[0] - Vector(p)).length < 0.003:
                out.append(name)
        return out

    ll = {"pairs": 0, "hidden": 0, "visible": 0, "seen": {v: 0 for v in VIEWS}, "seen_any": 0, "shell_pairs": 0}
    lb = {"pairs": 0, "hidden": 0, "visible": 0, "seen": {v: 0 for v in VIEWS}, "seen_any": 0}
    seen_list = []
    ids = list(shells)
    cen = {s: P[np.unique(tris[shells[s]])].mean(0) for s in ids}
    rad = {s: np.linalg.norm(P[np.unique(tris[shells[s]])] - cen[s], axis=1).max() for s in ids}
    for ai in range(len(ids)):
        for bi in range(ai + 1, len(ids)):
            sa, sb = ids[ai], ids[bi]
            if np.linalg.norm(cen[sa] - cen[sb]) > rad[sa] + rad[sb]:
                continue
            if sa in bodies and sb in bodies:
                continue
            ba, Ta = shell_bvh[sa]
            bb, Tb = shell_bvh[sb]
            pairs = ba.overlap(bb)
            if not pairs:
                continue
            tgt = lb if (sa in bodies or sb in bodies) else ll
            if tgt is ll:
                ll["shell_pairs"] += 1
            for i, j in pairs:
                ci, cj = P[Ta[i]].mean(0), P[Tb[j]].mean(0)
                tgt["pairs"] += 1
                if tgt is ll and inside(ci) and inside(cj):
                    tgt["hidden"] += 1
                    continue
                if tgt is lb:
                    leaf_c = cj if sa in bodies else ci
                    if inside(leaf_c):
                        tgt["hidden"] += 1
                        continue
                tgt["visible"] += 1
                sv = seen((ci + cj) / 2)
                for v in sv:
                    tgt["seen"][v] += 1
                if sv:
                    tgt["seen_any"] += 1
                    if tgt is ll:
                        seen_list.append({"at_m": [round(float(x), 4) for x in (ci + cj) / 2], "views": sv})
    res["leaf_leaf_crossings"] = ll
    res["leaf_body_crossings"] = lb
    res["leaf_leaf_seen_list"] = seen_list[:40]

    floating = 0
    inside_share = []
    for s in leaves:
        vs = P[np.unique(tris[shells[s]])]
        flags = [inside(v, 0.0005) for v in vs]
        if not any(flags):
            floating += 1
        inside_share.append(float(np.mean(flags)))
    res["floating_leaves"] = floating
    res["leaf_vertices_inside_body_share_median"] = round(float(np.median(inside_share)), 3)
    leaf_pos = np.unique(np.concatenate([tris[shells[s]].ravel() for s in leaves]))
    res["ground"] = {"min_z_m": round(float(P[:, 2].min()), 5),
                     "leaf_min_z_m": round(float(P[leaf_pos, 2].min()), 5),
                     "leaf_vertices_below_3mm": int((P[leaf_pos, 2] < 0.003 - 1e-6).sum())}
    flat_tris = [t for s in bodies for t in tris[shells[s]] if P[t, 2].max() < 1e-4]
    res["ground"]["body_bottom_triangles"] = len(flat_tris)
    lo, hi = P.min(0), P.max(0)
    res["bounds_blender_m"] = {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi],
                               "size": [round(float(x), 4) for x in hi - lo]}
    hits_body = hits_any = 0
    body_tri_set = set()
    for s in bodies:
        body_tri_set.update(shells[s])
    for x in np.arange(lo[0], hi[0], 0.005):
        for y in np.arange(lo[1], hi[1], 0.005):
            if body_top(x, y) is None:
                continue
            hits_any += 1
            hit = whole.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
            if hit[2] in body_tri_set:
                hits_body += 1
    res["body_seen_from_above"] = round(hits_body / max(hits_any, 1), 4)

    for k, bad in (("open_shells", res["open_shells"]), ("negative_volume", res["negative_volume"]),
                   ("self_crossing_shells", res["self_crossing_shells"]), ("floating_leaves", floating),
                   ("leaf_leaf_crossings_seen", ll["seen_any"]),
                   ("leaf_vertices_below_3mm", res["ground"]["leaf_vertices_below_3mm"])):
        if bad:
            fails.append(f"{o.name} {k} {bad}")
    if abs(res["ground"]["min_z_m"]) > 0.001:
        fails.append(f"{o.name} min z {res['ground']['min_z_m']}")
    report["pieces"][o.name] = res
    print("CHECK", o.name, json.dumps({k: v for k, v in res.items() if k not in ("leaf_leaf_seen_list",)}))

report["result"] = "PASS" if not fails else "FAIL"
report["fails"] = fails
json.dump(report, open(REP, "w"), indent=1)
print("CHECK_RESULT", report["result"], fails)
sys.exit(1 if fails else 0)
