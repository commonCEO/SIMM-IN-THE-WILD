"""ENV-003 B008 check (Fable). Reads both GLBs raw (JSON chunk and binary chunk); no Blender needed.

  python3 check_b008.py <birch_b008.glb> <birch_b004_review.glb> <birch_b008_build_info.json> <report.json>

B008 is B004 with new texture coordinates on the wood and nothing else changed. The rules:
  structure_same          the same nodes (B004 renamed B008), no transforms, the same materials, textures, samplers,
                          extensions and generator, the same attributes on each primitive, no animation, skin or camera
  images_same_bytes       both embedded images byte for byte
  foliage_same_bytes      every foliage accessor (positions, normals, texture coordinates, indices) byte for byte,
                          with the same accessor bounds
  wood_corners_same       the wood's triangles in the same order, each corner at the same position with the same normal
                          (float32 bit for bit); vertices may be split where the bark has a seam
  wood_bounds_same        the wood's position accessor bounds
  samplers_repeat         the bark texture repeats both ways (the new coordinates run past 0..1)
  no_wrap_jumps           no wood triangle stretches the bark more than 10 times in one direction than the other
                          (a corner that takes a far-away coordinate makes a long thin smear: B004's fault)
  few_stretched           at most 0.5 % of the wood's triangles stretch the bark more than 3 times
  density_even            at most 0.5 % of the wood's triangles have a texel density outside a third to three times
                          the median of their own height band and part (skinned trunk or tube)
  build_info_matches      the build info's triangle counts are the GLB's
Measured for both GLBs, per height band (z < 0.10, 0.10-1.10, 1.10-2.50, above 2.50 m, by triangle centre) and part:
U and V spans per triangle (in texture tiles), U span round the wood (B008's U less its stagger), texel density in
pixels of the 256 px bark per metre, stretch (largest over smallest singular value of the map from the surface to
the texture), and outlier counts. Also counts the wood's open edges above the ground cut (the same mesh in both).
"""
import hashlib
import json
import struct
import sys

import numpy as np

G8, G4, INFO, OUT = sys.argv[1:5]
STAGGER = 0.5
TEX_PX = 256
BANDS = [("z<0.10", -9.0, 0.10), ("0.10-1.10", 0.10, 1.10), ("1.10-2.50", 1.10, 2.50), ("above 2.50", 2.50, 99.0)]


def glb(path):
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20:20 + jl])
    bl = struct.unpack_from("<I", raw, 20 + jl)[0]
    return j, raw[28 + jl:28 + jl + bl], raw


def view_bytes(j, b, bv_i):
    bv = j["bufferViews"][bv_i]
    o = bv.get("byteOffset", 0)
    return b[o:o + bv["byteLength"]]


def acc(j, b, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
    w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    assert bv.get("byteStride", 0) in (0, w * np.dtype(dt).itemsize)
    arr = np.frombuffer(b, dtype=dt, count=a["count"] * w, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0))
    return arr.reshape(a["count"], w) if w > 1 else arr


def acc_bytes(j, b, i):
    a = j["accessors"][i]
    arr = acc(j, b, i)
    return arr.tobytes(), a.get("min"), a.get("max"), a["count"], a["componentType"], a["type"]


def prim(j, name):
    n = next(x for x in j["nodes"] if x.get("name") == name)
    ps = j["meshes"][n["mesh"]]["primitives"]
    assert len(ps) == 1, name
    return ps[0]


j8, b8, raw8 = glb(G8)
j4, b4, raw4 = glb(G4)
info = json.load(open(INFO))
rules = {}


