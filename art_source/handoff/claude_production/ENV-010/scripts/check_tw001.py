"""ENV-010 TW001 geometry checks (Fable), on the exported GLB as Blender imports it.

  blender -b --factory-startup --python-exit-code 1 -P check_tw001.py -- <branches_tw001.glb> <build_info.json> <report.json>

Per piece (Blender x long, y depth, z up; Godot width = x, height = z, depth = y). Vertices are joined by position
(1e-5 m) before the tests.
  shells        connected pieces of the mesh; each piece must be one shell
  closed        every edge is used by exactly two faces
  volume        signed volume from the face winding; positive means the shell faces out
  self_crossing pairs of triangles that intersect and share no vertex position (Blender BVH overlap)
  bounds        width 0.54 to 0.63 m, height 0.07 to 0.12 m, depth 0.18 to 0.33 m (Codex 3dd1de4)
  grounding     lowest point at z = 0 (0.5 mm) and the horizontal bounds centred on the origin (0.5 mm)
  supports      vertices within 3 mm of the ground, grouped so that points closer than 4 cm are one group; each
                group is a separate support point. Two or more are required.
  branches      from the build record (centre line and radius every third sample, in final coordinates): per
                branch, the lowest surface point (centre height minus radius) and the highest. A fork is buried
                when its lowest surface point is under the ground (below -1 mm); it floats when its lowest point
                is 15 mm or more above the ground.
  shaft px      the main shaft's visible thickness at 112.5 px per metre in the front view (39.8 degrees down) and
                the side view (35 down, turned 31 degrees): at each recorded centre sample, rays from the camera
                every 0.5 mm across the shaft's screen direction; the thickness is the span of rays that hit the
                mesh within 1.6 radii of the centre. Samples within 4 cm of a fork or knot are left out.
  creases       angle between the normals of faces that share an edge: 99th percentile and maximum, degrees
  triangles     the three pieces together under 6,000
Fails (exit 1) on more than one shell, an open shell, a negative volume, a self-crossing, bounds out of range,
grounding off, fewer than two supports, a buried or floating fork, or 6,000 triangles or more.
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, INFO, REP = argv[0], argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
info = json.load(open(INFO))

RANGE = {"width_x": (0.54, 0.63), "height_z": (0.07, 0.12), "depth_y": (0.18, 0.33)}
NAT = 112.5


def g2b(x, y, z):
    return Vector((x, -z, y))


def view_dir(down_deg, yaw_deg):
    a, y = math.radians(down_deg), math.radians(yaw_deg)
    return g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y)).normalized()


VIEWS = {"front": view_dir(39.8, 0.0), "side": view_dir(35.0, 31.0)}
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
    PL = P.tolist()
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
    shells = len(set(root[tris[:, 0]].tolist()))
    edges = {}
    for a, b, c in tris:
        for e in ((a, b), (b, c), (c, a)):
            k = (min(e), max(e))
            edges[k] = edges.get(k, 0) + 1
    open_edges = sum(1 for v in edges.values() if v != 2)
    vol = float(np.einsum("ij,ij->i", P[tris[:, 0]], np.cross(P[tris[:, 1]], P[tris[:, 2]])).sum() / 6.0)
    bvh = BVHTree.FromPolygons(PL, tris.tolist())
    sx = sum(1 for i, j in bvh.overlap(bvh) if i < j and not (set(tris[i]) & set(tris[j])))

    # creases
    fn = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    ef = {}
    for ti, (a, b, c) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            ef.setdefault((min(e), max(e)), []).append(ti)
    ang = np.array([math.degrees(math.acos(max(-1.0, min(1.0, float(fn[f[0]] @ fn[f[1]])))))
                    for f in ef.values() if len(f) == 2])

    lo, hi = P.min(0), P.max(0)
    size = hi - lo
    res = {"triangles": int(len(tris)), "vertex_positions": int(npos), "shells": shells, "open_edges": open_edges,
           "volume_cm3": round(vol * 1e6, 2), "self_crossing_pairs": sx,
           "bounds_blender_m": {"min": [round(float(x), 4) for x in lo], "max": [round(float(x), 4) for x in hi]},
           "size_godot_m": {"width_x": round(float(size[0]), 4), "height_z": round(float(size[2]), 4),
                            "depth_y": round(float(size[1]), 4)},
           "min_z_m": round(float(lo[2]), 5),
           "horizontal_centre_m": [round(float((lo[0] + hi[0]) / 2), 5), round(float((lo[1] + hi[1]) / 2), 5)],
           "crease_deg": {"p99": round(float(np.percentile(ang, 99)), 1), "max": round(float(ang.max()), 1)}}
    for k, (a, b) in RANGE.items():
        if not a <= res["size_godot_m"][k] <= b:
            fails.append(f"{o.name} {k} {res['size_godot_m'][k]} not in {a} to {b}")
    if shells != 1:
        fails.append(f"{o.name} shells {shells}")
    if open_edges:
        fails.append(f"{o.name} open edges {open_edges}")
    if vol <= 0:
        fails.append(f"{o.name} volume {vol}")
    if sx:
        fails.append(f"{o.name} self-crossing pairs {sx}")
    if abs(lo[2]) > 0.0005 or max(abs(v) for v in res["horizontal_centre_m"]) > 0.0005:
        fails.append(f"{o.name} grounding {res['min_z_m']} {res['horizontal_centre_m']}")

    # supports
    low = P[P[:, 2] < 0.003]
    lab = -np.ones(len(low), int)
    nlab = 0
    for i in range(len(low)):
        if lab[i] >= 0:
            continue
        lab[i] = nlab
        stack = [i]
        while stack:
            j = stack.pop()
            near = np.where((np.linalg.norm(low - low[j], axis=1) < 0.04) & (lab < 0))[0]
            lab[near] = nlab
            stack.extend(near.tolist())
        nlab += 1
    sup = []
    for g in range(nlab):
        Q = low[lab == g]
        sup.append({"centre_m": [round(float(x), 3) for x in Q.mean(0)], "vertices": int(len(Q)),
                    "span_m": round(float(np.linalg.norm(np.ptp(Q, 0))), 3)})
    sup.sort(key=lambda d: d["centre_m"][0])
    gaps = []
    for g in range(nlab):
        for h in range(g + 1, nlab):
            A, B = low[lab == g], low[lab == h]
            gaps.append(float(np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2).min()))
    res["supports"] = {"count": nlab, "groups": sup, "min_gap_m": round(min(gaps), 3) if gaps else None}
    if nlab < 2:
        fails.append(f"{o.name} supports {nlab}")

    # branches from the build record
    brs = info["pieces"][o.name]["branches"]
    blog = []
    for bi, br in enumerate(brs):
        C = np.array(br["centre_m"])
        R = np.array(br["radius_m"])
        lowp = float((C[:, 2] - R).min())
        highp = float((C[:, 2] + R).max())
        rec = {"kind": br["kind"], "length_m": br["length_m"], "lowest_surface_m": round(lowp, 4),
               "highest_surface_m": round(highp, 4), "tip_lowest_surface_m": round(float(C[-1, 2] - R[-1]), 4)}
        blog.append(rec)
        if br["kind"] == "fork" and lowp < -0.001:
            fails.append(f"{o.name} fork {bi} buried {lowp:.4f}")
        if br["kind"] == "fork" and lowp >= 0.015:
            fails.append(f"{o.name} fork {bi} floats {lowp:.4f}")
    res["branches"] = blog

    # shaft thickness in px
    sh = brs[0]
    C = np.array(sh["centre_m"])
    R = np.array(sh["radius_m"])
    avoid = []
    for br in brs[1:]:
        avoid.append(np.array(br["centre_m"])[0])
    for kn in sh["knots"]:
        avoid.append(C[min(int(round(kn["s"] * (len(C) - 1))), len(C) - 1)])
    px = {}
    for vname, dv in VIEWS.items():
        d = np.array(dv[:])
        q = (-dv).to_track_quat("-Z", "Y")
        right, upv = np.array((q @ Vector((1, 0, 0)))[:]), np.array((q @ Vector((0, 1, 0)))[:])
        vals = []
        for i in range(1, len(C) - 1):
            if any(np.linalg.norm(C[i] - a) < 0.04 for a in avoid):
                continue
            t = C[i + 1] - C[i - 1]
            ts = np.array([t @ right, t @ upv])
            ts /= max(np.linalg.norm(ts), 1e-9)
            nrm = ts[1] * right - ts[0] * upv
            span = []
            for off in np.arange(-2.0 * R[i], 2.0 * R[i] + 1e-9, 0.0005):
                p0 = C[i] + off * nrm + d * 2.0
                hit = bvh.ray_cast(Vector(p0), Vector(-d))
                if hit[0] is not None and np.linalg.norm(np.array(hit[0][:]) - C[i]) < 1.6 * R[i]:
                    span.append(off)
            if span:
                vals.append((max(span) - min(span) + 0.0005) * NAT)
        vals = np.array(vals)
        px[vname] = {"samples": int(len(vals)), "min": round(float(vals.min()), 2),
                     "median": round(float(np.median(vals)), 2), "max": round(float(vals.max()), 2)}
    res["shaft_px_at_112_5"] = px
    res["shaft_diameter_cm"] = {"start": round(float(2 * R[0]) * 100, 2), "end": round(float(2 * R[-1]) * 100, 2)}
    report["pieces"][o.name] = res
    print("CHECK", o.name, json.dumps(res))

report["total_triangles"] = total
if total >= 6000:
    fails.append(f"total triangles {total}")
report["result"] = "PASS" if not fails else "FAIL"
report["fails"] = fails
json.dump(report, open(REP, "w"), indent=1)
print("CHECK_RESULT", report["result"], fails)
sys.exit(1 if fails else 0)
