"""ENV-004 W003/W004 bake-correction check (Fable, for W004). Plain Python and numpy, no Blender.

  python3 check_w004_bake.py <workbench_w003.glb> <workbench_w004.glb> <out.json> [diff.png]

1. Preservation: for every mesh primitive, compares POSITION, NORMAL, TANGENT, TEXCOORD_0 and indices between the two
   GLBs byte for byte, plus node names (W003 to W004 renamed), transforms, material names and PBR factors.
2. Coverage: rasterises each part's UV triangles into the 2048 atlas (texel centres), per part and per material.
3. Changes: texels a face covers whose W003 albedo differs from W004 by more than 8/255 in any channel, per part
   and per material, and faces (area 0.5 cm2 or more) whose mean albedo over their texels moved by more than 0.04.
   Normal map: the same for the 1024 tangent normal.
4. Bleed: covered texels that changed by more than 40/255 (the wrong part's colour or paint style in W003), per part
   and material, the faces holding any such texel, and the mean W003 and W004 colour of those texels.
5. Dark margin: near-black texels (sRGB sum under 30) within 2 texels of an island, in each version (a filtering or
   mipmap risk: dark seams).
Writes the counts to <out.json> and, optionally, a picture of the changed texels.
"""
import io, json, struct, sys
import numpy as np
from PIL import Image


def load(path):
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20:20 + jl])
    b = raw[20 + jl + 8:]
    return j, b