def rule(name, ok, detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


# ---------------------------------------------------------------- structure
ren = lambda s: s.replace("B004", "B008")
diffs = []
names4 = [ren(n["name"]) for n in j4["nodes"]]
names8 = [n["name"] for n in j8["nodes"]]
if names4 != names8:
    diffs.append("node names %s vs %s" % (names8, names4))
for n4, n8 in zip(j4["nodes"], j8["nodes"]):
    for k in ("matrix", "translation", "rotation", "scale"):
        if k in n8 or k in n4:
            diffs.append("node %s has %s" % (n8["name"], k))
    if n4.get("children") != n8.get("children"):
        diffs.append("children of %s" % n8["name"])
    if ("mesh" in n4) != ("mesh" in n8):
        diffs.append("mesh on %s" % n8["name"])
    elif "mesh" in n4 and ren(j4["meshes"][n4["mesh"]]["name"]) != j8["meshes"][n8["mesh"]]["name"]:
        diffs.append("mesh name on %s" % n8["name"])
for key in ("materials", "textures", "samplers", "extensionsUsed", "extensionsRequired", "scenes", "scene"):
    if j4.get(key) != j8.get(key):
        diffs.append(key)
if [{k: v for k, v in im.items() if k != "bufferView"} for im in j4["images"]] != \
        [{k: v for k, v in im.items() if k != "bufferView"} for im in j8["images"]]:
    diffs.append("images")
if j4["asset"] != j8["asset"]:
    diffs.append("asset")
for key in ("animations", "skins", "cameras"):
    if key in j8:
        diffs.append("has " + key)
for n4, n8 in zip(j4["nodes"], j8["nodes"]):
    if "mesh" in n4:
        p4, p8 = j4["meshes"][n4["mesh"]]["primitives"], j8["meshes"][n8["mesh"]]["primitives"]
        if [sorted(p["attributes"]) for p in p4] != [sorted(p["attributes"]) for p in p8] or \
                [p.get("material") for p in p4] != [p.get("material") for p in p8] or \
                [p.get("mode", 4) for p in p4] != [p.get("mode", 4) for p in p8]:
            diffs.append("primitive of %s" % n8["name"])
rule("structure_same", not diffs, diffs or "nodes %s; materials %s; attributes on the wood %s" % (
    names8, [m["name"] for m in j8["materials"]], sorted(prim(j8, "ENV003_Birch_B008_Trunk")["attributes"])))

img_same = []
for i4, i8 in zip(j4["images"], j8["images"]):
    a, b = view_bytes(j4, b4, i4["bufferView"]), view_bytes(j8, b8, i8["bufferView"])
    img_same.append({"image": i8.get("name"), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "same": a == b})
rule("images_same_bytes", len(j4["images"]) == len(j8["images"]) and all(x["same"] for x in img_same), img_same)

# ---------------------------------------------------------------- foliage
pf4, pf8 = prim(j4, "ENV003_Birch_B004_Foliage"), prim(j8, "ENV003_Birch_B008_Foliage")
fol = {}
for k in sorted(pf4["attributes"]) + ["indices"]:
    i4 = pf4["attributes"][k] if k != "indices" else pf4["indices"]
    i8 = pf8["attributes"][k] if k != "indices" else pf8["indices"]
    fol[k] = acc_bytes(j4, b4, i4) == acc_bytes(j8, b8, i8)
rule("foliage_same_bytes", all(fol.values()), {k: ("same" if v else "DIFFERENT") for k, v in fol.items()})

# ---------------------------------------------------------------- wood


def wood(j, b, name):
    p = prim(j, name)
    P = acc(j, b, p["attributes"]["POSITION"])
    N = acc(j, b, p["attributes"]["NORMAL"])
    T = acc(j, b, p["attributes"]["TEXCOORD_0"]).astype(np.float64)
    I = acc(j, b, p["indices"]).reshape(-1, 3).astype(np.int64)
    pa = j["accessors"][p["attributes"]["POSITION"]]
    return dict(P=P, N=N, T=T, I=I, pmin=pa["min"], pmax=pa["max"], verts=len(P), tris=len(I))


w4 = wood(j4, b4, "ENV003_Birch_B004_Trunk")
w8 = wood(j8, b8, "ENV003_Birch_B008_Trunk")
same_n = w4["tris"] == w8["tris"]
pos_same = same_n and w4["P"][w4["I"]].tobytes() == w8["P"][w8["I"]].tobytes()
nrm_same = same_n and w4["N"][w4["I"]].tobytes() == w8["N"][w8["I"]].tobytes()
rule("wood_corners_same", pos_same and nrm_same,
     {"triangles": [w8["tris"], w4["tris"]], "vertices": [w8["verts"], w4["verts"]],
      "positions_per_corner": "same" if pos_same else "DIFFERENT", "normals_per_corner": "same" if nrm_same else "DIFFERENT"})
rule("wood_bounds_same", w4["pmin"] == w8["pmin"] and w4["pmax"] == w8["pmax"], {"min": w8["pmin"], "max": w8["pmax"]})

bark_tex = next(m for m in j8["materials"] if m["name"] == "birch_bark")["pbrMetallicRoughness"]["baseColorTexture"]["index"]
smp = j8["textures"][bark_tex].get("sampler")
sd = j8["samplers"][smp] if smp is not None else {}
rule("samplers_repeat", sd.get("wrapS", 10497) == 10497 and sd.get("wrapT", 10497) == 10497,
     {"bark_sampler": sd or "none (glTF default: repeat)"})


def parts_of(w):
    """connected pieces of the wood by welded position: the largest is the skinned trunk, the rest are tubes"""
    key = np.round(w["P"].astype(np.float64) / 1e-5).astype(np.int64)
    _, wid = np.unique(key, axis=0, return_inverse=True)
    wid = wid.ravel()
    par = np.arange(wid.max() + 1)

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for t in wid[w["I"]]:
        ra = find(t[0])
        for v in t[1:]:
            rb = find(v)
            if ra != rb:
                par[rb] = ra
    comp = np.array([find(wid[t[0]]) for t in w["I"]])
    big = np.bincount(comp).argmax()
    # open edges above the ground cut
    from collections import Counter
    E = Counter()
    for t in wid[w["I"]]:
        for a, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            E[(min(a, b_), max(a, b_))] += 1
    Pw = np.zeros((wid.max() + 1, 3))
    Pw[wid] = w["P"]
    open_e = [e for e, c in E.items() if c == 1]
    hi = [e for e in open_e if (Pw[e[0]][1] + Pw[e[1]][1]) / 2 > 0.0]
    hy = [round(float((Pw[a][1] + Pw[b_][1]) / 2), 3) for a, b_ in hi]
    return comp == big, len(set(comp)), {"open_edges": len(open_e), "open_edges_above_ground_cut": len(hi),
                                          "their_heights_m": [min(hy), max(hy)] if hy else None}


def tri_stats(w, stagger):
    p = w["P"][w["I"]].astype(np.float64)
    t = w["T"][w["I"]]
    e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    d1, d2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    n = np.cross(e1, e2)
    a3 = 0.5 * np.linalg.norm(n, axis=1)
    auv = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
    x = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-15)
    y = np.cross(n, x)
    A = np.stack([np.stack([(e1 * x).sum(1), (e1 * y).sum(1)], 1), np.stack([(e2 * x).sum(1), (e2 * y).sum(1)], 1)], 1)
    D = np.stack([d1, d2], 1)
    ok = np.abs(np.linalg.det(A)) > 1e-14
    J = np.zeros_like(A)
    J[ok] = np.linalg.solve(A[ok], D[ok])
    sv = np.linalg.svd(J, compute_uv=False)
    stretch = np.where(sv[:, 1] > 1e-9, sv[:, 0] / np.maximum(sv[:, 1], 1e-300), np.inf)
    u_round = t[:, :, 0] + stagger * t[:, :, 1]       # glTF's V is 1 - Blender's v, so the stagger reads +V here
    return dict(uspan=np.ptp(t[:, :, 0], 1), vspan=np.ptp(t[:, :, 1], 1), uround=np.ptp(u_round, 1),
                dens=np.sqrt(auv / np.maximum(a3, 1e-15)) * TEX_PX, stretch=stretch, cz=p[:, :, 1].mean(1), a3=a3, ok=ok)


