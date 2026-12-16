"""ENV-005 PB005 framing pine check (Fable). Rules on the colour study Codex asked for at 3974e03: PB004 with only
the crown's place on the existing palette changed. It shares no code with build_pine_pb005.py. Its light
measures are check_pb004.py's, copied.

  blender -b --factory-startup --python-exit-code 1 -P check_pb005.py -- <pine_pb005.glb> <check_pb005.json> <pine_pb005_build_info.json> <pine_pb004.glb> <check_pb004.json>

check_pb004.json is PB004's delivered check (all 20 rules PASS at 3b31346). Its GLB hash must be the PB004 GLB
given here. Every rule of it that rests on geometry, images or materials (parts, budget, axes, vectors, size,
trunk, collider, same, shells, sprays, colours, no_rings, all_sides, envelope, no_shelves, core_cover and the
tuft's shape) holds for PB005 because uv_only proves those parts of the file equal PB004's.

Rules (exit 1 and result FAIL if any fails):
  parts       one root ENV005_Pine_PB005 with identity transform, two meshes _Trunk (pine_pb005_bark) and _Crown
              (pine_pb005_foliage), both opaque; no camera, light, skin or animation
  uv_only     against PB004, read from the files as stored: the JSON chunk is PB004's once "pb005" is read as
              "pb004" in names, and every buffer view (positions, normals, indices, the trunk's texture
              coordinates, both images) holds PB004's bytes except the crown's TEXCOORD_0. No crown vertex
              moves down or towards the cool row of the palette: PB005 only adds light and warmth
  pb004_check check_pb004.json says PASS and its GLB hash is the PB004 GLB's
  no_side     the authored light's first harmonic round the trunk, by place and by the direction a face looks
              in, is at most 0.03 (check_pb004.py's rule; Codex: no baked directional light)
  occlusion   the upward faces' mean light less the downward faces' is at least 0.15: check_pb003.py's limit,
              which check_pb004.py lowered to 0.13 for PB004. The rule holds PB005 to 0.15. Both limits are
              reported for both trees on all faces and on the faces a camera sees from 24 directions. Also, as
              in check_pb004.py: the outer quarter's upward faces at least 0.15 lighter than the inner half's,
              at most 5 % of the area lighter than 0.95, and at most 0.5 % of the edges inside a piece with a
              step over 0.30
  top_down    upward faces in the top third at least 0.05 lighter than in the bottom third (check_pb004.py)
  tuft_light  the tuft's upward faces at least 0.08 lighter than the rest's (the light part of check_pb004.py's
              tuft rule; its shape part is PB004's)
  shoulders   where the light was added. Each piece of the crown is matched to the builder's record of its
              fan by triangle counts, in order, and the match must cover every triangle. Then:
                where       every changed piece is a spray of t2, t3 or t4 and none is an interior spray
                selected    in each of t2, t3 and t4 at least one bough has no changed spray
                not_a_ring  in each of t2, t3 and t4, over twelve 30 degree sectors round the trunk, the
                            upward faces' mean added light in the least lit sector is at most 0.25 times the
                            most lit sector's
                unequal     the lit sprays' greatest added light has a coefficient of variation of at least 0.15
                deep        the darkest quarter of the crown's area keeps PB004's light: its area-weighted
                            10th and 25th percentiles of light move by at most 0.005, and the inner half's
                            upward faces by at most 0.02
                soft        the added light changes slowly along the surface: over the crown's edges with
                            light added at either end, the 99th percentile of its change per centimetre is at
                            most 0.06 and at most half the 99th percentile of PB004's own paint's change per
                            centimetre over all the crown's edges. The texture coordinates are per vertex, so
                            the colour is continuous across every edge; this measures how fast it turns
                tips        on a lit spray, the vertices furthest out from the trunk (the last 12 % of its
                            reach in plan) gain on average at most 0.6 times what the vertices from 40 % to 85 %
                            gain, so its hanging tips keep PB004's paint more than its shoulder does

Limits first used here (not_a_ring 0.25, unequal 0.15, deep 0.005 and 0.02, soft 0.06 and 0.5, tips 0.6) were set after
PB005 was measured, so they guard a later build and are not a standard the look was derived from.

Reported and not ruled on: the crown's light percentiles for both trees, the changed vertices' count and share,
the added light by tier and by height, the share of lit sprays per tier.
"""

