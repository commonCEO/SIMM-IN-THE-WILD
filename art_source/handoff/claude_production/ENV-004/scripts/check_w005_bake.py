"""ENV-004 W004/W005 texture-pass check (Fable, for W005). Plain Python and numpy, no Blender.

  python3 check_w005_bake.py <workbench_w004.glb> <workbench_w005.glb> <workbench_w005_paint_ids.png> <out.json> [vis.png]

1. Preservation: for every mesh primitive, POSITION, NORMAL, TANGENT, TEXCOORD_0 and indices compared byte for byte
   between the two GLBs, the material per primitive, node names (W004 to W005 renamed), hierarchy, transforms,
   material names and PBR factors (base colour, metallic, roughness factors), the samplers, and the tangent normal
   image (pixels compared).
2. Coverage: each part's UV triangles rasterised into the 2048 atlas at texel centres (check_w004_bake.py's raster).
3. Bleed: the W005 builder writes the part index and paint style it used for every texel
   (workbench_w005_paint_ids.png). A bleed texel is one that both the bake and a face in the GLB cover, painted for
   a part or style other than that face's part and material. Counted per part and material. Reported apart:
   texels a GLB face covers at the texel centre that the bake did not (edge-exact centres; their paint comes from
   the 8-texel margin, as in W004), and those of them painted for another part or material; and texels that faces
   of two different parts or materials both cover (UV overlaps).
4. Dark margin: near-black texels (sRGB sum under 30) within 2 texels of an island, and anywhere uncovered, in each
   version (a filtering and mipmap risk: dark seams).
5. Colour: the median sRGB albedo of each part and material's covered texels, in each version.
Writes the counts to <out.json> and, optionally, a picture (grey covered, red bleed, orange unbaked edge texel
painted for another, blue overlap, yellow dark rim). Exit 1 unless the preservation holds, there is no bleed and no
dark rim texel.
"""
import io, json, struct, sys
import numpy as np
from PIL import Image

PARTS = ["Top", "Frame", "Tray", "Tools", "Vise", "Cup", "Cloth"]           # part index 1..7 in the builder
STYLE = {"workbench_wood": 0, "workbench_metal": 1, "workbench_cloth": 2}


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


