"""ENV-007 BR003 fruit check (Fable). Imports exported berry-bush GLBs and measures, per version, from the re-imported
meshes only:

  - berries: connected pieces of the Berries mesh (vertices joined by position); count, centre (mean of the piece's
    vertices), radius (largest vertex distance from the centre), height of the centre above the ground;
  - per berry, the gap to the nearest leaf, twig and core surface: the smallest distance from any berry vertex to
    that mesh and from any vertex of that mesh to the berry (BVH nearest point both ways, so it is exact to within the
    vertex spacing, about 1 cm on a berry), set to 0 where triangles cross; and the triangle pairs that cross between
    this berry and Foliage or Stems (BVH overlap);
  - the berries' cells: where crossings happen, in 0.1 m Blender cells;
  - bounds and triangles per part.

The Foliage mesh holds both the leaves and the hidden inner core. Pieces with 163 distinct vertex positions are the
core (BR003), so the leaf and core distances are reported apart.

  blender -b --factory-startup --python-exit-code 1 -P check_br003.py -- <out.json> <tag>=<glb> [<tag>=<glb> ...]
"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
CORE_PIECE = 163


def pieces(me):
    """piece id per vertex and the number of distinct positions in each piece (vertices joined by position)"""
    nv = len(me.vertices)
    co = np.zeros(nv * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    key = np.round(co * 1e5).astype(np.int64)
    _, pid = np.unique(key, axis=0, return_inverse=True)
    pid = pid.ravel()
    parent = np.arange(pid.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for p in me.polygons:
        vs = list(p.vertices)
        r0 = find(pid[vs[0]])
        for v in vs[1:]:
            r1 = find(pid[v])
            if r1 != r0:
                parent[r1] = r0
    roots = np.array([find(a) for a in range(len(parent))])
    vroot = roots[pid]
    sizes = np.bincount(roots)
    return co, vroot, sizes


def bm_of(o, faces=None):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    if faces is not None:
        keep = set(faces)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if i not in keep], context="FACES")
    bm.faces.ensure_lookup_table()
    return bm


def cell(c):
    return f"{round(c.x, 1):+.1f},{round(c.y, 1):+.1f},{round(c.z, 1):+.1f}"


report = {"note": "Blender Z-up metres from the re-imported GLBs; front of the bush is Blender -Y (Godot +Z).",
          "versions": {}}
for spec in argv[1:]:
    tag, path = spec.split("=", 1)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    obs = {o.name.split(".")[0].rsplit("_", 1)[1]: o for o in bpy.context.scene.objects if o.type == "MESH"}
    for o in obs.values():
        assert max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6, o.name

    # foliage: leaves and core apart
    fo = obs["Foliage"]
    fco, froot, fsize = pieces(fo.data)
    vert_core = fsize[froot] == CORE_PIECE
    face_core = [bool(vert_core[p.vertices[0]]) for p in fo.data.polygons]
    leaf_faces = [i for i, c in enumerate(face_core) if not c]
    core_faces = [i for i, c in enumerate(face_core) if c]
    bm_leaf, bm_core = bm_of(fo, leaf_faces), bm_of(fo, core_faces) if core_faces else None
    bvh_leaf = BVHTree.FromBMesh(bm_leaf)
    bvh_core = BVHTree.FromBMesh(bm_core) if bm_core else None
    bm_stem = bm_of(obs["Stems"])
    bvh_stem = BVHTree.FromBMesh(bm_stem)
    n_core_pieces = int(len(set(froot[vert_core].tolist())))
    n_leaf_pieces = int(len(set(froot[~vert_core].tolist())))

    # berries
    be = obs["Berries"]
    bco, broot, bsize = pieces(be.data)
    ids = sorted(set(broot.tolist()))
    berries = []
    cross_cells = {"leaf": {}, "stem": {}, "core": {}}
    for k, r in enumerate(ids):
        vs = np.nonzero(broot == r)[0]
        P = bco[vs]
        c = P.mean(axis=0)
        rad = float(np.max(np.linalg.norm(P - c, axis=1)))
        faces = [i for i, p in enumerate(be.data.polygons) if broot[p.vertices[0]] == r]
        bm_b = bm_of(be, faces)
        bvh_b = BVHTree.FromBMesh(bm_b)
        C = Vector(c.tolist())
        row = {"centre_m": [round(float(x), 4) for x in c], "radius_m": round(rad, 4), "height_m": round(float(c[2]), 4),
               "triangles": len(faces)}
        for name, bvh, bmx in (("leaf", bvh_leaf, bm_leaf), ("stem", bvh_stem, bm_stem), ("core", bvh_core, bm_core)):
            if bvh is None:
                continue
            pairs = bvh_b.overlap(bvh)
            # gap both ways, only from vertices within reach (centre distance under radius + 0.15 m)
            gap = min(bvh.find_nearest(Vector(p_.tolist()))[3] for p_ in P)
            near = [v.co for v in bmx.verts if (v.co - C).length < rad + 0.15]
            if near:
                gap = min(gap, min(bvh_b.find_nearest(q)[3] for q in near))
            row[f"clearance_{name}_m"] = 0.0 if pairs else round(gap, 4)
            row[f"crossings_{name}"] = len(pairs)
            for i, j in pairs:
                kk = cell(bm_b.faces[i].calc_center_median())
                cross_cells[name][kk] = cross_cells[name].get(kk, 0) + 1
        bm_b.free()
        berries.append(row)

    # bounds and triangles
    allco = []
    tris = {}
    for k, o in obs.items():
        me = o.data
        n = len(me.vertices)
        co = np.zeros(n * 3)
        me.vertices.foreach_get("co", co)
        allco.append(co.reshape(n, 3))
        tris[k] = sum(len(p.vertices) - 2 for p in me.polygons)
    A = np.vstack(allco)
    lo, hi = A.min(axis=0), A.max(axis=0)
    H = np.array([b["height_m"] for b in berries])
    R = np.array([b["radius_m"] for b in berries])
    cl_leaf = np.array([b["clearance_leaf_m"] for b in berries])
    cl_stem = np.array([b["clearance_stem_m"] for b in berries])
    front = np.array([b["centre_m"][1] < 0 for b in berries])
    summary = {
        "berries": len(berries),
        "berry_radius_m": {"min": round(float(R.min()), 4), "median": round(float(np.median(R)), 4), "max": round(float(R.max()), 4)},
        "berry_height_m": {"min": round(float(H.min()), 4), "median": round(float(np.median(H)), 4),
                           "max": round(float(H.max()), 4),
                           "share_above_0.30_m": round(float((H > 0.30).mean()), 3),
                           "count_by_0.1_m_band": {f"{b / 10:.1f}-{(b + 1) / 10:.1f}": int(((H >= b / 10) & (H < (b + 1) / 10)).sum())
                                                   for b in range(0, 7)}},
        "berries_on_front_half": int(front.sum()),
        "bush_height_m": round(float(hi[2]), 4),
        "berry_height_over_bush_height_median": round(float(np.median(H) / hi[2]), 3),
        "leaf_gap_m": {"min": round(float(cl_leaf.min()), 4), "median": round(float(np.median(cl_leaf)), 4),
                       "berries_touching_or_within_2_mm": int((cl_leaf < 0.002).sum())},
        "twig_gap_m": {"min": round(float(cl_stem.min()), 4), "median": round(float(np.median(cl_stem)), 4),
                       "berries_touching_or_within_2_mm": int((cl_stem < 0.002).sum())},
        "crossing_pairs": {k: int(sum(b.get(f"crossings_{k}", 0) for b in berries)) for k in ("leaf", "stem", "core")},
        "berries_with_crossings": {k: int(sum(1 for b in berries if b.get(f"crossings_{k}", 0) > 0)) for k in ("leaf", "stem", "core")},
        "foliage_pieces": {"leaves": n_leaf_pieces, "core": n_core_pieces},
        "triangles": tris, "triangles_total": int(sum(tris.values())),
        "bounds_blender_m": {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi],
                             "size": [round(float(x), 4) for x in hi - lo]},
    }
    report["versions"][tag] = {"glb": path.split("/")[-1], "summary": summary, "crossing_cells_blender_m":
                               {k: dict(sorted(v.items())) for k, v in cross_cells.items()}, "berries": berries}
    print("CHECK", tag, json.dumps(summary))
json.dump(report, open(OUT, "w"), indent=1)
