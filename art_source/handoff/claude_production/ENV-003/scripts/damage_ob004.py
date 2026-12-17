"""ENV-003 OB004 damage test (Fable): shows that check_ob004.py fails a GLB that breaks what it rules on. Writes damaged
copies of oak_ob004.glb into a scratch folder, runs check_ob004.py on each and records the result.

  python3 damage_ob004.py <oak_ob004.glb> <oak_ob003.glb> <oak_ob004_build_info.json> <renders dir> <scratch dir> <damage_ob004.json>

Cases (each changes the binary chunk only; the JSON chunk and the file's length stay as they are):
  control    the delivered GLB, unchanged: must pass
  wood       one trunk vertex moved 1 mm along glTF +X: must fail wood_unchanged
  bark       one byte of the embedded bark PNG changed: must fail bark_unchanged
  palette    one byte of the embedded palette PNG changed: must fail palette_unchanged
  volume     one corner of the supporting volume moved 1 mm: must fail volumes_kept
  lowered    the leaf with the lowest corner (all its corners) moved 0.05 m down: must fail clearance
  outward    the leaf with the corner furthest from the axis moved 0.05 m further out: must fail bounds
  uv         one corner of one leaf given a v between two palette rows: must fail leaves
The mask rules read the frames, which do not change, so they pass in every case.
"""
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys

import numpy as np

GLB, GLB3, INFO, REN, TMP, OUT = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
VOL_TRIS = 4184
raw = bytearray(open(GLB, "rb").read())
jl = struct.unpack_from("<I", raw, 12)[0]
js = json.loads(bytes(raw[20:20 + jl]))
BIN0 = 28 + jl
nodes = {n["name"]: n for n in js["nodes"]}


def prim(part):
    return js["meshes"][nodes["ENV003_Oak_OB004_%s" % part]["mesh"]]["primitives"][0]


def acc_off(i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    return BIN0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0), a["count"]


def indices(part):
    off, n = acc_off(prim(part)["indices"])
    ct = js["accessors"][prim(part)["indices"]]["componentType"]
    dt = {5125: np.uint32, 5123: np.uint16}[ct]
    return np.frombuffer(bytes(raw), dtype=dt, count=n, offset=off).reshape(-1, 3)


def move(buf, part, verts, delta):
    off, _ = acc_off(prim(part)["attributes"]["POSITION"])
    for v in sorted(set(int(x) for x in verts)):
        p = np.frombuffer(bytes(buf[off + 12 * v:off + 12 * v + 12]), dtype=np.float32) + np.array(delta, dtype=np.float32)
        buf[off + 12 * v:off + 12 * v + 12] = p.astype(np.float32).tobytes()


def image_off(name):
    im = next(i for i in js["images"] if i["name"] == name)
    bv = js["bufferViews"][im["bufferView"]]
    return BIN0 + bv.get("byteOffset", 0), bv["byteLength"]


fol = indices("Foliage")
p_off, p_n = acc_off(prim("Foliage")["attributes"]["POSITION"])
pos = np.frombuffer(bytes(raw), dtype=np.float32, count=3 * p_n, offset=p_off).reshape(-1, 3)
lt = fol[VOL_TRIS:]
_, pid = np.unique(pos, axis=0, return_inverse=True)
pid = pid.ravel()


def leaf_with(corner):
    """every vertex of the leaf that holds this corner: triangles joined by shared corner positions"""
    want, verts, grew = {int(pid[corner])}, set(), True
    while grew:
        grew = False
        for tri in lt:
            ps = {int(pid[c]) for c in tri}
            if ps & want and not ps <= want:
                want |= ps
                grew = True
    for tri in lt:
        if {int(pid[c]) for c in tri} <= want:
            verts |= {int(c) for c in tri}
    return sorted(verts)


lc = np.unique(lt.ravel())
leaf_low = leaf_with(int(lc[pos[lc][:, 1].argmin()]))
far_c = int(lc[np.hypot(pos[lc][:, 0], pos[lc][:, 2]).argmax()])
leaf_far = leaf_with(far_c)
out_dir = pos[far_c] * np.array([1, 0, 1], dtype=np.float32)
out_dir = out_dir / np.linalg.norm(out_dir)
uv_off, _ = acc_off(prim("Foliage")["attributes"]["TEXCOORD_0"])
cases = {}
os.makedirs(TMP, exist_ok=True)
for mode in ("control", "wood", "bark", "palette", "volume", "lowered", "outward", "uv"):
    b = bytearray(raw)
    if mode == "wood":
        move(b, "Trunk", [int(indices("Trunk")[100, 0])], (0.001, 0, 0))
    elif mode in ("bark", "palette"):
        off, n = image_off("oak_ob004_bark" if mode == "bark" else "oak_ob004_palette")
        k = off + n // 2
        b[k] = (b[k] + 1) % 256
    elif mode == "volume":
        move(b, "Foliage", [int(fol[10, 0])], (0, 0.001, 0))
    elif mode == "lowered":
        move(b, "Foliage", leaf_low, (0, -0.05, 0))
    elif mode == "outward":
        move(b, "Foliage", leaf_far, tuple(float(v) for v in out_dir * 0.05))
    elif mode == "uv":
        k = uv_off + 8 * int(lt[5, 0]) + 4
        v_ = np.frombuffer(bytes(b[k:k + 4]), dtype=np.float32)[0]
        b[k:k + 4] = np.float32(0.5 if abs(v_ - 0.5) > 0.1 else 0.25).tobytes()     # between two palette rows
    path = os.path.join(TMP, "damage_%s.glb" % mode)
    open(path, "wb").write(bytes(b))
    rep = os.path.join(TMP, "damage_%s.json" % mode)
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_ob004.py"), path, GLB3, INFO, REN, rep], capture_output=True, text=True)
    res = json.load(open(rep))
    cases[mode] = {"mode": mode, "glb_sha256": hashlib.sha256(bytes(b)).hexdigest(), "exit": r.returncode,
                   "rules_failed": sorted(k for k, v in res["rules"].items() if not v["pass"])}
    print(mode, r.returncode, cases[mode]["rules_failed"])
expect = {"control": [], "wood": ["wood_unchanged"], "bark": ["bark_unchanged"], "palette": ["palette_unchanged"],
          "volume": ["volumes_kept"], "lowered": ["clearance"], "outward": ["bounds"], "uv": ["leaves"]}
ok = all(set(expect[m]) <= set(c["rules_failed"]) and (c["exit"] == 0) == (m == "control") for m, c in cases.items())
json.dump({"how": "python3 damage_ob004.py: damaged copies of oak_ob004.glb (binary chunk only) checked by check_ob004.py; the copies are not kept",
           "glb_sha256": hashlib.sha256(bytes(raw)).hexdigest(), "expected_failures": expect,
           "cases": list(cases.values()), "result": "PASS" if ok else "FAIL"}, open(OUT, "w"), indent=1)
print("DAMAGE", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