import bpy, sys, os, json, math, hashlib, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, REP, INFO, GLB4, CHK4 = argv[0], argv[1], argv[2], argv[3], argv[4]
STEM = "PB005"
OCC_UD, OCC_UD_PB004 = 0.15, 0.13      # occlusion: check_pb003.py's limit, and check_pb004.py's lowered one
SH_TIERS = ("t2", "t3", "t4")
RING_MAX, CV_MIN, DEEP_PCT, DEEP_INNER, SOFT_CM, SOFT_SHARE, TIP_SHARE = 0.25, 0.15, 0.005, 0.02, 0.06, 0.5, 0.6
rules, report = {}, {}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r3(v):
    return round(float(v), 3)


def finish():
    res = "PASS" if all(r["pass"] for r in rules.values()) else "FAIL"
    json.dump({"glb": os.path.basename(GLB), "sha256": sha(GLB), "build_info": os.path.basename(INFO), "build_info_sha256": sha(INFO),
               "compared_with": os.path.basename(GLB4), "compared_with_sha256": sha(GLB4),
               "pb004_check": os.path.basename(CHK4), "pb004_check_sha256": sha(CHK4),
               "result": res, "rules": rules, "reported": report}, open(REP, "w"), indent=1)
    print("CHECK_%s" % STEM, res, {k: v["pass"] for k, v in rules.items()})
    sys.exit(0 if res == "PASS" else 1)


def read_glb(path):
    """the file's JSON and its binary chunk"""
    raw = open(path, "rb").read()
    jlen = struct.unpack("<I", raw[12:16])[0]
    b0 = 20 + jlen
    blen = struct.unpack("<I", raw[b0:b0 + 4])[0]
    return raw[20:b0], raw[b0 + 8:b0 + 8 + blen]


def accessor(gj, blob, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
    assert bv.get("byteStride") in (None, n * dt.itemsize), "interleaved buffer view"
    return np.frombuffer(blob, dtype=dt, count=a["count"] * n, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], n)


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
    luv = uv.reshape(-1, 2)
    vuv = np.zeros((n, 2))
    vuv[vi] = luv[li]                 # a crown vertex has one place on the palette (the builder writes it per vertex)
    return co.reshape(n, 3), vi.reshape(m, 3), luv[li.reshape(m, 3)], vuv


def weld(v):
    key = {}
    return np.array([key.setdefault(tuple(np.round(p, 5)), len(key)) for p in v], dtype=np.int64)


def light_measures(cv, cvi, cuv, pal_w):
    """the authored light of a crown: per triangle value, and how it lies round the tree (check_pb004.py's)"""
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
    return {"val": val, "area": area, "nz": nz, "mid": mid, "up": up, "down": down, "wmean": wmean, "paz": paz,
            "summary": {"by_place_round_the_trunk": {"amplitude": r3(hp[0]), "lightest_towards_deg": round(hp[1], 1)},
                        "by_direction_a_face_looks_in": {"amplitude": r3(hn[0]), "lightest_towards_deg": round(hn[1], 1)},
                        "upward_faces_by_sector_of_30_deg": by_sector,
                        "sector_spread": r3(max(by_sector) - min(by_sector))}}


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


info = json.load(open(INFO))
PAL_W = 32

# ---------------------------------------------------------------- uv_only: the files as stored
j5, b5 = read_glb(GLB)
j4, b4 = read_glb(GLB4)
g5, g4 = json.loads(j5), json.loads(j4)
g5_as_4 = json.loads(j5.decode("utf-8").replace("pb005", "pb004").replace("PB005", "PB004"))
same_json = g5_as_4 == g4
crown_node = next(n for n in g5["nodes"] if n.get("name") == "ENV005_Pine_%s_Crown" % STEM)
prims = g5["meshes"][crown_node["mesh"]]["primitives"]
uv_views = {g5["accessors"][p["attributes"]["TEXCOORD_0"]]["bufferView"] for p in prims}
views_diff, view_names = [], {}
for mi, m in enumerate(g5["meshes"]):
    for p in m["primitives"]:
        for k, a in list(p["attributes"].items()) + [("indices", p["indices"])]:
            view_names[g5["accessors"][a]["bufferView"]] = "%s %s" % (m.get("name", mi), k)
