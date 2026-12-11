"""ENV-005 pine PA001: independent preservation check (Fable). Plain python3 with numpy and PIL.

  python3 check_pa001_preservation.py <pine_p005.glb> <pine_p005_pa001.glb> <report.json>

Shares no code with paint_pine_pa001.py and does not read the paint dump: everything is taken from the two GLB
files. Exit 1 if anything that must be held differs.

Held (exact):
  - every accessor of every mesh primitive (POSITION, NORMAL, TANGENT, TEXCOORD_0, indices): the raw bytes, and the
    accessor entries (count, type, component type, min, max);
  - scenes, nodes (names, children, transforms), meshes, materials (factors, texture slots, extensions), textures,
    samplers, extensions used, asset block; image names and mime types;
  - the normal map PNG, byte for byte;
  - every albedo texel under the trunk's UV triangles. The trunk's coverage is drawn here with PIL at four times
    the atlas size (any texel a triangle touches counts) and grown by two texels, a different rasteriser and a wider
    margin than the paint script's own check.
Reported:
  - which images changed, sha256 and size of each PNG in both files;
  - albedo texels changed, in total and split by what lies on them: trunk UVs, crown UVs, neither;
  - colour of the changed texels' hue class to show no bark-coloured texel was touched (count of changed texels whose
    old colour is brown, hue below 50 degrees);
  - triangles, vertices and bounds from the buffers; no cameras, lights, skins or animations.
"""
import colorsys, hashlib, io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw

A, B, REPORT = sys.argv[1:4]
SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
h256 = lambda b: hashlib.sha256(b).hexdigest()


def read(path):
    raw = open(path, "rb").read()
    magic, version, total = struct.unpack_from("<4sII", raw, 0)
    assert magic == b"glTF" and version == 2 and total == len(raw), path
    jl, jt = struct.unpack_from("<I4s", raw, 12)
    assert jt == b"JSON"
    doc = json.loads(raw[20:20 + jl])
    bl, bt = struct.unpack_from("<I4s", raw, 20 + jl)
    assert bt == b"BIN\0"
    return raw, doc, raw[28 + jl:28 + jl + bl]


def accessor_bytes(doc, blob, i):
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    assert "byteStride" not in v and "sparse" not in a
    n = a["count"] * SIZE[a["type"]] * COMP[a["componentType"]][1]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return blob[start:start + n]


def accessor_array(doc, blob, i):
    a = doc["accessors"][i]
    code = COMP[a["componentType"]][0]
    return np.frombuffer(accessor_bytes(doc, blob, i), "<" + code).reshape(a["count"], SIZE[a["type"]])


def image_bytes(doc, blob, name):
    im = [x for x in doc["images"] if x["name"] == name]
    assert len(im) == 1, name
    v = doc["bufferViews"][im[0]["bufferView"]]
    return blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]


def coverage(uv, tri, n, grow):
    """Texels any UV triangle touches, grown by `grow` texels. Drawn at 4 n with fill and outline, then reduced."""
    k = 4
    big = Image.new("1", (n * k, n * k), 0)
    dr = ImageDraw.Draw(big)
    p = uv * (n * k)
    for a, b, c in tri:
        dr.polygon([tuple(p[a]), tuple(p[b]), tuple(p[c])], fill=1, outline=1)
    m = np.asarray(big, bool).reshape(n, k, n, k).any((1, 3))
    for _ in range(grow):
        q = np.pad(m, 1)
        m = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:] | q[:-2, :-2] | q[:-2, 2:] | q[2:, :-2] | q[2:, 2:]
    return m


raw_a, da, ba = read(A)
raw_b, db, bb = read(B)
fails = []
rep = {"p005": {"file": A.split("/")[-1], "sha256": h256(raw_a), "bytes": len(raw_a)},
       "pa001": {"file": B.split("/")[-1], "sha256": h256(raw_b), "bytes": len(raw_b)}}

# ---- document structure
same_keys = ["asset", "scene", "scenes", "nodes", "meshes", "materials", "textures", "samplers", "accessors",
             "extensionsUsed", "extensionsRequired", "extensions"]
rep["json_sections_equal"] = {k: da.get(k) == db.get(k) for k in same_keys if k in da or k in db}
rep["images_json_equal_apart_from_buffer_view"] = [
    {k: v for k, v in x.items() if k != "bufferView"} for x in da["images"]] == [
    {k: v for k, v in x.items() if k != "bufferView"} for x in db["images"]]
for k, ok in rep["json_sections_equal"].items():
    if not ok:
        fails.append("json section differs: " + k)
if not rep["images_json_equal_apart_from_buffer_view"]:
    fails.append("image entries differ")
rep["absent"] = {k: (k not in db) for k in ("cameras", "skins", "animations")}
rep["absent"]["lights_extension"] = "KHR_lights_punctual" not in json.dumps(db)
if not all(rep["absent"].values()):
    fails.append("camera, skin, animation or light present")
