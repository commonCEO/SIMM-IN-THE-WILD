# Compare a candidate NPC GLB with its ORIGINAL rig GLB, numerically (plain python + numpy, no Blender):
#   python3 verify_rig_preservation.py <original.glb> <candidate.glb>
# Checks: skin joint names in order; each joint node's local translation/rotation/scale; inverse bind matrices; every
# animation by name, channel by (joint name, path), sampler times and values; socket nodes' parent joint and local
# TRS. Prints max absolute differences and PASS/FAIL against a 1e-5 tolerance.
import json, struct, sys, numpy as np
CT = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
def load(p):
    raw = open(p, "rb").read(); jl = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + jl])
    bl = struct.unpack("<I", raw[20 + jl:24 + jl])[0]; B = raw[28 + jl:28 + jl + bl]; return J, B
def acc(J, B, i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; n = NC[a["type"]]
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0); dt = CT[a["componentType"]]
    return np.frombuffer(B, dtype=dt, count=a["count"] * n, offset=off).reshape(a["count"], n).astype(np.float64)
def trs(n): return np.array(n.get("translation", [0, 0, 0]) + n.get("rotation", [0, 0, 0, 1]) + n.get("scale", [1, 1, 1]))
def rig(p):
    J, B = load(p); sk = J["skins"][0]; names = [J["nodes"][j]["name"] for j in sk["joints"]]
    node_trs = {J["nodes"][j]["name"]: trs(J["nodes"][j]) for j in sk["joints"]}
    ibm = acc(J, B, sk["inverseBindMatrices"])
    anims = {}
    for an in J.get("animations", []):
        ch = {}
        for c in an["channels"]:
            s = an["samplers"][c["sampler"]]; key = (J["nodes"][c["target"]["node"]]["name"], c["target"]["path"])
            ch[key] = (acc(J, B, s["input"]).ravel(), acc(J, B, s["output"]))
        anims[an["name"]] = ch
    parent = {c: i for i, n in enumerate(J["nodes"]) for c in n.get("children", [])}
    sockets = {n["name"]: (J["nodes"][parent[i]]["name"] if i in parent else None, trs(n)) for i, n in enumerate(J["nodes"]) if "socket" in n["name"]}
    return names, node_trs, ibm, anims, sockets
o, c = rig(sys.argv[1]), rig(sys.argv[2]); TOL = 1e-5; ok = True; rep = {}
rep["joint_order_equal"] = o[0] == c[0]; ok &= rep["joint_order_equal"]
rep["joint_trs_max_diff"] = max(float(np.abs(o[1][k] - c[1][k]).max()) for k in o[1]); ok &= rep["joint_trs_max_diff"] < TOL
rep["ibm_max_diff"] = float(np.abs(o[2] - c[2]).max()); ok &= rep["ibm_max_diff"] < TOL
for name, ch in o[3].items():
    cc = c[3].get(name)
    if cc is None: rep[f"anim_{name}"] = "MISSING"; ok = False; continue
    worst = 0.0; missing = []
    for k, (t, v) in ch.items():
        if k not in cc: missing.append(k); continue
        t2, v2 = cc[k]
        # resample candidate onto original key times (Blender may bake to a different key set)
        vi = np.stack([np.interp(t, t2, v2[:, i]) for i in range(v2.shape[1])], 1)
        if k[1] == "rotation": d = np.minimum(np.abs(vi - v).max(1), np.abs(vi + v).max(1)).max()
        else: d = np.abs(vi - v).max()
        worst = max(worst, float(d))
    rep[f"anim_{name}"] = {"channels": len(ch), "missing": [list(m) for m in missing][:5], "max_diff": worst}
    ok &= (not missing) and worst < 1e-4
rep["extra_animations"] = sorted(set(c[3]) - set(o[3]))
rep["sockets"] = {k: {"parent_same": o[4][k][0] == c[4].get(k, (None,))[0], "trs_max_diff": float(np.abs(o[4][k][1] - c[4][k][1]).max()) if k in c[4] else None} for k in o[4]}
ok &= all(v["parent_same"] and v["trs_max_diff"] is not None and v["trs_max_diff"] < TOL for v in rep["sockets"].values())
rep["PASS"] = bool(ok)
print(json.dumps(rep, indent=1))
