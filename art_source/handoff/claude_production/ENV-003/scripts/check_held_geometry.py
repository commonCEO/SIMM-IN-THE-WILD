"""ENV-003 held-geometry check for a fill pass (Fable). Shows that a filled crown only ADDS to its control.

  python3 check_held_geometry.py <control.glb> <filled.glb> [report.json]

Meshes are matched by node-name suffix (_Trunk, _Foliage), so O005 and O006 names compare. For each mesh, every
control triangle is looked up, as its three vertex positions rounded to 0.01 mm (order-free), among the filled
mesh's triangles. Reports how many control triangles are held unchanged, how many are missing and how many are new.
"""
import json, struct, sys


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


def tris(gj, binc, mesh_index):
    out = []
    for p in gj["meshes"][mesh_index]["primitives"]:
        pos = acc_bytes(gj, binc, p["attributes"]["POSITION"])
        P = [tuple(round(x, 5) for x in struct.unpack_from("<3f", pos, 12 * k)) for k in range(len(pos) // 12)]
        a = gj["accessors"][p["indices"]]
        fmt = {5121: "B", 5123: "H", 5125: "I"}[a["componentType"]]
        ib = acc_bytes(gj, binc, p["indices"])
        idx = struct.unpack("<%d%s" % (a["count"], fmt), ib)
        for k in range(0, len(idx), 3):
            out.append(tuple(sorted((P[idx[k]], P[idx[k + 1]], P[idx[k + 2]]))))
    return out


def by_suffix(gj):
    return {nd["name"].rsplit("_", 1)[-1]: nd["mesh"] for nd in gj["nodes"] if "mesh" in nd}


c_gj, c_bin = load(sys.argv[1])
f_gj, f_bin = load(sys.argv[2])
cm, fm = by_suffix(c_gj), by_suffix(f_gj)
rep = {"control": sys.argv[1].rsplit("/", 1)[-1], "filled": sys.argv[2].rsplit("/", 1)[-1], "meshes": {}}
for suf in sorted(cm):
    ct = tris(c_gj, c_bin, cm[suf])
    ft = tris(f_gj, f_bin, fm[suf])
    fset = {}
    for t in ft:
        fset[t] = fset.get(t, 0) + 1
    held = 0
    for t in ct:
        if fset.get(t, 0) > 0:
            fset[t] -= 1
            held += 1
    rep["meshes"][suf] = {"control_tris": len(ct), "filled_tris": len(ft), "control_tris_held": held,
                          "control_tris_missing": len(ct) - held, "new_tris": len(ft) - held}
print(json.dumps(rep, indent=1))
if len(sys.argv) > 3:
    json.dump(rep, open(sys.argv[3], "w"), indent=1)