rep["materials"] = {m["name"]: {"metallicFactor": m["pbrMetallicRoughness"].get("metallicFactor", 1.0),
                                "roughnessFactor": m["pbrMetallicRoughness"].get("roughnessFactor", 1.0),
                                "baseColorFactor": m["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1, 1]),
                                "normalScale": m.get("normalTexture", {}).get("scale", 1.0),
                                "emissiveFactor": m.get("emissiveFactor", [0, 0, 0]),
                                "extensions": sorted(m.get("extensions", {}))} for m in db["materials"]}

# ---- mesh buffers
rep["parts"] = {}
uv_of, tri_of = {}, {}
tris_total = 0
lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
for node_a, node_b in zip(da["nodes"], db["nodes"]):
    if "mesh" not in node_a:
        continue
    prims_a, prims_b = da["meshes"][node_a["mesh"]]["primitives"], db["meshes"][node_b["mesh"]]["primitives"]
    assert len(prims_a) == len(prims_b) == 1
    pa, pb = prims_a[0], prims_b[0]
    part = {}
    for label, ia, ib in [("indices", pa["indices"], pb["indices"])] + [(k, pa["attributes"][k], pb["attributes"][k]) for k in sorted(pa["attributes"])]:
        xa, xb = accessor_bytes(da, ba, ia), accessor_bytes(db, bb, ib)
        part[label] = {"bytes": len(xa), "sha256": h256(xa), "equal": xa == xb}
        if xa != xb:
            fails.append(f"{node_a['name']} {label} differs")
    idx = accessor_array(db, bb, pb["indices"]).ravel().astype(np.int64)
    pos = accessor_array(db, bb, pb["attributes"]["POSITION"])
    part["triangles"], part["vertices"] = int(len(idx) // 3), int(len(pos))
    tris_total += part["triangles"]
    lo, hi = np.minimum(lo, pos.min(0)), np.maximum(hi, pos.max(0))
    uv_of[node_a["name"]] = accessor_array(db, bb, pb["attributes"]["TEXCOORD_0"]).astype(np.float64)
    tri_of[node_a["name"]] = idx.reshape(-1, 3)
    rep["parts"][node_a["name"]] = part
rep["triangles_total"] = tris_total
rep["bounds_gltf_yup_m"] = {"min": [round(float(v), 4) for v in lo], "max": [round(float(v), 4) for v in hi],
                            "size": [round(float(v), 4) for v in hi - lo]}

# ---- images
na, nb = image_bytes(da, ba, "pine_p005_normal"), image_bytes(db, bb, "pine_p005_normal")
aa, ab = image_bytes(da, ba, "pine_p005_albedo"), image_bytes(db, bb, "pine_p005_albedo")
rep["images"] = {"pine_p005_normal": {"equal_bytes": na == nb, "sha256": {"p005": h256(na), "pa001": h256(nb)}, "bytes": len(nb)},
                 "pine_p005_albedo": {"equal_bytes": aa == ab, "sha256": {"p005": h256(aa), "pa001": h256(ab)},
                                      "bytes": {"p005": len(aa), "pa001": len(ab)}}}
if na != nb:
    fails.append("normal map bytes differ")
ima, imb = Image.open(io.BytesIO(aa)), Image.open(io.BytesIO(ab))
rep["images"]["pine_p005_albedo"]["mode_size"] = {"p005": [ima.mode, list(ima.size)], "pa001": [imb.mode, list(imb.size)]}
pa_, pb_ = np.asarray(ima.convert("RGB")), np.asarray(imb.convert("RGB"))
assert pa_.shape == pb_.shape and pa_.shape[0] == pa_.shape[1]
n = pa_.shape[0]
changed = (pa_ != pb_).any(-1)
trunk = [k for k in uv_of if k.endswith("_Trunk")][0]
crown = [k for k in uv_of if k.endswith("_Crown")][0]
t_exact, t_grown = coverage(uv_of[trunk], tri_of[trunk], n, 0), coverage(uv_of[trunk], tri_of[trunk], n, 2)
c_exact = coverage(uv_of[crown], tri_of[crown], n, 0)
old = pa_[changed].astype(float) / 255
hsv = np.array([colorsys.rgb_to_hsv(*c) for c in np.unique(pa_[changed], axis=0) / 255.0]) if changed.any() else np.zeros((0, 3))
uniq, counts = np.unique(pa_[changed], axis=0, return_counts=True)
brown = int(counts[(hsv[:, 0] * 360 < 50) & (hsv[:, 1] > 0.2)].sum()) if len(uniq) else 0
rep["albedo_texels"] = {
    "total": int(n * n), "changed": int(changed.sum()),
    "under_trunk_uv": {"texels": int(t_exact.sum()), "changed": int((t_exact & changed).sum())},
    "under_trunk_uv_grown_2": {"texels": int(t_grown.sum()), "changed": int((t_grown & changed).sum())},
    "under_crown_uv": {"texels": int(c_exact.sum()), "changed": int((c_exact & changed).sum())},
    "under_both": int((c_exact & t_exact).sum()),
    "under_neither": {"texels": int((~c_exact & ~t_grown).sum()), "changed": int((~c_exact & ~t_grown & changed).sum())},
    "changed_texels_that_were_brown": brown}
if rep["albedo_texels"]["under_trunk_uv_grown_2"]["changed"]:
    fails.append("albedo texels under the trunk's UVs changed")
if brown:
    fails.append("brown texels changed")
rep["fails"] = fails
rep["result"] = "PASS" if not fails else "FAIL"
json.dump(rep, open(REPORT, "w"), indent=1)
print(json.dumps(rep, indent=1))
sys.exit(1 if fails else 0)
