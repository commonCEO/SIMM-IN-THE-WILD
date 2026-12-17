"""ENV-003 OB004 background oak check (Fable). Plain Python (numpy and PIL), no Blender: reads oak_ob004.glb and
oak_ob003.glb byte for byte, and the two trees' yaw mask frames from render_oak_ob004.py. It shares no code with
build_oak_ob004.py. It answers the checks Codex's brief at 4f84fca asks for: unchanged wood and palette, bounds,
clearance, triangle counts, and gaps, spacing and silhouette at several yaw angles.

  python3 check_ob004.py <oak_ob004.glb> <oak_ob003.glb> <oak_ob004_build_info.json> <renders dir> <check_ob004.json>

Axes: glTF is Y-up; every height and plan figure below is in Blender's Z-up metres (x, y, z) = (x, -z, y) of the
glTF.

Rules (exit 1 and result FAIL if any fails):
  parts          three nodes: ENV003_Oak_OB004 (the only scene root) holding ENV003_Oak_OB004_Trunk and
                 ENV003_Oak_OB004_Foliage, one primitive each, materials oak_ob004_bark and oak_ob004_foliage.
  identity       no node carries a translation, rotation, scale or matrix (as OB003).
  wood_unchanged the trunk's positions, normals, UVs, tangents and indices are OB003's, byte for byte (9,555
                 triangles).
  bark_unchanged the bark image's bytes, the bark material's factors and extensions, and the sampler are OB003's.
  palette_unchanged  the palette image's bytes, the foliage material's factors and extensions and the sampler are
                 OB003's.
  volumes_kept   the first 4,184 foliage triangles (OB002's supporting volumes) have OB003's corner positions,
                 normals, UVs and tangents, exactly.
  leaves         the other foliage triangles fall into separate leaves (triangles joined by shared corner
                 positions) of 8 (calm), 10 (turned), 12 or 14 triangles (with a 4 triangle underside), 9 or 10
                 distinct corners, as many of each as the build info gives; each leaf's UV v runs from 0.0625 (tip,
                 glTF v near 0) to 0.9375 (root), as OB003's; every leaf corner's u and v on the centre of a palette
                 texel (16 by 8, OB002's integer columns and rows); root to tip 0.06 to 0.30 m.
  budget         foliage triangles no more than OB003's 26,940 and at least 95 % of them; total under 40,000.
  bounds         per 5 degree sector of the plan, no foliage corner further from the axis than OB003's furthest in
                 the same sector, plus 0.02 m; the top no more than 0.02 m over OB003's; OB003's
                 size rule (top 3.78 to 3.86 m, plan at most 3.05 by 3.10 m).
  clearance      no foliage corner lower than OB003's lowest foliage, or than OB003's lowest foliage in the 3 by 3
                 plan cells of 0.25 m round it; none higher than OB003's highest there plus 0.02 m.
  envelope       OB003's measure in the native projection (39.8 degrees down, 112.5 px per metre, px above the
                 pivot): crest 334.2 to 350.2 px, lowest foliage 60.2 to 76.2 px, width 2.911 to 3.071 m.
  any_yaw        OB003's rule on the authored light (the palette column, area weighted) by 45 degree sector of the
                 plan: no sector more than 0.035 from the whole, no two halves more than 0.02 apart.
  silhouette     in each of the eight yaw masks (39.8 degrees down, every 45 degrees), the tree's envelope overlaps
                 OB003's with an intersection over union of at least 0.96. The envelope is the tree's pixels closed
                 with a disc of 9 px (0.08 m, under half a leaf) and with the enclosed background filled, so it
                 measures the outline of the groups and not the leaf edges along it. The raw pixel IoU is reported
                 beside it: new leaf shapes move every edge pixel, so it sits near 0.93 for any leaf change.
  openings       in each yaw mask, the background enclosed by the tree (the see-through gaps) is at least 80 % of
                 OB003's, and over all eight at least 90 %.
  bare_volume    over all eight yaw masks, the share of the foliage's pixels that show the supporting volume
                 (blue) rather than leaves (green) is no more than OB003's plus 0.03.
Reported and not ruled on: the lowest leaf and volume corner by quarter of the plan; the curved-normal share
(OB003's normals measure) on the leaves; the volume share and enclosed background at each yaw.

Mask frames: Cycles emission, wood red, leaves green, the volume blue, nothing else (render_oak_ob004.py), 420 by
560 px at 112.5 px per metre. A pixel is counted as a colour where its largest channel exceeds its middle one by
more than 40; otherwise it is background.
"""
import hashlib
import json
import math
import os
import struct
import sys
from collections import deque

