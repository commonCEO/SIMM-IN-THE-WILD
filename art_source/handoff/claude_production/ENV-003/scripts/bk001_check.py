"""ENV-003 BK001 preservation and atlas check (Fable). Plain python3 with numpy and PIL; no Blender.

Reads the two GLBs directly and reports, independently of the builder:
  trunk     every triangle's three positions and three normals, as exported, identical between O008 and BK001
            (exact float equality, winding kept); triangle counts; the UV and material differences that BK001 intends
  crown     the Foliage and Twigs primitives equal in every exported array, their materials equal, their images
            identical byte for byte
  scene     node names, transforms, no extra node kinds, bounds
  atlas     trunk UVs inside 0..1, texels covered by more than one triangle, coverage, texels per metre, the
            smallest gap between islands; along every seam the albedo read from both sides; beyond every island
            edge the albedo 2, 4 and 8 texels out; white or black texels

  python3 bk001_check.py <oak_o008.glb> <oak_bark_bk001.glb> <out.json>
"""
import hashlib, io, json, math, struct, sys
import numpy as np
from PIL import Image

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(path):
    raw = open(path, "rb").read()
    cl = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + cl]), raw[20 + cl + 8:], hashlib.sha256(raw).hexdigest(), len(raw)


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


def image_bytes(j, b, i):
    bv = j["bufferViews"][j["images"][i]["bufferView"]]
    return b[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]


def node(j, suffix):
    return next(n for n in j["nodes"] if n.get("name", "").endswith(suffix))


def prims(j, b, suffix):
    out = []
    for p in j["meshes"][node(j, suffix)["mesh"]]["primitives"]:
        d = {k: acc(j, b, v) for k, v in p["attributes"].items()}
        d["indices"] = acc(j, b, p["indices"]).ravel().astype(np.int64)
        d["material"] = p["material"]
        out.append(d)
    return out


def material(j, b, i):
    """A material with its textures replaced by the sha256 of their image bytes, so two files can be compared."""
    m = json.loads(json.dumps(j["materials"][i]))

    def walk(x):
        if isinstance(x, dict):
            if "index" in x and set(x) <= {"index", "texCoord", "scale", "strength"}:
                im = j["textures"][x["index"]]["source"]
                x["index"] = {"image": j["images"][im].get("name"), "sha256": hashlib.sha256(image_bytes(j, b, im)).hexdigest()}
            for v in x.values():
                walk(v)
    walk(m)
    return m


def corners(ps):
    """Sorted list of triangles; a triangle is its three (position, normal) corners, turned so the smallest corner is
    first, winding kept."""
    out = []
    for p in ps:
        tri = p["indices"].reshape(-1, 3)
        c = np.concatenate([p["POSITION"][tri], p["NORMAL"][tri]], axis=2)       # (t, 3, 6)
        for t in c:
            rows = [tuple(float(v) for v in r) for r in t]
            k = rows.index(min(rows))
            out.append((rows[k], rows[(k + 1) % 3], rows[(k + 2) % 3]))
    out.sort()
    return out


a_path, b_path, out_path = sys.argv[1:4]
ja, ba, sha_a, len_a = load(a_path)
jb, bb, sha_b, len_b = load(b_path)
R = {"o008": {"file": a_path.split("/")[-1], "sha256": sha_a, "bytes": len_a},
     "bk001": {"file": b_path.split("/")[-1], "sha256": sha_b, "bytes": len_b}, "checks": {}}
C = R["checks"]

# ---------------------------------------------------------------- scene
na = [n.get("name") for n in ja["nodes"]]
nb = [n.get("name") for n in jb["nodes"]]
strip = lambda n: {k: v for k, v in n.items() if k not in ("name", "mesh", "children")}
C["scene"] = {
    "nodes_o008": na, "nodes_bk001": nb,
    "names_match_after_rename": [x.replace("O008", "BK001") for x in na] == nb,
    "node_transforms_equal": [strip(n) for n in ja["nodes"]] == [strip(n) for n in jb["nodes"]],
    "no_cameras_lights_skins_animations": not any(k in jb for k in ("cameras", "skins", "animations")) and
    "KHR_lights_punctual" not in jb.get("extensions", {}),
    "node_extras_or_scripts": [n.get("name") for n in jb["nodes"] if "extras" in n or "extensions" in n]}
