"""ENV-004 T004 preservation and vine check (Fable). Plain Python 3 with numpy and Pillow; reads the delivered GLBs.

  python3 check_t004.py <t002.glb> <t003.glb> <t004.glb> <report.json>

Fails (exit 1) unless:
  preserved  for Canvas and Poles, every primitive's triangles are T003's: the POSITION and NORMAL of every triangle
             corner, in triangle order, are bit-identical (read through the index buffers). Raw accessor bytes,
             TEXCOORD_0 and TANGENT are reported as well
  paint      away from the vine T004 changed, the albedo the Canvas and Poles show is T003's: each triangle's albedo
             is sampled (bilinear) at its UV centroid in each GLB's own atlas, and no more than PAINT_FAR_MAX of the
             area of the triangles away from the changed vine differs by more than PAINT_TOL in any sRGB channel.
             "Changed vine": vine vertex positions in only one of T003 and T004 (leaves T004 adds, and T003's foot
             group it replaces). "Near" it: a triangle whose centroid's 0.1 m cell lies within NEAR_CELLS cells of a
             cell holding a changed-vine vertex. Near triangles get the contact shading of the new leaves (or lose
             that of the removed ones) baked in; their share and size are reported
  bounds     T004's overall bounds lie inside T003's (Godot Y-up, from the GLB accessors' vertices)
Reports, as diagnostics, the vine's two-sided surface area and triangle count for T002, T003 and T004, and the share
of the vine's area in the T003 doorway zone (see check_t003.py; the T004 foot clump lies on the ground in front of
the doorway's right corner, which that zone counts). The visible doorway is gated on the rendered straight-on mask
in t004_sheet.py, which is what the play camera sees.
"""
import sys, json, struct, hashlib, io
import numpy as np
from PIL import Image

T2, T3, T4, REP = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
WRAP, PAINT_TOL, PAINT_FAR_MAX, NEAR_CELLS = 0.10, 6, 0.001, 2
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    raw = open(path, "rb").read()
    clen = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + clen])
    off = 20 + clen
    blen = struct.unpack_from("<I", raw, off)[0]
    binc = raw[off + 8:off + 8 + blen]
    return gj, binc, hashlib.sha256(raw).hexdigest()


def accessor(gj, binc, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    n, k, dt = a["count"], NC[a["type"]], np.dtype(CT[a["componentType"]])
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0) or k * dt.itemsize
    if stride == k * dt.itemsize:
        arr = np.frombuffer(binc, dtype=dt, count=n * k, offset=start).reshape(n, k)
    else:
        rows = [np.frombuffer(binc, dtype=dt, count=k, offset=start + r * stride) for r in range(n)]
        arr = np.array(rows)
    return arr