import numpy as np
from PIL import Image

GLB4, GLB3, INFO, REN, REP = sys.argv[1:6]
VOL_TRIS = 4184
GROW, CELL, SECTOR = 0.02, 0.25, 5.0
rules = {}


def rule(name, ok, **detail):
    rules[name] = {"pass": bool(ok), "detail": detail}


def r4(v):
    return round(float(v), 4)


def glb_read(path):
    raw = open(path, "rb").read()
    jlen = struct.unpack_from("<I", raw, 12)[0]
    js = json.loads(raw[20:20 + jlen])
    blen = struct.unpack_from("<I", raw, 20 + jlen)[0]
    return js, raw[28 + jlen:28 + jlen + blen], hashlib.sha256(raw).hexdigest()


def accessor(js, bin_, i):
    acc = js["accessors"][i]
    bv = js["bufferViews"][acc["bufferView"]]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[acc["componentType"]]
    elem = ncomp * np.dtype(dt).itemsize
    stride = bv.get("byteStride", elem)
    start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    raw = b"".join(bin_[start + k * stride:start + k * stride + elem] for k in range(acc["count"])) \
        if stride != elem else bin_[start:start + elem * acc["count"]]
    arr = np.frombuffer(raw, dtype=dt).reshape(-1, ncomp) if ncomp > 1 else np.frombuffer(raw, dtype=dt)
    return raw, arr


