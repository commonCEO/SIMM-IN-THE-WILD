"""ENV-003 B009 check (Fable). Reads the GLBs raw (JSON chunk and binary chunk); no Blender needed.

  python3 check_b009.py <birch_b009.glb> <birch_b008.glb> <birch_b005.glb> <birch_b009_build_info.json> \
      <birch_b009_bark.png> <report.json>

B009 is B008 with the wood between the trunk ring at 0.95 m and the rings at 1.84 m (trunk) and 1.89 m (second
stem) rebuilt as one surface, and a new bark image in the same material. The rules:
  structure_same            the same nodes (B008 renamed B009), no transforms, the same materials, textures, samplers,
                            extensions and generator, the same attributes on each primitive, the same image count and
                            types; no animation, skin or camera
  palette_same_bytes        the foliage palette image byte for byte
  bark_image_is_new         the bark image is the builder's PNG byte for byte, 256 by 256, and not B008's image
  foliage_same_bytes        every foliage accessor (positions, normals, texture coordinates, indices) byte for byte
  wood_kept_outside_junction  every B008 wood triangle outside the junction is in B009 with the same corner positions
                            and texture coordinates (float32 bit for bit); the triangles B008 has and B009 lacks, and
                            the ones B009 adds, all lie in the junction (0.94 to 1.90 m) and number what the build info
                            says; corner normals differ only at vertices shared with a new triangle (the three rings)
  wood_bounds_same          the wood's position bounds
  closed_above_ground       on the wood welded by position, no open edge above the ground cut; the open edges at the
                            cut are B008's (the buried base stays open)
  junction_wound_right      no welded edge touching a new triangle is used twice in the same direction or by more
                            than two triangles, and no new triangle's winding disagrees with its corner normals
  junction_bark_even        no new triangle stretches the bark more than 3 times in one direction than the other,
                            and their texel density is within a third to three times the median of the trunk faces
                            at the same height outside the junction
  no_wrap_jumps, few_stretched, density_even   as in check_b008.py, on all of B009's wood
  bark_softer               the share of bark texels darker than luma 100 is under 2 % and darker than 150 under 8 %
                            (B008's image: 21.7 % and 23.3 %)
  budget                    65,000 triangles at most (B004's limit)
  build_info_matches        the build info's triangle counts and image hash are the GLB's
Measured and reported, not ruled: winding disagreements elsewhere on the wood (B004's own faces, kept), the bark
image's colour and contrast beside B008's and the foreground B005's, how much of the bark tile the wood's texture
coordinates reach, and per height band the same U, V, density and stretch table as check_b008.py.
"""
import hashlib
import json
import struct
import sys
import zlib
from collections import Counter, defaultdict

import numpy as np

G9, G8, G5, INFO, PNG, OUT = sys.argv[1:7]
STAGGER = 0.5
TEX_PX = 256
BANDS = [("z<0.10", -9.0, 0.10), ("0.10-1.10", 0.10, 1.10), ("1.10-2.50", 1.10, 2.50), ("above 2.50", 2.50, 99.0)]
J_LO, J_HI = 0.94, 1.90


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
    return acc(j, b, i).tobytes(), a.get("min"), a.get("max"), a["count"], a["componentType"], a["type"]


def prim(j, name):
    n = next(x for x in j["nodes"] if x.get("name") == name)
    ps = j["meshes"][n["mesh"]]["primitives"]
    assert len(ps) == 1, name
    return ps[0]