def acc(j, b, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    arr = np.frombuffer(b, dt, a["count"] * n, off)
    return arr.reshape(a["count"], n) if n > 1 else arr


def image(j, b, key):
    for im in j["images"]:
        if key in im["name"]:
            bv = j["bufferViews"][im["bufferView"]]
            o = bv.get("byteOffset", 0)
            return np.asarray(Image.open(io.BytesIO(b[o:o + bv["byteLength"]])).convert("RGB")).astype(np.int16)
    raise KeyError(key)


def raster(uv, idx, n):
    """Texel-centre coverage of triangles in UV (glTF v down) at n x n, plus a face id per texel (-1 none)."""
    fid = np.full((n, n), -1, dtype=np.int32)
    P = uv * n
    for t in range(len(idx) // 3):
        a, bq, c = P[idx[3 * t]], P[idx[3 * t + 1]], P[idx[3 * t + 2]]
        x0, x1 = max(0, int(min(a[0], bq[0], c[0]))), min(n - 1, int(max(a[0], bq[0], c[0])) + 1)
        y0, y1 = max(0, int(min(a[1], bq[1], c[1]))), min(n - 1, int(max(a[1], bq[1], c[1])) + 1)
        d = (bq[1] - c[1]) * (a[0] - c[0]) + (c[0] - bq[0]) * (a[1] - c[1])
        if abs(d) < 1e-14:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l1 = ((bq[1] - c[1]) * (X - c[0]) + (c[0] - bq[0]) * (Y - c[1])) / d
        l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        m = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        sub = fid[y0:y1 + 1, x0:x1 + 1]
        sub[m] = t
    return fid


def main():
    p3, p4, outp = sys.argv[1:4]
    j3, b3 = load(p3)
    j4, b4 = load(p4)
    rep = {"w003": p3, "w004": p4, "preservation": {}, "parts": {}}
    # node names, transforms
    n3 = [(n["name"], n.get("translation"), n.get("rotation"), n.get("scale"), n.get("children")) for n in j3["nodes"]]
    n4 = [(n["name"].replace("W004", "W003"), n.get("translation"), n.get("rotation"), n.get("scale"), n.get("children"))
          for n in j4["nodes"]]
    rep["preservation"]["nodes_same_after_rename"] = n3 == n4
    m3 = [(m["name"], m.get("pbrMetallicRoughness", {}).get("metallicFactor"),
           m.get("pbrMetallicRoughness", {}).get("roughnessFactor")) for m in j3["materials"]]
    m4 = [(m["name"], m.get("pbrMetallicRoughness", {}).get("metallicFactor"),
           m.get("pbrMetallicRoughness", {}).get("roughnessFactor")) for m in j4["materials"]]
    rep["preservation"]["materials_same"] = m3 == m4
    rep["preservation"]["materials"] = m4
    same = {}
    for mi, (me3, me4) in enumerate(zip(j3["meshes"], j4["meshes"])):
        for pi, (q3, q4) in enumerate(zip(me3["primitives"], me4["primitives"])):
            for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"):
                same[f"{me3['name']}/{pi}/{k}"] = bool(np.array_equal(acc(j3, b3, q3["attributes"][k]),
                                                                       acc(j4, b4, q4["attributes"][k])))
            same[f"{me3['name']}/{pi}/indices"] = bool(np.array_equal(acc(j3, b3, q3["indices"]), acc(j4, b4, q4["indices"])))
            same[f"{me3['name']}/{pi}/material"] = q3.get("material") == q4.get("material")
    rep["preservation"]["arrays_identical"] = all(same.values())
    rep["preservation"]["arrays_checked"] = len(same)
    rep["preservation"]["differing"] = [k for k, v in same.items() if not v]

    A3, A4 = image(j3, b3, "albedo"), image(j4, b4, "albedo")
    N3, N4 = image(j3, b3, "normal"), image(j4, b4, "normal")
    n, nn = A3.shape[0], N3.shape[0]
    dA = np.abs(A3 - A4).max(axis=2)
    dN = np.abs(N3 - N4).max(axis=2)
    chg = dA > 8
    bleed = dA > 40
    chgN = dN > 8
    covered_all = np.zeros((n, n), bool)
    covered_n = np.zeros((nn, nn), bool)
    tot = {"covered_texels": 0, "changed_covered_texels": 0, "faces_moved": 0}
    mats = [m["name"] for m in j4["materials"]]
    nodes_by_mesh = {n_["mesh"]: n_["name"] for n_ in j4["nodes"] if "mesh" in n_}
    for mi, me in enumerate(j4["meshes"]):
        pname = nodes_by_mesh.get(mi, me["name"])
        part = {}
        for pi, q in enumerate(me["primitives"]):
            uv = acc(j4, b4, q["attributes"]["TEXCOORD_0"]).astype(np.float64)
            idx = acc(j4, b4, q["indices"]).astype(np.int64)
            pos = acc(j4, b4, q["attributes"]["POSITION"]).astype(np.float64)
            fid = raster(uv, idx, n)
            fidn = raster(uv, idx, nn)
            cov = fid >= 0
            covered_all |= cov
            covered_n |= fidn >= 0
            tri = pos[idx].reshape(-1, 3, 3)
            area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
            nt = len(idx) // 3
            f = fid[cov]
            cnt = np.bincount(f, minlength=nt)
            mv = np.zeros(nt)
            for ch in range(3):
                s3 = np.bincount(f, weights=A3[..., ch][cov], minlength=nt)
                s4 = np.bincount(f, weights=A4[..., ch][cov], minlength=nt)
                mv = np.maximum(mv, np.abs(s3 - s4) / np.maximum(cnt, 1) / 255.0)
            moved = (cnt > 0) & (mv > 0.04)
            moved_big = moved & (area >= 0.5e-4)
            bl = bleed & cov
            bcnt = np.bincount(fid[bl], minlength=nt)
            part[mats[q["material"]]] = {
                "triangles": int(nt), "covered_texels": int(cov.sum()),
                "changed_covered_texels": int((chg & cov).sum()),
                "changed_covered_normal_texels": int((chgN & (fidn >= 0)).sum()),
                "triangles_with_texels": int((cnt > 0).sum()),
                "triangles_mean_albedo_moved_over_0.04": int(moved.sum()),
                "of_those_0.5cm2_or_more": int(moved_big.sum()),
                "bleed_texels_over_40": int(bl.sum()),
                "triangles_with_bleed_texels": int((bcnt > 0).sum()),
                "of_those_0.5cm2_or_more_bleed": int(((bcnt > 0) & (area >= 0.5e-4)).sum()),
                "bleed_mean_srgb_w003": [int(c) for c in A3[bl].mean(0)] if bl.any() else None,
                "bleed_mean_srgb_w004": [int(c) for c in A4[bl].mean(0)] if bl.any() else None,
                "largest_moved": [{"tri": int(t), "area_cm2": round(float(area[t] * 1e4), 2),
                                   "mean_change": round(float(mv[t]), 3),
                                   "centre_godot_m": [round(float(c), 3) for c in tri[t].mean(0)]}
                                  for t in np.argsort(-area * moved)[:5] if moved[t]]}
            tot["covered_texels"] += int(cov.sum())
            tot["changed_covered_texels"] += int((chg & cov).sum())
            tot["faces_moved"] += int(moved_big.sum())
        rep["parts"][pname] = part
    rep["atlas"] = {"albedo_px": n, "normal_px": nn,
                    "covered_texels_union": int(covered_all.sum()),
                    "coverage": round(float(covered_all.mean()), 4),
                    "changed_texels_covered": int((chg & covered_all).sum()),
                    "changed_texels_uncovered_margin": int((chg & ~covered_all).sum()),
                    "normal_changed_texels_covered": int((chgN & covered_n).sum()),
                    "normal_changed_texels_uncovered": int((chgN & ~covered_n).sum()),
                    "threshold": "max channel difference over 8/255"}
    near = covered_all.copy()
    for _ in range(2):
        near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    rim = near & ~covered_all
    rep["dark_margin_within_2px"] = {"w003": int(((A3.sum(2) < 30) & rim).sum()), "w004": int(((A4.sum(2) < 30) & rim).sum()),
                                     "rim_texels": int(rim.sum())}
    tot["bleed_texels_over_40"] = int((bleed & covered_all).sum())
    rep["totals"] = tot
    json.dump(rep, open(outp, "w"), indent=1)
    print(json.dumps({"preservation": rep["preservation"]["arrays_identical"], "nodes": rep["preservation"]["nodes_same_after_rename"],
                      "materials": rep["preservation"]["materials_same"], "atlas": rep["atlas"], "totals": tot,
                      "dark_margin": rep["dark_margin_within_2px"]}, indent=1))
    if len(sys.argv) > 4:
        vis = np.zeros((n, n, 3), np.uint8)
        vis[covered_all] = (60, 60, 60)
        vis[chg & ~covered_all] = (40, 90, 160)
        vis[chg & covered_all] = (255, 70, 40)
        Image.fromarray(vis).save(sys.argv[4])


main()