def band_report(st, skin):
    out = {}
    outl_total = 0
    for part, sel in (("skinned trunk", skin), ("tubes", ~skin)):
        for name, lo, hi in BANDS:
            k = sel & (st["cz"] >= lo) & (st["cz"] < hi)
            if not k.any():
                continue
            d = st["dens"][k]
            med = float(np.median(d))
            outl = int(((d > 3 * med) | (d < med / 3)).sum())
            outl_total += outl
            q = lambda a, pc: round(float(np.percentile(a, pc)), 3)
            s = st["stretch"][k]
            out["%s, %s" % (part, name)] = {
                "triangles": int(k.sum()), "area_m2": round(float(st["a3"][k].sum()), 4),
                "u_span": {"median": q(st["uspan"][k], 50), "p95": q(st["uspan"][k], 95), "max": q(st["uspan"][k], 100)},
                "u_span_round_the_wood": {"median": q(st["uround"][k], 50), "p95": q(st["uround"][k], 95),
                                          "max": q(st["uround"][k], 100)},
                "v_span": {"median": q(st["vspan"][k], 50), "p95": q(st["vspan"][k], 95), "max": q(st["vspan"][k], 100)},
                "density_px_per_m": {"median": round(med, 1), "p5": q(d, 5), "p95": q(d, 95)},
                "stretch": {"median": q(s[np.isfinite(s)], 50), "p95": q(s[np.isfinite(s)], 95),
                            "max": float(s.max()) if np.isfinite(s.max()) else "inf"},
                "stretch_over_3": int((s > 3).sum()), "stretch_over_10": int((s > 10).sum()),
                "density_outside_a_third_to_3x_median": outl}
    return out, outl_total