def png_rgb(data):
    """decode an 8-bit RGB or RGBA, non-interlaced PNG (all filter types)"""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, w = 8, b"", None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        t = data[pos + 4:pos + 8]
        d = data[pos + 8:pos + 8 + ln]
        if t == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", d)
            assert bd == 8 and ct in (2, 6) and il == 0
            ch = 3 if ct == 2 else 4
        elif t == b"IDAT":
            idat += d
        pos += 12 + ln
    raw = zlib.decompress(idat)
    stride = w * ch
    out = np.zeros((h, stride), np.int32)
    prev = np.zeros(stride, np.int32)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = np.frombuffer(raw, np.uint8, stride, y * (stride + 1) + 1).astype(np.int32)
        cur = np.zeros(stride, np.int32)
        for x in range(stride):
            a = cur[x - ch] if x >= ch else 0
            b_ = prev[x]
            c = prev[x - ch] if x >= ch else 0
            if f == 0:
                p = 0
            elif f == 1:
                p = a
            elif f == 2:
                p = b_
            elif f == 3:
                p = (a + b_) // 2
            else:
                pa, pb, pc = abs(b_ - c), abs(a - c), abs(a + b_ - 2 * c)
                p = a if pa <= pb and pa <= pc else (b_ if pb <= pc else c)
            cur[x] = (line[x] + p) & 255
        out[y] = cur
        prev = cur
    return out.reshape(h, w, ch)[..., :3].astype(np.uint8)


j9, b9, raw9 = glb(G9)
j8, b8, raw8 = glb(G8)
j5, b5, raw5 = glb(G5)
info = json.load(open(INFO))
png_bytes = open(PNG, "rb").read()
rules = {}