class Tree:
    def __init__(self, path, ver):
        self.js, self.bin, self.sha = glb_read(path)
        js = self.js
        self.nodes = {n.get("name"): n for n in js["nodes"]}
        self.ver = ver
        self.prims = {}
        for part in ("Trunk", "Foliage"):
            node = self.nodes.get("ENV003_Oak_%s_%s" % (ver, part))
            if node is None or "mesh" not in node:
                self.prims[part] = None
                continue
            mesh = js["meshes"][node["mesh"]]
            prim = mesh["primitives"][0]
            rec = {"count": len(mesh["primitives"]), "material": js["materials"][prim["material"]], "raw": {}, "arr": {}}
            for attr, ai in prim["attributes"].items():
                rec["raw"][attr], rec["arr"][attr] = accessor(js, self.bin, ai)
            rec["raw"]["indices"], idx = accessor(js, self.bin, prim["indices"])
            rec["tris"] = idx.reshape(-1, 3).astype(np.int64)
            self.prims[part] = rec

    def image(self, mat):
        tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        t = self.js["textures"][tex]
        img = self.js["images"][t["source"]]
        bv = self.js["bufferViews"][img["bufferView"]]
        b = self.bin[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        return b, self.js["samplers"][t.get("sampler", 0)] if "samplers" in self.js else None

    def corners_blender(self, part, tris=None):
        p = self.prims[part]["arr"]["POSITION"].astype(np.float64)
        pb = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
        t = self.prims[part]["tris"] if tris is None else tris
        return pb[t.ravel()]


def factors(mat):
    pbr = dict(mat.get("pbrMetallicRoughness", {}))
    pbr.pop("baseColorTexture", None)
    return {"pbr": pbr, "extensions": mat.get("extensions", {}), "double_sided": mat.get("doubleSided", False),
            "alpha_mode": mat.get("alphaMode", "OPAQUE")}


t4, t3 = Tree(GLB4, "OB004"), Tree(GLB3, "OB003")
info = json.load(open(INFO))

# ---------------------------------------------------------------- parts and transforms
roots = [t4.js["nodes"][i].get("name") for i in t4.js["scenes"][t4.js.get("scene", 0)]["nodes"]]
root = t4.nodes.get("ENV003_Oak_OB004", {})
child_names = sorted(t4.js["nodes"][i].get("name") for i in root.get("children", []))
mats = {k: (v["material"].get("name") if v else None) for k, v in t4.prims.items()}
ok = (sorted(t4.nodes) == ["ENV003_Oak_OB004", "ENV003_Oak_OB004_Foliage", "ENV003_Oak_OB004_Trunk"]
      and roots == ["ENV003_Oak_OB004"] and child_names == ["ENV003_Oak_OB004_Foliage", "ENV003_Oak_OB004_Trunk"]
      and all(t4.prims.values()) and all(v["count"] == 1 for v in t4.prims.values())
      and mats == {"Trunk": "oak_ob004_bark", "Foliage": "oak_ob004_foliage"})
rule("parts", ok, nodes=sorted(t4.nodes), scene_roots=roots, root_children=child_names, materials=mats,
     primitives={k: v["count"] for k, v in t4.prims.items() if v})
if not ok:
    json.dump({"glb": os.path.basename(GLB4), "sha256": t4.sha, "rules": rules, "result": "FAIL"}, open(REP, "w"), indent=1)
    print("CHECK FAIL parts")
    sys.exit(1)
trs = [n.get("name") for n in t4.js["nodes"] if any(k in n for k in ("matrix", "translation", "rotation", "scale"))]
rule("identity", not trs, nodes_with_a_transform=trs)

# ---------------------------------------------------------------- wood, bark, palette
w4, w3 = t4.prims["Trunk"], t3.prims["Trunk"]
same = {k: hashlib.sha256(w4["raw"][k]).hexdigest() == hashlib.sha256(w3["raw"].get(k, b"")).hexdigest()
        for k in sorted(w4["raw"])}
rule("wood_unchanged", all(same.values()) and set(w4["raw"]) == set(w3["raw"]) and len(w4["tris"]) == 9555,
     equal_to_ob003=same, triangles=len(w4["tris"]),
     sha256={k: hashlib.sha256(w4["raw"][k]).hexdigest() for k in sorted(w4["raw"])})
b4, s4 = t4.image(w4["material"])
b3, s3 = t3.image(w3["material"])
rule("bark_unchanged", b4 == b3 and factors(w4["material"]) == factors(w3["material"]) and s4 == s3,
     image_bytes=len(b4), image_sha256=hashlib.sha256(b4).hexdigest(), equal_to_ob003=b4 == b3,
     factors=factors(w4["material"]), factors_equal=factors(w4["material"]) == factors(w3["material"]), sampler=s4)
f4, f3 = t4.prims["Foliage"], t3.prims["Foliage"]
p4, ps4 = t4.image(f4["material"])
p3, ps3 = t3.image(f3["material"])
rule("palette_unchanged", p4 == p3 and factors(f4["material"]) == factors(f3["material"]) and ps4 == ps3,
     image_bytes=len(p4), image_sha256=hashlib.sha256(p4).hexdigest(), equal_to_ob003=p4 == p3,
     factors=factors(f4["material"]), factors_equal=factors(f4["material"]) == factors(f3["material"]), sampler=ps4)

# ---------------------------------------------------------------- volumes and leaves
vol = {}
for attr in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT"):
    a4 = f4["arr"][attr][f4["tris"][:VOL_TRIS].ravel()]
    a3 = f3["arr"][attr][f3["tris"][:VOL_TRIS].ravel()]
    vol[attr] = bool(a4.shape == a3.shape and np.array_equal(a4, a3))
rule("volumes_kept", all(vol.values()) and len(f4["tris"]) > VOL_TRIS, triangles=VOL_TRIS, equal_to_ob003=vol)


def leaves_of(prim):
    """the leaf triangles grouped by shared corner positions (union find)"""
    lt = prim["tris"][VOL_TRIS:]
    pos = prim["arr"]["POSITION"]
    _, pid = np.unique(pos, axis=0, return_inverse=True)
    pid = pid.ravel()
    par = list(range(len(lt)))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    first = {}
    for ti, tri in enumerate(lt):
        for c in tri:
            p = int(pid[c])
            if p in first:
                a, b = find(ti), find(first[p])
                if a != b:
                    par[a] = b
            else:
                first[p] = ti
    groups = {}
    for ti in range(len(lt)):
        groups.setdefault(find(ti), []).append(ti)
    return lt, pid, list(groups.values())


lt, pid, groups = leaves_of(f4)
pos, uv = f4["arr"]["POSITION"].astype(np.float64), f4["arr"]["TEXCOORD_0"]
sizes, corners_n, v_tip, v_root, length, us = [], [], [], [], [], []
for g in groups:
    idx = lt[g].ravel()
    sizes.append(len(g))
    corners_n.append(len(np.unique(pid[idx])))
    v = uv[idx, 1]
    us += [float(uv[idx, 0].min()), float(uv[idx, 0].max())]
    v_tip.append(float(v.min()))
    v_root.append(float(v.max()))
    length.append(float(np.linalg.norm(pos[idx[v.argmax()]] - pos[idx[v.argmin()]])))
sizes, corners_n = np.array(sizes), np.array(corners_n)
leaf_uv = uv[np.unique(lt.ravel())]
off_centre = int((np.abs(leaf_uv[:, 0] * 16 - 0.5 - np.round(leaf_uv[:, 0] * 16 - 0.5)) > 1e-4).sum()
                 + (np.abs(leaf_uv[:, 1] * 8 - 0.5 - np.round(leaf_uv[:, 1] * 8 - 0.5)) > 1e-4).sum())
on_centres = off_centre == 0
by_size = {int(k): int((sizes == k).sum()) for k in sorted(set(sizes.tolist()))}
calm = int(((sizes == 8) | (sizes == 12)).sum())
turned = int(((sizes == 10) | (sizes == 14)).sum())
under = int(((sizes == 12) | (sizes == 14)).sum())
ok_c = all((c == 9 and s in (8, 12)) or (c == 10 and s in (10, 14)) for s, c in zip(sizes, corners_n))
ok = (set(by_size) <= {8, 10, 12, 14} and ok_c and len(groups) == info["leaves"]
      and calm == info["leaf_kinds"]["calm"] and turned == info["leaf_kinds"]["turned"]
      and under == info["leaves_with_underside"] and min(v_tip) == max(v_tip) == np.float32(0.0625)
      and min(v_root) == max(v_root) == np.float32(0.9375) and 0 <= min(us) and max(us) <= 1 and on_centres
      and 0.06 <= min(length) and max(length) <= 0.30)
rule("leaves", ok, leaves=len(groups), triangles_per_leaf=by_size, uv_off_palette_centres=off_centre, calm=calm, turned=turned, with_underside=under,
     distinct_corners=sorted(set(corners_n.tolist())), corners_match_kind=ok_c,
     v_tip=[r4(min(v_tip)), r4(max(v_tip))], v_root=[r4(min(v_root)), r4(max(v_root))], u=[r4(min(us)), r4(max(us))],
     root_to_tip_m={"min": r4(min(length)), "median": r4(np.median(length)), "max": r4(max(length))},
     build_info={"leaves": info["leaves"], "kinds": info["leaf_kinds"], "with_underside": info["leaves_with_underside"]})

tri4 = len(w4["tris"]) + len(f4["tris"])
tri3 = len(w3["tris"]) + len(f3["tris"])
rule("budget", 0.95 * len(f3["tris"]) <= len(f4["tris"]) <= len(f3["tris"]) and tri4 < 40000,
     triangles={"trunk": len(w4["tris"]), "foliage": len(f4["tris"]), "total": tri4},
     ob003={"trunk": len(w3["tris"]), "foliage": len(f3["tris"]), "total": tri3},
     foliage_split={"volumes": VOL_TRIS, "leaves": len(f4["tris"]) - VOL_TRIS}, limit_total=40000)

# ---------------------------------------------------------------- bounds, clearance, envelope
C4, C3 = t4.corners_blender("Foliage"), t3.corners_blender("Foliage")
mn4, mx4, mn3, mx3 = C4.min(0), C4.max(0), C3.min(0), C3.max(0)
n_s = int(round(360 / SECTOR))
sec3 = (np.degrees(np.arctan2(C3[:, 1], C3[:, 0])) % 360 // SECTOR).astype(int)
sec4 = (np.degrees(np.arctan2(C4[:, 1], C4[:, 0])) % 360 // SECTOR).astype(int)
r3_, r4_ = np.hypot(C3[:, 0], C3[:, 1]), np.hypot(C4[:, 0], C4[:, 1])
reach3 = np.zeros(n_s)
np.maximum.at(reach3, sec3, r3_)
reach4 = np.zeros(n_s)
np.maximum.at(reach4, sec4, r4_)
allow = reach3 + GROW
over = r4_ - allow[sec4]
wb = np.concatenate([w4["arr"]["POSITION"][:, [0]], -w4["arr"]["POSITION"][:, [2]], w4["arr"]["POSITION"][:, [1]]], 1)
amn, amx = np.minimum(mn4, wb.min(0)), np.maximum(mx4, wb.max(0))
size = amx - amn
ok = (over.max() <= 1e-6 and mx4[2] <= mx3[2] + GROW + 1e-6 and 3.78 <= amx[2] <= 3.86 and size[0] <= 3.05
      and size[1] <= 3.10)
rule("bounds", ok, ob004_foliage_min=[r4(v) for v in mn4], ob004_foliage_max=[r4(v) for v in mx4],
     ob003_foliage_min=[r4(v) for v in mn3], ob003_foliage_max=[r4(v) for v in mx3],
     corners_past_the_sector_reach=int((over > 1e-6).sum()), most_past_ob003_sector_reach_m=r4(max(0.0, (r4_ - reach3[sec4]).max())),
     sector_reach_change_m={"least": r4((reach4 - reach3).min()), "most": r4((reach4 - reach3).max()),
                            "mean": r4((reach4 - reach3).mean())},
     top_m={"ob004": r4(mx4[2]), "ob003": r4(mx3[2])}, tree_size_m=[r4(v) for v in size], tree_top_m=r4(amx[2]),
     limits={"grow_m": GROW, "sector_deg": SECTOR, "top_m": [3.78, 3.86], "plan_m": [3.05, 3.10]})

low, high = {}, {}
for (a, b), z in zip(map(tuple, np.floor(C3[:, :2] / CELL).astype(int)), C3[:, 2]):
    low[(a, b)] = min(low.get((a, b), 9.0), z)
    high[(a, b)] = max(high.get((a, b), -9.0), z)
cells = np.floor(C4[:, :2] / CELL).astype(int)
nb = [[(a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (a + i, b + j) in low] for a, b in cells]
fl = np.array([min(low[k] for k in n) if n else -9.0 for n in nb])
ce = np.array([max(high[k] for k in n) if n else 9.0 for n in nb])
no_cell = sum(1 for n in nb if not n)
below, above = fl - C4[:, 2], C4[:, 2] - (ce + GROW)


def lows(C):
    vol_c, leaf_c = C[:VOL_TRIS * 3], C[VOL_TRIS * 3:]
    ang = np.degrees(np.arctan2(C[:, 1], C[:, 0])) % 360
    quarters = {"+x": (ang >= 315) | (ang < 45), "+y": (ang >= 45) & (ang < 135), "-x": (ang >= 135) & (ang < 225),
                "-y": (ang >= 225) & (ang < 315)}
    return {"lowest_leaf_m": r4(leaf_c[:, 2].min()), "lowest_volume_m": r4(vol_c[:, 2].min()),
            "lowest_by_quarter_m": {k: r4(C[m][:, 2].min()) for k, m in quarters.items()}}


ok = int((below > 1e-6).sum()) == 0 and int((above > 1e-6).sum()) == 0 and no_cell == 0 and mn4[2] >= mn3[2] - 1e-6
rule("clearance", ok, corners_below_ob003_local_floor=int((below > 1e-6).sum()),
     corners_above_ob003_local_top=int((above > 1e-6).sum()), corners_outside_ob003_cells=no_cell,
     lowest_foliage_m={"ob004": r4(mn4[2]), "ob003": r4(mn3[2])}, cell_m=CELL, neighbourhood="3 by 3 cells",
     ob004=lows(C4), ob003=lows(C3))

A = math.radians(39.8)


def native(C):
    up = (C[:, 2] * math.cos(A) + C[:, 1] * math.sin(A)) * 112.5
    return {"foliage_crest_px": round(float(up.max()), 1), "foliage_lowest_px": round(float(up.min()), 1),
            "foliage_width_m": r4(C[:, 0].max() - C[:, 0].min())}


e4, e3 = native(C4), native(C3)
rule("envelope", 334.2 <= e4["foliage_crest_px"] <= 350.2 and 60.2 <= e4["foliage_lowest_px"] <= 76.2
     and 2.911 <= e4["foliage_width_m"] <= 3.071, ob004=e4, ob003=e3,
     limits={"crest_px": [334.2, 350.2], "lowest_px": [60.2, 76.2], "width_m": [2.911, 3.071]},
     projection="orthographic, 39.8 degrees down along +Y (Blender), px above the pivot at 112.5 px per metre, from the corners")


def light_by_sector(prim):
    t = prim["tris"]
    P = prim["arr"]["POSITION"].astype(np.float64)
    P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    f = P[t]
    area = 0.5 * np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1)
    col = prim["arr"]["TEXCOORD_0"][t][:, :, 0].mean(1).astype(np.float64)
    cen = f.mean(1)
    az = np.degrees(np.arctan2(cen[:, 1], cen[:, 0])) % 360
    whole = float((col * area).sum() / area.sum())
    sect = [float((col[m] * area[m]).sum() / area[m].sum()) for m in ((az >= i * 45) & (az < (i + 1) * 45) for i in range(8))]
    halves = {}
    for name, a0 in (("front_back", 0.0), ("left_right", 90.0), ("diagonal_a", 45.0), ("diagonal_b", 135.0)):
        s_ = ((az - a0) % 360) < 180
        halves[name] = abs(float((col[s_] * area[s_]).sum() / area[s_].sum()) - float((col[~s_] * area[~s_]).sum() / area[~s_].sum()))
    return whole, sect, halves


wh4, se4, ha4 = light_by_sector(f4)
wh3, se3, ha3 = light_by_sector(f3)
dev4 = max(abs(v - wh4) for v in se4)
rule("any_yaw", dev4 <= 0.035 and max(ha4.values()) <= 0.02, mean_palette_column=r4(wh4),
     by_sector_of_45_degrees=[r4(v) for v in se4], greatest_sector_difference=r4(dev4),
     difference_between_halves={k: r4(v) for k, v in ha4.items()},
     ob003={"mean_palette_column": r4(wh3), "greatest_sector_difference": r4(max(abs(v - wh3) for v in se3)),
            "greatest_difference_between_halves": r4(max(ha3.values()))})

# curved normals on the leaves (OB003's normals measure, reported)
lt_all = f4["tris"][VOL_TRIS:]
P_ = f4["arr"]["POSITION"].astype(np.float64)[lt_all]
N_ = f4["arr"]["NORMAL"].astype(np.float64)[lt_all]
fn = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0])
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
ang = np.degrees(np.arccos(np.clip(np.abs((N_ * fn[:, None, :]).sum(2)), 0, 1)))
reported = {"leaf_corners_with_shading_normal_over_25_degrees_from_the_face": r4((ang > 25).mean()),
            "median_angle_degrees": round(float(np.median(ang)), 1)}

# ---------------------------------------------------------------- the yaw masks
W_, H_ = 420, 560
def classify(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    s = np.sort(a, axis=2)
    coloured = (s[:, :, 2] - s[:, :, 1]) > 40
    arg = a.argmax(2)
    return coloured & (arg == 0), coloured & (arg == 1), coloured & (arg == 2)


def enclosed(tree):
    """background pixels not 4-connected to the frame's border"""
    bg = ~tree
    seen = np.zeros_like(bg)
    q = deque()
    for y in range(H_):
        for x in (0, W_ - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    for x in range(W_):
        for y in (0, H_ - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < H_ and 0 <= xx < W_ and bg[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                q.append((yy, xx))
    return bg & ~seen



DISC = [(dy, dx) for dy in range(-4, 5) for dx in range(-4, 5) if dy * dy + dx * dx <= 16]    # 9 px across


def shifted(m, dy, dx, pad):
    out = np.full_like(m, pad)
    ys, yd = (slice(dy, None), slice(None, -dy or None)) if dy >= 0 else (slice(None, dy), slice(-dy, None))
    xs, xd = (slice(dx, None), slice(None, -dx or None)) if dx >= 0 else (slice(None, dx), slice(-dx, None))
    out[ys, xs] = m[yd, xd]
    return out


def envelope(tree):
    grown = np.zeros_like(tree)
    for dy, dx in DISC:
        grown |= shifted(tree, dy, dx, False)
    closed = np.ones_like(tree)
    for dy, dx in DISC:
        closed &= shifted(grown, dy, dx, True)
    closed |= tree
    return closed | enclosed(closed)


rows, have = {}, True
tot = {t: {"tree": 0, "holes": 0, "leaf": 0, "vol": 0} for t in ("ob004", "ob003")}
iou, raw_iou = {}, {}
for yaw in range(0, 360, 45):
    got, env_ = {}, {}
    for t in ("ob004", "ob003"):
        path = os.path.join(REN, "yaw_%s_mask_%03d.png" % (t, yaw))
        if not os.path.isfile(path):
            have = False
            continue
        wood, leaf, volm = classify(path)
        tree = wood | leaf | volm
        holes = enclosed(tree)
        got[t] = tree
        env_[t] = envelope(tree)
        rows.setdefault(yaw, {})[t] = {"tree_px": int(tree.sum()), "leaf_px": int(leaf.sum()), "volume_px": int(volm.sum()),
                                       "volume_share_of_foliage_px": round(float(volm.sum()) / max(1, leaf.sum() + volm.sum()), 4),
                                       "see_through_px": int(holes.sum()),
                                       "mask_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
        for k, v in (("tree", tree), ("holes", holes), ("leaf", leaf), ("vol", volm)):
            tot[t][k] += int(v.sum())
    if len(got) == 2:
        raw_iou[yaw] = round(float((got["ob004"] & got["ob003"]).sum()) / float((got["ob004"] | got["ob003"]).sum()), 4)
        iou[yaw] = round(float((env_["ob004"] & env_["ob003"]).sum()) / float((env_["ob004"] | env_["ob003"]).sum()), 4)
        rows[yaw]["silhouette_raw_pixel_iou"] = raw_iou[yaw]
        rows[yaw]["silhouette_envelope_iou"] = iou[yaw]
        for t in ("ob004", "ob003"):
            rows[yaw][t]["envelope_px"] = int(env_[t].sum())
have = have and len(iou) == 8
both = [y for y in rows if "ob004" in rows[y] and "ob003" in rows[y]]
rule("silhouette", have and min(iou.values()) >= 0.96, envelope_iou_by_yaw=iou, limit=0.96,
     raw_pixel_iou_by_yaw=raw_iou, tree_px_total={t: tot[t]["tree"] for t in tot})
rule("openings", have and all(rows[y]["ob004"]["see_through_px"] >= 0.8 * rows[y]["ob003"]["see_through_px"] for y in both)
     and tot["ob004"]["holes"] >= 0.9 * tot["ob003"]["holes"],
     see_through_px={y: {t: rows[y][t]["see_through_px"] for t in ("ob004", "ob003")} for y in both},
     total={t: tot[t]["holes"] for t in tot}, limit="80 % of OB003's in each yaw, 90 % over all eight")
share = {t: round(tot[t]["vol"] / max(1, tot[t]["vol"] + tot[t]["leaf"]), 4) for t in tot}
rule("bare_volume", have and share["ob004"] <= share["ob003"] + 0.03, volume_share_of_foliage_px=share,
     by_yaw={y: {t: rows[y][t]["volume_share_of_foliage_px"] for t in ("ob004", "ob003")} for y in both},
     limit="OB003's share plus 0.03, over all eight yaw masks")
reported["yaw_masks"] = rows

result = "PASS" if all(v["pass"] for v in rules.values()) else "FAIL"
out = {"glb": os.path.basename(GLB4), "sha256": t4.sha, "ob003_glb": os.path.basename(GLB3), "ob003_sha256": t3.sha,
       "build_info_sha256": hashlib.sha256(open(INFO, "rb").read()).hexdigest(), "rules": rules, "reported": reported,
       "result": result}
with open(REP, "w") as fh:
    json.dump(out, fh, indent=1)
for k, v in rules.items():
    print("%-18s %s" % (k, "pass" if v["pass"] else "FAIL"))
print("CHECK", result)
sys.exit(0 if result == "PASS" else 1)
