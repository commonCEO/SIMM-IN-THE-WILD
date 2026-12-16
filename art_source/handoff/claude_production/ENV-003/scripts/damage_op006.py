"""ENV-003 OP006 damage tests for check_op006.py (Fable). Writes one damaged copy of the delivered GLB:

  python3 damage_op006.py <mode> <oak_op006.glb> <oak_op005.glb> <out_dir>    ->  <out_dir>/oak_op006.glb

then run check_op006.py on <out_dir>/oak_op006.glb with the same OP005 GLB, OP004 GLB and build info as the
delivery. The control copy must pass; every other copy must fail. Modes (glTF axes: y is up):
  control          the GLB unchanged
  op005_as_op006   OP005's GLB with every name changed to OP006's
  foliage_move     one foliage vertex 1 mm higher
  foliage_low      one foliage vertex at 1.50 m
  palette_rename   the foliage material's roughness factor 0.5
  trunk_wide       one trunk vertex near 1.0 m pushed out to 0.296 m from the axis
  leg_zone         one wood vertex 0.47 m or more from the axis lifted to 0.20 m
  kept_move        one kept wood vertex above 2.0 m moved 1 mm
  kept_uv          the u of one kept wood vertex above 2.0 m moved 0.01 tile
  seam_low         the u of one wood vertex at 0.6 to 0.8 m, within 0.32 m of the axis, moved 0.3 tile
  hole             the first wood triangle at 0.6 to 0.8 m replaced by a copy of the second
  flip             the first wood triangle at 0.6 to 0.8 m with its winding reversed
  bark_factor      the bark material's roughness factor 0.5
  node_move        the trunk node given a translation of 1 cm upwards
  foliage_normal   one foliage normal scaled by 0.98
  head_gap         one trunk vertex near 1.30 m, below 1.38 m, pushed out to 0.33 m from the axis
New for OP006:
  tuck_low         the wood vertex farthest from the axis at 0.50 to 0.60 m pushed out to 0.266 m
  tuck_high        the wood vertex farthest from the axis at 1.17 to 1.21 m pushed out to 0.259 m
  toe_high         the highest wood vertex 0.52 m or more from the axis (below 0.10 m) lifted to 0.070 m
  ground_out       every wood vertex below 0.06 m with x above 0.40 m moved 0.05 m further along +x
  belt             every wood vertex at 0.60 to 0.70 m moved 6% of its distance towards the axis
"""
import sys, json, struct, os
import numpy as np
mode, G6, G5, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(out, exist_ok=True)

def read(p):
    raw = bytearray(open(p, "rb").read()); jl = struct.unpack("<I", raw[12:16])[0]
    return raw, json.loads(bytes(raw[20:20 + jl])), 20 + jl + 8
