"""ENV-007 leaf contact check (Fable, BR004). Reproduces Codex's 27a9f94 count for the berry bush foliage: weld the
Foliage mesh by exact vertex position, split it into connected components, drop the hidden cores (components of
exactly 322 triangles), and count the pairs of different components whose triangles intersect (BVH overlap).

It also reports, per contacting pair, whether the contact can be seen from the review cameras: each intersecting
triangle pair gives a point on its intersection line (where an edge of one triangle passes through the other), and a
ray from that point towards each camera is cast against the whole GLB (all parts). A pair counts as visible from a
camera if any of its contact points has a clear ray. Cameras are orthographic directions: front 39.8 degrees down,
side 31 degrees right and 35 down, alt 220 degrees and 25 down, low 12 degrees down from the front.

  blender -b --factory-startup --python-exit-code 1 -P check_leaf_contacts.py -- <out.json> tag=path.glb [tag=path.glb ...]
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
JOBS = [a.split("=", 1) for a in argv[1:]]


def cam(el, yaw):
    el, yaw = math.radians(el), math.radians(yaw)
    return np.array([math.cos(el) * math.sin(yaw), -math.cos(el) * math.cos(yaw), math.sin(el)])


CAMS = {"front": cam(39.8, 0), "side": cam(35, 31), "alt": cam(25, 220), "low": cam(12, 0)}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    parts = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        M = np.array(ob.matrix_world)
        V = np.array([v.co for v in me.vertices], np.float64)
        V = V @ M[:3, :3].T + M[:3, 3]
        T = np.array([t.vertices for t in me.loop_triangles], np.int64)
        key = ob.name.split("_")[-1]
        parts[key] = (V, T)
    return parts


def components(V, T):
    """Union-find over triangles after welding vertices with identical positions."""
    _, wid = np.unique(V, axis=0, return_inverse=True)
    wid = wid.reshape(-1)
    TT = wid[T]
    par = np.arange(wid.max() + 1)

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    for a, b, c in TT:
        ra, rb, rc = find(a), find(b), find(c)
        par[rb] = ra
        par[find(rc)] = ra
    roots = np.array([find(t[0]) for t in TT])
    _, comp = np.unique(roots, return_inverse=True)
    return comp.reshape(-1)


def seg_tri(p, q, A, B, C):
    """Point where segment p->q passes through triangle ABC, or None (Moller-Trumbore)."""
    d = q - p
    e1, e2 = B - A, C - A
    h = np.cross(d, e2)
    a = np.dot(e1, h)
    if abs(a) < 1e-14:
        return None
    f = 1.0 / a
    s = p - A
    u = f * np.dot(s, h)
    if u < 0 or u > 1:
        return None
    qv = np.cross(s, e1)
    v = f * np.dot(d, qv)
    if v < 0 or u + v > 1:
        return None
    t = f * np.dot(e2, qv)
    if t < 0 or t > 1:
        return None
    return p + t * d


def contact_point(t1, t2):
    pts = []
    for X, Y in ((t1, t2), (t2, t1)):
        for i in range(3):
            r = seg_tri(X[i], X[(i + 1) % 3], Y[0], Y[1], Y[2])
            if r is not None:
                pts.append(r)
    return np.mean(pts, axis=0) if pts else None


def run(path):
    parts = load(path)
    V, T = parts["Foliage"]
    comp = components(V, T)
    ncomp = comp.max() + 1
    sizes = np.bincount(comp, minlength=ncomp)
    core = set(np.where(sizes == 322)[0].tolist())
    first = np.full(ncomp, len(T))
    np.minimum.at(first, comp, np.arange(len(T)))
    order = first                                     # build order: the component's first triangle in the GLB
    keep = np.array([c not in core for c in comp])
    Tk = T[keep]
    ck = comp[keep]
    bvh = BVHTree.FromPolygons(V.tolist(), Tk.tolist(), all_triangles=True)
    pairs = bvh.overlap(bvh)
    by_pair = {}
    for i, j in pairs:
        a, b = int(ck[i]), int(ck[j])
        if a == b:
            continue
        key = (min(a, b), max(a, b))
        by_pair.setdefault(key, set()).add((min(i, j), max(i, j)))
    # whole-GLB BVH for the visibility rays
    allV, allT, n0 = [], [], 0
    for k, (Vp, Tp) in parts.items():
        allV.append(Vp)
        allT.append(Tp + n0)
        n0 += len(Vp)
    allV, allT = np.concatenate(allV), np.concatenate(allT)
    world = BVHTree.FromPolygons(allV.tolist(), allT.tolist(), all_triangles=True)
    vis = {c: 0 for c in CAMS}
    vis_any = 0
    vis_pairs = []
    for key, tris in by_pair.items():
        pts = []
        for i, j in sorted(tris)[:40]:
            p = contact_point(V[Tk[i]], V[Tk[j]])
            if p is not None:
                pts.append(p)
        seen = []
        for cname, D in CAMS.items():
            for p in pts:
                hit = world.ray_cast(Vector(p + D * 0.0015), Vector(D), 3.0)
                if hit[0] is None:
                    seen.append(cname)
                    break
        for c in seen:
            vis[c] += 1
        if seen:
            vis_any += 1
            vis_pairs.append({"pair": list(key), "tris": [int(sizes[key[0]]), int(sizes[key[1]])],
                              "first_tri": [int(order[key[0]]), int(order[key[1]])],
                              "at": [round(float(x), 3) for x in np.mean(pts, axis=0)], "cams": seen})
    deg = np.zeros(ncomp, np.int64)
    for a, b in by_pair:
        deg[a] += 1
        deg[b] += 1
    leaf_ids = [c for c in range(ncomp) if c not in core]
    all_pairs = sorted([int(order[a]), int(order[b])] for a, b in by_pair)
    return {"glb": path, "foliage_tris": int(len(T)), "components": int(ncomp), "cores_excluded": len(core),
            "leaf_components": len(leaf_ids),
            "leaf_component_sizes": {str(s): int(n) for s, n in zip(*np.unique(sizes[leaf_ids], return_counts=True))},
            "contacting_pairs": len(by_pair),
            "leaves_with_contact": int(np.sum(deg[leaf_ids] > 0)),
            "max_contacts_per_leaf": int(deg[leaf_ids].max()) if leaf_ids else 0,
            "visible_pairs_by_camera": vis, "visible_pairs_any_camera": vis_any,
            "visible_pairs": vis_pairs, "all_pairs_first_tri": all_pairs}


res = {"method": __doc__.split("\n\n")[0], "cameras": {k: [round(float(x), 4) for x in v] for k, v in CAMS.items()},
       "results": {}}
for tag, path in JOBS:
    r = run(path)
    res["results"][tag] = r
    print("LEAF_CONTACTS", tag, r["contacting_pairs"], "visible", r["visible_pairs_any_camera"], r["visible_pairs_by_camera"])
json.dump(res, open(OUT, "w"), indent=1)