skin4, n4, open4 = parts_of(w4)
skin8, n8_, open8 = parts_of(w8)
st4, st8 = tri_stats(w4, 0.0), tri_stats(w8, STAGGER)
rep4, outl4 = band_report(st4, skin4)
rep8, outl8 = band_report(st8, skin8)
tris = w8["tris"]
s8 = st8["stretch"]
rule("no_wrap_jumps", int((s8 > 10).sum()) == 0,
     {"b008_triangles_stretch_over_10": int((s8 > 10).sum()), "b004_triangles_stretch_over_10": int((st4["stretch"] > 10).sum()),
      "b008_max_stretch": round(float(s8.max()), 2)})
rule("few_stretched", (s8 > 3).sum() <= 0.005 * tris,
     {"b008_triangles_stretch_over_3": int((s8 > 3).sum()), "limit": int(0.005 * tris),
      "b004_triangles_stretch_over_3": int((st4["stretch"] > 3).sum()),
      "b008_area_stretch_over_3_m2": round(float(st8["a3"][s8 > 3].sum()), 4)})
rule("density_even", outl8 <= 0.005 * tris, {"b008_outliers": outl8, "limit": int(0.005 * tris), "b004_outliers": outl4})
rule("build_info_matches", info["wood_triangles"] == w8["tris"] and info["foliage_triangles"] == len(acc(j8, b8, pf8["indices"])) // 3,
     {"build_info": [info["wood_triangles"], info["foliage_triangles"]]})

report = {
    "glb": {"b008": {"file": G8.split("/")[-1], "sha256": hashlib.sha256(raw8).hexdigest(), "bytes": len(raw8)},
            "b004": {"file": G4.split("/")[-1], "sha256": hashlib.sha256(raw4).hexdigest(), "bytes": len(raw4)}},
    "result": "PASS" if all(r["pass"] for r in rules.values()) else "FAIL",
    "rules": rules,
    "wood_pieces": {"b008": n8_, "b004": n4, "note": "the largest piece is the skinned trunk, stems and roots; the rest "
                    "are branch and twig tubes"},
    "wood_open_edges": {"b008": open8, "b004": open4,
                        "note": "the same mesh: B004's skin has a hole at the fork that B008 keeps (geometry frozen)"},
    "uv_by_band": {"b004": rep4, "b008": rep8},
    "units": "spans in texture tiles (the 256 px bark tiles both ways); density in px of that texture per metre of "
             "surface; stretch is the largest over the smallest singular value of the map from surface to texture "
             "(1 is no stretch; B008's stagger of half a tile per tile makes 1.64 on every untouched face)",
}
json.dump(report, open(OUT, "w"), indent=1)
print(report["result"], {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if report["result"] == "PASS" else 1)
