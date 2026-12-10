"""ENV-003 O008 held-trunk check (Fable). Plain python3 with numpy; no Blender. Reads the GLBs directly and compares
the trunk node's triangles: every triangle's three positions and three UVs, as exported, sorted, must be identical
between each held GLB and O008 (exact float equality). Also compares the two bark images byte for byte.

  python3 o008_trunk_check.py <oak_o008.glb> <out.json> <held.glb> [<held.glb> ...]
"""
import json, struct, sys, hashlib
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path):
    raw = open(path, "rb").read()
    cl = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20:20 + cl])
    return j, raw[20 + cl + 8:]


def acc(j, b, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    n = NC[a["type"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    dt = np.dtype(CT[a["componentType"]])
    stride = bv.get("byteStride", dt.itemsize * n)
    if stride == dt.itemsize * n:
        return np.frombuffer(b, dt, a["count"] * n, off).reshape(a["count"], n)
    return np.array([np.frombuffer(b, dt, n, off + k * stride) for k in range(a["count"])])


def trunk(path):
    j, b = load(path)
    node = [n for n in j["nodes"] if n.get("name", "").endswith("_Trunk")][0]
    out = {}
    for p in j["meshes"][node["mesh"]]["primitives"]:
        mat = j["materials"][p["material"]]["name"]
        idx = acc(j, b, p["indices"]).ravel().astype(np.int64)
        pos = acc(j, b, p["attributes"]["POSITION"])[idx].reshape(-1, 9)
        uv = acc(j, b, p["attributes"]["TEXCOORD_0"])[idx].reshape(-1, 6)
        t = np.concatenate([pos, uv], axis=1)
        out[mat] = t[np.lexsort(t.T[::-1])]
    imgs = {}
    for im in j.get("images", []):
        bv = j["bufferViews"][im["bufferView"]]
        imgs[im["name"]] = hashlib.sha256(b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]).hexdigest()
    return out, imgs


b, ib = trunk(sys.argv[1])
rep = {"o008": sys.argv[1].split("/")[-1], "against": {}}
ok = True
for path in sys.argv[3:]:
    a, ia = trunk(path)
    r = {"materials": {}, "images": {}}
    good = sorted(a) == sorted(b)
    for m in sorted(a):
        same = m in b and a[m].shape == b[m].shape and bool(np.array_equal(a[m], b[m]))
        r["materials"][m] = {"held_triangles": int(len(a[m])), "o008_triangles": int(len(b[m])) if m in b else 0,
                             "positions_and_uvs_identical": same}
        good = good and same
    for n in ("oak_bark_grain", "oak_bark_moss"):
        same = n in ia and n in ib and ia[n] == ib[n]
        r["images"][n] = {"held_sha256": ia.get(n), "o008_sha256": ib.get(n), "identical": same}
        good = good and same
    r["result"] = "PASS" if good else "FAIL"
    rep["against"][path.split("/")[-1]] = r
    ok = ok and good
    print("TRUNK_HELD", path.split("/")[-1], r["result"], json.dumps(r["materials"]),
          {k: v["identical"] for k, v in r["images"].items()})
rep["result"] = "PASS" if ok else "FAIL"
json.dump(rep, open(sys.argv[2], "w"), indent=1)
sys.exit(0 if ok else 1)
