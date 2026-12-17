"""ENV-003 OP007 damage test (Fable): shows that check_op007.py fails a GLB that breaks what it rules on. Writes damaged
copies of oak_op007.glb into a scratch folder, runs check_op007.py on each and records the result.

  python3 damage_op007.py <oak_op007.glb> <oak_op006.glb> <oak_op007_build_info.json> <renders dir> <scratch dir> <damage_op007.json>

Cases (each changes the binary chunk only; the JSON chunk and the file's length stay as they are):
  control    the delivered GLB, unchanged: must pass
  wood       one trunk vertex moved 1 mm along glTF +X: must fail wood_unchanged
  bark       one byte of the embedded bark PNG changed: must fail bark_unchanged
  palette    one byte of the embedded palette PNG changed: must fail palette_unchanged
  volume     one corner of the supporting volume moved 1 mm: must fail volumes_kept
  lowered    the lowest leaf (all 12 corners) moved 0.05 m down: must fail clearance and bounds
  tentward   the leaf that reaches furthest towards +X (the tent) moved 0.05 m further: must fail bounds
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

GLB, GLB6, INFO, REN, TMP, OUT = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
VOL_TRIS, LEAF_TRIS = 14063, 20
raw = bytearray(open(GLB, "rb").read())
jl = struct.unpack_from("<I", raw, 12)[0]
js = json.loads(bytes(raw[20:20 + jl]))
BIN0 = 28 + jl
nodes = {n["name"]: n for n in js["nodes"]}


def prim(part):
    return js["meshes"][nodes["ENV003_Oak_OP007_%s" % part]["mesh"]]["primitives"][0]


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
leaves = fol[VOL_TRIS:].reshape(-1, LEAF_TRIS * 3)
leaf_far = leaves[pos[leaves][:, :, 0].max(1).argmax()]
leaf_low = leaves[pos[leaves][:, :, 1].min(1).argmin()]
cases = {}
os.makedirs(TMP, exist_ok=True)
for mode in ("control", "wood", "bark", "palette", "volume", "lowered", "tentward"):
    b = bytearray(raw)
    if mode == "wood":
        move(b, "Trunk", [int(indices("Trunk")[100, 0])], (0.001, 0, 0))
    elif mode in ("bark", "palette"):
        off, n = image_off("oak_op007_bark" if mode == "bark" else "oak_op007_palette")
        k = off + n // 2
        b[k] = (b[k] + 1) % 256
    elif mode == "volume":
        move(b, "Foliage", [int(fol[10, 0])], (0, 0.001, 0))
    elif mode == "lowered":
        move(b, "Foliage", leaf_low, (0, -0.05, 0))
    elif mode == "tentward":
        move(b, "Foliage", leaf_far, (0.05, 0, 0))
    path = os.path.join(TMP, "damage_%s.glb" % mode)
    open(path, "wb").write(bytes(b))
    rep = os.path.join(TMP, "damage_%s.json" % mode)
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_op007.py"), path, GLB6, INFO, REN, rep], capture_output=True, text=True)
    res = json.load(open(rep))
    cases[mode] = {"mode": mode, "glb_sha256": hashlib.sha256(bytes(b)).hexdigest(), "exit": r.returncode,
                   "rules_failed": sorted(k for k, v in res["rules"].items() if not v["pass"])}
    print(mode, r.returncode, cases[mode]["rules_failed"])
expect = {"control": [], "wood": ["wood_unchanged"], "bark": ["bark_unchanged"], "palette": ["palette_unchanged"],
          "volume": ["volumes_kept"], "lowered": ["bounds", "clearance"], "tentward": ["bounds"]}
ok = all(set(expect[m]) <= set(c["rules_failed"]) and (c["exit"] == 0) == (m == "control") for m, c in cases.items())
json.dump({"how": "python3 damage_op007.py: damaged copies of oak_op007.glb (binary chunk only) checked by check_op007.py; the copies are not kept",
           "glb_sha256": hashlib.sha256(bytes(raw)).hexdigest(), "expected_failures": expect,
           "cases": list(cases.values()), "result": "PASS" if ok else "FAIL"}, open(OUT, "w"), indent=1)
print("DAMAGE", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