bounds = {}
for tag, j, b in (("o008", ja, ba), ("bk001", jb, bb)):
    pts = np.concatenate([p["POSITION"] for s in ("_Trunk", "_Foliage", "_Twigs") for p in prims(j, b, s)])
    bounds[tag] = [[round(float(v), 6) for v in pts.min(0)], [round(float(v), 6) for v in pts.max(0)]]
C["bounds_gltf_m"] = dict(bounds, equal=bounds["o008"] == bounds["bk001"],
                          size=[round(bounds["bk001"][1][k] - bounds["bk001"][0][k], 4) for k in range(3)])

# ---------------------------------------------------------------- trunk
ta, tb = prims(ja, ba, "_Trunk"), prims(jb, bb, "_Trunk")
ca, cb = corners(ta), corners(tb)
uva = np.concatenate([p["TEXCOORD_0"] for p in ta])
uvb = np.concatenate([p["TEXCOORD_0"] for p in tb])
C["trunk"] = {
    "triangles": [len(ca), len(cb)],
    "triangle_positions_and_normals_identical": ca == cb,
    "primitives": [len(ta), len(tb)],
    "materials": [[ja["materials"][p["material"]]["name"] for p in ta], [jb["materials"][p["material"]]["name"] for p in tb]],
    "exported_vertices": [int(sum(len(p["POSITION"]) for p in ta)), int(sum(len(p["POSITION"]) for p in tb))],
    "attributes": [sorted(k for k in ta[0] if k not in ("indices", "material")), sorted(k for k in tb[0] if k not in ("indices", "material"))],
    "uv_range": [[[round(float(v), 4) for v in uva.min(0)], [round(float(v), 4) for v in uva.max(0)]],
                 [[round(float(v), 4) for v in uvb.min(0)], [round(float(v), 4) for v in uvb.max(0)]]],
    "intended_differences": "UVs (O008: tiling coordinates; BK001: one unique atlas inside 0..1), one material in place of two, "
                            "and the exported vertex count, because vertices are split along the new UV seams"}

# ---------------------------------------------------------------- crown and twigs
C["crown"] = {}
for s in ("_Foliage", "_Twigs"):
    pa, pb = prims(ja, ba, s), prims(jb, bb, s)
    same = len(pa) == len(pb)
    arrays = {}
    for x, y in zip(pa, pb):
        for k in sorted(set(x) | set(y)):
            if k == "material":
                continue
            ok = k in x and k in y and x[k].shape == y[k].shape and x[k].dtype == y[k].dtype and np.array_equal(x[k], y[k])
            arrays[k] = bool(ok)
            same &= bool(ok)
    mats = [material(ja, ba, p["material"]) for p in pa], [material(jb, bb, p["material"]) for p in pb]
    C["crown"][s.strip("_")] = {"primitives": [len(pa), len(pb)], "triangles": int(sum(len(p["indices"]) for p in pb) // 3),
                                "arrays_equal": arrays, "all_arrays_equal": bool(same), "materials_equal": mats[0] == mats[1],
                                "material": [m["name"] for m in mats[1]]}
ima = {im.get("name"): hashlib.sha256(image_bytes(ja, ba, i)).hexdigest() for i, im in enumerate(ja["images"])}
imb = {im.get("name"): hashlib.sha256(image_bytes(jb, bb, i)).hexdigest() for i, im in enumerate(jb["images"])}
C["images"] = {"o008": ima, "bk001": imb,
               "crown_images_byte_identical": all(ima.get(k) == imb.get(k) for k in ("oak_o008_albedo", "oak_o008_normal")),
               "removed": sorted(set(ima) - set(imb)), "added": sorted(set(imb) - set(ima))}

# ---------------------------------------------------------------- atlas
tp = tb[0]
assert len(tb) == 1
mat = jb["materials"][tp["material"]]
alb_i = jb["textures"][mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
nrm_i = jb["textures"][mat["normalTexture"]["index"]]["source"]
alb = np.asarray(Image.open(io.BytesIO(image_bytes(jb, bb, alb_i))).convert("RGB")).astype(np.float32)
nrm = np.asarray(Image.open(io.BytesIO(image_bytes(jb, bb, nrm_i))).convert("RGB")).astype(np.float32)
H, W = alb.shape[:2]
tri = tp["indices"].reshape(-1, 3)
UV, POS = tp["TEXCOORD_0"].astype(np.float64), tp["POSITION"].astype(np.float64)
tuv = UV[tri]
a2 = 0.5 * np.abs((tuv[:, 1, 0] - tuv[:, 0, 0]) * (tuv[:, 2, 1] - tuv[:, 0, 1]) - (tuv[:, 1, 1] - tuv[:, 0, 1]) * (tuv[:, 2, 0] - tuv[:, 0, 0]))
a3 = 0.5 * np.linalg.norm(np.cross(POS[tri[:, 1]] - POS[tri[:, 0]], POS[tri[:, 2]] - POS[tri[:, 0]]), axis=1)
ok = a3 > 1e-10
dens = W * np.sqrt(a2[ok] / a3[ok])
# islands: triangles joined through shared exported vertices
par = np.arange(len(UV))


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for t in tri:
    r0 = find(t[0])
    for v in t[1:]:
        par[find(v)] = r0
isl_of_tri = np.array([find(t[0]) for t in tri])
ids = {r: k for k, r in enumerate(sorted(set(isl_of_tri.tolist())))}
count = np.zeros((H, W), np.int32)
isl = np.full((H, W), -1, np.int32)
for ti in range(len(tri)):
    p = tuv[ti] * (W, H) - 0.5
    x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(W - 1, math.ceil(p[:, 0].max())))
    y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(H - 1, math.ceil(p[:, 1].max())))
    d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
    if x1 < x0 or y1 < y0 or abs(d) < 1e-12:
        continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    w0 = ((p[1, 1] - p[2, 1]) * (X - p[2, 0]) + (p[2, 0] - p[1, 0]) * (Y - p[2, 1])) / d
    w1 = ((p[2, 1] - p[0, 1]) * (X - p[2, 0]) + (p[0, 0] - p[2, 0]) * (Y - p[2, 1])) / d
    inside = (w0 > 1e-4) & (w1 > 1e-4) & (1 - w0 - w1 > 1e-4)
    count[Y[inside], X[inside]] += 1
    isl[Y[inside], X[inside]] = ids[isl_of_tri[ti]]
