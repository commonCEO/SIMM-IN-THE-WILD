"""ENV-004 T005 cloth check (Fable). Imports T004 and T005 and measures the canvas on the re-imported meshes.

  blender -b --factory-startup --python-exit-code 1 -P check_t005_cloth.py -- <t004.glb> <t005.glb> <report.json>

Per tent (Blender Z-up metres after import):
  self       canvas self-intersection: triangle pairs that intersect and share no vertex (BVH overlap on the welded,
             triangulated canvas), by the kind of each triangle: roll (within 7.5 cm of the rolled right flap's
             axis, ties included), ground (ground sheet), back (back wall), flap (door flap), side (side canvas)
  clearance  canvas against poles and against vine: intersecting triangle pairs, and the smallest distance from a
             canvas vertex to the other part's surface and from its vertices to the canvas surface, with the number
             of canvas vertices closer than 5 mm
  contact    lowest canvas point near each front pole foot (within 0.25 m in x and y of the foot at (+-1.02, -0.94))
             and the hem's height along each side (vertices more than 0.85 m out, below 0.12 m), per 0.2 m of depth
  flap       the door flap's inner edge (the largest x of flap vertices per 5 cm of height, 0.15 to 1.20 m, above
             the lifted corner): its largest distance from the straight line between its ends there; the flap's depth relief per row (largest minus
             smallest y of its outer surface) at 25, 50 and 75 % of its height
  roof       per slope, faces between 0.15 and 1.30 m: the angle between each face's normal and the straight
             slope's normal (median, 90th and 99th percentile, area weighted)
Fails (exit 1) unless, for T005: the only self-intersections are roll/roll (the ties pressed into the roll, by
design) and no more of them than T004's; no canvas triangle intersects poles or vine; both front feet keep canvas
contact no higher than T004's plus 3 mm; bounds inside T004's.
"""
import bpy, bmesh, sys, json, math, hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
G4, G5, REP = argv
bpy.ops.wm.read_factory_settings(use_empty=True)
CZ, TPx, TPz, HPx, YC = 1.42762, 0.05457, 1.46107, 0.95, 0.80      # T004's frame numbers (build info paint_dims)
FEET = {"left": (-1.02, -0.94), "right": (1.02, -0.94)}


def x_at(z):
    q = min(1.0, max(0.0, (TPz - z) / TPz))
    return TPx + (HPx - TPx) * q


ROLL = []
for i in range(41):
    t = i / 40
    z = (CZ - 0.145) * (1 - t) + 0.07 * t
    ROLL.append((x_at(z) - 0.115 - 0.01 * math.sin(math.pi * t), -YC + 0.004 - 0.004 * math.sin(math.pi * t), z))
ROLL = np.array(ROLL)


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return {o.name.rsplit("_", 1)[1]: o for o in bpy.data.objects if o not in before and o.type == "MESH"}


def bm_of(o, weld):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    return bm


def kind(f):
    c = np.array(f.calc_center_median())
    n = f.normal
    if np.min(np.linalg.norm(ROLL - c, axis=1)) < 0.075 and c[1] < -0.70:
        return "roll"
    if c[2] < 0.015 and abs(n.z) > 0.6:
        return "ground"
    if c[1] > YC - 0.07 and abs(n.y) > 0.6:
        return "back"
    if c[1] < -YC - 0.002 and c[0] < 0.2:
        return "flap"
    return "side"