for ii, im in enumerate(g5.get("images", [])):
    view_names[im["bufferView"]] = "image %s" % im.get("name", ii)
if same_json and len(b5) == len(b4):
    for vi_, bv in enumerate(g5["bufferViews"]):
        a, n = bv.get("byteOffset", 0), bv["byteLength"]
        if b5[a:a + n] != b4[a:a + n]:
            views_diff.append(vi_)
uv5 = np.concatenate([accessor(g5, b5, p["attributes"]["TEXCOORD_0"]) for p in prims]).astype(float)
uv4 = np.concatenate([accessor(g4, b4, p["attributes"]["TEXCOORD_0"]) for p in g4["meshes"][crown_node["mesh"]]["primitives"]]).astype(float)
if uv5.shape != uv4.shape:      # not the PB004 this study was painted over: nothing below can be compared
    rule("uv_only", False, json_equal_after_names=same_json, crown_vertices_pb005_pb004=[len(uv5), len(uv4)])
    finish()
du_st, dv_st = uv5[:, 0] - uv4[:, 0], -(uv5[:, 1] - uv4[:, 1])     # glTF stores 1 - v: warmth rises as the stored v falls
u_only = {"json_equal_after_names": same_json, "binary_chunk_bytes": [len(b5), len(b4)],
          "buffer_views": len(g5["bufferViews"]), "buffer_views_that_differ": [view_names.get(v, str(v)) for v in views_diff],
          "allowed_to_differ": [view_names.get(v, str(v)) for v in sorted(uv_views)],
          "crown_vertices_as_stored": int(len(uv5)), "vertices_changed": int(((np.abs(du_st) > 1e-7) | (np.abs(dv_st) > 1e-7)).sum()),
          "least_change_along_the_palette": float(du_st.min()), "greatest_change_along_the_palette": r3(du_st.max()),
          "least_change_in_warmth": float(dv_st.min()), "greatest_change_in_warmth": r3(dv_st.max())}
u_only["share_of_crown_vertices_changed"] = r3(u_only["vertices_changed"] / len(uv5))
rule("uv_only", same_json and len(b5) == len(b4) and set(views_diff) <= uv_views and len(views_diff) >= 1
     and du_st.min() >= -1e-7 and dv_st.min() >= -1e-7, **u_only)

# ---------------------------------------------------------------- pb004_check
c4 = json.load(open(CHK4))
rule("pb004_check", c4.get("result") == "PASS" and c4.get("sha256") == sha(GLB4), result=c4.get("result"),
     its_glb_sha256=c4.get("sha256"), pb004_glb_sha256=sha(GLB4),
     rules_carried=sorted(k for k in c4.get("rules", {}) if k not in ("occlusion", "no_side", "top_down")))

# ---------------------------------------------------------------- parts (a fresh import)
extras = {k: len(g5[k]) for k in ("cameras", "skins", "animations") if g5.get(k)}
if g5.get("extensions", {}).get("KHR_lights_punctual"):
    extras["lights"] = len(g5["extensions"]["KHR_lights_punctual"].get("lights", []))
objs = load(GLB4)
m4 = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
c4v, c4vi, c4uv, c4vuv = arrays(m4["ENV005_Pine_PB004_Crown"])
objs = load(GLB)
roots = [o for o in objs if o.parent is None]
meshes = {o.name: o for o in objs if o.type == "MESH"}
trunk = meshes.get("ENV005_Pine_%s_Trunk" % STEM)
crown = meshes.get("ENV005_Pine_%s_Crown" % STEM)
mats = {n: [s.material.name.split(".")[0] for s in o.material_slots] for n, o in meshes.items()}
BARK_MAT, FOL_MAT = "pine_pb005_bark", "pine_pb005_foliage"
ident = all(max(abs(o.matrix_world[i][j] - (i == j)) for i in range(4) for j in range(4)) < 1e-6 for o in objs)
alpha = {m["name"]: m.get("alphaMode", "OPAQUE") for m in g5.get("materials", [])}
ok_parts = (len(roots) == 1 and roots[0].name == "ENV005_Pine_%s" % STEM and len(meshes) == 2 and len(objs) == 3
            and trunk is not None and crown is not None and mats.get(trunk.name if trunk else "") == [BARK_MAT]
            and mats.get(crown.name if crown else "") == [FOL_MAT] and ident and not extras
            and sorted(alpha) == [BARK_MAT, FOL_MAT] and all(v == "OPAQUE" for v in alpha.values()))
