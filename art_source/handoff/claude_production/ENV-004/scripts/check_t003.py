"""ENV-004 T003 preservation and vine check (Fable). Plain Python 3 with numpy; reads both delivered GLBs directly.

  python3 check_t003.py <t002.glb> <t003.glb> <report.json>

Fails (exit 1) unless:
  preserved  for Canvas and Poles, every primitive's triangles are T002's: the POSITION and NORMAL of every triangle
             corner, in triangle order, are bit-identical (read through the index buffers, so a different vertex
             order or seam split from the re-packed atlas does not matter). The raw accessor bytes are compared and
             reported as well; TEXCOORD_0 and TANGENT are reported (they follow the re-packed atlas)
  bounds     T003's overall bounds lie inside T002's (Godot Y-up, from the GLB accessors' vertices)
  doorway    no more than DOOR_MAX of the vine's surface area lies over the open doorway in the straight-on view
Reports the vine area over the doorway for both versions, and the area in the wrap zone just inside the pole. The
doorway, Blender metres: in front of the canvas (y < -0.70), right of the closed left door flap's edge (x > 0.16),
above the ground sheet (z > 0.03) and more than WRAP horizontally inside the front right pole's axis
(x < 1.02 (1 - z / 1.28) - WRAP). WRAP 0.10 m is the pole radius (about 0.045) plus the stem winding round it
(0.065 from the axis, 0.083 horizontally on the 38.6 degree pole). The wrap zone is 0.05 to WRAP inside the axis.
A triangle counts by its centroid.
"""
import sys, json, struct, hashlib
import numpy as np

T2, T3, REP = sys.argv[1], sys.argv[2], sys.argv[3]
DOOR_MAX, WRAP = 0.01, 0.10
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


g2, b2, sha2 = read_glb(T2)
g3, b3, sha3 = read_glb(T3)
m2, m3 = meshes(g2, b2), meshes(g3, b3)
fails = []
rep = {"t002_glb_sha256": sha2, "t003_glb_sha256": sha3, "preserved": {}, "door_max_share": DOOR_MAX}

for part in ("Canvas", "Poles"):
    p2, p3 = m2.get(part), m3.get(part)
    if p2 is None or p3 is None or len(p2) != len(p3):
        fails.append("%s: missing or different primitive count" % part)
        continue
    for k, (a, b) in enumerate(zip(p2, p3)):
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
        if not r["material_same"]:
            fails.append("%s: material differs" % key)
        rep["preserved"][key] = r


def bounds(ms):
    pts = np.concatenate([p["POSITION"] for prims in ms.values() for p in prims])
    return pts.min(0), pts.max(0)


mn2, mx2 = bounds(m2)
mn3, mx3 = bounds(m3)
rep["bounds_godot_yup_m"] = {"t002": [mn2.round(4).tolist(), mx2.round(4).tolist()],
                             "t003": [mn3.round(4).tolist(), mx3.round(4).tolist()]}
if (mn3 < mn2 - 1e-5).any() or (mx3 > mx2 + 1e-5).any():
    fails.append("T003 bounds outside T002's")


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


rep["vine_area_over_doorway_share"] = {"t002": door_share(m2)[0], "t003": door_share(m3)[0]}
rep["vine_area_m2_two_sided"] = {"t002": door_share(m2)[1], "t003": door_share(m3)[1]}
rep["vine_area_in_pole_wrap_zone_share"] = {"t002": door_share(m2)[2], "t003": door_share(m3)[2]}
if rep["vine_area_over_doorway_share"]["t003"] > DOOR_MAX:
    fails.append("vine over the doorway")
rep["vine_triangles"] = {"t002": sum(len(p["idx"]) // 3 for p in m2["Vine"]),
                         "t003": sum(len(p["idx"]) // 3 for p in m3["Vine"])}
rep["fails"] = fails
rep["result"] = "PASS" if not fails else "FAIL"
json.dump(rep, open(REP, "w"), indent=1)
print("CHECK_T003", rep["result"], fails, json.dumps(rep["vine_area_over_doorway_share"]))
sys.exit(1 if fails else 0)