def measure(obs):
    r = {}
    cb = bm_of(obs["Canvas"], True)
    ct = BVHTree.FromBMesh(cb)
    vs = [set(v.index for v in f.verts) for f in cb.faces]
    pairs = [(i, j) for i, j in ct.overlap(ct) if i < j and not (vs[i] & vs[j])]
    kinds = {}
    for i, j in pairs:
        k = "/".join(sorted((kind(cb.faces[i]), kind(cb.faces[j]))))
        kinds[k] = kinds.get(k, 0) + 1
    r["self_intersections"] = {"pairs": len(pairs), "by_kind": kinds}
    cv = np.array([v.co for v in cb.verts])
    r["clearance"] = {}
    for part in ("Poles", "Vine"):
        ob = bm_of(obs[part], False)
        ot = BVHTree.FromBMesh(ob)
        hits = ct.overlap(ot)
        d1 = np.array([(v.co - ot.find_nearest(v.co)[0]).length for v in cb.verts])
        d2 = np.array([(v.co - ct.find_nearest(v.co)[0]).length for v in ob.verts])
        r["clearance"][part] = {"intersecting_pairs": len(hits), "min_canvas_vertex_to_part_m": round(float(d1.min()), 4),
                                "min_part_vertex_to_canvas_m": round(float(d2.min()), 4),
                                "canvas_vertices_within_5mm": int((d1 < 0.005).sum())}
        ob.free()
    r["contact"] = {}
    for name, (fx, fy) in FEET.items():
        sel = (np.abs(cv[:, 0] - fx) < 0.25) & (np.abs(cv[:, 1] - fy) < 0.25)
        r["contact"]["front_%s_foot_lowest_canvas_z_m" % name] = round(float(cv[sel, 2].min()), 4)
    for name, s in (("left", -1), ("right", 1)):
        sel = (s * cv[:, 0] > 0.85) & (cv[:, 2] < 0.12) & (cv[:, 1] < YC - 0.07)      # not the back wall
        bins = {}
        for x, y, z in cv[sel]:
            k = "%+.1f" % (math.floor(y / 0.2) * 0.2 + 0.1)
            bins[k] = min(bins.get(k, 9.0), z)
        r["contact"]["hem_%s_lowest_z_per_0.2m_depth" % name] = {k: round(float(v), 4) for k, v in sorted(bins.items())}
    # flap
    fl = [f for f in cb.faces if kind(f) == "flap"]
    fv = np.array(sorted({tuple(v.co) for f in fl for v in f.verts}))
    zb = np.floor(fv[:, 2] / 0.05).astype(int)
    edge = np.array([(fv[zb == k, 0].max(), (k + 0.5) * 0.05) for k in np.unique(zb) if 0.15 <= (k + 0.5) * 0.05 <= 1.20])
    a, b = edge[0], edge[-1]
    dirn = (b - a) / np.linalg.norm(b - a)
    dev = np.abs((edge - a) @ np.array([-dirn[1], dirn[0]]))
    out = np.array([tuple(v.co) for f in fl if f.normal.y < -0.3 for v in f.verts])
    ztop = fv[:, 2].max()
    rel = {}
    for share in (0.25, 0.50, 0.75):
        zc = ztop * (1 - share)
        row = out[np.abs(out[:, 2] - zc) < 0.03]
        rel["%d%%" % int(share * 100)] = round(float(row[:, 1].max() - row[:, 1].min()), 4) if len(row) else None
    r["flap"] = {"faces": len(fl), "inner_edge_max_deviation_from_straight_m": round(float(dev.max()), 4),
                 "inner_edge_x_top_bottom_m": [round(float(edge[-1][0]), 4), round(float(edge[0][0]), 4)],
                 "outer_surface_depth_relief_m": rel}
    # roof
    nt = Vector((TPz, 0, HPx - TPx)).normalized()                     # the straight slope's outward normal
    r["roof"] = {}
    for name, s in (("left", -1), ("right", 1)):
        fs = [f for f in cb.faces if kind(f) == "side" and s * f.calc_center_median().x > 0.1 and
              0.15 < f.calc_center_median().z < 1.30 and abs(f.calc_center_median().y) < YC - 0.02]
        nn = Vector((s * nt.x, 0, nt.z))
        ang, w = [], []
        for f in fs:
            n = f.normal if f.normal.dot(nn) > 0 else -f.normal
            ang.append(math.degrees(n.angle(nn)))
            w.append(f.calc_area())
        ang, w = np.array(ang), np.array(w)
        o = np.argsort(ang)
        cw = np.cumsum(w[o]) / w.sum()
        pct = lambda p: round(float(ang[o][np.searchsorted(cw, p)]), 1)
        r["roof"][name] = {"faces": len(fs), "normal_angle_deg_p50_p90_p99": [pct(0.5), pct(0.9), pct(0.99)]}
    pts = np.array([v.co for o in obs.values() for v in o.data.vertices])
    r["bounds"] = [pts.min(0).round(4).tolist(), pts.max(0).round(4).tolist()]
    cb.free()
    return r


R = {"glb_sha256": {k: hashlib.sha256(open(p, "rb").read()).hexdigest() for k, p in (("t004", G4), ("t005", G5))},
     "t004": measure(load(G4)), "t005": measure(load(G5))}
fails = []
s4, s5 = R["t004"]["self_intersections"], R["t005"]["self_intersections"]
if set(s5["by_kind"]) - {"roll/roll"} or s5["by_kind"].get("roll/roll", 0) > s4["by_kind"].get("roll/roll", 0):
    fails.append("canvas self-intersections other than T004's roll and ties: %s" % s5["by_kind"])
for part, c in R["t005"]["clearance"].items():
    if c["intersecting_pairs"]:
        fails.append("canvas intersects %s (%d pairs)" % (part, c["intersecting_pairs"]))
for k, v in R["t005"]["contact"].items():
    if k.startswith("front_") and v > R["t004"]["contact"][k] + 0.003:
        fails.append("%s %.4f above T004's %.4f" % (k, v, R["t004"]["contact"][k]))
b4, b5 = R["t004"]["bounds"], R["t005"]["bounds"]
if any(b5[0][i] < b4[0][i] - 1e-4 or b5[1][i] > b4[1][i] + 1e-4 for i in range(3)):
    fails.append("bounds outside T004's")
R["fails"] = fails
R["result"] = "PASS" if not fails else "FAIL"
json.dump(R, open(REP, "w"), indent=1)
print("CHECK_T005_CLOTH", R["result"], fails)
for k in ("self_intersections", "clearance", "flap", "roof"):
    print(k, json.dumps(R["t004"][k]), "|", json.dumps(R["t005"][k]))
sys.exit(1 if fails else 0)