rule("parts", ok_parts, roots=[o.name for o in roots], meshes=mats, objects=len(objs), identity_transforms=ident,
     alpha_modes=alpha, cameras_lights_skins_animations=extras)
if not ok_parts:
    finish()
cv, cvi, cuv, cvuv = arrays(crown)
same_mesh = cv.shape == c4v.shape and cvi.shape == c4vi.shape and np.array_equal(cv, c4v) and np.array_equal(cvi, c4vi)
if not same_mesh:
    rule("shoulders", False, note="the imported crowns of PB004 and PB005 differ in vertices or triangles")
    finish()

# ---------------------------------------------------------------- the authored light, both trees
LM, L4 = light_measures(cv, cvi, cuv, PAL_W), light_measures(c4v, c4vi, c4uv, PAL_W)
val, area, nz, cmid, up, down, wmean = LM["val"], LM["area"], LM["nz"], LM["mid"], LM["up"], LM["down"], LM["wmean"]
val4, wmean4 = L4["val"], L4["wmean"]
ls = LM["summary"]
rule("no_side", ls["by_place_round_the_trunk"]["amplitude"] <= 0.03 and ls["by_direction_a_face_looks_in"]["amplitude"] <= 0.03,
     limit=0.03, pb005=ls, pb004=L4["summary"])

zb = np.floor(cmid[:, 2] / 0.10).astype(int)
vzb = np.floor(cv[:, 2] / 0.10).astype(int)
vr = np.hypot(cv[:, 0], cv[:, 1])
Rz = {int(b): float(np.percentile(vr[vzb == b], 97)) for b in set(vzb.tolist())}
rel = np.hypot(cmid[:, 0], cmid[:, 1]) / np.array([max(Rz.get(int(b), 1e-9), 1e-9) for b in zb])
inner, outer = up & (rel < 0.5), up & (rel >= 0.75)
wv = weld(cv)
cwv = wv[cvi]
first, big, shared = {}, 0, 0
dtri = val - val4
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
seen = seen_faces(cv, cvi)           # the same mesh: PB004's faces seen are these
ud = lambda wm, sel_up, sel_dn: wm(sel_up) - wm(sel_dn)
both = {}
for name, wm in (("pb005", wmean), ("pb004", wmean4)):
    a_ = ud(wm, up, down)
    s_ = ud(wm, up & seen, down & seen)
    both[name] = {"all_faces": {"upward_less_downward": r3(a_), "passes_0_15": bool(round(a_, 3) >= OCC_UD), "passes_0_13": bool(round(a_, 3) >= OCC_UD_PB004)},
                  "faces_seen": {"upward_faces": r3(wm(up & seen)), "downward_faces": r3(wm(down & seen)), "upward_less_downward": r3(s_),
                                 "passes_0_15": bool(round(s_, 3) >= OCC_UD), "passes_0_13": bool(round(s_, 3) >= OCC_UD_PB004)}}
both["area_share_seen"] = r3(area[seen].sum() / area.sum())
rule("occlusion", oc["upward_less_downward"] >= OCC_UD and oc["outer_less_inner"] >= 0.15 and oc["area_share_lighter_than_0_95"] <= 0.05
     and big / max(shared, 1) <= 0.005, limits={"upward_less_downward": OCC_UD, "outer_less_inner": 0.15}, by_test=both, **oc,
     note="PB005 is held to check_pb003.py's 0.15, not check_pb004.py's 0.13. by_test gives both trees against both "
          "limits, on all faces and on the faces a camera sees from 24 directions")

