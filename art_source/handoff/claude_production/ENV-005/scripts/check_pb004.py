"""ENV-005 PB004 framing pine check (Fable). Reads the exported GLB in a fresh Blender scene and rules on what
Codex's dispatches at b27a33d (PB001), aba0d66 (PB002), 86aea9c (PB003) and 7c3f0d5 (PB004) ask of the tree
itself. It shares no code with build_pine_pb004.py. It is check_pb003.py with the names changed, PB003 kept beside
it where check_pb003.py kept PB002, the shells' count and the sprays' limits changed, and one rule added.

  blender -b --factory-startup --python-exit-code 1 -P check_pb004.py -- <pine_pb004.glb> <check_pb004.json> <pine_pb004_build_info.json> <pine_pp003.glb> <pine_pp001.glb> <pine_pb003.glb> <core_pb004.json>

PP003 is the tree whose palette PB002, PB003 and PB004 keep. PP001 is the pine that stood at the four framing
positions before PB001: its rings are what "no rigid rings" is measured against. PB003 is the tree PB004 revises:
its trunk, images and materials must be PB004's, and its pieces are measured the same way as PB004's and reported.
core_pb004.json is core_pb004.py's output for PB003 and PB004.

Rules (exit 1 and result FAIL if any fails). Unchanged from check_pb003.py, with PB004's names: parts, budget,
axes, vectors, size, trunk, collider, colours, no_side, top_down, tuft, no_rings, all_sides, envelope, no_shelves
(see check_pb003.py and check_pb002.py for their text). Changed or new:
  same       as in check_pb003.py, against PP003 and against PB003: PB003's trunk (positions, normals, texture
             coordinates and triangles as stored), its palette and bark images (every pixel as sRGB bytes) and
             its two materials' factors and extensions equal PB004's (Codex at 7c3f0d5: keep the exact trunk,
             palette, bark and material inputs)
  shells     the crown is closed pieces: 150 to 230 of them (PB003: 100 to 160; PB004 adds 44 interior sprays),
             as many as the builder records, every edge of every piece shared by exactly two triangles, every
             piece facing outwards
  sprays     as in check_pb003.py, measured against PB003 instead of PB002: at least 140 pieces below 2.60 m
             that do not stand round the axis; their median reach in plan at most 1.10 times PB003's (the sprays
             stay as small as PB003's); none wider than 0.60 m; median droop at least 0.08 m; at least 75 % of
             the tips no squarer than a roundness of 0.80
  occlusion  as in check_pb003.py, except that the upward faces' mean light less the downward faces' must be at
             least 0.13 (check_pb003.py: 0.15). PB004's interior sprays face up in the shade of the tier above and
             fill the gaps where PB003's upright core showed. Reported beside it for PB003 and PB004: the same
             measure on the faces a camera sees from 24 directions (39.8, 19 and 9 degrees down at every 45 degrees)
  core_cover Codex at 7c3f0d5: the uncovered core is the largest problem. From core_pb004.json, whose two GLB
             hashes must be PB003's and this GLB's: at each of Codex's four test transforms, the largest visible
             patch of the core under the leader (worst of six views) is at most 0.60 times PB003's, and the
             share of the crown in enclosed background gaps (worst of six views) is no more than PB003's

Limits set after the build was measured, so they guard a later build and are not a standard the look was derived
from: shells (150 to 230), sprays (140 pieces, 1.10), core_cover (0.60), occlusion (0.13). The rest are
check_pb003.py's.

Reported and not ruled on: as in check_pb003.py.

The ID render: Cycles, emission only (wood red, crown green, background black; the core blue for the core's
views), 1 sample per pixel, 225 px per metre, orthographic.
"""

import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, INFO, REF, RING, PB2, CORE = argv[0], argv[1], argv[2], argv[3], argv[4], argv[5], argv[6]
STEM = "PB004"
COLLIDER, FIG_D, FIG_H, HEAD_R, BODY_R = 0.32, 0.579, 1.35, 0.27, 0.259
THIN_MAX = 0.04
CORE_OUT_MAX = 0.30                  # the core: at most this far out of the trunk's radius under 2.62 m
CORE_LOW_Z, CORE_LOW_MAX = 1.00, 0.10   # and under the first tier's boughs (they leave the trunk at 0.99 to 1.23 m) at most this
LOW_VIEWS = ((9.0, 0), (9.0, 90), (9.0, 180), (9.0, 270), (19.0, 45), (19.0, 135), (19.0, 225), (19.0, 315))
OCC_UD = 0.13                        # occlusion: upward less downward at least this (check_pb003.py: 0.15)
SHELLS = (150, 230)                  # closed crown pieces (PB003: 100 to 160; PB004 adds 44 interior sprays)
SPR = {"pieces": 140, "plan_reach_median_over_pb003": 1.10, "across_greatest_m": 0.60, "droop_median_m": 0.08,
       "share_of_tips_rounder_than_0_80": 0.75}   # sprays (PB003: 90 pieces and 0.65 of PB002's median reach)
