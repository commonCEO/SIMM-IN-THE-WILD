"""ENV-005 TIP-G001 checks and measurements (Fable). Reads the exported GLB twice: its raw JSON (forbidden content,
names) and a fresh Blender import (counts, bounds, pieces, and the tip measurements, made on the imported mesh by ray
casting, not taken from the build parameters).

  blender -b --factory-startup --python-exit-code 1 -P measure_tip_gate.py -- <glb> <build_info.json> <report.json>

Fails (exit 1) on: cameras, lights, animations, skins, images with external URIs, node names other than the root and
its one Branch mesh, a non-identity root, more than one connected piece, or a tip whose end cannot be found.

Per tip (paths P2, P3 and end direction t from the build info, shared by baseline and candidate):
  apex       where a ray from P3 - 6 cm t along +t leaves the surface (the actual end of the tip)
  radius_1cm, radius_2cm, radius_4cm  section radius 1, 2 and 4 cm back from the apex: 16 rays in the plane across t from a
             centre re-estimated twice from the hits; median hit distance
Between neighbouring tips of the same spray (in their left-to-right order):
  gap_3cm, gap_mid  clear air along the line between the two tips' centres 3 cm behind their apexes, and between
             their P2 points; 0 when the line never leaves the surface (the tips are joined there)
  valley_mid  depth of the groove between them at P2: how much lower the surface is midway between the two tips
             than on the lower of their two crests, measured down the spray's normal; "open" when the ray midway
             meets no surface within 0.6 m (a clear gap right through)
"""
import bpy, sys, json, struct, hashlib, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, INFO, REP = argv[0], argv[1], argv[2]
info = json.load(open(INFO))
fails = []
raw = open(GLB, "rb").read()
sha = hashlib.sha256(raw).hexdigest()
clen = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + clen])
for k in ("cameras", "animations", "skins"):
    if gj.get(k):
        fails.append(f"GLB has {k}")
if any(n.get("extensions", {}).get("KHR_lights_punctual") for n in gj.get("nodes", [])):
    fails.append("GLB has lights")
if any("uri" in im for im in gj.get("images", [])):
    fails.append("GLB references external images")
names = [n.get("name") for n in gj.get("nodes", [])]
root = f"ENV005_TipGate_G001_{info['variant'].capitalize()}"
if sorted(names) != sorted([root, root + "_Branch"]):
    fails.append(f"node names {names}")
rn = [n for n in gj["nodes"] if n.get("name") == root]
if rn and any(k in rn[0] for k in ("translation", "rotation", "scale", "matrix")):
    fails.append("root is not identity")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
obs = [o for o in bpy.data.objects if o.type == "MESH"]
ob = obs[0]
me = ob.data
M = ob.matrix_world
V = [M @ v.co for v in me.vertices]
T = []
for p in me.polygons:
    vs = list(p.vertices)
    for i in range(1, len(vs) - 1):
        T.append((vs[0], vs[i], vs[i + 1]))
bvh = BVHTree.FromPolygons(V, T)
arr = np.array([v[:] for v in V])

# connected pieces, with vertices welded by position (the importer splits them at smooth-normal seams)
key = {}
wid = [key.setdefault(tuple(np.round(np.array(v[:]), 5)), len(key)) for v in V]
par = list(range(len(key)))


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for a, b, c in T:
    ra = find(wid[a])
    for v in (b, c):
        rv = find(wid[v])
        if rv != ra:
            par[rv] = ra
pieces = len({find(wid[v]) for t in T for v in t})
if pieces != 1:
    fails.append(f"{pieces} connected pieces")


def first_hit(o, d, maxd=1.0):
    loc, nrm, idx, dist = bvh.ray_cast(o, d, maxd)
    return (loc, dist) if loc is not None else (None, None)


def perp_basis(t):
    a = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    u = t.cross(a).normalized()
    return u, t.cross(u).normalized()


