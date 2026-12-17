"""ENV-003 OP007 oak check (Fable). Plain Python (numpy and PIL), no Blender: reads oak_op007.glb and
oak_op006.glb byte for byte, and the two trees' mask frames from render_oak_op007.py. It shares no code with
build_oak_op007.py. It answers the checks Codex's review at 5431a4e asks for: unchanged wood, bounds, lowest leaf,
clearance, visible gaps and triangle count.

  python3 check_op007.py <oak_op007.glb> <oak_op006.glb> <oak_op007_build_info.json> <renders dir> <check_op007.json>

Axes: glTF is Y-up; every height and plan figure below is in Blender's Z-up metres (x, y, z) = (x, -z, y) of the
glTF, front towards -Y (Godot +Z), the tent stand-in towards +X.

Rules (exit 1 and result FAIL if any fails):
  parts          three nodes: ENV003_Oak_OP007 (the only scene root) holding ENV003_Oak_OP007_Trunk and
                 ENV003_Oak_OP007_Foliage, one primitive each, materials oak_op007_bark and oak_op007_foliage.
  identity       no node carries a translation, rotation, scale or matrix (as OP006).
  wood_unchanged the trunk's positions, normals, UVs, tangents and indices are OP006's, byte for byte (11,094
                 triangles).
  bark_unchanged the bark image's bytes, the bark material's factors and extensions, and the sampler are OP006's.
  palette_unchanged  the palette image's bytes and the foliage material's factors and extensions are OP006's.
  volumes_kept   the first 14,063 foliage triangles (the supporting volumes) have OP006's corner positions,
                 normals, UVs and tangents, exactly.
  leaves         the remaining foliage triangles come in leaves of 20 triangles, as many as the build info's
                 leaves; each leaf has 12 distinct corners; each leaf's UV v runs from 0.0625 (tip, glTF v near 0)
                 to 0.9375 (root, glTF v near 1), as OP006's; u stays inside the palette (0 to 1); the root to tip
                 distance is 0.06 to 0.30 m.
  budget         total triangles no more than OP006's (69,293).
  bounds         the foliage reaches no further towards +X than OP006's (the tent's side), its lowest corner is no
                 lower than OP006's, and on -X, -Y, +Y and +Z it grows by at most 0.03 m.
  clearance      no foliage corner lies lower than OP006's lowest foliage corner in the 3 by 3 plan cells of
                 0.25 m round it (the curled tips do not lower the crown's underside anywhere).
  tent_gap       the least screen distance in the front view (39.8 degrees down, Codex's playable projection) from
                 the foliage's corners to the tent stand-in's outline is no less than OP006's, nor than 0.107 m
                 (check_op006.py's limit). The stand-in is render_oak_op007.py's: 2.4 by 2.0 by 1.5 m ridge
                 tent centred at Godot (+2.5, 0, -1.8). Reported for side31 too.
  fork_seen      in the front and side31 masks, the wood pixels above the screen row of the point 1.80 m above
                 the pivot (the boughs and the forks inside the crown) are at least 90 % of OP006's.
  openings       in the front and side31 masks, the background pixels enclosed by the tree (not connected to the
                 frame's border: the see-through gaps in the crown) are at least 80 % of OP006's.
Reported and not ruled on: the lowest leaf and lowest volume corner, the lowest foliage over each quarter of the
plan and within 0.8 m and 1.2 m of the axis, and the share of the foliage's pixels that show the supporting volume
(blue) rather than leaves (green) in each mask.

Mask frames: Cycles emission, wood red, leaves green, the volume blue (render_oak_op007.py), 900 by 600 px at
112.5 px per metre, the camera centred 1.00 m to the right of the pivot along the screen and 1.60 m up. A pixel is
counted as a colour where its largest channel exceeds its middle one by more than 40 (the grey background does
not); otherwise it is background.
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

GLB7, GLB6, INFO, REN, REP = sys.argv[1:6]
VOL_TRIS, LEAF_TRIS = 14063, 20
EDGE_GROW, FLOOR_CELL = 0.03, 0.25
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


t7, t6 = Tree(GLB7, "OP007"), Tree(GLB6, "OP006")
info = json.load(open(INFO))

# ---------------------------------------------------------------- parts and transforms
roots = [t7.js["nodes"][i].get("name") for i in t7.js["scenes"][t7.js.get("scene", 0)]["nodes"]]
root = t7.nodes.get("ENV003_Oak_OP007", {})
child_names = sorted(t7.js["nodes"][i].get("name") for i in root.get("children", []))
mats = {k: (v["material"].get("name") if v else None) for k, v in t7.prims.items()}
ok = (sorted(t7.nodes) == ["ENV003_Oak_OP007", "ENV003_Oak_OP007_Foliage", "ENV003_Oak_OP007_Trunk"] and roots == ["ENV003_Oak_OP007"]
      and child_names == ["ENV003_Oak_OP007_Foliage", "ENV003_Oak_OP007_Trunk"] and all(t7.prims.values())
      and all(v["count"] == 1 for v in t7.prims.values()) and mats == {"Trunk": "oak_op007_bark", "Foliage": "oak_op007_foliage"})
rule("parts", ok, nodes=sorted(t7.nodes), scene_roots=roots, root_children=child_names, materials=mats,
     primitives={k: v["count"] for k, v in t7.prims.items() if v})
if not ok:
    json.dump({"glb": os.path.basename(GLB7), "sha256": t7.sha, "rules": rules, "result": "FAIL"}, open(REP, "w"), indent=1)
    print("CHECK FAIL parts")
    sys.exit(1)

trs = [n.get("name") for n in t7.js["nodes"] if any(k in n for k in ("matrix", "translation", "rotation", "scale"))]
rule("identity", not trs, nodes_with_a_transform=trs)

# ---------------------------------------------------------------- wood, bark, palette
w7, w6 = t7.prims["Trunk"], t6.prims["Trunk"]
same = {k: hashlib.sha256(w7["raw"][k]).hexdigest() == hashlib.sha256(w6["raw"].get(k, b"")).hexdigest()
        for k in sorted(w7["raw"])}
rule("wood_unchanged", all(same.values()) and set(w7["raw"]) == set(w6["raw"]) and len(w7["tris"]) == 11094,
     equal_to_op006=same, triangles=len(w7["tris"]),
     sha256={k: hashlib.sha256(w7["raw"][k]).hexdigest() for k in sorted(w7["raw"])})

b7, s7 = t7.image(w7["material"])
b6, s6 = t6.image(w6["material"])
rule("bark_unchanged", b7 == b6 and factors(w7["material"]) == factors(w6["material"]) and s7 == s6,
     image_bytes=len(b7), image_sha256=hashlib.sha256(b7).hexdigest(), equal_to_op006=b7 == b6,
     factors=factors(w7["material"]), factors_equal=factors(w7["material"]) == factors(w6["material"]), sampler=s7)

f7, f6 = t7.prims["Foliage"], t6.prims["Foliage"]
p7, _ = t7.image(f7["material"])
p6, _ = t6.image(f6["material"])
rule("palette_unchanged", p7 == p6 and factors(f7["material"]) == factors(f6["material"]),
     image_bytes=len(p7), image_sha256=hashlib.sha256(p7).hexdigest(), equal_to_op006=p7 == p6,
     factors=factors(f7["material"]), factors_equal=factors(f7["material"]) == factors(f6["material"]))

# ---------------------------------------------------------------- volumes and leaves
vol = {}
for attr in ("POSITION", "NORMAL", "TEXCOORD_0", "TANGENT"):
    a7 = f7["arr"][attr][f7["tris"][:VOL_TRIS].ravel()]
    a6 = f6["arr"][attr][f6["tris"][:VOL_TRIS].ravel()]
    vol[attr] = bool(a7.shape == a6.shape and np.array_equal(a7, a6))
rule("volumes_kept", all(vol.values()) and len(f7["tris"]) > VOL_TRIS, triangles=VOL_TRIS, equal_to_op006=vol)


def leaf_rows(prim, per):
    lt = prim["tris"][VOL_TRIS:]
    n = len(lt) // per
    groups = lt[:n * per].reshape(n, per * 3)
    pos, uv = prim["arr"]["POSITION"], prim["arr"]["TEXCOORD_0"]
    distinct = np.array([len(np.unique(pos[g], axis=0)) for g in groups])
    v = uv[groups][:, :, 1]
    u = uv[groups][:, :, 0]
    root_i = groups[np.arange(n), v.argmax(1)]
    tip_i = groups[np.arange(n), v.argmin(1)]
    length = np.linalg.norm(pos[root_i].astype(np.float64) - pos[tip_i], axis=1)
    return {"leaves": int(n), "remainder_triangles": int(len(lt) - n * per), "distinct_corners": sorted(set(distinct.tolist())),
            "v_tip": [r4(v.min(1).min()), r4(v.min(1).max())], "v_root": [r4(v.max(1).min()), r4(v.max(1).max())],
            "u": [r4(u.min()), r4(u.max())],
            "root_to_tip_m": {"min": r4(length.min()), "median": r4(np.median(length)), "max": r4(length.max())}}


L7, L6 = leaf_rows(f7, LEAF_TRIS), leaf_rows(f6, 18)
ok = (L7["remainder_triangles"] == 0 and L7["leaves"] == info["leaves"] and L7["distinct_corners"] == [12]
      and L7["v_tip"] == [0.0625, 0.0625] and L7["v_root"] == [0.9375, 0.9375] and 0 <= L7["u"][0] and L7["u"][1] <= 1
      and 0.06 <= L7["root_to_tip_m"]["min"] and L7["root_to_tip_m"]["max"] <= 0.30)
rule("leaves", ok, op007=L7, op006_18_triangle_leaves=L6, build_info_leaves=info["leaves"])

tri7 = len(w7["tris"]) + len(f7["tris"])
tri6 = len(w6["tris"]) + len(f6["tris"])
rule("budget", tri7 <= tri6, triangles={"trunk": len(w7["tris"]), "foliage": len(f7["tris"]), "total": tri7},
     op006={"trunk": len(w6["tris"]), "foliage": len(f6["tris"]), "total": tri6}, limit=tri6,
     foliage_split={"volumes": VOL_TRIS, "leaves": len(f7["tris"]) - VOL_TRIS})

# ---------------------------------------------------------------- bounds and clearance
C7, C6 = t7.corners_blender("Foliage"), t6.corners_blender("Foliage")
mn7, mx7, mn6, mx6 = C7.min(0), C7.max(0), C6.min(0), C6.max(0)
grow = {"-x": mn6[0] - mn7[0], "-y": mn6[1] - mn7[1], "+y": mx7[1] - mx6[1], "+z": mx7[2] - mx6[2]}
ok = mx7[0] <= mx6[0] + 1e-6 and mn7[2] >= mn6[2] - 1e-6 and all(g <= EDGE_GROW + 1e-6 for g in grow.values())
rule("bounds", ok, op007_min=[r4(v) for v in mn7], op007_max=[r4(v) for v in mx7], op006_min=[r4(v) for v in mn6],
     op006_max=[r4(v) for v in mx6], plus_x_m={"op007": r4(mx7[0]), "op006": r4(mx6[0])},
     lowest_m={"op007": r4(mn7[2]), "op006": r4(mn6[2])}, growth_m={k: r4(v) for k, v in grow.items()},
     growth_limit_m=EDGE_GROW)

floor = {}
for (a, b), z in zip(map(tuple, np.floor(C6[:, :2] / FLOOR_CELL).astype(int)), C6[:, 2]):
    floor[(a, b)] = min(floor.get((a, b), 9.0), z)
cells = np.floor(C7[:, :2] / FLOOR_CELL).astype(int)
fl = np.array([min([floor[(a + i, b + j)] for i in (-1, 0, 1) for j in (-1, 0, 1) if (a + i, b + j) in floor] or [mn6[2]])
               for a, b in cells])
below = fl - C7[:, 2]


def lows(C, n_vol):
    vol_c, leaf_c = C[:n_vol * 3], C[n_vol * 3:]
    ang = np.degrees(np.arctan2(C[:, 1], C[:, 0])) % 360
    quarters = {"right_+x": (ang >= 315) | (ang < 45), "back_+y": (ang >= 45) & (ang < 135),
                "left_-x": (ang >= 135) & (ang < 225), "front_-y": (ang >= 225) & (ang < 315)}
    r = np.hypot(C[:, 0], C[:, 1])
    return {"lowest_leaf_m": r4(leaf_c[:, 2].min()), "lowest_volume_m": r4(vol_c[:, 2].min()),
            "lowest_by_quarter_m": {k: r4(C[m][:, 2].min()) for k, m in quarters.items()},
            "lowest_within_0_8_m_of_axis": r4(C[r < 0.8][:, 2].min()), "lowest_within_1_2_m_of_axis": r4(C[r < 1.2][:, 2].min())}


rule("clearance", int((below > 1e-6).sum()) == 0, corners_below_op006_local_floor=int((below > 1e-6).sum()),
     largest_drop_below_it_m=r4(max(0.0, below.max())), cell_m=FLOOR_CELL, neighbourhood="3 by 3 cells",
     op007=lows(C7, VOL_TRIS), op006=lows(C6, VOL_TRIS), check_figure_height_m=1.40)


# ---------------------------------------------------------------- screen geometry (render_oak_op007.py's cameras)
def g2b(x, y, z):
    return np.array([x, -z, y], dtype=np.float64)


def view_dir(down, yaw):
    a, y = math.radians(down), math.radians(yaw)
    d = g2b(math.cos(a) * math.sin(y), math.sin(a), math.cos(a) * math.cos(y))
    return d / np.linalg.norm(d)


def basis(d):
    v = -d
    r = np.cross(v, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    return r, np.cross(r, v)


def hull(pts):
    pts = sorted(map(tuple, pts))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def signed_gap(Q, H):
    best, inside = np.full(len(Q), np.inf), np.ones(len(Q), bool)
    for i in range(len(H)):
        a, b = H[i], H[(i + 1) % len(H)]
        ab = b - a
        t = np.clip(((Q - a) @ ab) / (ab @ ab), 0, 1)
        best = np.minimum(best, np.linalg.norm(Q - (a + t[:, None] * ab), axis=1))
        inside &= (ab[0] * (Q[:, 1] - a[1]) - ab[1] * (Q[:, 0] - a[0])) >= 0
    return np.where(inside, -best, best)


DIRS = {"front": view_dir(39.8, 0.0), "side31": view_dir(35.0, 31.0)}
TW, TD, TH = 2.4, 2.0, 1.5
TENT = np.array([(-TW / 2, -TD / 2, 0), (TW / 2, -TD / 2, 0), (0, -TD / 2, TH), (-TW / 2, TD / 2, 0),
                 (TW / 2, TD / 2, 0), (0, TD / 2, TH)]) + g2b(2.5, 0, -1.8)
gaps = {}
for view, d in DIRS.items():
    r, u = basis(d)
    H = hull(np.stack([TENT @ r, TENT @ u], 1))
    gaps[view] = {t: r4(signed_gap(np.stack([C @ r, C @ u], 1), H).min()) for t, C in (("op007", C7), ("op006", C6))}
rule("tent_gap", gaps["front"]["op007"] >= gaps["front"]["op006"] and gaps["front"]["op007"] >= 0.107,
     least_screen_distance_m=gaps, limit_m=0.107, measured="from every foliage corner to the stand-in's outline")

# ---------------------------------------------------------------- the masks
PX, W, Hh = 112.5, 900, 600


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
    for y in range(Hh):
        for x in (0, W - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    for x in range(W):
        for y in (0, Hh - 1):
            if bg[y, x] and not seen[y, x]:
                seen[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < Hh and 0 <= xx < W and bg[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                q.append((yy, xx))
    return bg & ~seen


masks = {}
for view, d in DIRS.items():
    r, u = basis(d)
    centre = np.array([r[0], r[1], 0.0]) / np.hypot(r[0], r[1]) * 1.00 + np.array([0, 0, 1.60])
    row_18 = Hh / 2 - (np.array([0, 0, 1.80]) - centre) @ u * PX
    for t in ("op007", "op006"):
        path = os.path.join(REN, "mask_%s_%s.png" % (t, view))
        if not os.path.isfile(path):
            masks.setdefault(view, {})[t] = None
            continue
        wood, leaf, volm = classify(path)
        holes = enclosed(wood | leaf | volm)
        rows = np.arange(Hh)[:, None] < row_18
        masks.setdefault(view, {})[t] = {"wood_px": int(wood.sum()), "crown_wood_px": int((wood & rows).sum()),
                                         "leaf_px": int(leaf.sum()), "volume_px": int(volm.sum()),
                                         "volume_share_of_foliage_px": round(float(volm.sum()) / max(1, leaf.sum() + volm.sum()), 4),
                                         "see_through_px": int(holes.sum()),
                                         "mask_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}
    masks[view]["row_of_1_80_m_above_the_pivot"] = round(float(row_18), 1)
have = all(masks[v][t] for v in DIRS for t in ("op007", "op006"))
rule("fork_seen", have and all(masks[v]["op007"]["crown_wood_px"] >= 0.9 * masks[v]["op006"]["crown_wood_px"] for v in DIRS),
     masks=masks, limit="OP007's crown wood pixels at least 90 % of OP006's in each view")
rule("openings", have and all(masks[v]["op007"]["see_through_px"] >= 0.8 * masks[v]["op006"]["see_through_px"] for v in DIRS),
     see_through_px={v: {t: masks[v][t]["see_through_px"] if masks[v][t] else None for t in ("op007", "op006")} for v in DIRS},
     limit="OP007's enclosed background pixels at least 80 % of OP006's in each view")

result = "PASS" if all(v["pass"] for v in rules.values()) else "FAIL"
out = {"glb": os.path.basename(GLB7), "sha256": t7.sha, "op006_glb": os.path.basename(GLB6), "op006_sha256": t6.sha,
       "build_info_sha256": hashlib.sha256(open(INFO, "rb").read()).hexdigest(), "rules": rules, "result": result}
with open(REP, "w") as fh:
    json.dump(out, fh, indent=1)
for k, v in rules.items():
    print("%-18s %s" % (k, "pass" if v["pass"] else "FAIL"))
print("CHECK", result)
sys.exit(0 if result == "PASS" else 1)
