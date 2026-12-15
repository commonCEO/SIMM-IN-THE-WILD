"""ENV-010 ST001 geometry checks (Fable), on the exported GLB as Blender imports it.

  blender -b --factory-startup --python-exit-code 1 -P check_st001.py -- <pebbles_st001.glb> <build_info.json> <report.json>

Per piece (Blender x long, y depth, z up; Godot width = x, height = z, depth = y). Vertices are joined by position
(1e-5 m) before the tests.
  shells        connected parts of the mesh; the count must match the build record (A 2, B 3, C 1): one stone plus
                its satellite or chips
  closed        every edge is used by exactly two faces
  volume        signed volume per shell from the face winding; positive means the shell faces out
  main share    the stone's share of the piece's volume; 85 % or more (one main silhouette)
  self_crossing pairs of triangles that intersect and share no vertex position (Blender BVH overlap), over the whole
                piece, so a chip touching or entering the stone also counts
  gaps          nearest distance between vertices of the stone and each chip: 3 mm or more (not touching) and 30 mm
                or less (close, no broad scatter)
  bounds        width 0.34 to 0.43 m, height 0.12 to 0.18 m, depth 0.21 to 0.31 m (Codex 4a1dc14)
  grounding     every shell's lowest point at z = 0 (0.5 mm); the piece's horizontal bounds centred on the origin
                (0.5 mm)
  contact       the stone's vertices within 2 mm of the ground: the area of their convex hull in plan as a share of
                the area of the stone's whole plan hull; 20 % or more, so the stone sits on a flat foot and does not
                balance on a point
  creases       angle between the normals of faces that share an edge: 99th percentile and maximum, degrees
  triangles     the three pieces together under 5,000
Fails (exit 1) on a shell count that differs from the record, an open shell, a negative volume, a main share under
85 %, a self-crossing, a gap out of range, bounds out of range, grounding off, contact under 20 %, or 5,000
triangles or more.
"""
import bpy, sys, json, math
import numpy as np
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, INFO, REP = argv[0], argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
info = json.load(open(INFO))

RANGE = {"width_x": (0.34, 0.43), "height_z": (0.12, 0.18), "depth_y": (0.21, 0.31)}
GAP_RANGE = (0.003, 0.030)


def hull2(pts):
    pts = sorted(set(map(tuple, np.round(pts, 6).tolist())))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def area2(h):
    if len(h) < 3:
        return 0.0
    a = np.array(h)
    return 0.5 * abs(float(np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1))))


report = {"glb": GLB.split("/")[-1], "definitions": __doc__.split("\n\n", 2)[2].strip(), "pieces": {}}
fails = []
total = 0
objs = sorted([o for o in bpy.context.scene.objects if o.type == "MESH"], key=lambda o: o.name)
roots = [o for o in bpy.context.scene.objects if o.parent is None]
report["root"] = [o.name for o in roots]
report["root_identity"] = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6
                              for o in bpy.context.scene.objects)
if not report["root_identity"]:
    fails.append("a transform is not identity")

