"""ENV-007 BR005 fruit check (Fable). Imports exported berry-bush GLBs and measures, per version, from the re-imported
meshes only (check_br004.py; BR005 adds the stalk leaflet attachments, last paragraph):

  - berries: connected pieces of the Berries mesh (vertices joined by position); count, centre (mean of the piece's
    vertices), radius (largest vertex distance from the centre), height of the centre above the ground;
  - per berry, the gap to the nearest leaf, twig and core surface: the smallest distance from any berry vertex to
    that mesh and from any vertex of that mesh to the berry (BVH nearest point both ways, so it is exact to within the
    vertex spacing, about 1 cm on a berry), set to 0 where triangles cross; and the triangle pairs that cross between
    this berry and Foliage or Stems (BVH overlap);
  - the berries' cells: where crossings happen, in 0.1 m Blender cells;
  - bounds and triangles per part.

  - BR004, support: the Stems mesh in connected pieces (each twig, rachis and pedicel is one closed tube); two pieces
    are joined where their triangles cross (BVH overlap), and a piece is grounded if it reaches the ground (z under
    3 mm) or is joined, through any chain, to one that does. Per berry: the stem pieces that cross it (its pedicel,
    inserted into the back), whether one of them is grounded (supported), and the gap to every other stem piece
    (unwanted crossings show as 0). Per pedicel and per rachis (a piece joined to a pedicel that does not reach the
    ground): the triangle pairs that cross a leaf, and how many of those crossings can be seen: the leaf triangle's
    centre has a clear ray (whole GLB) towards the front (39.8 down), side (31 right, 35 down), alt (220, 25 down)
    or low (12 down) view.

  - BR005, stalk leaflets: small leaves grown from a rachis start inside it by design. Where the build info next to
    the GLB lists their bases, a rachis/leaf crossing is counted as an attachment when the leaf triangle belongs to
    the leaf piece that has a vertex at one of those bases (within 2 mm), apart from the other crossings.

The Foliage mesh holds both the leaves and the hidden inner core. Pieces with 163 distinct vertex positions are the
core (BR003), so the leaf and core distances are reported apart.

  blender -b --factory-startup --python-exit-code 1 -P check_br005.py -- <out.json> <tag>=<glb> [<tag>=<glb> ...]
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
    try:
        _info = json.load(open(path.replace(".glb", "_build_info.json")))
        LEAFLETS = np.array(_info["composition"].get("br005", {}).get("stalk_leaflet_bases", []), float).reshape(-1, 3)
    except (OSError, KeyError, ValueError):
        LEAFLETS = np.zeros((0, 3))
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
    leaflet_roots = set()
    for b_ in LEAFLETS:
        d_ = np.linalg.norm(fco - b_, axis=1)
        if d_.min() < 0.002:
            leaflet_roots.add(int(froot[int(np.argmin(d_))]))
    face_root = [int(froot[fo.data.polygons[i].vertices[0]]) for i in leaf_faces]
    bvh_leaf = BVHTree.FromBMesh(bm_leaf)
    bvh_core = BVHTree.FromBMesh(bm_core) if bm_core else None
    bm_stem = bm_of(obs["Stems"])
    bvh_stem = BVHTree.FromBMesh(bm_stem)
    n_core_pieces = int(len(set(froot[vert_core].tolist())))
    n_leaf_pieces = int(len(set(froot[~vert_core].tolist())))

    # BR004: stem pieces, the overlap graph between them, and the grounded ones
    st = obs["Stems"]
    sco, sroot, ssize = pieces(st.data)
    face_piece = np.array([sroot[p.vertices[0]] for p in st.data.polygons])
    sp_ids = sorted(set(face_piece.tolist()))
    sp_bvh, sp_c, sp_r, sp_zmin = {}, {}, {}, {}
    for q in sp_ids:
        bmx = bm_of(st, np.nonzero(face_piece == q)[0].tolist())
        sp_bvh[q] = BVHTree.FromBMesh(bmx)
        P_ = np.array([v.co[:] for v in bmx.verts])
        sp_c[q], sp_zmin[q] = P_.mean(0), float(P_[:, 2].min())
        sp_r[q] = float(np.linalg.norm(P_ - sp_c[q], axis=1).max())
        bmx.free()
    adj = {q: set() for q in sp_ids}
    for i, a in enumerate(sp_ids):
        for b in sp_ids[i + 1:]:
            if np.linalg.norm(sp_c[a] - sp_c[b]) < sp_r[a] + sp_r[b] and sp_bvh[a].overlap(sp_bvh[b]):
                adj[a].add(b)
                adj[b].add(a)
    grounded = {q for q in sp_ids if sp_zmin[q] < 0.003}
    stack = list(grounded)
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in grounded:
                grounded.add(y)
                stack.append(y)
    pedicels = set()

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
        # BR004: the stem pieces crossing this berry, support, and the gap to every other stem piece
        cen = np.array(c)
        near = [q for q in sp_ids if np.linalg.norm(sp_c[q] - cen) < sp_r[q] + rad + 0.15]
        crossing = [q for q in near if bvh_b.overlap(sp_bvh[q])]
        pedicels.update(crossing)
        row["stem_pieces_crossing"] = len(crossing)
        row["supported"] = any(q in grounded for q in crossing)
        others = [q for q in near if q not in crossing]
        gap_o = min([min(sp_bvh[q].find_nearest(Vector(p_.tolist()))[3] for p_ in P) for q in others] or [1.0])
        row["gap_to_other_stems_m"] = round(float(gap_o), 4)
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
    rachis = {y for x in pedicels for y in adj[x] if y not in pedicels and sp_zmin[y] >= 0.003}
    bm_all = bmesh.new()
    for o in obs.values():
        me_ = o.data.copy()
        me_.transform(o.matrix_world)
        bm_all.from_mesh(me_)
    world = BVHTree.FromBMesh(bm_all)
    bm_leaf.faces.ensure_lookup_table()
    def vdir(el, yaw):
        el, yaw = math.radians(el), math.radians(yaw)
        return Vector((math.cos(el) * math.sin(yaw), -math.cos(el) * math.cos(yaw), math.sin(el)))
    VIEWS = [vdir(39.8, 0), vdir(35, 31), vdir(25, 220), vdir(12, 0)]
    def leaf_cross(qs):
        rows, seen, attach = {}, {}, 0
        for q in qs:
            prs = sp_bvh[q].overlap(bvh_leaf)
            if leaflet_roots:
                keep = []
                for i, j in prs:
                    if face_root[j] in leaflet_roots:
                        attach += 1
                    else:
                        keep.append((i, j))
                prs = keep
            rows[q] = len(prs)
            seen[q] = any(world.ray_cast(bm_leaf.faces[j].calc_center_median() + D * 0.0015, D, 3.0)[0] is None
                          for _, j in prs[:60] for D in VIEWS)
        return {"pieces": len(qs), "pieces_crossing_a_leaf": int(sum(1 for v in rows.values() if v)),
                "triangle_pairs": int(sum(rows.values())), "pieces_with_a_crossing_seen": int(sum(seen.values())),
                "leaflet_attachment_pairs": attach}
    gap_o = np.array([b["gap_to_other_stems_m"] for b in berries])
    summary = {
        "berries": len(berries),
        "support": {"stem_pieces": len(sp_ids), "grounded_pieces": len(grounded),
                    "berries_supported": int(sum(b["supported"] for b in berries)),
                    "berries_with_one_stalk": int(sum(b["stem_pieces_crossing"] == 1 for b in berries)),
                    "berries_with_more_than_one_stem_crossing": int(sum(b["stem_pieces_crossing"] > 1 for b in berries)),
                    "gap_to_other_stems_m": {"min": round(float(gap_o.min()), 4), "median": round(float(np.median(gap_o)), 4)},
                    "pedicels_vs_leaves": leaf_cross(sorted(pedicels)), "rachises_vs_leaves": leaf_cross(sorted(rachis))},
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
