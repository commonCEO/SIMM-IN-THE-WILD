"""ENV-007 BR006: leaf shell check on re-imported GLBs (Fable), following Codex's method at 9e8b1de.

  blender -b --factory-startup --python-exit-code 1 -P check_leaf_shells.py -- <out.json> <tag>=<glb> [<tag>=<glb> ...]

For each GLB, the Foliage part's triangles are welded at exact positions and split into shells that are connected by
shared EDGES (a spray's leaves that share only their root vertex stay separate shells). For each shell:
- closed: every edge has exactly two faces, using it in opposite directions (consistent winding);
- self crossings: pairs of the shell's triangles that share no vertex and intersect (mathutils BVHTree.overlap of
  the shell's triangles with themselves, pairs sharing any vertex removed);
- signed volume (divergence theorem; positive = outward winding).
Shells are grouped by triangle count (the leaf resolutions and the 322-triangle cores). Reported per GLB: shells, shells
with a self crossing, crossing pairs, shells with negative or near-zero volume, open or inconsistently wound shells,
the same by triangle count, and the worst shells (centre, triangles, crossings, volume). Exits 1 if a GLB has no Foliage
part. Does not change any file.
"""
import json
import os
import sys
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
PAIRS = [a.split("=", 1) for a in argv[1:]]


def foliage(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("_Foliage")]
    if len(obs) != 1:
        raise SystemExit("no single Foliage part in %s" % path)
    o = obs[0]
    me = o.data
    me.calc_loop_triangles()
    M = np.array(o.matrix_world)
    co = np.array([v.co for v in me.vertices], np.float64)
    co = co @ M[:3, :3].T + M[:3, 3]
    tri = np.array([t.vertices[:] for t in me.loop_triangles], np.int64)
    return co, tri


def weld(co, tri):
    key = {}
    remap = np.empty(len(co), np.int64)
    for i, p in enumerate(map(tuple, co)):
        remap[i] = key.setdefault(p, len(key))
    P = np.zeros((len(key), 3))
    P[remap] = co
    return P, remap[tri]


def shells_by_edge(T):
    parent = list(range(len(T)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    owner = {}
    for f, (a, b, c) in enumerate(T):
        for u, v in ((a, b), (b, c), (c, a)):
            e = (min(u, v), max(u, v))
            if e in owner:
                ra, rb = find(owner[e]), find(f)
                if ra != rb:
                    parent[ra] = rb
            else:
                owner[e] = f
    groups = defaultdict(list)
    for f in range(len(T)):
        groups[find(f)].append(f)
    return list(groups.values())


def check_shell(P, T, faces):
    t = T[faces]
    directed = defaultdict(int)
    for a, b, c in t:
        for u, v in ((a, b), (b, c), (c, a)):
            directed[(u, v)] += 1
    closed = all(directed[(u, v)] == 1 and directed.get((v, u), 0) == 1 for (u, v) in directed)
    A, B, C = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]
    vol = float(np.einsum("ij,ij->i", A, np.cross(B, C)).sum() / 6.0)
    verts = sorted(set(t.ravel().tolist()))
    loc = {v: i for i, v in enumerate(verts)}
    tl = [[loc[v] for v in f] for f in t]
    bvh = BVHTree.FromPolygons([Vector(P[v]) for v in verts], tl, all_triangles=True, epsilon=0.0)
    cross = set()
    for i, j in bvh.overlap(bvh):
        if i >= j:
            continue
        if set(tl[i]) & set(tl[j]):
            continue
        cross.add((i, j))
    return {"tris": len(faces), "crossings": len(cross), "volume_cm3": vol * 1e6, "closed": closed,
            "centre_m": P[verts].mean(0).round(3).tolist(), "first_tri": int(min(faces))}


def run(path):
    co, tri = foliage(path)
    P, T = weld(co, tri)
    shells = shells_by_edge(T)
    rows = [check_shell(P, T, s) for s in shells]
    by = defaultdict(lambda: {"shells": 0, "crossing_shells": 0, "crossing_pairs": 0, "negative_volume": 0,
                              "near_zero_volume": 0, "open_or_misoriented": 0})
    for r in rows:
        g = by[r["tris"]]
        g["shells"] += 1
        g["crossing_shells"] += r["crossings"] > 0
        g["crossing_pairs"] += r["crossings"]
        g["negative_volume"] += r["volume_cm3"] < 0
        g["near_zero_volume"] += abs(r["volume_cm3"]) < 0.01
        g["open_or_misoriented"] += not r["closed"]
    tot = {k: sum(g[k] for g in by.values()) for k in ("shells", "crossing_shells", "crossing_pairs", "negative_volume",
                                                        "near_zero_volume", "open_or_misoriented")}
    worst = sorted(rows, key=lambda r: (-r["crossings"], r["volume_cm3"]))[:12]
    vols = np.array([r["volume_cm3"] for r in rows if r["tris"] != 322])
    return {"glb": os.path.basename(path), "foliage_triangles": int(len(T)), "totals": tot,
            "by_triangle_count": {str(k): v for k, v in sorted(by.items())},
            "leaf_volume_cm3": {"min": round(float(vols.min()), 3), "median": round(float(np.median(vols)), 3)},
            "worst": [{**w, "volume_cm3": round(w["volume_cm3"], 3)} for w in worst]}


out = {"method": __doc__.strip(), "results": {}}
for tag, path in PAIRS:
    r = run(path)
    out["results"][tag] = r
    print("SHELLS", tag, json.dumps(r["totals"]), json.dumps(r["by_triangle_count"]))
json.dump(out, open(OUT, "w"), indent=1)
