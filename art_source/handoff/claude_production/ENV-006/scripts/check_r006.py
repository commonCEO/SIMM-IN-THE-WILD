"""ENV-006 R006 boulder checks (Fable). Reads the two GLB files straight (JSON, binary buffer and embedded images); no
Blender scene is involved. Deterministic.

  python3 check_r006.py <rock_r006.glb> <rock_r005.glb> <rock_r006_build_info.json> <report.json>

Rules (exit 1 if any fails):
  parts       root ENV006_Rock_R006 with exactly two mesh children, ENV006_Rock_R006_Stone (rock_stone) and
              ENV006_Rock_R006_Moss (rock_moss), one primitive each; every node transform is identity
  budget      under 32,000 triangles in all (R005 23,964; reported)
  envelope    Godot size within 0.01 m of 1.00 x 0.51 x 0.85 (x, y, z); footprint centre within 5 mm of the pivot;
              lowest point within 1 mm of the ground; plan extents and height within 0.01 m of R005's
  stone_preserved
              R006's stone is R005's: the same triangle count, the same set of triangles (vertex positions compared to
              0.01 mm, order free) and the same normal at every position (to 0.001); the UVs may differ because the
              shared atlas is repacked
  material    both materials opaque, metallic 0, no emission, a base colour and a normal texture, embedded PNG;
              the albedo is 8-bit RGB (sRGB by the glTF rules); the normal texture's mean blue over 0.7 (tangent
              space); the two materials share the one albedo and the one normal image
  uvs         TEXCOORD_0 on both parts, every UV inside [0, 1]; normals and tangents present, finite and of unit
              length
  no_light_direction
              the stone's albedo, weighted by triangle area and read at each triangle's UV centre, on faces that
              look sideways (horizontal part over 0.7) towards +X, -X, +Z and -Z: the brightest of the four means is
              at most 1.10 times the darkest (a fixed light direction painted in would split them). Measured
              separately on the exposed stone and on the stone under the moss (a stone triangle is under the moss when
              a ray from its centre along its normal meets a moss triangle within 6 cm), because the bakes' occlusion
              darkens covered stone, and a side with more covered stone would otherwise read as a darker side. The
              ratio over all the stone, as R005's check measured it, is reported.
  grounded    in each of 72 azimuth bins round the pivot some geometry is within 5 mm of the ground
Reported, not ruled, for R005 and R006: moss share of the surface area and of the area that looks up, the share of
the 72 bins whose outermost geometry within 2 cm of the ground is moss (the moss's contact with the grass), stone
albedo luminance on faces that look up against faces that look sideways, stone and moss albedo percentiles by area,
the share of the stone under the moss and the exposed stone's albedo percentiles.
"""
import sys, json, struct, io, hashlib
import numpy as np
from PIL import Image

GLB6, GLB5, INFO, REP = sys.argv[1:5]


def read(path):
    raw = open(path, "rb").read()
    n = struct.unpack_from("<I", raw, 12)[0]
    js = json.loads(raw[20:20 + n])
    off = 20 + n
    bl = struct.unpack_from("<I", raw, off)[0]
    return js, raw[off + 8:off + 8 + bl], hashlib.sha256(raw).hexdigest()


COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def acc(js, b, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    dt = np.dtype(COMP[a["componentType"]])
    k = NCOMP[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", dt.itemsize * k)
    arr = np.ndarray((a["count"], k), dt, b, start, (stride, dt.itemsize))
    return np.array(arr).reshape(a["count"], k) if k > 1 else np.array(arr).ravel()


def load(path):
    js, b, sha = read(path)
    parts = {}
    for n in js["nodes"]:
        if "mesh" not in n:
            continue
        m = js["meshes"][n["mesh"]]
        prims = m["primitives"]
        p = prims[0]
        at = p["attributes"]
        parts[n["name"]] = {"prims": len(prims), "material": js["materials"][p["material"]]["name"],
                            "mat_index": p["material"], "pos": acc(js, b, at["POSITION"]),
                            "nrm": acc(js, b, at["NORMAL"]) if "NORMAL" in at else None,
                            "tan": acc(js, b, at["TANGENT"]) if "TANGENT" in at else None,
                            "uv": acc(js, b, at["TEXCOORD_0"]) if "TEXCOORD_0" in at else None,
                            "idx": acc(js, b, p["indices"]).reshape(-1, 3)}
    imgs = {}
    for i, im in enumerate(js.get("images", [])):
        bv = js["bufferViews"][im["bufferView"]]
        s = bv.get("byteOffset", 0)
        imgs[i] = (im.get("mimeType"), Image.open(io.BytesIO(b[s:s + bv["byteLength"]])))
    return js, parts, imgs, sha


def tex_image(js, ti):
    return js["textures"][ti]["source"]


def tri_data(part):
    v = part["pos"][part["idx"]]
    cr = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    area = 0.5 * np.linalg.norm(cr, axis=1)
    n = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    return v, area, n


def albedo_at(js, imgs, part):
    mat = js["materials"][part["mat_index"]]
    img = imgs[tex_image(js, mat["pbrMetallicRoughness"]["baseColorTexture"]["index"])][1].convert("RGB")
    a = np.asarray(img).astype(np.float32) / 255.0
    uvc = part["uv"][part["idx"]].mean(1)
    x = np.clip((uvc[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)
    y = np.clip((uvc[:, 1] * a.shape[0]).astype(int), 0, a.shape[0] - 1)     # glTF UV origin is the top left
    return a[y, x]


def lum(c):
    return c @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def covered(stone, moss, reach=0.06):
    """Stone triangles under the moss: a ray from the centre along the normal meets a moss triangle within reach."""
    v, area, n = tri_data(stone)
    o = (v.mean(1) + n * 1e-4).astype(np.float64)
    n = n.astype(np.float64)
    mv = moss["pos"][moss["idx"]].astype(np.float64)
    e1, e2 = mv[:, 1] - mv[:, 0], mv[:, 2] - mv[:, 0]
    hit = np.zeros(len(o), bool)
    for s in range(0, len(o), 256):
        O, D = o[s:s + 256, None, :], n[s:s + 256, None, :]
        pv = np.cross(D, e2[None])
        det = (e1[None] * pv).sum(-1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = O - mv[None, :, 0]
        u = (tv * pv).sum(-1) * inv
        qv = np.cross(tv, e1[None])
        w = (D * qv).sum(-1) * inv
        t = (e2[None] * qv).sum(-1) * inv
        hit[s:s + 256] = (ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0) & (t < reach)).any(1)
    return hit


def side_means(L, sa, sn, base):
    h = np.hypot(sn[:, 0], sn[:, 2])
    means = {}
    for name, (ax, sgn) in {"+X": (0, 1), "-X": (0, -1), "+Z": (2, 1), "-Z": (2, -1)}.items():
        sel = base & (h > 0.7) & (sgn * sn[:, ax] / np.maximum(h, 1e-9) > 0.7)
        means[name] = round(float((L[sel] * sa[sel]).sum() / max(sa[sel].sum(), 1e-12)), 4)
    return means, round(max(means.values()) / max(min(means.values()), 1e-9), 4)


def measure(js, parts, imgs, prefix):
    st, ms = parts[prefix + "_Stone"], parts[prefix + "_Moss"]
    out = {}
    (sv, sa, sn), (mv, ma, mn) = tri_data(st), tri_data(ms)
    out["moss_share_of_area"] = round(float(ma.sum() / (ma.sum() + sa.sum())), 4)
    upm, ups = ma[mn[:, 1] > 0.5].sum(), sa[sn[:, 1] > 0.5].sum()
    out["moss_share_of_area_looking_up"] = round(float(upm / (upm + ups)), 4)
    allp = np.concatenate([st["pos"], ms["pos"]])
    who = np.concatenate([np.zeros(len(st["pos"]), int), np.ones(len(ms["pos"]), int)])
    az = np.degrees(np.arctan2(allp[:, 0], allp[:, 2])) % 360
    r = np.hypot(allp[:, 0], allp[:, 2])
    bins = (az // 5).astype(int)
    touch, moss_out = 0, 0
    for k in range(72):
        sel = bins == k
        if (sel & (allp[:, 1] < 0.005)).any():
            touch += 1
        low = sel & (allp[:, 1] < 0.02)
        if low.any():
            i = np.argmax(np.where(low, r, -1))
            moss_out += int(who[i] == 1)
    out["azimuth_bins_touching_ground"] = touch
    out["moss_outermost_at_ground_share"] = round(moss_out / 72, 4)
    col = albedo_at(js, imgs, st)
    L = lum(col)
    h = np.hypot(sn[:, 0], sn[:, 2])
    means = {}
    for name, (ax, sgn) in {"+X": (0, 1), "-X": (0, -1), "+Z": (2, 1), "-Z": (2, -1)}.items():
        sel = (h > 0.7) & (sgn * sn[:, ax] / np.maximum(h, 1e-9) > 0.7)
        means[name] = round(float((L[sel] * sa[sel]).sum() / max(sa[sel].sum(), 1e-12)), 4)
    out["stone_albedo_luminance_facing"] = means
    out["stone_albedo_luminance_ratio_sideways"] = round(max(means.values()) / max(min(means.values()), 1e-9), 4)
    cov = covered(st, ms)
    out["stone_share_of_area_under_moss"] = round(float(sa[cov].sum() / sa.sum()), 4)
    for nm, base in (("exposed", ~cov), ("under_moss", cov)):
        m_, r_ = side_means(L, sa, sn, base)
        out["stone_albedo_luminance_facing_" + nm] = m_
        out["stone_albedo_luminance_ratio_sideways_" + nm] = r_
    ex = ~cov
    order = np.argsort(L[ex])
    cw = np.cumsum(sa[ex][order]) / sa[ex].sum()
    out["stone_albedo_by_area_exposed"] = {"p%d" % q: "".join("%02X" % int(round(c * 255)) for c in col[ex][order][np.searchsorted(cw, q / 100)])
                                           for q in (5, 25, 50, 75, 95)}
    up = sn[:, 1] > 0.6
    side = h > 0.7
    out["stone_albedo_luminance_up_vs_side"] = [round(float((L[up] * sa[up]).sum() / sa[up].sum()), 4),
                                                round(float((L[side] * sa[side]).sum() / sa[side].sum()), 4)]
    order = np.argsort(L)
    cw = np.cumsum(sa[order]) / sa.sum()
    out["stone_albedo_by_area"] = {"p%d" % q: "".join("%02X" % int(round(c * 255)) for c in col[order][np.searchsorted(cw, q / 100)])
                                   for q in (5, 25, 50, 75, 95)}
    mc = albedo_at(js, imgs, ms)
    order = np.argsort(lum(mc))
    cw = np.cumsum(ma[order]) / ma.sum()
    out["moss_albedo_by_area"] = {"p%d" % q: "".join("%02X" % int(round(c * 255)) for c in mc[order][np.searchsorted(cw, q / 100)])
                                  for q in (5, 25, 50, 75, 95)}
    return out


js, parts, imgs, sha6 = load(GLB6)
js5, parts5, imgs5, sha5 = load(GLB5)
info = json.load(open(INFO))
P = "ENV006_Rock_R006"
P5 = "ENV006_Rock_R005"
rules, fails = {}, []


def rule(name, ok, detail):
    rules[name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        fails.append(name)


names = [n.get("name") for n in js["nodes"]]
root = [n for n in js["nodes"] if n.get("name") == P]
kids = sorted(names[c] for c in root[0].get("children", [])) if root else []
ident = all(("matrix" not in n or n["matrix"] == [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])
            and n.get("translation", [0, 0, 0]) == [0, 0, 0] and n.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
            and n.get("scale", [1, 1, 1]) == [1, 1, 1] for n in js["nodes"])
want = {P + "_Stone": "rock_stone", P + "_Moss": "rock_moss"}
ok = (len(root) == 1 and kids == sorted(want) and sorted(parts) == sorted(want)
      and all(parts[k]["material"] == v and parts[k]["prims"] == 1 for k, v in want.items()) and ident
      and names.count(P) == 1 and all(names.count(k) == 1 for k in want))
rule("parts", ok, {"root": P, "children": kids, "materials": {k: parts[k]["material"] for k in parts},
                   "identity_transforms": ident})
tris = {k: len(v["idx"]) for k, v in parts.items()}
tris5 = {k: len(v["idx"]) for k, v in parts5.items()}
rule("budget", sum(tris.values()) < 32000, {"triangles": tris, "total": sum(tris.values()), "r005_triangles": tris5,
                                          "r005_total": sum(tris5.values())})
allp = np.concatenate([v["pos"] for v in parts.values()])
mn, mx = allp.min(0), allp.max(0)
size = mx - mn
allp5 = np.concatenate([v["pos"] for v in parts5.values()])
mn5, mx5 = allp5.min(0), allp5.max(0)
ok = (np.all(np.abs(size - [1.00, 0.51, 0.85]) <= 0.01) and abs((mn[0] + mx[0]) / 2) <= 0.005
      and abs((mn[2] + mx[2]) / 2) <= 0.005 and abs(mn[1]) <= 0.001
      and all(abs(a - b) <= 0.01 for a, b in ((mn[0], mn5[0]), (mx[0], mx5[0]), (mn[2], mn5[2]), (mx[2], mx5[2]),
                                              (mx[1], mx5[1]))))
rule("envelope", ok, {"godot_min": mn.round(4).tolist(), "godot_max": mx.round(4).tolist(),
                      "size": size.round(4).tolist(), "r005_min": mn5.round(4).tolist(), "r005_max": mx5.round(4).tolist(),
                      "r005_size": (mx5 - mn5).round(4).tolist()})

def tri_keys(part):
    q = np.round(part["pos"].astype(np.float64) * 1e5).astype(np.int64)
    t = q[part["idx"]]                                     # (n, 3, 3)
    flat = t.reshape(len(t), 3, 3)
    order = np.lexsort((flat[:, :, 2], flat[:, :, 1], flat[:, :, 0]), axis=1)
    srt = np.take_along_axis(flat, order[:, :, None], 1).reshape(len(t), 9)
    return srt[np.lexsort(srt.T[::-1])]


def pos_normals(part):
    q = np.round(part["pos"].astype(np.float64) * 1e5).astype(np.int64)
    n = np.round(part["nrm"].astype(np.float64) * 1e3).astype(np.int64)
    u = np.unique(np.concatenate([q, n], 1), axis=0)
    return u


s6, s5 = parts[P + "_Stone"], parts5[P5 + "_Stone"]
k6, k5 = tri_keys(s6), tri_keys(s5)
same_tris = k6.shape == k5.shape and bool(np.array_equal(k6, k5))
pn6, pn5 = pos_normals(s6), pos_normals(s5)
same_pos = bool(np.array_equal(np.unique(pn6[:, :3], axis=0), np.unique(pn5[:, :3], axis=0)))
if pn6.shape == pn5.shape:
    nd = int(np.abs(pn6 - pn5).max()) if same_pos else None
else:
    nd = None
same_nrm = nd is not None and nd <= 1
rule("stone_preserved", same_tris and same_pos and same_nrm,
     {"r006_triangles": len(s6["idx"]), "r005_triangles": len(s5["idx"]), "same_triangle_set": same_tris,
      "same_positions": same_pos, "position_normal_pairs": [len(pn6), len(pn5)],
      "max_normal_difference_thousandths": nd,
      "r006_stone_min": s6["pos"].min(0).round(4).tolist(), "r006_stone_max": s6["pos"].max(0).round(4).tolist(),
      "r005_stone_min": s5["pos"].min(0).round(4).tolist(), "r005_stone_max": s5["pos"].max(0).round(4).tolist()})
mdet, ok = {}, True
alb, nrm = set(), set()
for k in want:
    m = js["materials"][parts[k]["mat_index"]]
    pbr = m.get("pbrMetallicRoughness", {})
    has = "baseColorTexture" in pbr and "normalTexture" in m
    em = m.get("emissiveFactor", [0, 0, 0])
    d = {"alphaMode": m.get("alphaMode", "OPAQUE"), "metallic": pbr.get("metallicFactor", 1.0),
         "roughness": pbr.get("roughnessFactor", 1.0), "emissive": em, "textures": has}
    ok &= d["alphaMode"] == "OPAQUE" and d["metallic"] == 0 and max(em) == 0 and has
    if has:
        ai, ni = tex_image(js, pbr["baseColorTexture"]["index"]), tex_image(js, m["normalTexture"]["index"])
        alb.add(ai)
        nrm.add(ni)
        d["albedo"] = {"mime": imgs[ai][0], "mode": imgs[ai][1].mode, "size": imgs[ai][1].size}
        na = np.asarray(imgs[ni][1].convert("RGB")).astype(np.float32) / 255.0
        d["normal"] = {"mime": imgs[ni][0], "size": imgs[ni][1].size, "mean_blue": round(float(na[..., 2].mean()), 4)}
        ok &= imgs[ai][0] == "image/png" and imgs[ni][0] == "image/png" and imgs[ai][1].mode == "RGB"
        ok &= d["normal"]["mean_blue"] > 0.7
    mdet[m["name"]] = d
ok &= len(alb) == 1 and len(nrm) == 1 and all("uri" not in im for im in js.get("images", []))
rule("material", ok, mdet)
ud, ok = {}, True
for k, v in parts.items():
    good = v["uv"] is not None and v["nrm"] is not None and v["tan"] is not None
    if good:
        uvin = bool(np.all((v["uv"] >= 0) & (v["uv"] <= 1)))
        nl = np.linalg.norm(v["nrm"], axis=1)
        tl = np.linalg.norm(v["tan"][:, :3], axis=1)
        fin = bool(np.isfinite(v["nrm"]).all() and np.isfinite(v["tan"]).all())
        good = uvin and fin and np.abs(nl - 1).max() < 1e-3 and np.abs(tl - 1).max() < 1e-3
        ud[k] = {"uv_in_unit_square": uvin, "finite": fin, "normal_len_err": round(float(np.abs(nl - 1).max()), 6),
                 "tangent_len_err": round(float(np.abs(tl - 1).max()), 6)}
    ok &= good
ud["uv_overlap_px_1024_from_build"] = info.get("uv_overlap_px_1024")
rule("uvs", ok, ud)
M6 = measure(js, parts, imgs, P)
M5 = measure(js5, parts5, imgs5, P5)
rule("no_light_direction", M6["stone_albedo_luminance_ratio_sideways_exposed"] <= 1.10
     and M6["stone_albedo_luminance_ratio_sideways_under_moss"] <= 1.10,
     {"r006_exposed": M6["stone_albedo_luminance_facing_exposed"],
      "r006_ratio_exposed": M6["stone_albedo_luminance_ratio_sideways_exposed"],
      "r006_under_moss": M6["stone_albedo_luminance_facing_under_moss"],
      "r006_ratio_under_moss": M6["stone_albedo_luminance_ratio_sideways_under_moss"],
      "r006_all_stone_reported": M6["stone_albedo_luminance_facing"],
      "r006_ratio_all_stone_reported": M6["stone_albedo_luminance_ratio_sideways"],
      "r005_ratio_exposed": M5["stone_albedo_luminance_ratio_sideways_exposed"],
      "r005_ratio_under_moss": M5["stone_albedo_luminance_ratio_sideways_under_moss"],
      "r005_ratio_all_stone": M5["stone_albedo_luminance_ratio_sideways"]})
rule("grounded", M6["azimuth_bins_touching_ground"] == 72,
     {"r006_bins_touching": M6["azimuth_bins_touching_ground"], "r005_bins_touching": M5["azimuth_bins_touching_ground"]})
report = {"result": "FAIL" if fails else "PASS", "fails": fails, "glb_sha256": sha6, "r005_glb_sha256": sha5,
          "rules": rules, "reported": {"r006": M6, "r005": M5}}
json.dump(report, open(REP, "w"), indent=1)
print("CHECK", report["result"], fails)
sys.exit(1 if fails else 0)