def grow(m, k):
    for _ in range(k):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def main():
    p4, p5, pids, outp = sys.argv[1:5]
    j4, b4 = load(p4)
    j5, b5 = load(p5)
    rep = {"w004": p4, "w005": p5, "paint_ids": pids, "preservation": {}, "parts": {}}
    pres = rep["preservation"]
    n4 = [(n["name"], n.get("translation"), n.get("rotation"), n.get("scale"), n.get("children"), n.get("mesh"))
          for n in j4["nodes"]]
    n5 = [(n["name"].replace("W005", "W004"), n.get("translation"), n.get("rotation"), n.get("scale"), n.get("children"),
           n.get("mesh")) for n in j5["nodes"]]
    pres["nodes_same_after_rename"] = n4 == n5
    pres["node_names_w005"] = [n["name"] for n in j5["nodes"]]
    mat = lambda j: [(m["name"], m.get("pbrMetallicRoughness", {}).get("baseColorFactor"),
                      m.get("pbrMetallicRoughness", {}).get("metallicFactor"),
                      m.get("pbrMetallicRoughness", {}).get("roughnessFactor"), m.get("doubleSided"),
                      m.get("alphaMode")) for m in j["materials"]]
    pres["materials_and_pbr_factors_same"] = mat(j4) == mat(j5)
    pres["materials"] = mat(j5)
    pres["samplers_same"] = j4.get("samplers") == j5.get("samplers")
    pres["scenes_same_after_rename"] = json.dumps(j4["scenes"]) == json.dumps(j5["scenes"]).replace("W005", "W004")
    same = {}
    for me4, me5 in zip(j4["meshes"], j5["meshes"]):
        same[f"{me5['name']}/name"] = me4["name"] == me5["name"]
        for pi, (q4, q5) in enumerate(zip(me4["primitives"], me5["primitives"])):
            for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"):
                same[f"{me5['name']}/{pi}/{k}"] = bool(np.array_equal(acc(j4, b4, q4["attributes"][k]),
                                                                       acc(j5, b5, q5["attributes"][k])))
            same[f"{me5['name']}/{pi}/indices"] = bool(np.array_equal(acc(j4, b4, q4["indices"]), acc(j5, b5, q5["indices"])))
            same[f"{me5['name']}/{pi}/material"] = q4.get("material") == q5.get("material")
            same[f"{me5['name']}/{pi}/attribute_set"] = sorted(q4["attributes"]) == sorted(q5["attributes"])
        same[f"{me5['name']}/primitive_count"] = len(me4["primitives"]) == len(me5["primitives"])
    same["mesh_count"] = len(j4["meshes"]) == len(j5["meshes"])
    pres["arrays_identical"] = all(same.values())
    pres["arrays_checked"] = len(same)
    pres["differing"] = [k for k, v in same.items() if not v]
    N4, N5 = image(j4, b4, "normal"), image(j5, b5, "normal")
    pres["normal_image_pixels_identical"] = bool(np.array_equal(N4, N5))
    pres["normal_image_size"] = list(N5.shape[:2])

    A4, A5 = image(j4, b4, "albedo"), image(j5, b5, "albedo")
    IDS = np.asarray(Image.open(pids).convert("RGB")).astype(np.int16)
    n = A5.shape[0]
    assert IDS.shape[:2] == A5.shape[:2] == A4.shape[:2]
    id_part = np.rint(IDS[..., 0] / 32).astype(int)
    id_style = np.rint((IDS[..., 1] - 20) / 100).astype(int)
    id_cov = IDS[..., 2] > 127
    covered = np.zeros((n, n), bool)
    count = np.zeros((n, n), np.int16)
    owner = np.full((n, n), -1, np.int32)          # (part index * 3 + style) of the covering face
    bleed_all = np.zeros((n, n), bool)
    edge_other_all = np.zeros((n, n), bool)
    nodes_by_mesh = {n_["mesh"]: n_["name"] for n_ in j5["nodes"] if "mesh" in n_}
    mats = [m["name"] for m in j5["materials"]]
    tot = {"covered_texels": 0, "bleed_texels_part": 0, "bleed_texels_style": 0}
    for mi, me in enumerate(j5["meshes"]):
        pname = nodes_by_mesh[mi].rsplit("_", 1)[1]
        pidx = PARTS.index(pname) + 1
        part = {}
        for q in me["primitives"]:
            uv = acc(j5, b5, q["attributes"]["TEXCOORD_0"]).astype(np.float64)
            idx = acc(j5, b5, q["indices"]).astype(np.int64)
            cov = raster(uv, idx, n) >= 0
            mname = mats[q["material"]]
            sidx = STYLE[mname]
            key = pidx * 3 + sidx
            count[cov & (owner != key)] += 1
            owner[cov] = key
            covered |= cov
            bp = cov & id_cov & (id_part != pidx)
            bs = cov & id_cov & (id_style != sidx)
            edge_other = cov & ~id_cov & ((id_part != pidx) | (id_style != sidx))
            edge_other_all |= edge_other
            bleed_all |= bp | bs
            part[mname] = {"covered_texels": int(cov.sum()),
                           "covered_texels_the_bake_also_covered": int((cov & id_cov).sum()),
                           "bleed_texels_wrong_part": int(bp.sum()), "bleed_texels_wrong_style": int(bs.sum()),
                           "unbaked_edge_texels_painted_for_another": int(edge_other.sum()),
                           "median_srgb_w004": [int(c) for c in np.median(A4[cov], axis=0)],
                           "median_srgb_w005": [int(c) for c in np.median(A5[cov], axis=0)]}
            tot["covered_texels"] += int(cov.sum())
            tot["bleed_texels_part"] += int(bp.sum())
            tot["bleed_texels_style"] += int(bs.sum())
        rep["parts"][pname] = part
    overlap = count > 1
    tot["texels_covered_by_two_parts_or_materials"] = int(overlap.sum())
    tot["bleed_texels_outside_overlaps"] = int((bleed_all & ~overlap).sum())
    tot["unbaked_edge_texels"] = int((covered & ~id_cov).sum())
    tot["unbaked_edge_texels_painted_for_another"] = int(edge_other_all.sum())
    rep["totals"] = tot
    rep["atlas"] = {"albedo_px": n, "coverage": round(float(covered.mean()), 4),
                    "bake_coverage_from_paint_ids": round(float(id_cov.mean()), 4),
                    "raster_covered_not_baked": int((covered & ~id_cov).sum()),
                    "baked_not_raster_covered": int((id_cov & ~covered).sum()),
                    "texels_outside_the_8_texel_margin": int((~grow(covered, 8)).sum())}
    rim = grow(covered, 2) & ~covered
    dark4, dark5 = A4.sum(2) < 30, A5.sum(2) < 30
    rep["dark_texels"] = {"within_2px_of_an_island": {"w004": int((dark4 & rim).sum()), "w005": int((dark5 & rim).sum())},
                          "anywhere_uncovered": {"w004": int((dark4 & ~covered).sum()), "w005": int((dark5 & ~covered).sum())},
                          "covered": {"w004": int((dark4 & covered).sum()), "w005": int((dark5 & covered).sum())},
                          "rim_texels": int(rim.sum()), "uncovered_texels": int((~covered).sum())}
    rep["pass"] = bool(pres["arrays_identical"] and pres["nodes_same_after_rename"] and pres["materials_and_pbr_factors_same"]
                       and pres["samplers_same"] and pres["normal_image_pixels_identical"]
                       and tot["bleed_texels_outside_overlaps"] == 0 and rep["dark_texels"]["within_2px_of_an_island"]["w005"] == 0)
    json.dump(rep, open(outp, "w"), indent=1)
    print(json.dumps({"pass": rep["pass"], "preservation": {k: v for k, v in pres.items() if k not in ("materials", "node_names_w005")},
                      "totals": tot, "atlas": rep["atlas"], "dark": rep["dark_texels"]}, indent=1))
    if len(sys.argv) > 5:
        vis = np.zeros((n, n, 3), np.uint8)
        vis[covered] = (70, 70, 70)
        vis[dark5 & rim] = (255, 220, 0)
        vis[overlap] = (40, 90, 200)
        vis[edge_other_all] = (255, 140, 0)
        vis[bleed_all & ~overlap] = (255, 40, 30)
        Image.fromarray(vis).save(sys.argv[5])
    sys.exit(0 if rep["pass"] else 1)


main()