c_lo, c_hi = float(cv[:, 2].min()), float(cv[:, 2].max())
third = lambda wm, a, b: wm(up & (cmid[:, 2] >= c_lo + a * (c_hi - c_lo)) & (cmid[:, 2] < c_lo + b * (c_hi - c_lo) + 1e-9))
td = {"crown_from_to_m": [r3(c_lo), r3(c_hi)]}
for name, wm in (("pb005", wmean), ("pb004", wmean4)):
    td[name] = {"upward_faces_bottom_third": r3(third(wm, 0, 1 / 3)), "upward_faces_middle_third": r3(third(wm, 1 / 3, 2 / 3)),
                "upward_faces_top_third": r3(third(wm, 2 / 3, 1.0)),
                "upward_faces_by_half_metre": {"%.1f to %.1f" % (a, a + 0.5): r3(wm(up & (cmid[:, 2] >= a) & (cmid[:, 2] < a + 0.5)))
                                               for a in (0.5, 1.0, 1.5, 2.0, 2.5)}}
    td[name]["top_less_bottom"] = r3(td[name]["upward_faces_top_third"] - td[name]["upward_faces_bottom_third"])
rule("top_down", td["pb005"]["top_less_bottom"] >= 0.05, limit=0.05, **td)

tuft_up, rest_up = up & (cmid[:, 2] > 2.62), up & (cmid[:, 2] <= 2.62)
tl = {"pb005": {"upward_faces_above_2_62_m": r3(wmean(tuft_up)), "upward_faces_below": r3(wmean(rest_up)),
                "tuft_less_rest": r3(wmean(tuft_up) - wmean(rest_up))},
      "pb004": {"tuft_less_rest": r3(wmean4(tuft_up) - wmean4(rest_up))}}
rule("tuft_light", tl["pb005"]["tuft_less_rest"] >= 0.08, limit=0.08, **tl)

# ---------------------------------------------------------------- shoulders
fans = info["fans"]
counts = [int(f["triangles"]) for f in fans]
starts = np.concatenate([[0], np.cumsum(counts)])
fan_of_tri = np.full(len(cvi), -1)
for fi in range(len(fans)):
    fan_of_tri[starts[fi]:starts[fi + 1]] = fi
# the record must match the mesh: each fan's triangles are one welded piece of their own
parent = np.arange(int(cwv.max()) + 1)


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


for t in cwv:
    a, b, c = find(t[0]), find(t[1]), find(t[2])
    parent[b] = a
    parent[c] = a
piece = np.array([find(t[0]) for t in cwv])
match_ok = int(starts[-1]) <= len(cvi)
for fi in range(len(fans)):
    p = piece[starts[fi]:starts[fi + 1]]
    if len(p) == 0 or (p != p[0]).any():
        match_ok = False
        break
fan_pieces = [piece[starts[fi]] for fi in range(len(fans))] if match_ok else []
match_ok = match_ok and len(set(fan_pieces)) == len(fans) and not (set(piece[int(starts[-1]):].tolist()) & set(fan_pieces))
dv_vert = np.clip((cvuv[:, 0] * PAL_W - 0.5) / (PAL_W - 1), 0, 1) - np.clip((c4vuv[:, 0] * PAL_W - 0.5) / (PAL_W - 1), 0, 1)
changed_tri = (np.abs(dv_vert[cvi]).max(1) > 1e-6) | (np.abs(cvuv[cvi][:, :, 1] - c4vuv[cvi][:, :, 1]).max(1) > 1e-7)
changed_fans = sorted(set(int(f) for f in fan_of_tri[changed_tri]))
outside = [fi for fi in changed_fans if fi < 0 or fans[fi]["kind"] != "spray" or fans[fi]["tier"] not in SH_TIERS
           or fans[fi]["row"] == "interior"]
