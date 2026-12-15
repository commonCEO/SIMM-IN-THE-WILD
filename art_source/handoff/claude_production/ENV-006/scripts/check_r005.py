"""ENV-006 R005 boulder checks (Fable). Reads the two GLB files straight (JSON, binary buffer and embedded images); no
Blender scene is involved. Deterministic.

  python3 check_r005.py <rock_r005.glb> <rock_r003.glb> <rock_r005_build_info.json> <report.json>

Rules (exit 1 if any fails):
  parts       root ENV006_Rock_R005 with exactly two mesh children, ENV006_Rock_R005_Stone (rock_stone) and
              ENV006_Rock_R005_Moss (rock_moss), one primitive each; every node transform is identity
  budget      under 32,000 triangles in all (the brief's aim is about 23,000; reported)
  envelope    Godot size within 0.01 m of 1.00 x 0.51 x 0.85 (x, y, z); footprint centre within 5 mm of the pivot;
              lowest point within 1 mm of the ground; plan extents within 0.01 m of R003's
  material    both materials opaque, metallic 0, no emission, a base colour and a normal texture, embedded PNG;
              the albedo is 8-bit RGB (sRGB by the glTF rules); the normal texture's mean blue over 0.7 (tangent
              space); the two materials share the one albedo and the one normal image
  uvs         TEXCOORD_0 on both parts, every UV inside [0, 1]; normals and tangents present, finite and of unit
              length
  no_light_direction
              the stone's albedo, weighted by triangle area and read at each triangle's UV centre, on faces that
              look sideways (horizontal part over 0.7) towards +X, -X, +Z and -Z: the brightest of the four means is
              at most 1.10 times the darkest (a fixed light direction painted in would split them)
  grounded    in each of 72 azimuth bins round the pivot some geometry is within 5 mm of the ground
Reported, not ruled, for R003 and R005: moss share of the surface area and of the area that looks up, the share of
the 72 bins whose outermost geometry within 2 cm of the ground is moss (the moss's contact with the grass), stone
albedo luminance on faces that look up against faces that look sideways, moss albedo percentiles.
"""
import sys, json, struct, io, hashlib
import numpy as np
from PIL import Image

GLB5, GLB3, INFO, REP = sys.argv[1:5]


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
    up = sn[:, 1] > 0.6
    side = h > 0.7
    out["stone_albedo_luminance_up_vs_side"] = [round(float((L[up] * sa[up]).sum() / sa[up].sum()), 4),
                                                round(float((L[side] * sa[side]).sum() / sa[side].sum()), 4)]
    mc = albedo_at(js, imgs, ms)
    order = np.argsort(lum(mc))
    cw = np.cumsum(ma[order]) / ma.sum()
    out["moss_albedo_by_area"] = {"p%d" % q: "".join("%02X" % int(round(c * 255)) for c in mc[order][np.searchsorted(cw, q / 100)])
                                  for q in (5, 25, 50, 75, 95)}
    return out


js, parts, imgs, sha5 = load(GLB5)
js3, parts3, imgs3, sha3 = load(GLB3)
info = json.load(open(INFO))
P = "ENV006_Rock_R005"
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
rule("budget", sum(tris.values()) < 32000, {"triangles": tris, "total": sum(tris.values()), "aim": 23000})
allp = np.concatenate([v["pos"] for v in parts.values()])
mn, mx = allp.min(0), allp.max(0)
size = mx - mn
allp3 = np.concatenate([v["pos"] for v in parts3.values()])
mn3, mx3 = allp3.min(0), allp3.max(0)
ok = (np.all(np.abs(size - [1.00, 0.51, 0.85]) <= 0.01) and abs((mn[0] + mx[0]) / 2) <= 0.005
      and abs((mn[2] + mx[2]) / 2) <= 0.005 and abs(mn[1]) <= 0.001
      and all(abs(a - b) <= 0.01 for a, b in ((mn[0], mn3[0]), (mx[0], mx3[0]), (mn[2], mn3[2]), (mx[2], mx3[2]))))
rule("envelope", ok, {"godot_min": mn.round(4).tolist(), "godot_max": mx.round(4).tolist(),
                      "size": size.round(4).tolist(), "r003_min": mn3.round(4).tolist(), "r003_max": mx3.round(4).tolist()})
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
M5 = measure(js, parts, imgs, P)
M3 = measure(js3, parts3, imgs3, "ENV006_Rock_R003")
rule("no_light_direction", M5["stone_albedo_luminance_ratio_sideways"] <= 1.10,
     {"r005": M5["stone_albedo_luminance_facing"], "r005_ratio": M5["stone_albedo_luminance_ratio_sideways"],
      "r003": M3["stone_albedo_luminance_facing"], "r003_ratio": M3["stone_albedo_luminance_ratio_sideways"]})
rule("grounded", M5["azimuth_bins_touching_ground"] == 72,
     {"r005_bins_touching": M5["azimuth_bins_touching_ground"], "r003_bins_touching": M3["azimuth_bins_touching_ground"]})
report = {"result": "FAIL" if fails else "PASS", "fails": fails, "glb_sha256": sha5, "r003_glb_sha256": sha3,
          "rules": rules, "reported": {"r005": M5, "r003": M3}}
json.dump(report, open(REP, "w"), indent=1)
print("CHECK", report["result"], fails)
sys.exit(1 if fails else 0)
