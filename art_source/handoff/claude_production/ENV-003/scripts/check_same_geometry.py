"""ENV-003 geometry identity check (Fable). Compares two GLBs mesh by mesh, by node name.

  python3 check_same_geometry.py <control.glb> <variant.glb> [report.json]

For every mesh node, every primitive: the raw bytes of the POSITION, NORMAL and index accessors must be identical.
TEXCOORD_0 is reported (it is allowed to differ: that is where colour roles live). Exit 1 on any geometry difference.
"""
import hashlib, json, struct, sys


def load(path):
    raw = open(path, "rb").read()
    clen = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + clen])
    off = 20 + clen
    blen = struct.unpack_from("<I", raw, off)[0]
    binc = raw[off + 8:off + 8 + blen]
    return gj, binc


def acc_bytes(gj, binc, i):
    a = gj["accessors"][i]
    bv = gj["bufferViews"][a["bufferView"]]
    comp = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", comp * n)
    if stride == comp * n:
        return binc[start:start + a["count"] * comp * n]
    return b"".join(binc[start + k * stride:start + k * stride + comp * n] for k in range(a["count"]))


def meshes(gj, binc):
    out = {}
    for nd in gj["nodes"]:
        if "mesh" not in nd:
            continue
        prims = []
        for p in gj["meshes"][nd["mesh"]]["primitives"]:
            d = {k: hashlib.sha256(acc_bytes(gj, binc, p["attributes"][k])).hexdigest()
                 for k in ("POSITION", "NORMAL", "TEXCOORD_0") if k in p["attributes"]}
            d["indices"] = hashlib.sha256(acc_bytes(gj, binc, p["indices"])).hexdigest()
            prims.append(d)
        out[nd["name"]] = prims
    return out


a, b = meshes(*load(sys.argv[1])), meshes(*load(sys.argv[2]))
rep = {"control": sys.argv[1].split("/")[-1], "variant": sys.argv[2].split("/")[-1], "meshes": {}, "geometry_identical": True}
if sorted(a) != sorted(b):
    rep["geometry_identical"] = False
    rep["node_names"] = {"control": sorted(a), "variant": sorted(b)}
for name in sorted(set(a) & set(b)):
    pa, pb = a[name], b[name]
    rows = []
    for k in range(max(len(pa), len(pb))):
        x, y = (pa[k] if k < len(pa) else {}), (pb[k] if k < len(pb) else {})
        row = {key: (x.get(key) == y.get(key)) for key in ("POSITION", "NORMAL", "indices", "TEXCOORD_0")}
        if not (row["POSITION"] and row["NORMAL"] and row["indices"]):
            rep["geometry_identical"] = False
        row["POSITION_sha256"] = x.get("POSITION")
        rows.append(row)
    rep["meshes"][name] = rows
print(json.dumps(rep, indent=1))
if len(sys.argv) > 3:
    json.dump(rep, open(sys.argv[3], "w"), indent=1)
sys.exit(0 if rep["geometry_identical"] else 1)