covered = isl >= 0
gap = None
for r in range(1, 48):
    clash = False
    for dy in range(-r, r + 1):
        for dx in ((-r, r) if abs(dy) != r else range(-r, r + 1)):
            sh = np.roll(np.roll(isl, dy, 0), dx, 1)
            if np.any((sh >= 0) & covered & (sh != isl)):
                clash = True
                break
        if clash:
            break
    if clash:
        gap = r
        break


def sample(img, uv):
    """Bilinear read at UV (glTF: v down from the top row)."""
    x = np.clip(uv[:, 0] * W - 0.5, 0, W - 1.001)
    y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy)
            + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)


edges = {}
for ti, t in enumerate(tri):
    for k in range(3):
        i, j_, o = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
        key = tuple(sorted((POS[i].tobytes(), POS[j_].tobytes())))
        first = POS[i].tobytes() == key[0]
        edges.setdefault(key, []).append((UV[i] if first else UV[j_], UV[j_] if first else UV[i], UV[o]))
ts = np.linspace(0.04, 0.96, 24)[:, None]
seam_d, out_d, n_seam, n_border = [], {2: [], 4: [], 8: []}, 0, 0
worst = []
for key, lst in edges.items():
    border = len(lst) == 1 or any(not (np.allclose(lst[0][0], e[0], atol=1e-7) and np.allclose(lst[0][1], e[1], atol=1e-7)) for e in lst[1:])
    if not border:
        continue
    n_border += 1
    if len(lst) >= 2:
        n_seam += 1
        cols = [sample(alb, e[0] + ts * (e[1] - e[0])) for e in lst]
        for c in cols[1:]:
            seam_d.append(np.abs(c - cols[0]).max(axis=1))
            worst.append((float(seam_d[-1].max()), key))
    for e in lst:
        d = (e[1] - e[0]) * (W, H)
        nrm_ = np.array([d[1], -d[0]])
        if np.linalg.norm(nrm_) < 1e-9:
            continue
        nrm_ /= np.linalg.norm(nrm_)
        if np.dot(nrm_, (e[2] - e[0]) * (W, H)) > 0:
            nrm_ = -nrm_                                   # away from the triangle's third corner
        base = e[0] + ts * (e[1] - e[0])
        c0 = sample(alb, base)
        for k in out_d:
            out_d[k].append(np.abs(sample(alb, base + nrm_ * k / np.array([W, H])) - c0).max(axis=1))