for o in objs:
    me = o.data
    me.calc_loop_triangles()
    co = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
    key = np.round(co * 1e5).astype(np.int64)
    _, pid = np.unique(key, axis=0, return_inverse=True)
    pid = pid.ravel()
    npos = pid.max() + 1
    P = np.zeros((npos, 3))
    P[pid] = co
    tris = np.array([[pid[i] for i in t.vertices] for t in me.loop_triangles])
    total += len(tris)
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
    troot = root[tris[:, 0]]
    shell_ids = sorted(set(troot.tolist()))
    edges = {}
    for a, b, c in tris:
        for e in ((a, b), (b, c), (c, a)):
            k = (min(e), max(e))
            edges[k] = edges.get(k, 0) + 1
    open_edges = sum(1 for v in edges.values() if v != 2)
    bvh = BVHTree.FromPolygons(P.tolist(), tris.tolist())
    sx = sum(1 for i, j in bvh.overlap(bvh) if i < j and not (set(tris[i]) & set(tris[j])))

    fn = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    ef = {}
    for ti, (a, b, c) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            ef.setdefault((min(e), max(e)), []).append(ti)
    ang = np.array([math.degrees(math.acos(max(-1.0, min(1.0, float(fn[f[0]] @ fn[f[1]])))))
                    for f in ef.values() if len(f) == 2])

    shells = []
    for s in shell_ids:
        T = tris[troot == s]
        vid = np.unique(T)
        V = P[vid]
        vol = float(np.einsum("ij,ij->i", P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]])).sum() / 6.0)
        shells.append({"tris": T, "verts": V, "vol": vol})
    shells.sort(key=lambda d: -d["vol"])
    main = shells[0]
    vols = [s["vol"] for s in shells]
    share = vols[0] / max(sum(vols), 1e-12)
    gaps = []
    for s in shells[1:]:
        g = float(np.linalg.norm(s["verts"][:, None, :] - main["verts"][None, :, :], axis=2).min())
        gaps.append(g)
    low = main["verts"][main["verts"][:, 2] < 0.002]
    contact = area2(hull2(low[:, :2])) / max(area2(hull2(main["verts"][:, :2])), 1e-12)

    lo, hi = P.min(0), P.max(0)
    size = hi - lo
    want_shells = len(info["pieces"][o.name]["shells"])
    res = {"triangles": int(len(tris)), "vertex_positions": int(npos), "shells": len(shells),
           "shells_expected": want_shells, "open_edges": open_edges,
           "shell_volumes_cm3": [round(v * 1e6, 2) for v in vols], "main_share": round(share, 4),
           "shell_tris": [int(len(s["tris"])) for s in shells],
           "shell_min_z_m": [round(float(s["verts"][:, 2].min()), 5) for s in shells],
           "shell_size_m": [[round(float(v), 4) for v in (s["verts"].max(0) - s["verts"].min(0))] for s in shells],
           "gap_to_stone_m": [round(g, 4) for g in gaps], "self_crossing_pairs": sx,
           "bounds_blender_m": {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi]},
           "size_godot_m": {"width_x": round(float(size[0]), 4), "height_z": round(float(size[2]), 4),
                            "depth_y": round(float(size[1]), 4)},
           "horizontal_centre_m": [round(float((lo[0] + hi[0]) / 2), 5), round(float((lo[1] + hi[1]) / 2), 5)],
           "contact_share": round(contact, 4),
           "crease_deg": {"p99": round(float(np.percentile(ang, 99)), 1), "max": round(float(ang.max()), 1)}}
    for k, (a, b) in RANGE.items():
        if not a <= res["size_godot_m"][k] <= b:
            fails.append(f"{o.name} {k} {res['size_godot_m'][k]} not in {a} to {b}")
    if len(shells) != want_shells:
        fails.append(f"{o.name} shells {len(shells)} expected {want_shells}")
    if open_edges:
        fails.append(f"{o.name} open edges {open_edges}")
    if min(vols) <= 0:
        fails.append(f"{o.name} volume {min(vols)}")
    if share < 0.85:
        fails.append(f"{o.name} main share {share:.3f}")
    if sx:
        fails.append(f"{o.name} self-crossing pairs {sx}")
    for g in gaps:
        if not GAP_RANGE[0] <= g <= GAP_RANGE[1]:
            fails.append(f"{o.name} gap {g:.4f} not in {GAP_RANGE}")
    if max(abs(z) for z in res["shell_min_z_m"]) > 0.0005 or max(abs(v) for v in res["horizontal_centre_m"]) > 0.0005:
        fails.append(f"{o.name} grounding {res['shell_min_z_m']} {res['horizontal_centre_m']}")
    if contact < 0.20:
        fails.append(f"{o.name} contact {contact:.3f}")
    report["pieces"][o.name] = res
    print("CHECK", o.name, json.dumps(res))

report["total_triangles"] = total
if total >= 5000:
    fails.append(f"total triangles {total}")
report["result"] = "PASS" if not fails else "FAIL"
report["fails"] = fails
json.dump(report, open(REP, "w"), indent=1)
print("CHECK_RESULT", report["result"], fails)
sys.exit(1 if fails else 0)