def rule(name, ok, detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


# ---------------------------------------------------------------- structure
ren = lambda s: s.replace("B008", "B009")
diffs = []
names8 = [ren(n["name"]) for n in j8["nodes"]]
names9 = [n["name"] for n in j9["nodes"]]
if names8 != names9:
    diffs.append("node names %s vs %s" % (names9, names8))
for n8, n9 in zip(j8["nodes"], j9["nodes"]):
    for k in ("matrix", "translation", "rotation", "scale"):
        if k in n8 or k in n9:
            diffs.append("node %s has %s" % (n9["name"], k))
    if n8.get("children") != n9.get("children"):
        diffs.append("children of %s" % n9["name"])
    if ("mesh" in n8) != ("mesh" in n9):
        diffs.append("mesh on %s" % n9["name"])
    elif "mesh" in n8 and ren(j8["meshes"][n8["mesh"]]["name"]) != j9["meshes"][n9["mesh"]]["name"]:
        diffs.append("mesh name on %s" % n9["name"])
for key in ("materials", "textures", "samplers", "extensionsUsed", "extensionsRequired", "scenes", "scene", "asset"):
    if j8.get(key) != j9.get(key):
        diffs.append(key)
if [im.get("mimeType") for im in j8["images"]] != [im.get("mimeType") for im in j9["images"]]:
    diffs.append("image types")
for key in ("animations", "skins", "cameras"):
    if key in j9:
        diffs.append("has " + key)
for n8, n9 in zip(j8["nodes"], j9["nodes"]):
    if "mesh" in n8:
        p8, p9 = j8["meshes"][n8["mesh"]]["primitives"], j9["meshes"][n9["mesh"]]["primitives"]
        if [sorted(p["attributes"]) for p in p8] != [sorted(p["attributes"]) for p in p9] or \
                [p.get("material") for p in p8] != [p.get("material") for p in p9] or \
                [p.get("mode", 4) for p in p8] != [p.get("mode", 4) for p in p9]:
            diffs.append("primitive of %s" % n9["name"])
rule("structure_same", not diffs, diffs or "nodes %s; materials %s (settings as B008's); attributes on the wood %s" % (
    names9, [m["name"] for m in j9["materials"]], sorted(prim(j9, "ENV003_Birch_B009_Trunk")["attributes"])))


def mat_image(j, name):
    t = next(m for m in j["materials"] if m["name"] == name)["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    return j["images"][j["textures"][t]["source"]]


pal8, pal9 = mat_image(j8, "birch_foliage"), mat_image(j9, "birch_foliage")
pa8, pa9 = view_bytes(j8, b8, pal8["bufferView"]), view_bytes(j9, b9, pal9["bufferView"])
rule("palette_same_bytes", pa8 == pa9 and pal8.get("name") == pal9.get("name"),
     {"image": pal9.get("name"), "bytes": len(pa9), "sha256": hashlib.sha256(pa9).hexdigest()})
bk8, bk9 = mat_image(j8, "birch_bark"), mat_image(j9, "birch_bark")
bb8, bb9 = view_bytes(j8, b8, bk8["bufferView"]), view_bytes(j9, b9, bk9["bufferView"])
img9 = png_rgb(bb9)
img8 = png_rgb(bb8)
img5 = png_rgb(view_bytes(j5, b5, mat_image(j5, "birch_bark")["bufferView"]))
rule("bark_image_is_new", bb9 == png_bytes and img9.shape == (256, 256, 3) and bb9 != bb8,
     {"image": bk9.get("name"), "bytes": len(bb9), "sha256": hashlib.sha256(bb9).hexdigest(),
      "is_the_builders_png": bb9 == png_bytes, "b008_image": bk8.get("name")})

# ---------------------------------------------------------------- foliage
pf8, pf9 = prim(j8, "ENV003_Birch_B008_Foliage"), prim(j9, "ENV003_Birch_B009_Foliage")
fol = {}
for k in sorted(pf8["attributes"]) + ["indices"]:
    i8 = pf8["attributes"][k] if k != "indices" else pf8["indices"]
    i9 = pf9["attributes"][k] if k != "indices" else pf9["indices"]
    fol[k] = acc_bytes(j8, b8, i8) == acc_bytes(j9, b9, i9)
rule("foliage_same_bytes", all(fol.values()), {k: ("same" if v else "DIFFERENT") for k, v in fol.items()})


# ---------------------------------------------------------------- wood
def wood(j, b, name):
    p = prim(j, name)
    P = acc(j, b, p["attributes"]["POSITION"])
    N = acc(j, b, p["attributes"]["NORMAL"])
    T = acc(j, b, p["attributes"]["TEXCOORD_0"])
    I = acc(j, b, p["indices"]).reshape(-1, 3).astype(np.int64)
    pa = j["accessors"][p["attributes"]["POSITION"]]
    return dict(P=P, N=N, T=T, I=I, pmin=pa["min"], pmax=pa["max"], verts=len(P), tris=len(I))


w8 = wood(j8, b8, "ENV003_Birch_B008_Trunk")
w9 = wood(j9, b9, "ENV003_Birch_B009_Trunk")


def tri_keys(w):
    """per triangle: its corners' position and texture bytes, rotated to start at the smallest corner"""
    keys = []
    for t in w["I"]:
        cs = [w["P"][i].tobytes() + w["T"][i].tobytes() for i in t]
        k = min(range(3), key=lambda r: cs[r])
        keys.append(tuple(cs[k:] + cs[:k]))
    return keys


k8, k9 = tri_keys(w8), tri_keys(w9)
c8, c9 = Counter(k8), Counter(k9)
gone = [i for i, k in enumerate(k8) if c9[k] == 0]
added = [i for i, k in enumerate(k9) if c8[k] == 0]
cz8 = w8["P"][w8["I"]][:, :, 1].mean(1)          # glTF y is up
cz9 = w9["P"][w9["I"]][:, :, 1].mean(1)
gone_in = all(J_LO <= cz8[i] <= J_HI for i in gone)
added_in = all(J_LO <= cz9[i] <= J_HI for i in added)
# corner normals of the kept triangles: the same except at a vertex shared with a new triangle
new_pos = {w9["P"][v].tobytes() for i in added for v in w9["I"][i]}
pos_of = lambda w, k: w["P"][k].tobytes()
n8_at = {}
for t in w8["I"]:
    for v in t:
        n8_at[(pos_of(w8, v), w8["T"][v].tobytes())] = w8["N"][v].tobytes()
changed_n, changed_off_ring = 0, 0
added_set = set(added)
for ti, t in enumerate(w9["I"]):
    if ti in added_set:
        continue
    for v in t:
        k = (pos_of(w9, v), w9["T"][v].tobytes())
        if n8_at.get(k) != w9["N"][v].tobytes():
            changed_n += 1
            if pos_of(w9, v) not in new_pos:
                changed_off_ring += 1
want_gone, want_new = info["junction"]["removed_triangles"], info["junction"]["new_triangles"]
rule("wood_kept_outside_junction",
     gone_in and added_in and len(gone) == want_gone and len(added) == want_new and changed_off_ring == 0
     and len(k8) - len(gone) + len(added) == len(k9),
     {"b008_triangles": len(k8), "b009_triangles": len(k9), "kept_bit_for_bit": len(k8) - len(gone),
      "b008_triangles_not_in_b009": len(gone), "build_info_removed": want_gone, "all_within_m": [J_LO, J_HI] if gone_in else "NO",
      "b009_triangles_not_in_b008": len(added), "build_info_new": want_new, "new_all_within_m": [J_LO, J_HI] if added_in else "NO",
      "kept_corners_with_a_new_normal": changed_n, "of_them_not_at_a_ring_vertex": changed_off_ring,
      "heights_of_removed_m": [round(float(cz8[gone].min()), 3), round(float(cz8[gone].max()), 3)] if gone else None,
      "heights_of_new_m": [round(float(cz9[added].min()), 3), round(float(cz9[added].max()), 3)] if added else None})
rule("wood_bounds_same", w8["pmin"] == w9["pmin"] and w8["pmax"] == w9["pmax"], {"min": w9["pmin"], "max": w9["pmax"]})


def weld(w):
    key = np.round(w["P"].astype(np.float64) / 1e-5).astype(np.int64)
    _, wid = np.unique(key, axis=0, return_inverse=True)
    wid = wid.ravel()
    Pw = np.zeros((wid.max() + 1, 3))
    Pw[wid] = w["P"]
    return wid, Pw


def topology(w, new_tris=()):
    wid, Pw = weld(w)
    use = defaultdict(list)            # undirected edge -> [(triangle, direction)]
    for ti, t in enumerate(wid[w["I"]]):
        for a, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            use[(min(a, b_), max(a, b_))].append((ti, 1 if a < b_ else -1))
    open_e = [e for e, u in use.items() if len(u) == 1]
    mid = lambda e: (Pw[e[0]] + Pw[e[1]]) / 2
    hi = [e for e in open_e if mid(e)[1] > 0.0]
    lo = [e for e in open_e if mid(e)[1] <= 0.0]
    bad = [e for e, u in use.items() if len(u) > 2 or (len(u) == 2 and u[0][1] == u[1][1])]
    ns = set(new_tris)
    bad_new = [e for e in bad if any(t in ns for t, _ in use[e])]
    bad_old = [e for e in bad if e not in set(bad_new)]
    g2b = lambda p: [round(float(p[0]), 3), round(float(-p[2]), 3), round(float(p[1]), 3)]
    # winding against the corner normals
    p = w["P"][w["I"]].astype(np.float64)
    gn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    cn = w["N"][w["I"]].astype(np.float64).sum(1)
    disagree = np.where((gn * cn).sum(1) < 0)[0]
    return {"open_edges": len(open_e), "open_above_ground_cut": len(hi), "open_at_ground_cut": len(lo),
            "open_above_heights_m": sorted({round(float(mid(e)[1]), 3) for e in hi})[:3] + (["..."] if len(hi) > 3 else []),
            "edges_wound_alike_or_overused": len(bad), "of_them_touching_new_triangles": len(bad_new),
            "elsewhere_midpoints_blender_m": sorted(g2b(mid(e)) for e in bad_old),
            "triangles_whose_winding_disagrees_with_their_corner_normals": len(disagree),
            "of_them_new": int(sum(1 for t in disagree if t in ns)),
            "disagreeing_elsewhere_centres_blender_m": sorted(g2b(p[t].mean(0)) for t in disagree if t not in ns)}


top8, top9 = topology(w8), topology(w9, added)
rule("closed_above_ground", top9["open_above_ground_cut"] == 0 and top9["open_at_ground_cut"] == top8["open_at_ground_cut"],
     {"b009": {k: top9[k] for k in ("open_edges", "open_above_ground_cut", "open_at_ground_cut")},
      "b008": {k: top8[k] for k in ("open_edges", "open_above_ground_cut", "open_at_ground_cut", "open_above_heights_m")}})
rule("junction_wound_right", top9["of_them_touching_new_triangles"] == 0 and top9["of_them_new"] == 0,
     {"edges_touching_new_triangles_wound_alike_or_overused": top9["of_them_touching_new_triangles"],
      "new_triangles_disagreeing_with_their_normals": top9["of_them_new"]})


def tri_stats(w, stagger):
    p = w["P"][w["I"]].astype(np.float64)
    t = w["T"][w["I"]].astype(np.float64)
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
    u_round = t[:, :, 0] + stagger * t[:, :, 1]
    return dict(uspan=np.ptp(t[:, :, 0], 1), vspan=np.ptp(t[:, :, 1], 1), uround=np.ptp(u_round, 1),
                dens=np.sqrt(auv / np.maximum(a3, 1e-15)) * TEX_PX, stretch=stretch, cz=p[:, :, 1].mean(1), a3=a3)


def skin_mask(w):
    wid, _ = weld(w)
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
    return comp == np.bincount(comp).argmax(), len(set(comp))


def band_report(st, skin):
    out, outl_total = {}, 0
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


st8, st9 = tri_stats(w8, STAGGER), tri_stats(w9, STAGGER)
skin8, npc8 = skin_mask(w8)
skin9, npc9 = skin_mask(w9)
rep8, outl8 = band_report(st8, skin8)
rep9, outl9 = band_report(st9, skin9)
tris = w9["tris"]
s9 = st9["stretch"]
A = np.array(added, dtype=np.int64)
sA = s9[A]
# the new faces' density against the untouched skinned trunk at the same heights (0.85 to 2.0 m)
ref = skin9 & (st9["cz"] > 0.85) & (st9["cz"] < 2.0) & ~np.isin(np.arange(tris), A)
med_ref = float(np.median(st9["dens"][ref]))
dA = st9["dens"][A]
rule("junction_bark_even", (sA <= 3).all() and ((dA > med_ref / 3) & (dA < 3 * med_ref)).all(),
     {"new_triangles": len(A), "stretch_median": round(float(np.median(sA)), 3), "stretch_max": round(float(sA.max()), 3),
      "stretch_over_3": int((sA > 3).sum()),
      "density_px_per_m": {"median": round(float(np.median(dA)), 1), "min": round(float(dA.min()), 1),
                           "max": round(float(dA.max()), 1)},
      "untouched_trunk_0.85_to_2.0_m_density_median": round(med_ref, 1)})
rule("no_wrap_jumps", int((s9 > 10).sum()) == 0,
     {"b009_triangles_stretch_over_10": int((s9 > 10).sum()), "b008": int((st8["stretch"] > 10).sum()),
      "b009_max_stretch": round(float(s9.max()), 2)})
rule("few_stretched", (s9 > 3).sum() <= 0.005 * tris,
     {"b009_triangles_stretch_over_3": int((s9 > 3).sum()), "limit": int(0.005 * tris),
      "b008": int((st8["stretch"] > 3).sum())})
rule("density_even", outl9 <= 0.005 * tris, {"b009_outliers": outl9, "limit": int(0.005 * tris), "b008": outl8})


# ---------------------------------------------------------------- the bark image
def luma(im):
    return im.astype(np.float64) @ np.array([0.2126, 0.7152, 0.0722])


def image_stats(im):
    L = luma(im)
    return {"size": [int(im.shape[1]), int(im.shape[0])],
            "median_srgb": [int(np.median(im[..., c])) for c in range(3)],
            "luma_p2_p50_p98": [round(float(np.percentile(L, q)), 1) for q in (2, 50, 98)],
            "share_luma_under_100": round(float((L < 100).mean()), 4),
            "share_luma_under_150": round(float((L < 150).mean()), 4),
            "share_darker_than_85pc_of_median": round(float((L < 0.85 * np.median(L)).mean()), 4),
            "darkest_1pc_mean_luma": round(float(np.sort(L.ravel())[:max(1, L.size // 100)].mean()), 1)}


bs9, bs8, bs5 = image_stats(img9), image_stats(img8), image_stats(img5)
rule("bark_softer", bs9["share_luma_under_100"] < 0.02 and bs9["share_luma_under_150"] < 0.08,
     {"b009": {k: bs9[k] for k in ("share_luma_under_100", "share_luma_under_150")},
      "b008": {k: bs8[k] for k in ("share_luma_under_100", "share_luma_under_150")}})

# how much of the bark tile the wood's coordinates reach: sample each triangle on a barycentric grid
hit = np.zeros((TEX_PX, TEX_PX), bool)
T9 = w9["T"][w9["I"]].astype(np.float64)
for a in np.linspace(0, 1, 9):
    for b_ in np.linspace(0, 1 - a, max(2, int(9 * (1 - a)))):
        uv = T9[:, 0] * (1 - a - b_) + T9[:, 1] * a + T9[:, 2] * b_
        x = (np.floor(uv[:, 0] % 1.0 * TEX_PX).astype(int)) % TEX_PX
        y = (np.floor(uv[:, 1] % 1.0 * TEX_PX).astype(int)) % TEX_PX
        hit[y, x] = True
rule("budget", tris + len(acc(j9, b9, pf9["indices"])) // 3 <= 65000,
     {"triangles": tris + len(acc(j9, b9, pf9["indices"])) // 3, "wood": tris, "limit": 65000})
rule("build_info_matches",
     info["wood_triangles"] == tris and info["foliage_triangles"] == len(acc(j9, b9, pf9["indices"])) // 3
     and info["bark_image"]["png_sha256"] == hashlib.sha256(bb9).hexdigest(),
     {"build_info": [info["wood_triangles"], info["foliage_triangles"], info["bark_image"]["png_sha256"][:12]]})

report = {
    "glb": {k: {"file": p.split("/")[-1], "sha256": hashlib.sha256(r).hexdigest(), "bytes": len(r)}
            for k, p, r in (("b009", G9, raw9), ("b008", G8, raw8), ("b005", G5, raw5))},
    "result": "PASS" if all(r["pass"] for r in rules.values()) else "FAIL",
    "rules": rules,
    "wood_pieces": {"b009": npc9, "b008": npc8},
    "wood_topology": {"b009": top9, "b008": top8,
                      "note": "welded by position; open edges at the ground cut are the buried base, open by design. "
                              "Edges wound alike elsewhere are B004's own faces at the root collar, kept outside the "
                              "junction and reported here"},
    "bark_image": {"b009": bs9, "b008": bs8, "b005_foreground": bs5,
                   "tile_texels_reached_by_the_wood": round(float(hit.mean()), 4)},
    "uv_by_band": {"b008": rep8, "b009": rep9},
    "units": "spans in texture tiles (the 256 px bark tiles both ways); density in px of that texture per metre of "
             "surface; stretch is the largest over the smallest singular value of the map from surface to texture "
             "(B008's stagger of half a tile per tile makes 1.64 on every face it maps round the wood); heights are "
             "Blender z (glTF y)",
}
json.dump(report, open(OUT, "w"), indent=1)
print(report["result"], {k: v["pass"] for k, v in rules.items()})
sys.exit(0 if report["result"] == "PASS" else 1)