def section(c, t):
    u, w = perp_basis(t)
    for _ in range(3):
        hits = []
        for k in range(16):
            ang = 2 * math.pi * k / 16
            d = (u * math.cos(ang) + w * math.sin(ang)).normalized()
            loc, dist = first_hit(c, d, 0.3)
            if loc is not None:
                hits.append(loc)
        if len(hits) < 10:
            return None, c
        cen = sum(hits, Vector()) / len(hits)
        c = c + (cen - c) - t * (cen - c).dot(t)        # move the centre within the section plane only
    r = sorted((h - c).length for h in hits)
    return r[len(r) // 2], c


lobes = info["lobes"]
tips = []
for l in lobes:
    P2, P3, t = Vector(l["P2"]), Vector(l["P3"]), Vector(l["end_dir"]).normalized()
    start = P3 - t * 0.06
    loc, dist = first_hit(start, t, 0.5)
    if loc is None:
        fails.append(f"no apex for spray {l['spray']} tip {l['tip']}")
        tips.append(None)
        continue
    rec = {"spray": l["spray"], "tip": l["tip"], "apex": [round(c, 4) for c in loc],
           "apex_past_P3_m": round(dist - 0.06, 4)}
    for back in (0.01, 0.02, 0.04):
        r, c = section(loc - t * back, t)
        rec[f"radius_{int(back * 100)}cm"] = None if r is None else round(r, 4)
    r3, c3 = section(loc - t * 0.03, t)
    rec["_c3"] = c3
    rec["_P2"] = P2
    tips.append(rec)


def gap(a, b):
    d = b - a
    L = d.length
    d.normalize()
    loc, d1 = first_hit(a, d, L)
    if loc is None:
        return 0.0                                   # never leaves the surface: joined
    loc2, d2 = first_hit(loc + d * 1e-4, d, L)
    if loc2 is None or d1 + d2 > L:
        return round(L - d1, 4)                      # left one tip and did not reach the other's surface on the line
    return round(d2, 4)


pairs = []
for sp in sorted({l["spray"] for l in lobes}):
    nrm = Vector(info["bough"]["spray_normals_mid"][sp]).normalized()
    st = [x for x in tips if x and x["spray"] == sp]
    st.sort(key=lambda x: x["tip"])
    for a, b in zip(st, st[1:]):
        g3 = gap(a["_c3"], b["_c3"])
        gm = gap(a["_P2"], b["_P2"])
        m = (a["_P2"] + b["_P2"]) / 2
        _, dm = first_hit(m + nrm * 0.3, -nrm, 0.9)
        _, da = first_hit(a["_P2"] + nrm * 0.3, -nrm, 0.9)
        _, db = first_hit(b["_P2"] + nrm * 0.3, -nrm, 0.9)
        if dm is None:
            valley = "open"
        elif da is None or db is None:
            valley = None
        else:
            valley = round(dm - max(da, db), 4)
        pairs.append({"spray": sp, "tips": [a["tip"], b["tip"]], "gap_3cm": g3, "gap_mid": gm, "valley_mid": valley})
for x in tips:
    if x:
        for k in ("_c3", "_P2"):
            x.pop(k)

rad1 = [x["radius_1cm"] for x in tips if x and x["radius_1cm"]]
rad2 = [x["radius_2cm"] for x in tips if x and x["radius_2cm"]]
rad4 = [x["radius_4cm"] for x in tips if x and x["radius_4cm"]]
vals = [p["valley_mid"] for p in pairs if isinstance(p["valley_mid"], float)]
q = lambda a: [round(float(np.percentile(a, p)), 4) for p in (0, 50, 100)] if a else None
tri = len(T)
rep = {"glb": GLB.split("/")[-1], "sha256": sha, "bytes": len(raw), "variant": info["variant"], "tris": tri,
       "verts": len(V), "pieces": pieces,
       "bounds_blender": {"min": arr.min(0).round(4).tolist(), "max": arr.max(0).round(4).tolist(),
                          "size": (arr.max(0) - arr.min(0)).round(4).tolist()},
       "bounds_godot_xyz": {"min": [round(arr[:, 0].min(), 4), round(arr[:, 2].min(), 4), round(-arr[:, 1].max(), 4)],
                            "max": [round(arr[:, 0].max(), 4), round(arr[:, 2].max(), 4), round(-arr[:, 1].min(), 4)]},
       "summary": {"radius_1cm_min_med_max": q(rad1), "radius_2cm_min_med_max": q(rad2), "radius_4cm_min_med_max": q(rad4),
                   "gap_3cm_min_med_max": q([p["gap_3cm"] for p in pairs]),
                   "gap_mid_min_med_max": q([p["gap_mid"] for p in pairs]),
                   "valley_mid_min_med_max": q(vals), "valleys_open": sum(p["valley_mid"] == "open" for p in pairs),
                   "pairs": len(pairs)},
       "tips": tips, "pairs": pairs, "fails": fails}
json.dump(rep, open(REP, "w"), indent=1)
print("MEASURE", json.dumps(rep["summary"]), "tris", tri, "pieces", pieces, "fails", fails)
sys.exit(1 if fails else 0)