seam_d = np.concatenate(seam_d) if seam_d else np.zeros(1)
v = nrm / 255.0 * 2 - 1
tilt = np.degrees(np.arccos(np.clip(v[..., 2] / np.maximum(np.linalg.norm(v, axis=2), 1e-9), -1, 1)))
C["atlas"] = {
    "albedo_px": [W, H], "normal_px": list(nrm.shape[1::-1]),
    "uv_inside_0_1": bool(UV.min() >= 0 and UV.max() <= 1),
    "islands": len(ids),
    "texels_covered_by_more_than_one_triangle": int((count > 1).sum()),
    "coverage_by_area": round(float(a2.sum()), 4),
    "trunk_area_m2": round(float(a3.sum()), 3),
    "texels_per_metre_p5_p50_p95": [round(float(x), 1) for x in np.percentile(dens, [5, 50, 95])],
    "smallest_gap_between_islands_texels": gap,
    "border_edges": n_border, "seam_edges_read_from_both_sides": n_seam,
    "seam_albedo_difference_levels_mean_p95_max": [round(float(seam_d.mean()), 2), round(float(np.percentile(seam_d, 95)), 2), round(float(seam_d.max()), 2)],
    "seam_samples_over_12_levels_share": round(float((seam_d > 12).mean()), 4),
    "worst_seam_edges_levels_and_midpoint_gltf_m": [[round(w, 1)] + [round(float(x), 3) for x in
                                                   (np.frombuffer(k[0], np.float64) + np.frombuffer(k[1], np.float64)) / 2]
                                                  for w, k in sorted(worst, key=lambda t: -t[0])[:8]],
    "albedo_change_beyond_island_edge_levels_p95_max": {f"{k}_texels": [round(float(np.percentile(np.concatenate(x), 95)), 2), round(float(np.concatenate(x).max()), 2)] for k, x in out_d.items()},
    "albedo_texels_near_white_or_black": int(((alb.min(axis=2) > 235) | (alb.max(axis=2) < 20)).sum()),
    "albedo_mean_srgb_covered": "#%02X%02X%02X" % tuple(int(round(x)) for x in alb[covered].mean(axis=0)),
    "albedo_darkest_lightest_luma_covered": [round(float(x), 3) for x in np.percentile((alb[covered] @ np.array([0.2126, 0.7152, 0.0722])) / 255, [0.1, 99.9])],
    "normal_tilt_deg_p50_p95_max_covered": [round(float(x), 2) for x in (np.percentile(tilt[covered], 50), np.percentile(tilt[covered], 95), tilt[covered].max())],
    "normal_seams": "not compared across seams: each island has its own tangent frame, so the stored vectors differ by design"}
A = C["atlas"]
R["pass"] = bool(C["scene"]["names_match_after_rename"] and C["scene"]["node_transforms_equal"]
                 and C["scene"]["no_cameras_lights_skins_animations"] and not C["scene"]["node_extras_or_scripts"]
                 and C["bounds_gltf_m"]["equal"] and C["trunk"]["triangle_positions_and_normals_identical"]
                 and all(x["all_arrays_equal"] and x["materials_equal"] for x in C["crown"].values())
                 and C["images"]["crown_images_byte_identical"] and A["uv_inside_0_1"]
                 and A["texels_covered_by_more_than_one_triangle"] == 0 and A["albedo_texels_near_white_or_black"] == 0)
with open(out_path, "w") as fh:
    json.dump(R, fh, indent=1)
print("BK001_CHECK", "PASS" if R["pass"] else "FAIL")
print(json.dumps({"trunk": {k: C["trunk"][k] for k in ("triangles", "triangle_positions_and_normals_identical", "exported_vertices", "attributes")},
                  "crown": {k: (v["all_arrays_equal"], v["materials_equal"]) for k, v in C["crown"].items()},
                  "images": {k: C["images"][k] for k in ("crown_images_byte_identical", "removed", "added")},
                  "bounds_equal": C["bounds_gltf_m"]["equal"], "scene": {k: v for k, v in C["scene"].items() if not k.startswith("nodes_")},
                  "atlas": {k: v for k, v in A.items() if k != "normal_seams"}}, indent=1))