def meshes(gj, binc):
    out = {}
    for node in gj["nodes"]:
        if "mesh" not in node:
            continue
        part = node["name"].rsplit("_", 1)[1]
        prims = []
        for p in gj["meshes"][node["mesh"]]["primitives"]:
            at = p["attributes"]
            idx = accessor(gj, binc, p["indices"]).ravel()
            prims.append({"material": gj["materials"][p["material"]]["name"], "idx": idx,
                          **{k: accessor(gj, binc, at[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT") if k in at},
                          "raw": {k: bytes(accessor(gj, binc, at[k]).tobytes()) for k in at}})
        out[part] = prims
    return out


def albedo(gj, binc):
    mat = gj["materials"][0]
    img = gj["images"][gj["textures"][mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]
    bv = gj["bufferViews"][img["bufferView"]]
    data = binc[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGB")).astype(np.float64)


def sample(tex, uv):
    """bilinear sample at glTF UVs (origin top left, texel centres at half integers)"""
    h, w = tex.shape[:2]
    x = np.clip(uv[:, 0] * w - 0.5, 0, w - 1.001)
    y = np.clip(uv[:, 1] * h - 0.5, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return ((tex[y0, x0] * (1 - fx) + tex[y0, x0 + 1] * fx) * (1 - fy) +
            (tex[y0 + 1, x0] * (1 - fx) + tex[y0 + 1, x0 + 1] * fx) * fy)


G, M, SHA, TEX = {}, {}, {}, {}
for key, path in (("t002", T2), ("t003", T3), ("t004", T4)):
    gj, binc, SHA[key] = read_glb(path)
    M[key] = meshes(gj, binc)
    TEX[key] = albedo(gj, binc)
fails = []
rep = {"glb_sha256": SHA, "preserved": {}, "paint_tolerance_srgb": PAINT_TOL, "paint_far_max_area_share": PAINT_FAR_MAX,
       "near_cells_0p1m": NEAR_CELLS, "paint": {}}
m3, m4 = M["t003"], M["t004"]
old = {r.tobytes() for p in m3["Vine"] for r in p["POSITION"]}
new = {r.tobytes() for p in m4["Vine"] for r in p["POSITION"]}
added = [r for p in m4["Vine"] for r in p["POSITION"] if r.tobytes() not in old]
removed = [r for p in m3["Vine"] for r in p["POSITION"] if r.tobytes() not in new]
rep["changed_vine_vertices"] = {"added_in_t004": len(added), "removed_from_t003": len(removed)}
changed = np.array(added + removed, dtype=np.float64)
cells = {tuple(c) for c in np.floor(changed / 0.1).astype(int)}
near_cells = {(a + i, b + j, c + k) for a, b, c in cells for i in range(-NEAR_CELLS, NEAR_CELLS + 1)
              for j in range(-NEAR_CELLS, NEAR_CELLS + 1) for k in range(-NEAR_CELLS, NEAR_CELLS + 1)}

for part in ("Canvas", "Poles"):
    p3, p4 = m3.get(part), m4.get(part)
    if p3 is None or p4 is None or len(p3) != len(p4):
        fails.append("%s: missing or different primitive count" % part)
        continue
    for k, (a, b) in enumerate(zip(p3, p4)):
        key = "%s/%d/%s" % (part, k, a["material"])
        r = {"material_same": a["material"] == b["material"], "triangles": [len(a["idx"]) // 3, len(b["idx"]) // 3],
             "vertices": [len(a["POSITION"]), len(b["POSITION"])]}
        same_tri = len(a["idx"]) == len(b["idx"])
        for att in ("POSITION", "NORMAL"):
            corners_same = same_tri and np.array_equal(a[att][a["idx"]].view(np.uint32), b[att][b["idx"]].view(np.uint32))
            r[att + "_per_corner_bit_identical"] = bool(corners_same)
            r[att + "_accessor_bytes_identical"] = a["raw"][att] == b["raw"][att]
            if not corners_same:
                fails.append("%s: %s differs" % (key, att))
        r["indices_bytes_identical"] = a["idx"].tobytes() == b["idx"].tobytes()
        for att in ("TEXCOORD_0", "TANGENT"):
            r[att + "_accessor_bytes_identical"] = a["raw"].get(att) == b["raw"].get(att)
            if same_tri and att in a and att in b:
                d_ = np.abs(a[att][a["idx"]].astype(np.float64) - b[att][b["idx"]].astype(np.float64))
                r[att + "_per_corner_bit_identical"] = bool(np.array_equal(a[att][a["idx"]].view(np.uint32),
                                                                         b[att][b["idx"]].view(np.uint32)))
                r[att + "_per_corner_max_abs_difference"] = float(d_.max())
        if not r["material_same"]:
            fails.append("%s: material differs" % key)
        rep["preserved"][key] = r
        if not same_tri:
            continue
        P = a["POSITION"].astype(np.float64)[a["idx"]].reshape(-1, 3, 3)
        area = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
        ca = sample(TEX["t003"], a["TEXCOORD_0"].astype(np.float64)[a["idx"]].reshape(-1, 3, 2).mean(1))
        cb = sample(TEX["t004"], b["TEXCOORD_0"].astype(np.float64)[b["idx"]].reshape(-1, 3, 2).mean(1))
        d = np.abs(ca - cb).max(1)
        moved = d > PAINT_TOL
        cen = P.mean(1)
        near = np.array([tuple(c_) in near_cells for c_ in np.floor(cen / 0.1).astype(int)])
        far = ~near
        where = {}
        for c_ in cen[moved]:
            cell = "%+.1f,%+.1f,%+.1f" % (c_[0], -c_[2], c_[1])          # Blender (x, y, z), 0.1 m cells
            where[cell] = where.get(cell, 0) + 1
        sh = lambda sel: round(float(area[moved & sel].sum() / max(area[sel].sum(), 1e-12)), 4)
        rep["paint"][key] = {"triangles_over_tolerance": int(moved.sum()),
                             "area_share_over_tolerance": round(float(area[moved].sum() / area.sum()), 4),
                             "near_changed_vine_area_share": round(float(area[near].sum() / area.sum()), 4),
                             "far_area_share_over_tolerance": sh(far), "near_area_share_over_tolerance": sh(near),
                             "far_max_channel_difference": round(float(d[far].max()), 1) if far.any() else 0.0,
                             "near_max_channel_difference": round(float(d[near].max()), 1) if near.any() else 0.0,
                             "triangles_identical_share": round(float((d == 0).mean()), 4),
                             "cells_blender_m": dict(sorted(where.items(), key=lambda kv: -kv[1])[:12])}
        if sh(far) > PAINT_FAR_MAX:
            fails.append("%s: paint away from the changed vine differs on %.2f %% of that area" % (key, 100 * sh(far)))


def bounds(ms):
    pts = np.concatenate([p["POSITION"] for prims in ms.values() for p in prims])
    return pts.min(0), pts.max(0)


B = {k: bounds(M[k]) for k in M}
rep["bounds_godot_yup_m"] = {k: [v[0].round(4).tolist(), v[1].round(4).tolist()] for k, v in B.items()}
if (B["t004"][0] < B["t003"][0] - 1e-5).any() or (B["t004"][1] > B["t003"][1] + 1e-5).any():
    fails.append("T004 bounds outside T003's")


def door_share(ms):
    tot = door = wrap = 0.0
    for p in ms["Vine"]:
        P = p["POSITION"].astype(np.float64)[p["idx"]].reshape(-1, 3, 3)
        area = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
        c = P.mean(1)
        x, y, z = c[:, 0], -c[:, 2], c[:, 1]          # Godot Y-up back to Blender (x, y, z)
        dx = 1.02 * (1 - z / 1.28) - x
        front = (y < -0.70) & (x > 0.16) & (z > 0.03)
        tot += area.sum()
        door += area[front & (dx > WRAP)].sum()
        wrap += area[front & (dx > 0.05) & (dx <= WRAP)].sum()
    return round(door / tot, 4), round(tot, 4), round(wrap / tot, 4)


DS = {k: door_share(M[k]) for k in M}
rep["vine_area_m2_two_sided"] = {k: v[1] for k, v in DS.items()}
rep["vine_area_in_t003_doorway_zone_share"] = {k: v[0] for k, v in DS.items()}
rep["vine_area_in_t003_doorway_zone_m2"] = {k: round(v[0] * v[1], 4) for k, v in DS.items()}
rep["vine_area_in_pole_wrap_zone_share"] = {k: v[2] for k, v in DS.items()}
rep["vine_triangles"] = {k: sum(len(p["idx"]) // 3 for p in M[k]["Vine"]) for k in M}
rep["fails"] = fails
rep["result"] = "PASS" if not fails else "FAIL"
json.dump(rep, open(REP, "w"), indent=1)
print("CHECK_T004", rep["result"], fails, json.dumps({k: [v["far_area_share_over_tolerance"], v["near_area_share_over_tolerance"]]
                                                        for k, v in rep["paint"].items()}))
sys.exit(1 if fails else 0)