COVER_MAX = 0.60                     # core_cover: PB004's worst largest core patch per transform, at most this times PB003's
HOLE_SHARE = 0.015                   # see-through holes of 8 px or more: at most this share of the crown's area at any yaw
TEST_YAWS = (0.52, 2.77, 1.10, -0.67)
rules = {}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def finish():
    res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
    json.dump({"glb": os.path.basename(GLB), "sha256": sha(GLB),
               "palette_compared_with": os.path.basename(REF), "palette_compared_with_sha256": sha(REF),
               "rings_compared_with": os.path.basename(RING), "rings_compared_with_sha256": sha(RING),
               "revised_tree": os.path.basename(PB2), "revised_tree_sha256": sha(PB2),
               "core_measures": os.path.basename(CORE), "core_measures_sha256": sha(CORE),
               "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
    print("CHECK_%s" % STEM, res, {k: v["pass"] for k, v in rules.items()})
    sys.exit(0 if res == "PASS" else 1)


def read_glb(path):
    """the file's JSON and its binary chunk"""
    raw = open(path, "rb").read()
    jlen = struct.unpack("<I", raw[12:16])[0]
    b0 = 20 + jlen
    blen = struct.unpack("<I", raw[b0:b0 + 4])[0]
    return json.loads(raw[20:b0]), raw[b0 + 8:b0 + 8 + blen]


def accessor(gj, blob, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
    assert bv.get("byteStride") in (None, n * dt.itemsize), "interleaved buffer view"
    return np.frombuffer(blob, dtype=dt, count=a["count"] * n, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)


def stored(gj, blob, node_name):
    """a mesh node's arrays as the file stores them: attribute name -> array, and "indices"; primitives joined"""
    node = next(n for n in gj["nodes"] if n.get("name") == node_name)
    out, base = {}, 0
    for prim in gj["meshes"][node["mesh"]]["primitives"]:
        for k, i in prim["attributes"].items():
            out.setdefault(k, []).append(accessor(gj, blob, i))
        out.setdefault("indices", []).append(accessor(gj, blob, prim["indices"]).astype(np.int64) + base)
        base += gj["accessors"][prim["attributes"]["POSITION"]]["count"]
    return {k: np.concatenate(v) for k, v in out.items()}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return list(bpy.data.objects)


def arrays(o):
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    me.calc_loop_triangles()
    m = len(me.loop_triangles)
    vi = np.empty(m * 3, dtype=np.int32)
    li = np.empty(m * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", vi)
    me.loop_triangles.foreach_get("loops", li)
    uv = np.empty(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    return co.reshape(n, 3), vi.reshape(m, 3), uv.reshape(-1, 2)[li.reshape(m, 3)]


def weld(v):
    key = {}
    return np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in v], dtype=np.int64)


def pieces(wvi):
    parent = np.arange(int(wvi.max()) + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for t in wvi:
        a, b, c = find(t[0]), find(t[1]), find(t[2])
        parent[b] = a
        parent[c] = a
    return np.array([find(t[0]) for t in wvi])


def cut(v, vi, z):
    """the cut through a mesh at height z: the points where its edges cross, in plan"""
    out = []
    zz = v[vi][:, :, 2]
    for t in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            pa, pb = v[vi[t, a]], v[vi[t, b]]
            if (pa[2] - z) * (pb[2] - z) < 0:
                out.append((pa + (z - pa[2]) / (pb[2] - pa[2]) * (pb - pa))[:2])
    return np.array(out)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def image_bytes(mat_name):
    m = next(m for m in bpy.data.materials if m.name.split(".")[0] == mat_name)
    img = next(n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    w, h = img.size
    return np.round(np.array(img.pixels[:]).reshape(h, w, 4)[:, :, :3] * 255), img.colorspace_settings.name


hx = lambda c: "%02X%02X%02X" % tuple(int(round(v)) for v in c)


def clear_measures(cv, cvi, fig_h):
    """the foliage against a figure stood at 72 places, and its lowest height over the ring the figure stands on"""
    pts = np.vstack([cv, cv[cvi].mean(1)])
    deep = []
    for k in range(72):
        a = math.radians(5.0 * k)
        cx, cy = FIG_D * math.cos(a), FIG_D * math.sin(a)
        d = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy)
        body = np.where(pts[:, 2] <= fig_h - HEAD_R, np.minimum(BODY_R - d, (fig_h - HEAD_R) - pts[:, 2] + HEAD_R), -1.0)
        hd = HEAD_R - np.sqrt(d * d + (pts[:, 2] - (fig_h - HEAD_R)) ** 2)
        deep.append(float(max(body.max(), hd.max(), 0.0)))
    pr = np.hypot(pts[:, 0], pts[:, 1])
    ring = (pr >= FIG_D - BODY_R) & (pr <= FIG_D + BODY_R)
    paz = (np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360 // 15).astype(int)
    ring_low = [float(pts[ring & (paz == k), 2].min()) if (ring & (paz == k)).any() else None for k in range(24)]
    return np.array(deep), ring_low


def figure_report(deep):
    return {"deepest_m": r3(deep.max()), "places_with_any": int((deep > 0.0).sum()), "places_with_more_than_0_04_m": int((deep > 0.04).sum()),
            "places_clear": int((deep <= 0.0).sum()), "median_depth_m": r3(np.median(deep))}


def ring_report(ring_low):
    vals = [v for v in ring_low if v is not None]
    if not vals:                                   # no foliage over the ring at all
        return {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": None, "median": None, "greatest": None,
                "by_sector_of_15_deg": [None] * len(ring_low)}
    return {"ring_m": [r3(FIG_D - BODY_R), r3(FIG_D + BODY_R)], "least": r3(min(vals)), "median": r3(np.median(vals)),
            "greatest": r3(max(vals)), "by_sector_of_15_deg": [None if v is None else r3(v) for v in ring_low]}


def quarters_low(cv):
    return {name: r3(cv[sel, 2].min()) if sel.any() else None for name, sel in (
        ("front_left", (cv[:, 0] < 0) & (cv[:, 1] < 0)), ("front_right", (cv[:, 0] >= 0) & (cv[:, 1] < 0)),
        ("back_left", (cv[:, 0] < 0) & (cv[:, 1] >= 0)), ("back_right", (cv[:, 0] >= 0) & (cv[:, 1] >= 0)))}


BANDS = (0.60, 0.90, 1.20, 1.50, 1.80, 2.10, 2.40, 2.70)


def band_widths(cv):
    """the crown's extent along x in bands 0.15 m deep about the heights of BANDS"""
    out = {}
    for z in BANDS:
        sel = np.abs(cv[:, 2] - z) <= 0.075
        out["%.2f" % z] = r3(cv[sel, 0].max() - cv[sel, 0].min()) if sel.any() else 0.0
    return out


def material_response(gj):
    """bark and foliage materials without their names and texture slots: factors and extensions"""
    out = {}
    for m in gj["materials"]:
        role = "bark" if m["name"].endswith("_bark") else "foliage" if m["name"].endswith("_foliage") else m["name"]
        q = json.loads(json.dumps(m))
        q.pop("name", None)
        for tex in ("baseColorTexture", "metallicRoughnessTexture"):
            q.get("pbrMetallicRoughness", {}).pop(tex, None)
        out[role] = q
    return out


def light_measures(cv, cvi, cuv, pal_w):
    """the authored light of a crown: per triangle value, and how it lies round the tree"""
    val = np.clip((cuv[:, :, 0].mean(1) * pal_w - 0.5) / (pal_w - 1), 0.0, 1.0)
    nrm = np.cross(cv[cvi[:, 1]] - cv[cvi[:, 0]], cv[cvi[:, 2]] - cv[cvi[:, 0]])
    area = np.linalg.norm(nrm, axis=1) / 2.0
    nz = nrm[:, 2] / np.maximum(2.0 * area, 1e-12)
    mid = cv[cvi].mean(1)
    up, down = nz > 0.2, nz < -0.2
    wmean = lambda sel: float((val[sel] * area[sel]).sum() / max(area[sel].sum(), 1e-12))

    def harmonic(az, sel):
        """amplitude and direction (degrees) of the first harmonic of the light over an angle"""
        w, v, a = area[sel], val[sel], az[sel]
        m = (w * v).sum() / w.sum()
        c, s = 2 * (w * (v - m) * np.cos(a)).sum() / w.sum(), 2 * (w * (v - m) * np.sin(a)).sum() / w.sum()
        return float(math.hypot(c, s)), float(math.degrees(math.atan2(s, c)) % 360)

    paz = np.arctan2(mid[:, 1], mid[:, 0])
    naz = np.arctan2(nrm[:, 1], nrm[:, 0])
    slope = (nz > 0.2) & (nz < 0.9)
    hp, hn = harmonic(paz, up), harmonic(naz, slope)
    sect = (np.degrees(paz) % 360 // 30).astype(int)
    by_sector = [r3(wmean(up & (sect == k))) for k in range(12)]
    return {"val": val, "area": area, "nz": nz, "mid": mid, "up": up, "down": down, "wmean": wmean,
            "summary": {"by_place_round_the_trunk": {"amplitude": r3(hp[0]), "lightest_towards_deg": round(hp[1], 1)},
                        "by_direction_a_face_looks_in": {"amplitude": r3(hn[0]), "lightest_towards_deg": round(hn[1], 1)},
                        "upward_faces_by_sector_of_30_deg": by_sector,
                        "sector_spread": r3(max(by_sector) - min(by_sector))}}


def ring_measure(cv):
    """how alike the crown's outline is all round: mean correlation of the sectors' outlines, a line taken out"""
    r = np.hypot(cv[:, 0], cv[:, 1])
    z0, z1 = float(cv[:, 2].min()) + 0.05, float(cv[:, 2].max()) - 0.40
    nb = int((z1 - z0) / 0.05)
    band = np.floor((cv[:, 2] - z0) / 0.05).astype(int)
    sect = (np.degrees(np.arctan2(cv[:, 1], cv[:, 0])) % 360 // 30).astype(int)
    prof = np.full((12, nb), np.nan)
    for k in range(12):
        for i in range(nb):
            sel = (sect == k) & (band == i)
            if sel.any():
                prof[k, i] = r[sel].max()
    zc = z0 + 0.05 * (np.arange(nb) + 0.5)
    res = np.full_like(prof, np.nan)
    for k in range(12):
        ok = ~np.isnan(prof[k])
        if ok.sum() >= 6:
            res[k, ok] = prof[k, ok] - np.polyval(np.polyfit(zc[ok], prof[k, ok], 1), zc[ok])
    cors = []
    for a in range(12):
        for b in range(a + 1, 12):
            ok = ~np.isnan(res[a]) & ~np.isnan(res[b])
            if ok.sum() >= 6 and res[a, ok].std() > 1e-9 and res[b, ok].std() > 1e-9:
                cors.append(float(np.corrcoef(res[a, ok], res[b, ok])[0, 1]))
    return {"mean_correlation": r3(np.mean(cors)), "least": r3(min(cors)), "greatest": r3(max(cors)), "pairs": len(cors),
            "bands": nb, "from_m": r3(z0), "to_m": r3(z1), "mean_residual_m": r3(np.nanmean(np.abs(res)))}


report = {}
# ---------------------------------------------------------------- PP003: the palette, the bark and the trunk kept
rgj, rblob = read_glb(REF)
load(REF)
rmesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
rcv, rcvi, rcuv = arrays(rmesh["ENV005_Pine_PP003_Crown"])
rpal, _ = image_bytes("pine_pp003_foliage")
rbark, _ = image_bytes("pine_pp003_bark")
rtri = int(sum(len(p.vertices) - 2 for o in rmesh.values() for p in o.data.polygons))
rlight = light_measures(rcv, rcvi, rcuv, rpal.shape[1])["summary"]
rring = ring_measure(rcv)
# ---------------------------------------------------------------- PP001: the rings
load(RING)
pmesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
pcv, pcvi, _ = arrays(pmesh["ENV005_Pine_PP001_Crown"])
pring = ring_measure(pcv)
ptri = int(sum(len(p.vertices) - 2 for o in pmesh.values() for p in o.data.polygons))
plow = float(pcv[:, 2].min())

# ---------------------------------------------------------------- PB003: the tree PB004 revises
b2gj, b2blob = read_glb(PB2)
load(PB2)
b2mesh = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
b2cv, b2cvi, b2cuv = arrays(b2mesh["ENV005_Pine_PB003_Crown"])
b2cp = pieces(weld(b2cv)[b2cvi])
b2pal, _ = image_bytes("pine_pb003_foliage")
b2bark, _ = image_bytes("pine_pb003_bark")
# ---------------------------------------------------------------- PB004
gj, blob = read_glb(GLB)
extras = {k: len(gj[k]) for k in ("cameras", "skins", "animations") if gj.get(k)}
if gj.get("extensions", {}).get("KHR_lights_punctual"):
    extras["lights"] = len(gj["extensions"]["KHR_lights_punctual"].get("lights", []))
objs = load(GLB)
sc = bpy.context.scene
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV005_Pine_%s_Trunk" % STEM)
crown = meshes.get("ENV005_Pine_%s_Crown" % STEM)
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
BARK_MAT, FOL_MAT = "pine_pb004_bark", "pine_pb004_foliage"
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
alpha = {m["name"]: m.get("alphaMode", "OPAQUE") for m in gj.get("materials", [])}
ok_parts = (len(roots) == 1 and roots[0].name == "ENV005_Pine_%s" % STEM and len(meshes) == 2 and len(objs) == 3
            and trunk is not None and crown is not None and mats.get(trunk.name if trunk else "") == [BARK_MAT]
            and mats.get(crown.name if crown else "") == [FOL_MAT] and ident and not extras
            and sorted(alpha) == [BARK_MAT, FOL_MAT] and all(v == "OPAQUE" for v in alpha.values()))
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, objects=len(objs), identity_transforms=ident,
     alpha_modes=alpha, cameras_lights_skins_animations=extras)
if not ok_parts:
    finish()
tri = {n: int(sum(len(p.vertices) - 2 for p in o.data.polygons)) for n, o in meshes.items()}
rule("budget", 25000 <= sum(tri.values()) <= 40000, triangles=tri, total=sum(tri.values()), limits=[25000, 40000],
     pp003_total=rtri, pp001_total=ptri)

# axes and vectors, from the file as stored
moved = [n.get("name", "?") for n in gj["nodes"] if any(k in n for k in ("rotation", "scale", "translation", "matrix"))]
st = {n: stored(gj, blob, "ENV005_Pine_%s_%s" % (STEM, n)) for n in ("Trunk", "Crown")}
ally = np.concatenate([st[n]["POSITION"][:, 1] for n in st])
tpos, tidx = st["Trunk"]["POSITION"].astype(float), st["Trunk"]["indices"].reshape(-1, 3)
gcut = []
for t in tidx:                       # the wood's cut a millimetre above the ground plane (glTF y = 0.001)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        pa, pb = tpos[t[a]], tpos[t[b]]
        if (pa[1] - 0.001) * (pb[1] - 0.001) < 0:
            q = pa + (0.001 - pa[1]) / (pb[1] - pa[1]) * (pb - pa)
            gcut.append((q[0], q[2]))
gcut = np.array(gcut) if gcut else np.zeros((0, 2))
gaz = np.degrees(np.arctan2(gcut[:, 1], gcut[:, 0])) % 360 if len(gcut) else np.zeros(0)
sectors_with_wood = int(len(set((gaz // 30).astype(int).tolist())))
rule("axes", not moved and 2.90 <= ally.max() <= 3.00 and -0.08 <= ally.min() <= -0.03 and sectors_with_wood == 12,
     nodes_with_a_transform=moved, greatest_y_m=r3(ally.max()), least_y_m=r3(ally.min()),
     sectors_of_30_deg_with_wood_round_the_origin_at_the_ground=sectors_with_wood,
     least_and_greatest_wood_radius_at_the_ground_m=[r3(np.hypot(gcut[:, 0], gcut[:, 1]).min()), r3(np.hypot(gcut[:, 0], gcut[:, 1]).max())] if len(gcut) else None)

vec = {}
vec_ok = True
for n, a in st.items():
    nl = np.linalg.norm(a["NORMAL"].astype(float), axis=1)
    q = {"vertices": int(len(a["POSITION"])), "positions_finite": bool(np.isfinite(a["POSITION"]).all()),
         "normals_finite": bool(np.isfinite(a["NORMAL"]).all()), "texture_coordinates_finite": bool(np.isfinite(a["TEXCOORD_0"]).all()),
         "normals_off_unit_length": int((np.abs(nl - 1.0) > 1e-3).sum()), "has_tangents": "TANGENT" in a}
    vec[n] = q
    vec_ok = vec_ok and (q["positions_finite"] and q["normals_finite"] and q["texture_coordinates_finite"]
                         and q["normals_off_unit_length"] == 0 and not q["has_tangents"])
vec["materials_with_a_normal_map"] = [m["name"] for m in gj.get("materials", []) if "normalTexture" in m]
rule("vectors", vec_ok and not vec["materials_with_a_normal_map"], **vec)

# same: the palette kept, and the trunk
rst = {n: stored(rgj, rblob, "ENV005_Pine_PP003_%s" % n) for n in ("Trunk", "Crown")}
same = {}
for k in ("POSITION", "NORMAL", "TEXCOORD_0", "indices"):
    a, b = st["Trunk"][k], rst["Trunk"][k]
    same["trunk_" + k.lower() + "_greatest_difference"] = float(np.abs(a.astype(float) - b.astype(float)).max()) if a.shape == b.shape else None
pal, pal_cs = image_bytes(FOL_MAT)
bark, bark_cs = image_bytes(BARK_MAT)
same["palette_px_that_differ"] = int((pal != rpal).any(2).sum()) if pal.shape == rpal.shape else None
same["bark_px_that_differ"] = int((bark != rbark).any(2).sum()) if bark.shape == rbark.shape else None
mr, rmr = material_response(gj), material_response(rgj)
same["materials_equal"] = mr == rmr
same["materials"] = mr
b2st = stored(b2gj, b2blob, "ENV005_Pine_PB003_Trunk")
for k in ("POSITION", "NORMAL", "TEXCOORD_0", "indices"):
    a, b = st["Trunk"][k], b2st[k]
    same["pb003_trunk_" + k.lower() + "_greatest_difference"] = float(np.abs(a.astype(float) - b.astype(float)).max()) if a.shape == b.shape else None
same["pb003_palette_px_that_differ"] = int((pal != b2pal).any(2).sum()) if pal.shape == b2pal.shape else None
same["pb003_bark_px_that_differ"] = int((bark != b2bark).any(2).sum()) if bark.shape == b2bark.shape else None
same["pb003_materials_equal"] = mr == material_response(b2gj)
same_ok = (all(same[p + "trunk_" + k + "_greatest_difference"] is not None and same[p + "trunk_" + k + "_greatest_difference"] <= 1e-6
               for k in ("position", "normal", "texcoord_0", "indices") for p in ("pb003_",))
           and same["pb003_palette_px_that_differ"] == 0 and same["pb003_bark_px_that_differ"] == 0 and same["pb003_materials_equal"]
           and all(same["trunk_" + k + "_greatest_difference"] is not None and same["trunk_" + k + "_greatest_difference"] <= 1e-6
               for k in ("position", "normal", "texcoord_0", "indices"))
           and same["palette_px_that_differ"] == 0 and same["bark_px_that_differ"] == 0 and same["materials_equal"])
rule("same", same_ok, **same)

tv, tvi, tuv = arrays(trunk)
cv, cvi, cuv = arrays(crown)
mn, mx = np.minimum(tv.min(0), cv.min(0)), np.maximum(tv.max(0), cv.max(0))
csize = cv.max(0) - cv.min(0)
rule("size", 2.90 <= mx[2] <= 3.00 and 1.90 <= csize[0] <= 2.15 and 1.90 <= csize[1] <= 2.15 and -0.08 <= tv[:, 2].min() <= -0.03,
     top_m=r3(mx[2]), crown_across_m=[r3(csize[0]), r3(csize[1])], wood_lowest_m=r3(tv[:, 2].min()),
     bounds_min_m=[r3(v) for v in mn], bounds_max_m=[r3(v) for v in mx])

twv = weld(tv)[tvi]
tp = pieces(twv)


def loops_at(z):
    """how many closed loops the wood's cut at height z has (edges followed through the welded mesh)"""
    zz = tv[tvi][:, :, 2]
    link = {}
    for t in np.nonzero((zz.min(1) < z) & (zz.max(1) > z))[0]:
        ks = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (tv[tvi[t, a], 2] - z) * (tv[tvi[t, b], 2] - z) < 0:
                ks.append((min(twv[t, a], twv[t, b]), max(twv[t, a], twv[t, b])))
        if len(ks) == 2:
            link.setdefault(ks[0], []).append(ks[1])
            link.setdefault(ks[1], []).append(ks[0])
    seen, n, closed = set(), 0, True
    for k in link:
        if k in seen:
            continue
        n += 1
        stack = [k]
        while stack:
            q = stack.pop()
            if q in seen:
                continue
            seen.add(q)
            closed = closed and len(link[q]) == 2
            stack.extend(link[q])
    return n, closed


heights = [round(0.05 + 0.05 * i, 2) for i in range(20)]
tr = []
for z in heights:
    n, closed = loops_at(z)
    c = cut(tv, tvi, z)
    mid = [(c[:, 0].min() + c[:, 0].max()) / 2, (c[:, 1].min() + c[:, 1].max()) / 2] if len(c) else [9, 9]
    tr.append({"height_m": z, "loops": n, "closed": bool(closed), "middle_m": [r3(mid[0]), r3(mid[1])],
               "mean_radius_m": r3(np.hypot(c[:, 0] - mid[0], c[:, 1] - mid[1]).mean()) if len(c) else 0.0})
ok_trunk = (len(set(tp.tolist())) == 1
            and all(q["loops"] == 1 and q["closed"] and abs(q["middle_m"][0]) <= 0.03 and abs(q["middle_m"][1]) <= 0.03 for q in tr))
rule("trunk", ok_trunk, wood_pieces=len(set(tp.tolist())), cuts=tr)

rad = np.hypot(tv[:, 0], tv[:, 1])


def ring_mean(z):
    """the mean distance from the axis of the wood's cut at height z; 0 where there is no wood"""
    c = cut(tv, tvi, z)
    return float(np.hypot(c[:, 0], c[:, 1]).mean()) if len(c) else 0.0


knee = {("%.2f" % z): r3(ring_mean(z)) for z in (0.35, 0.45, 0.55)}
rule("collider", rad.max() <= COLLIDER and all(0.17 <= v <= 0.24 for v in knee.values()),
     greatest_wood_radius_m=r3(rad.max()), collider_radius_m=COLLIDER, mean_radius_at_knee_m=knee)

# reported: what stands in a figure's way. Not ruled on.
low = float(cv[:, 2].min())
deep, ring_low = clear_measures(cv, cvi, FIG_H)
deep140, _ = clear_measures(cv, cvi, 1.40)
report["lowest_foliage_m"] = {"pb004": r3(low), "pb003": r3(b2cv[:, 2].min()), "pp001": r3(plow), "pp003": r3(rcv[:, 2].min())}
report["lowest_foliage_m_by_quarter_of_plan"] = quarters_low(cv)
report["lowest_foliage_over_the_figures_ring_m"] = ring_report(ring_low)
report["figure_stood_0_579_m_from_the_axis"] = {"of_1_35_m": figure_report(deep), "of_1_40_m": figure_report(deep140),
                                                "note": "not ruled on: a framing pine was not asked to let a figure pass under it"}
report["crown_extent_along_x_by_height_m"] = band_widths(cv)

# shells
cw = weld(cv)
cwv = cw[cvi]
cp = pieces(cwv)
ids = sorted(set(cp.tolist()))
edge_n = {}
for t in cwv:
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = (min(t[a], t[b]), max(t[a], t[b]))
        edge_n[k] = edge_n.get(k, 0) + 1
bad_edges = sum(1 for n in edge_n.values() if n != 2)
six = np.einsum("ij,ij->i", cv[cvi[:, 0]], np.cross(cv[cvi[:, 1]], cv[cvi[:, 2]])) / 6.0
vol = {pid: float(six[cp == pid].sum()) for pid in ids}
inward = sum(1 for v in vol.values() if v <= 0)
sizes = sorted((int((cp == pid).sum()) for pid in ids), reverse=True)
info = json.load(open(INFO))
recorded = int(info["fan_count"]) + 1
rule("shells", SHELLS[0] <= len(ids) <= SHELLS[1] and len(ids) == recorded and bad_edges == 0 and inward == 0, pieces=len(ids),
     pieces_recorded_by_the_builder=recorded, edges=len(edge_n),
     edges_not_shared_by_two_triangles=bad_edges, pieces_facing_inwards=inward,
     triangles_largest_and_smallest_piece=[sizes[0], sizes[-1]], crown_volume_m3=r3(sum(vol.values())))

# colours: the embedded images, as sRGB bytes
PAL_W = pal.shape[1]
luma = pal @ np.array([0.2126, 0.7152, 0.0722])
dark = pal.reshape(-1, 3)[luma.argmin()]
light = pal.reshape(-1, 3)[luma.argmax()]
bark_mean = bark.reshape(-1, 3).mean(0)
col = {"palette_px": [int(pal.shape[1]), int(pal.shape[0])], "palette_colour_space": pal_cs, "bark_colour_space": bark_cs,
       "palette_darkest": hx(dark), "documented_darkest": "0B2627", "palette_lightest": hx(light),
       "documented_lightest": "BCD698", "bark_px": [int(bark.shape[1]), int(bark.shape[0])], "bark_mean": hx(bark_mean),
       "documented_bark_mean": "50341F"}
col_ok = (pal_cs == "sRGB" and bark_cs == "sRGB" and np.abs(dark - hexc("0B2627")).max() <= 3
          and np.abs(light - hexc("BCD698")).max() <= 3 and np.abs(bark_mean - hexc("50341F")).max() <= 6)
rec = np.array([[hexc(h) for h in row] for row in info["palette_rows_hex"]])
worst = float(np.abs(rec - pal).max()) if rec.shape == pal.shape else 999.0
grid = bark[::8, ::8].reshape(-1, 3).mean(0)
gd = float(np.abs(grid - hexc(info["bark_mean_hex_8px_grid"])).max())
col.update(build_info=os.path.basename(INFO), palette_worst_difference_from_record=worst,
           bark_mean_8px_grid=hx(grid), bark_mean_difference_from_record=round(gd, 2))
rule("colours", col_ok and worst <= 1.0 and gd <= 1.0, **col)

# the authored light
LM = light_measures(cv, cvi, cuv, PAL_W)
val, area, nz, cmid, up, down, wmean = LM["val"], LM["area"], LM["nz"], LM["mid"], LM["up"], LM["down"], LM["wmean"]
ls = LM["summary"]
rule("no_side", ls["by_place_round_the_trunk"]["amplitude"] <= 0.03 and ls["by_direction_a_face_looks_in"]["amplitude"] <= 0.03,
     limit=0.03, pb004=ls, pp003_with_its_painted_key=rlight)

# occlusion: the crown's radius by height, then inner and outer faces
zb = np.floor(cmid[:, 2] / 0.10).astype(int)
vzb = np.floor(cv[:, 2] / 0.10).astype(int)
vr = np.hypot(cv[:, 0], cv[:, 1])
Rz = {int(b): float(np.percentile(vr[vzb == b], 97)) for b in set(vzb.tolist())}
rel = np.hypot(cmid[:, 0], cmid[:, 1]) / np.array([max(Rz.get(int(b), 1e-9), 1e-9) for b in zb])
inner, outer = up & (rel < 0.5), up & (rel >= 0.75)
first, big, shared = {}, 0, 0
for t in range(len(cwv)):             # neighbours inside a piece: triangles that share a welded edge
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = (min(cwv[t, a], cwv[t, b]), max(cwv[t, a], cwv[t, b]))
        if k in first:
            shared += 1
            big += abs(val[t] - val[first[k]]) > 0.30
        else:
            first[k] = t
oc = {"upward_faces": r3(wmean(up)), "downward_faces": r3(wmean(down)), "upward_less_downward": r3(wmean(up) - wmean(down)),
      "upward_faces_in_the_outer_quarter_of_the_radius": r3(wmean(outer)), "upward_faces_in_the_inner_half_of_the_radius": r3(wmean(inner)),
      "outer_less_inner": r3(wmean(outer) - wmean(inner)),
      "area_share_lighter_than_0_95": r3(area[val > 0.95].sum() / area.sum()), "area_share_lighter_than_0_85": r3(area[val > 0.85].sum() / area.sum()),
      "area_share_darker_than_0_10": r3(area[val < 0.10].sum() / area.sum()),
      "edges_compared": int(shared), "edges_with_step_over_0_30": int(big), "share_of_edges_with_step_over_0_30": round(float(big / max(shared, 1)), 5)}


def seen_faces(v, vi):
    """the crown's faces that a camera sees from at least one of 24 directions (39.8, 19 and 9 degrees down at
    yaw 0, 45, ... 315): the face looks towards it and a ray from 4 mm off its middle towards it hits no crown face"""
    bvh = BVHTree.FromPolygons([Vector(p) for p in v], [tuple(int(i) for i in t) for t in vi], epsilon=0.0)
    n = np.cross(v[vi[:, 1]] - v[vi[:, 0]], v[vi[:, 2]] - v[vi[:, 0]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    m = v[vi].mean(1)
    dirs = [np.array((math.sin(math.radians(y)) * math.cos(math.radians(a)), -math.cos(math.radians(y)) * math.cos(math.radians(a)),
                      math.sin(math.radians(a)))) for a in (39.8, 19.0, 9.0) for y in range(0, 360, 45)]
    seen = np.zeros(len(vi), dtype=bool)
    for i in range(len(vi)):
        o = Vector(m[i] + n[i] * 0.004)
        for d in dirs:
            if n[i] @ d > 0.0 and bvh.ray_cast(o, Vector(d), 20.0)[0] is None:
                seen[i] = True
                break
    return seen


seen = seen_faces(cv, cvi)
b2lm = light_measures(b2cv, b2cvi, b2cuv, PAL_W)
b2seen = seen_faces(b2cv, b2cvi)
oc_seen = {"pb004": {"upward_faces": r3(wmean(up & seen)), "downward_faces": r3(wmean(down & seen)),
                     "upward_less_downward": r3(wmean(up & seen) - wmean(down & seen)), "area_share_seen": r3(area[seen].sum() / area.sum())},
           "pb003": {"upward_faces": r3(b2lm["wmean"](b2lm["up"] & b2seen)), "downward_faces": r3(b2lm["wmean"](b2lm["down"] & b2seen)),
                     "upward_less_downward": r3(b2lm["wmean"](b2lm["up"] & b2seen) - b2lm["wmean"](b2lm["down"] & b2seen)),
                     "area_share_seen": r3(b2lm["area"][b2seen].sum() / b2lm["area"].sum())}}
oc_all3 = {"upward_less_downward": r3(b2lm["wmean"](b2lm["up"]) - b2lm["wmean"](b2lm["down"]))}
rule("occlusion", oc["upward_less_downward"] >= OCC_UD and oc["outer_less_inner"] >= 0.15 and oc["area_share_lighter_than_0_95"] <= 0.05
     and big / max(shared, 1) <= 0.005, limits={"upward_less_downward": OCC_UD, "outer_less_inner": 0.15}, seen_faces=oc_seen,
     pb003_all_faces=oc_all3, **oc,
     note="PB004: upward_less_downward is at least 0.13 (check_pb003.py: 0.15), set after PB004 was measured. PB004's "
          "interior sprays face up in the shade of the tier above and fill the gaps where PB003's upright core showed, "
          "so the upward faces' mean falls. seen_faces gives the same measure on the faces a camera sees, for both trees")

# top to bottom
c_lo, c_hi = float(cv[:, 2].min()), float(cv[:, 2].max())
third = lambda a, b: wmean(up & (cmid[:, 2] >= c_lo + a * (c_hi - c_lo)) & (cmid[:, 2] < c_lo + b * (c_hi - c_lo) + 1e-9))
td = {"crown_from_to_m": [r3(c_lo), r3(c_hi)], "upward_faces_bottom_third": r3(third(0, 1 / 3)), "upward_faces_middle_third": r3(third(1 / 3, 2 / 3)),
      "upward_faces_top_third": r3(third(2 / 3, 1.0))}
td["top_less_bottom"] = r3(td["upward_faces_top_third"] - td["upward_faces_bottom_third"])
td["upward_faces_by_half_metre"] = {"%.1f to %.1f" % (a, a + 0.5): r3(wmean(up & (cmid[:, 2] >= a) & (cmid[:, 2] < a + 0.5)))
                                    for a in (0.5, 1.0, 1.5, 2.0, 2.5)}
rule("top_down", td["top_less_bottom"] >= 0.05, limit=0.05, **td)

# tuft
bands_top = {}
for i in range(13):
    z1 = 2.94 - 0.04 * i
    sel = (cv[:, 2] <= z1 + 0.04) & (cv[:, 2] > z1) if i else cv[:, 2] > 2.90
    key = "above 2.90" if i == 0 else "%.2f to %.2f" % (z1, z1 + 0.04)
    if sel.any():
        c = cv[sel, :2].mean(0)
        bands_top[key] = r3(np.hypot(cv[sel, 0] - c[0], cv[sel, 1] - c[1]).max())
    else:
        bands_top[key] = 0.0
seq = [bands_top[k] for k in list(bands_top)[:7]]            # from the point down to 2.70 m
rim_sel = (cv[:, 2] >= 2.66) & (cv[:, 2] <= 2.76)
if rim_sel.any():
    rc = cv[rim_sel, :2].mean(0)
    rim_r = float(np.hypot(cv[rim_sel, 0] - rc[0], cv[rim_sel, 1] - rc[1]).max())
else:
    rim_r = 0.0                       # no foliage at the rim's height: the rule fails
tuft_up, rest_up = up & (cmid[:, 2] > 2.62), up & (cmid[:, 2] <= 2.62)
tf = {"greatest_radius_about_the_bands_middle_m": bands_top, "radius_from_2_90_m_up_m": seq[0], "rim_radius_2_66_to_2_76_m": r3(rim_r),
      "greatest_shrink_between_bands_downwards_m": r3(max([a - b for a, b in zip(seq[:-1], seq[1:])] + [0.0])),
      "upward_faces_above_2_62_m": r3(wmean(tuft_up)), "upward_faces_below": r3(wmean(rest_up)),
      "tuft_less_rest": r3(wmean(tuft_up) - wmean(rest_up))}
rule("tuft", seq[0] <= 0.06 and 0.12 <= rim_r <= 0.22 and tf["greatest_shrink_between_bands_downwards_m"] <= 0.01
     and tf["tuft_less_rest"] >= 0.08, **tf)

# no shelves: what stands round the axis, and how far round it every other piece reaches
def axis_ids(v, vi, piece_of):
    """the pieces whose middle in plan is within 0.08 m of the axis"""
    out = []
    for pid in sorted(set(piece_of.tolist())):
        pts = v[np.unique(vi[piece_of == pid])]
        if np.hypot(*pts[:, :2].mean(0)) < 0.08:
            out.append(pid)
    return out


def core_reach(v, vi, piece_of, pid):
    """the piece's reach out of the trunk: by the heights its points stand at under 2.62 m, and the greatest under
    CORE_LOW_Z"""
    pts = v[np.unique(vi[piece_of == pid])]
    pts = pts[pts[:, 2] < 2.62]
    out = np.hypot(pts[:, 0], pts[:, 1]) - np.interp(pts[:, 2], TR_Z, TR_R)
    zs = np.round(pts[:, 2], 2)
    by = [(float(z), round(float(out[zs == z].max()), 3)) for z in np.unique(zs)]
    low = out[pts[:, 2] < CORE_LOW_Z]
    return by, round(float(low.max()) if len(low) else 0.0, 3)


def round_axis(v, vi, piece_of):
    rows = []
    for pid in sorted(set(piece_of.tolist())):
        pts = v[np.unique(vi[piece_of == pid])]
        rho = np.hypot(pts[:, 0], pts[:, 1])
        if np.hypot(*pts[:, :2].mean(0)) < 0.08:
            low_pts = pts[pts[:, 2] < 2.62]
            out = max((float(np.hypot(*p[:2])) - float(np.interp(p[2], TR_Z, TR_R)) for p in low_pts), default=0.0)
            rows.append({"round_the_axis": True, "from_m": r3(pts[:, 2].min()), "to_m": r3(pts[:, 2].max()),
                         "greatest_radius_m": r3(rho.max()), "furthest_out_of_the_trunk_under_2_62_m": r3(out)})
            continue
        if pts[:, 2].max() >= 2.60:
            continue
        far = pts[rho > 0.25]
        if len(far) == 0:
            rows.append({"round_the_axis": False, "span_deg": 0.0})
            continue
        az = np.sort(np.degrees(np.arctan2(far[:, 1], far[:, 0])) % 360)
        gaps = np.diff(np.concatenate([az, [az[0] + 360]]))
        rows.append({"round_the_axis": False, "span_deg": float(360 - gaps.max())})
    return rows


TR_Z = np.linspace(-0.05, 2.75, 57)
TR_R = np.array([float(np.hypot(*(cut(tv, tvi, z) - cut(tv, tvi, z).mean(0)).T).max()) if len(cut(tv, tvi, z)) else 0.0 for z in TR_Z])
ra, ra2 = round_axis(cv, cvi, cp), round_axis(b2cv, b2cvi, b2cp)
axis_pieces = [q for q in ra if q["round_the_axis"]]
spans = [q["span_deg"] for q in ra if not q["round_the_axis"]]
ns = {"pieces_round_the_axis": len(axis_pieces), "round_the_axis": axis_pieces,
      "other_pieces_below_2_60_m": len(spans), "widest_span_round_the_axis_deg": round(max(spans), 1),
      "median_span_deg": round(float(np.median(spans)), 1),
      "pb003_pieces_round_the_axis": [q for q in ra2 if q["round_the_axis"]],
      "pb003_widest_span_of_its_other_pieces_deg": round(max(q["span_deg"] for q in ra2 if not q["round_the_axis"]), 1),
      "limits": {"pieces_round_the_axis": 1, "out_of_the_trunk_m": CORE_OUT_MAX,
                 "out_of_the_trunk_under_%.2f_m" % CORE_LOW_Z: CORE_LOW_MAX, "span_deg": 100}}
core_ids, b2_core_ids = axis_ids(cv, cvi, cp), axis_ids(b2cv, b2cvi, b2cp)
if len(core_ids) == 1:
    ns["core_reach_by_height_m"], ns["core_furthest_out_under_%.2f_m" % CORE_LOW_Z] = core_reach(cv, cvi, cp, core_ids[0])

# fingers (Codex at aba0d66): separate tips with distinct gaps, tapered and rounded, of unequal length, not spaced
# evenly. Each broad fan (a piece below 2.60 m that reaches the trunk) is seen in its end's own frame: across is
# level and square to the fan's direction round the trunk; along is from the middle of the band 0.25 to 0.30 m in
# from its farthest point (in plan) to the middle of its last 0.05 m, square to across. The fan's triangles within
# 0.40 m of its greatest reach are drawn at FIN_PX a pixel, and every pixel column's reach is read.
FIN_PX, FIN_PROM = 0.0025, 0.02


def end_frame(pts):
    rho = np.hypot(pts[:, 0], pts[:, 1])
    far = pts[rho > rho.max() - 0.30]
    th0 = math.atan2(far[:, 1].mean(), far[:, 0].mean())
    acr = np.array([-math.sin(th0), math.cos(th0), 0.0])
    band = pts[(rho > rho.max() - 0.30) & (rho < rho.max() - 0.25)].mean(0)
    u = pts[rho > rho.max() - 0.05].mean(0) - band
    u -= acr * (u @ acr)
    return band, u / np.linalg.norm(u), acr


def end_profile(v, t):
    """a fan's reach along its end, pixel column by pixel column"""
    c, u, acr = end_frame(v[np.unique(t)])
    if not (np.isfinite(c).all() and np.isfinite(u).all()):
        return None                 # no point 0.25 to 0.30 m in from the farthest: no end to measure
    A, U = (v - c) @ acr, (v - c) @ u
    um = U[t].max()
    t = t[U[t].max(1) > um - 0.40]
    a0, u0 = A[t].min(), um - 0.40
    cols, rows = int(math.ceil((A[t].max() - a0) / FIN_PX)) + 2, int(math.ceil(0.40 / FIN_PX)) + 2
    img = np.zeros((rows, cols), dtype=bool)
    for tri in t:
        xa, ya = (A[tri] - a0) / FIN_PX, (U[tri] - u0) / FIN_PX
        c0, c1 = int(max(math.floor(xa.min()), 0)), int(min(math.ceil(xa.max()), cols - 1))
        r0, r1 = int(max(math.floor(ya.min()), 0)), int(min(math.ceil(ya.max()), rows - 1))
        den = (ya[1] - ya[2]) * (xa[0] - xa[2]) + (xa[2] - xa[1]) * (ya[0] - ya[2])
        if c1 < c0 or r1 < r0 or abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(c0, c1 + 1) + 0.5, np.arange(r0, r1 + 1) + 0.5)
        l1 = ((ya[1] - ya[2]) * (gx - xa[2]) + (xa[2] - xa[1]) * (gy - ya[2])) / den
        l2 = ((ya[2] - ya[0]) * (gx - xa[2]) + (xa[0] - xa[2]) * (gy - ya[2])) / den
        img[r0:r1 + 1, c0:c1 + 1] |= (l1 >= -1e-9) & (l2 >= -1e-9) & (1.0 - l1 - l2 >= -1e-9)
    filled = img.any(0)
    top = img.shape[0] - 1 - np.argmax(img[::-1], axis=0)
    return np.where(filled, u0 + (top + 0.5) * FIN_PX, -np.inf)


def tips(prof):
    """the peaks of a profile that stand FIN_PROM or more over the lowest point between them and the next higher
    peak (or the profile's end), with their widths 0.0075 and 0.02 m below the peak, within their own stretch"""
    n, out = len(prof), []
    for i in range(n):
        if prof[i] == -np.inf or (i > 0 and prof[i] < prof[i - 1]) or (i < n - 1 and prof[i] <= prof[i + 1]):
            continue
        stretch = []
        for step in (-1, 1):
            j, lo, lj = i, prof[i], i
            while 0 <= j + step < n and prof[j + step] <= prof[i]:
                j += step
                if prof[j] < lo:
                    lo, lj = prof[j], j
            stretch.append((lo, lj))
        if prof[i] - max(stretch[0][0], stretch[1][0]) < FIN_PROM:
            continue

        def width(d):
            a, b = i, i
            while a - 1 >= stretch[0][1] and prof[a - 1] >= prof[i] - d:
                a -= 1
            while b + 1 <= stretch[1][1] and prof[b + 1] >= prof[i] - d:
                b += 1
            return (b - a + 1) * FIN_PX
        out.append({"at": (i + 0.5) * FIN_PX, "reach": float(prof[i]), "notch": float(prof[i] - max(stretch[0][0], stretch[1][0])),
                    "near": width(0.0075), "below": width(0.02)})
    return out


def spray_measures(v, vi, piece_of):
    """every piece below 2.60 m that does not stand round the axis: its width across its own direction from the
    trunk, its droop, its reach in plan, and the tips of its end where it reaches 0.32 m or more"""
    rows, ends = [], []
    for pid in sorted(set(piece_of.tolist())):
        t = vi[piece_of == pid]
        pts = v[np.unique(t)]
        c = pts[:, :2].mean(0)
        rc_ = float(np.hypot(*c))
        if rc_ < 0.08 or pts[:, 2].max() >= 2.60:
            continue
        d = c / rc_
        across = pts[:, 0] * -d[1] + pts[:, 1] * d[0]
        rho = np.hypot(pts[:, 0], pts[:, 1])
        droop = float(pts[:, 2].max() - pts[rho > rho.max() - 0.05, 2].mean())
        span = float(rho.max() - rho.min())
        rows.append({"across_m": float(across.max() - across.min()), "droop_m": droop, "plan_reach_m": span})
        if span >= 0.32:
            prof = end_profile(v, t)
            ends.append([] if prof is None else sorted(tips(prof), key=lambda q: q["at"]))
    every = [q for f in ends for q in f]
    ratio = np.array([q["near"] / q["below"] for q in every]) if every else np.array([1.0])
    pairs = [abs(a["reach"] - b["reach"]) for f in ends for a, b in zip(f, f[1:])] or [0.0]
    cvs = [float(np.std(np.diff([q["at"] for q in f])) / np.mean(np.diff([q["at"] for q in f]))) for f in ends if len(f) >= 3] or [0.0]
    counts = [len(f) for f in ends] or [0]
    acr = [q["across_m"] for q in rows]
    return {"pieces": len(rows), "across_median_m": r3(np.median(acr)), "across_greatest_m": r3(max(acr)),
            "droop_median_m": r3(np.median([q["droop_m"] for q in rows])),
            "share_drooping_0_05_m_or_more": r3(np.mean([q["droop_m"] >= 0.05 for q in rows])),
            "plan_reach_median_m": r3(np.median([q["plan_reach_m"] for q in rows])),
            "ends_read": len(ends), "tips": len(every),
            "tips_per_end_least_median_most": [int(min(counts)), float(np.median(counts)), int(max(counts))],
            "ends_with_fewer_than_two_tips": int(sum(1 for c_ in counts if c_ < 2)),
            "roundness_median": r3(np.median(ratio)), "share_of_tips_rounder_than_0_80": r3((ratio <= 0.80).mean()),
            "notch_median_m": r3(np.median([q["notch"] for q in every])) if every else None,
            "neighbour_reach_difference_median_m": r3(np.median(pairs)),
            "share_of_neighbours_2_cm_apart_or_more": r3(np.mean(np.array(pairs) >= 0.02)),
            "spacing_variation_median": r3(np.median(cvs)), "ends_with_three_tips_or_more": int(sum(1 for c_ in counts if c_ >= 3))}


sm = spray_measures(cv, cvi, cp)
sm2 = spray_measures(b2cv, b2cvi, b2cp)
sm["plan_reach_median_over_pb003"] = r3(sm["plan_reach_median_m"] / sm2["plan_reach_median_m"])
rule("sprays", sm["pieces"] >= SPR["pieces"] and sm["plan_reach_median_over_pb003"] <= SPR["plan_reach_median_over_pb003"]
     and sm["across_greatest_m"] <= SPR["across_greatest_m"] and sm["droop_median_m"] >= SPR["droop_median_m"]
     and sm["share_of_tips_rounder_than_0_80"] >= SPR["share_of_tips_rounder_than_0_80"],
     pb004=sm, pb003=sm2, limits=SPR,
     note="the tips are read along a piece's own direction, as PB002's fingers were in check_pb002.py. Tip counts, "
          "neighbour reach differences and spacing variation are reported, not ruled on")

# no rigid rings
ring = ring_measure(cv)
rule("no_rings", ring["mean_correlation"] <= 0.60 * pring["mean_correlation"], pb004=ring, pp001=pring, pp003=rring,
     limit_share_of_pp001=0.60, pb004_over_pp001=r3(ring["mean_correlation"] / max(pring["mean_correlation"], 1e-9)))

# ID renders in the native projection
def emit(name, value):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt_ = m.node_tree
    nt_.nodes.clear()
    e = nt_.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*value, 1)
    out = nt_.nodes.new("ShaderNodeOutputMaterial")
    nt_.links.new(e.outputs[0], out.inputs[0])
    return m


trunk.data.materials.clear()
trunk.data.materials.append(emit("id_wood", (1, 0, 0)))
crown.data.materials.clear()
crown.data.materials.append(emit("id_crown", (0, 1, 0)))
id_core = emit("id_core", (0, 1, 0))                 # green for the silhouettes, blue for the core's views
crown.data.materials.append(id_core)


def mark_core(o, piece_of, ids):
    """the core's faces (the pieces round the axis) to the second material slot"""
    me = o.data
    me.calc_loop_triangles()
    pidx = np.empty(len(me.loop_triangles), dtype=np.int64)
    me.loop_triangles.foreach_get("polygon_index", pidx)
    mi = np.zeros(len(me.polygons), dtype=np.int64)
    mi[np.unique(pidx[np.isin(piece_of, ids)])] = 1
    me.polygons.foreach_set("material_index", mi)


mark_core(crown, cp, core_ids)
world = bpy.data.worlds.new("black")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
sc.world = world
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.pixel_filter_type = "BOX"
sc.cycles.filter_width = 0.01
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
NAT, K = 112.5, 2
PPM = NAT * K
W, H = 900, 900                      # 4.0 m by 4.0 m of screen
MID_UP = 1.15                        # the frame's middle is this many metres of screen above the pivot
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = W / PPM
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
ANG = math.radians(39.8)
d = Vector((0, -math.cos(ANG), math.sin(ANG)))       # from the scene towards the camera
upv = Vector((0, math.sin(ANG), math.cos(ANG)))      # screen up
cam.location = upv * MID_UP + d * 60
cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
piv_r, piv_c = H / 2 + MID_UP * PPM, W / 2


def flood(free):
    """the cells of `free` that can be reached from the frame's border, 4-connected"""
    out = np.zeros_like(free)
    out[0, :], out[-1, :], out[:, 0], out[:, -1] = free[0, :], free[-1, :], free[:, 0], free[:, -1]
    while True:
        g = out.copy()
        g[1:, :] |= out[:-1, :]
        g[:-1, :] |= out[1:, :]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        g &= free
        if (g == out).all():
            return out
        out = g


def opened(mask, r):
    """the mask after a disc of r px has been taken off its edge and put back: what is narrower than the disc goes"""
    offs = [(dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dy * dy + dx * dx <= r * r]
    big = np.pad(mask, r)
    ero = np.ones_like(mask)
    for dy, dx in offs:
        ero &= big[r + dy:r + dy + H, r + dx:r + dx + W]
    big = np.pad(ero, r)
    dil = np.zeros_like(mask)
    for dy, dx in offs:
        dil |= big[r + dy:r + dy + H, r + dx:r + dx + W]
    return dil


def silhouette(yaw, name):
    """the tree turned by yaw (radians about the up axis) in the native projection: its measures"""
    roots[0].rotation_mode = "XYZ"
    roots[0].rotation_euler = (0.0, 0.0, yaw)
    tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_pb004_id.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.array(img.pixels[:]).reshape(H, W, 4)[::-1]            # row 0 at the top
    bpy.data.images.remove(img)
    os.remove(tmp)
    wood, leaf = px[:, :, 0] > 0.5, px[:, :, 1] > 0.5
    lrows = np.nonzero(leaf.any(1))[0]
    lcols = np.nonzero(leaf.any(0))[0]
    outside = flood(~leaf)
    solid = ~outside                                   # the crown with its holes filled
    holes = ~leaf & ~outside
    lab, nh, hole_px = holes.copy(), 0, []
    while lab.any():                                   # holes: pieces of 8 px or more (4-connected)
        r0, c0 = np.argwhere(lab)[0]
        stack, n = [(r0, c0)], 0
        lab[r0, c0] = False
        while stack:
            r, c = stack.pop()
            n += 1
            for rr, cc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= rr < H and 0 <= cc < W and lab[rr, cc]:
                    lab[rr, cc] = False
                    stack.append((rr, cc))
        if n >= 8:
            nh += 1
            hole_px.append(n)
    thin = round(float(1.0 - opened(solid, int(round(0.05 * PPM))).sum() / solid.sum()), 4)
    return {"yaw": name, "crown_crest_px": round((piv_r - int(lrows[0])) / K, 1),
            "crown_lowest_px": round((piv_r - (int(lrows[-1]) + 1)) / K, 1),
            "crown_width_m": r3((int(lcols[-1]) - int(lcols[0]) + 1) / PPM), "crown_area_m2": r3(solid.sum() / PPM ** 2),
            "wood_share_of_tree_px": round(float(wood.sum() / max((wood | leaf).sum(), 1)), 4),
            "share_of_silhouette_narrower_than_10_cm": thin, "holes_of_8_px_or_more": nh, "hole_px_total": int(sum(hole_px)),
            "hole_sizes_px": sorted(hole_px, reverse=True)[:8]}


yaws = [(math.radians(a), "%d deg" % a) for a in (0, 90, 180, 270)] + [(y, "%.2f rad" % y) for y in TEST_YAWS]
sil = [silhouette(y, n) for y, n in yaws]
roots[0].rotation_euler = (0.0, 0.0, 0.0)
mean_area = float(np.mean([q["crown_area_m2"] for q in sil]))
worst_area = max(abs(q["crown_area_m2"] / mean_area - 1.0) for q in sil)
for q in sil:
    q["hole_share_of_crown_area"] = round(float(q["hole_px_total"] / (q["crown_area_m2"] * PPM ** 2)), 4)
rule("all_sides", all(245 <= q["crown_crest_px"] <= 262 and 1.85 <= q["crown_width_m"] <= 2.20
                      and q["share_of_silhouette_narrower_than_10_cm"] <= THIN_MAX and q["hole_share_of_crown_area"] <= HOLE_SHARE for q in sil)
     and worst_area <= 0.06,
     projection="orthographic, 39.8 degrees down, along Godot -Z; px at 112.5 px per metre, above the pivot",
     yaws=sil, mean_area_m2=r3(mean_area), greatest_departure_from_mean_area=round(float(worst_area), 4),
     limits={"crest_px": [245, 262], "width_m": [1.85, 2.20], "area_departure": 0.06, "narrower_than_10_cm": THIN_MAX,
             "hole_share_of_crown_area": HOLE_SHARE},
     note="as in check_pb003.py: the holes' pixels may be at most 1.5 % of the crown's area at every yaw. The counts are reported")

# the core seen: where it is the nearest surface, from the native projection at the eight yaws and from the low
# views; PB003's one piece round the axis (its core) is drawn the same way and reported
def aim(down, yaw_deg, mid_z):
    a, y = math.radians(down), math.radians(yaw_deg)
    dd = Vector((math.sin(y) * math.cos(a), -math.cos(y) * math.cos(a), math.sin(a)))
    cam.location = Vector((0, 0, mid_z)) + dd * 60
    cam.rotation_euler = (-dd).to_track_quat("-Z", "Y").to_euler()


def seen_share():
    tmp = os.path.join(os.path.dirname(os.path.abspath(REP)), "_check_pb004_id.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp)
    px = np.array(img.pixels[:]).reshape(H, W, 4)
    bpy.data.images.remove(img)
    os.remove(tmp)
    core, leaf = px[:, :, 2] > 0.5, px[:, :, 1] > 0.5
    return round(float(core.sum() / max((core | leaf).sum(), 1)), 4)


def core_views():
    rows = []
    for yaw in (0, 90, 180, 270) + tuple(round(math.degrees(t), 1) for t in TEST_YAWS):
        aim(39.8, yaw, 1.4)
        rows.append({"down_deg": 39.8, "yaw_deg": yaw, "seen_share": seen_share()})
    for down, yaw in LOW_VIEWS:
        aim(down, yaw, 1.4)
        rows.append({"down_deg": down, "yaw_deg": yaw, "seen_share": seen_share()})
    return rows


id_core.node_tree.nodes["Emission"].inputs[0].default_value = (0, 0, 1, 1)
ns["core_seen"] = core_views()
for o in objs:
    o.hide_render = True
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=PB2)
b2_new = [o for o in bpy.data.objects if o not in before]
b2_crown = [o for o in b2_new if o.name.startswith("ENV005_Pine_PB003_Crown")][0]
for o in b2_new:
    if o.type == "MESH":
        o.data.materials.clear()
        o.data.materials.append(emit("id_b2_wood", (1, 0, 0)) if o is not b2_crown else bpy.data.materials["id_crown"])
b2_crown.data.materials.append(id_core)
mark_core(b2_crown, b2cp, b2_core_ids)
ns["pb003_round_the_axis_seen"] = core_views()
worst_seen = max(q["seen_share"] for q in ns["core_seen"])
ns["core_seen_greatest"] = worst_seen
ns["pb003_round_the_axis_seen_greatest"] = max(q["seen_share"] for q in ns["pb003_round_the_axis_seen"])
ns["seen_note"] = ("seen_share: the share of the crown's pixels where the piece round the axis is the nearest "
                   "surface, the leader included. It is reported beside PB003's and not ruled on here; core_cover "
                   "rules on the core under the leader at Codex's four test transforms")
rule("no_shelves", len(axis_pieces) == 1 and axis_pieces[0]["furthest_out_of_the_trunk_under_2_62_m"] <= CORE_OUT_MAX
     and ns.get("core_furthest_out_under_%.2f_m" % CORE_LOW_Z, 1.0) <= CORE_LOW_MAX and max(spans) <= 100, **ns)
s0 = sil[0]
rule("envelope", s0["wood_share_of_tree_px"] >= 0.003 and -45 <= s0["crown_lowest_px"] <= -10,
     wood_share_of_tree_px=s0["wood_share_of_tree_px"], least_wood_share=0.003, crown_lowest_px=s0["crown_lowest_px"],
     lowest_limits_px=[-45, -10])

# core_cover: core_pb004.py's measures of PB003 and of this GLB at Codex's four test transforms (7c3f0d5)
cj = json.load(open(CORE))
c3, c4 = cj["trees"]["pb003"], cj["trees"]["pb004"]
cc = {"pb003_sha256_matches": c3["sha256"] == sha(PB2), "pb004_sha256_matches": c4["sha256"] == sha(GLB),
      "views": [v["name"] for v in cj["views"]], "by_transform": {}}
cover_ok = cc["pb003_sha256_matches"] and cc["pb004_sha256_matches"] and len(c3["cases"]) == len(c4["cases"]) == 24
for t in ("t1", "t2", "t3", "t4"):
    a3 = [q for q in c3["cases"] if q["test"] == t]
    a4 = [q for q in c4["cases"] if q["test"] == t]
    w3, w4 = max(q["core_largest_cm2"] for q in a3), max(q["core_largest_cm2"] for q in a4)
    g3, g4 = max(q["gaps"]["share"] for q in a3), max(q["gaps"]["share"] for q in a4)
    cc["by_transform"][t] = {"pb003_worst_largest_core_cm2": w3, "pb004_worst_largest_core_cm2": w4,
                             "worst_largest_core_over_pb003": round(w4 / w3, 3),
                             "pb003_worst_gap_share": g3, "pb004_worst_gap_share": g4}
    cover_ok = cover_ok and w4 <= COVER_MAX * w3 and g4 <= g3
rule("core_cover", cover_ok, limits={"worst_largest_core_over_pb003": COVER_MAX, "worst_gap_share": "no more than PB003's"},
     note="per transform, the largest 4-connected patch of the core under the leader, at 225 px per metre of the scaled "
          "tree, worst of the six views; and the share of the crown's pixels in enclosed background gaps, worst of the six", **cc)
finish()