raw, gj, B0 = read(G6)
def view(acc_i):
    a = gj["accessors"][acc_i]; bv = gj["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]])
    off = B0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    arr = np.frombuffer(bytes(raw[off:off + a["count"] * n * dt.itemsize]), dtype=dt).reshape(a["count"], n).copy()
    return arr, off
def put(arr, off):
    b = arr.tobytes(); raw[off:off + len(b)] = b
def setjson(gj_):
    global raw
    j = json.dumps(gj_, separators=(",", ":")).encode()
    old = struct.unpack("<I", raw[12:16])[0]
    j += b" " * ((old - len(j)) if len(j) <= old else (-len(j)) % 4)
    raw = bytearray(raw[:12] + struct.pack("<I", len(j)) + raw[16:20] + j + raw[20 + old:])
    struct.pack_into("<I", raw, 8, len(raw))
tn = next(n for n in gj["nodes"] if n["name"].endswith("_Trunk")); tp = gj["meshes"][tn["mesh"]]["primitives"][0]
fn = next(n for n in gj["nodes"] if n["name"].endswith("_Foliage")); fp = gj["meshes"][fn["mesh"]]["primitives"][0]
TP, tpo = view(tp["attributes"]["POSITION"]); TUV, tuo = view(tp["attributes"]["TEXCOORD_0"])
TI, tio = view(tp["indices"]); TI3 = TI.reshape(-1, 3)
FP, fpo = view(fp["attributes"]["POSITION"]); FN, fno = view(fp["attributes"]["NORMAL"])
h = TP[:, 1]; rho = np.hypot(TP[:, 0], TP[:, 2])          # glTF: y is up
if mode == "control":
    pass
elif mode == "op005_as_op006":
    raw5, gj5, B5 = read(G5)
    j = bytes(raw5[20:20 + struct.unpack("<I", raw5[12:16])[0]]).replace(b"op005", b"op006").replace(b"OP005", b"OP006")
    raw = bytearray(raw5[:20] + j + raw5[20 + len(j):])
elif mode == "foliage_move":
    FP[10, 1] += 0.001; put(FP, fpo)
elif mode == "foliage_low":
    FP[10, 1] = 1.50; put(FP, fpo)
elif mode == "palette_rename":
    for m in gj["materials"]:
        if "foliage" in m["name"]:
            m["pbrMetallicRoughness"]["roughnessFactor"] = 0.5
    setjson(gj)
elif mode == "trunk_wide":
    k = int(np.argmin(np.abs(h - 1.0) + (rho < 0.2)))
    s = 0.296 / rho[k]; TP[k, 0] *= s; TP[k, 2] *= s; put(TP, tpo)
elif mode == "leg_zone":
    k = int(np.argmax((rho > 0.47) & (h > 0.02) & (h < 0.10)))
    TP[k, 1] = 0.20; put(TP, tpo)
elif mode == "kept_move":
    k = int(np.argmax(h > 2.0)); TP[k, 0] += 0.001; put(TP, tpo)
elif mode == "kept_uv":
    k = int(np.argmax(h > 2.0)); TUV[k, 0] += 0.01; put(TUV, tuo)
elif mode == "seam_low":
    k = int(np.argmax((h > 0.6) & (h < 0.8) & (rho < 0.32))); TUV[k, 0] += 0.3; put(TUV, tuo)
elif mode == "hole":
    ts = [i for i in range(len(TI3)) if h[TI3[i]].min() > 0.6 and h[TI3[i]].max() < 0.8]
    TI3[ts[0]] = TI3[ts[1]]; put(TI3.reshape(-1, 1).astype(TI.dtype), tio)
elif mode == "flip":
    ts = [i for i in range(len(TI3)) if h[TI3[i]].min() > 0.6 and h[TI3[i]].max() < 0.8]
    a = TI3[ts[0]].copy(); TI3[ts[0]] = a[[0, 2, 1]]; put(TI3.reshape(-1, 1).astype(TI.dtype), tio)
elif mode == "bark_factor":
    for m in gj["materials"]:
        if "bark" in m["name"]:
            m["pbrMetallicRoughness"]["roughnessFactor"] = 0.5
    setjson(gj)
elif mode == "node_move":
    tn["translation"] = [0.0, 0.01, 0.0]; setjson(gj)
elif mode == "foliage_normal":
    FN[5] = FN[5] * 0.98; put(FN, fno)
elif mode == "head_gap":
    k = int(np.argmin(np.abs(h - 1.30) + (rho < 0.2) * 9 + (h > 1.38) * 9))
    s = 0.33 / rho[k]; TP[k, 0] *= s; TP[k, 2] *= s; put(TP, tpo)
elif mode == "tuck_low":
    k = int(np.argmax(rho * ((h > 0.50) & (h < 0.60))))
    s = 0.266 / rho[k]; TP[k, 0] *= s; TP[k, 2] *= s; put(TP, tpo)
elif mode == "tuck_high":
    k = int(np.argmax(rho * ((h > 1.17) & (h < 1.21))))
    s = 0.259 / rho[k]; TP[k, 0] *= s; TP[k, 2] *= s; put(TP, tpo)
elif mode == "toe_high":
    k = int(np.argmax(h * ((rho >= 0.52) & (h < 0.10)) - 9 * ~((rho >= 0.52) & (h < 0.10))))
    TP[k, 1] = 0.070; put(TP, tpo)
elif mode == "ground_out":
    m = (h < 0.06) & (TP[:, 0] > 0.40)
    TP[m, 0] += 0.05; put(TP, tpo)
elif mode == "belt":
    m = (h > 0.60) & (h < 0.70)
    TP[m, 0] *= 0.94; TP[m, 2] *= 0.94; put(TP, tpo)
else:
    raise SystemExit("unknown mode")
open(out + "/oak_op006.glb", "wb").write(raw)