where_ok = match_ok and not outside
sel = {}
for tname in SH_TIERS:
    boughs = sorted({fans[fi]["bough"] for fi in range(len(fans)) if fans[fi]["tier"] == tname and fans[fi]["kind"] == "spray"
                     and fans[fi]["row"] != "interior"})
    lit_b = sorted({fans[fi]["bough"] for fi in changed_fans if fi >= 0 and fans[fi]["tier"] == tname}, key=str)   # interior sprays name a gap
    n_spr = sum(1 for f in fans if f["tier"] == tname and f["kind"] == "spray" and f["row"] != "interior")
    n_lit = sum(1 for fi in changed_fans if fi >= 0 and fans[fi]["tier"] == tname)
    sel[tname] = {"boughs": len(boughs), "boughs_with_light": len(lit_b), "boughs_without": sorted(set(boughs) - set(lit_b), key=str),
                  "sprays_not_interior": n_spr, "sprays_with_light": n_lit}
selected_ok = all(0 < s["boughs_with_light"] < s["boughs"] for s in sel.values())
# added light per triangle, as the faces' light (val) less PB004's
ring = {}
sect = (np.degrees(LM["paz"]) % 360 // 30).astype(int)
tier_of_tri = np.array([fans[f]["tier"] if f >= 0 else "" for f in fan_of_tri])
for tname in SH_TIERS:
    s_t = up & (tier_of_tri == tname)
    per = []
    for k in range(12):
        s = s_t & (sect == k)
        per.append(float((dtri[s] * area[s]).sum() / max(area[s].sum(), 1e-12)) if s.any() else 0.0)
    ring[tname] = {"added_light_on_upward_faces_by_sector_of_30_deg": [r3(v) for v in per],
                   "least_over_greatest": r3(min(per) / max(max(per), 1e-12))}
ring_ok = all(r["least_over_greatest"] <= RING_MAX for r in ring.values())
peaks = np.array([float(dtri[fan_of_tri == fi].max()) for fi in changed_fans if fi >= 0])
cv_peak = float(peaks.std() / max(peaks.mean(), 1e-12)) if len(peaks) > 1 else 0.0
w_pct = lambda v, q: float(np.interp(q / 100.0, np.cumsum(area[np.argsort(v)]) / area.sum(), np.sort(v)))
deep = {"pb004_area_p10": r3(w_pct(val4, 10)), "pb005_area_p10": r3(w_pct(val, 10)),
        "pb004_area_p25": r3(w_pct(val4, 25)), "pb005_area_p25": r3(w_pct(val, 25)),
        "inner_half_upward_pb004": r3(wmean4(inner)), "inner_half_upward_pb005": r3(wmean(inner))}
deep_ok = (abs(w_pct(val, 10) - w_pct(val4, 10)) <= DEEP_PCT and abs(w_pct(val, 25) - w_pct(val4, 25)) <= DEEP_PCT
           and abs(wmean(inner) - wmean4(inner)) <= DEEP_INNER)
# tips: per lit spray, the vertices' reach in plan from the trunk's axis, as a share of the spray's own span
vfan = np.full(len(cv), -1)
for fi in changed_fans:
    if fi >= 0:
        vfan[np.unique(cvi[fan_of_tri == fi])] = fi
# soft: the added light's change per centimetre along the crown's edges, against PB004's paint's
vval5 = np.clip((cvuv[:, 0] * PAL_W - 0.5) / (PAL_W - 1), 0, 1)
vval4 = np.clip((c4vuv[:, 0] * PAL_W - 0.5) / (PAL_W - 1), 0, 1)
ed = np.unique(np.sort(np.concatenate([cvi[:, [0, 1]], cvi[:, [1, 2]], cvi[:, [2, 0]]]), 1), axis=0)
elen = np.maximum(np.linalg.norm(cv[ed[:, 0]] - cv[ed[:, 1]], axis=1) * 100.0, 1e-6)
add_v = vval5 - vval4
g_add = np.abs(add_v[ed[:, 0]] - add_v[ed[:, 1]]) / elen
g_own = np.abs(vval4[ed[:, 0]] - vval4[ed[:, 1]]) / elen
lit_e = (add_v[ed[:, 0]] > 1e-6) | (add_v[ed[:, 1]] > 1e-6)
soft = {"edges_with_added_light": int(lit_e.sum()),
        "added_light_change_per_cm_50_90_99_100": [round(float(np.percentile(g_add[lit_e], q)), 4) for q in (50, 90, 99, 100)] if lit_e.any() else [],
        "pb004_paint_change_per_cm_50_90_99_100": [round(float(np.percentile(g_own, q)), 4) for q in (50, 90, 99, 100)],
        "edge_length_cm_50_99": [round(float(np.percentile(elen[lit_e], q)), 2) for q in (50, 99)] if lit_e.any() else [],
        "limits": {"p99_per_cm": SOFT_CM, "share_of_pb004_p99": SOFT_SHARE}}
p99_add = float(np.percentile(g_add[lit_e], 99)) if lit_e.any() else 0.0
soft_ok = p99_add <= SOFT_CM and p99_add <= SOFT_SHARE * float(np.percentile(g_own, 99))
tip_g, sh_g = [], []
bins = [[] for _ in range(10)]
for fi in changed_fans:
    if fi < 0:
        continue
    vs = np.nonzero(vfan == fi)[0]
    rr = np.hypot(cv[vs, 0], cv[vs, 1])
    s = (rr - rr.min()) / max(rr.max() - rr.min(), 1e-9)
    tip_g.append(float(dv_vert[vs][s >= 0.88].mean()))
    sh_g.append(float(dv_vert[vs][(s >= 0.40) & (s <= 0.85)].mean()))
    for k in range(10):
        q = (s >= k / 10) & (s < (k + 1) / 10 if k < 9 else s <= 1.0)
        if q.any():
            bins[k].append(float(dv_vert[vs][q].mean()))
tip_ratio = float(np.mean(tip_g) / max(np.mean(sh_g), 1e-12)) if sh_g else 0.0
by_tier = {t: r3(float((dtri[tier_of_tri == t] * area[tier_of_tri == t]).sum() / max(area[tier_of_tri == t].sum(), 1e-12)))
           for t in ("t1", "t2", "t3", "t4", "t5", "tuft")}
sh = {"record_matches_mesh": bool(match_ok), "sprays_changed": len(changed_fans), "changed_outside_t2_t4_or_interior": outside,
      "selected": sel, "not_a_ring": ring, "not_a_ring_limit": RING_MAX,
      "unequal": {"lit_sprays_greatest_added_light_mean": r3(peaks.mean()) if len(peaks) else 0.0,
                  "least": r3(peaks.min()) if len(peaks) else 0.0, "greatest": r3(peaks.max()) if len(peaks) else 0.0,
                  "coefficient_of_variation": r3(cv_peak), "limit": CV_MIN},
      "deep": dict(deep, limits={"percentiles": DEEP_PCT, "inner_half": DEEP_INNER}),
      "soft": soft,
      "tips": {"lit_sprays_mean_gain_last_12_percent_of_reach": r3(np.mean(tip_g)) if tip_g else 0.0,
               "lit_sprays_mean_gain_40_to_85_percent": r3(np.mean(sh_g)) if sh_g else 0.0, "ratio": r3(tip_ratio), "limit": TIP_SHARE,
               "mean_gain_by_tenth_of_reach": [r3(np.mean(b)) if b else 0.0 for b in bins]},
      "added_light_by_tier_area_weighted": by_tier}
sh["parts_passing"] = {"where": bool(where_ok), "selected": bool(selected_ok), "not_a_ring": bool(ring_ok), "unequal": bool(cv_peak >= CV_MIN),
                       "deep": bool(deep_ok), "soft": bool(soft_ok), "tips": bool(tip_ratio <= TIP_SHARE)}
rule("shoulders", all(sh["parts_passing"].values()), **sh)

# ---------------------------------------------------------------- reported
pc = lambda v: [r3(w_pct(v, q)) for q in (10, 25, 50, 75, 90, 97)]
report["crown_light_area_weighted_percentiles_10_25_50_75_90_97"] = {"pb005": pc(val), "pb004": pc(val4)}
report["upward_faces_light_by_height"] = {"pb005": td["pb005"]["upward_faces_by_half_metre"], "pb004": td["pb004"]["upward_faces_by_half_metre"]}
report["area_share_with_added_light_over_0_02"] = r3(area[dtri > 0.02].sum() / area.sum())
finish()
