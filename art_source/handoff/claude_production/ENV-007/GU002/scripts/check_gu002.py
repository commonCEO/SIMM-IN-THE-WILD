"""ENV-007 GU002: independent packet check (Fable). Plain python3 with numpy; no Blender.

  python3 check_gu002.py <packet_dir> <report.json> [re-export dir]

Shares no code with build_gu002.py: everything is read from the three GLB files themselves. Exit 1 on a failure.
With a third argument the same-named GLBs in that folder (written by export_gu002.py from the saved .blend) must be
byte-identical to the packet's.

Fails on, per file:
  - anything but one scene, one identity node that carries the one mesh, one primitive of triangles, one material;
    a camera, skin, animation, light, image, texture, sampler, extension or extras block;
  - a material that is not GU002_Grass with metallic 0, roughness 0.9 to 1.0, no texture, no emission, base colour
    factor 1, opaque, double-sided;
  - attributes other than POSITION, NORMAL, TANGENT, TEXCOORD_0 and COLOR_0, or unequal counts;
  - indices: not triangles, out of range, an unused vertex, a degenerate or repeated triangle; more than 140
    triangles (the review ceiling); two vertices at one position (the mesh would not be shared by index);
  - normals not unit length, or more than 0.5 degrees from the angle-weighted normals recomputed here from the
    triangles; a triangle wound against its vertices' normals;
  - tangents not unit length, not at right angles to the normal, w not +1 or -1, or more than 25 degrees from the
    tangents recomputed here from positions and UVs; w against the handedness of the UVs (w * normal x tangent
    must point towards decreasing v, because glTF's v runs down the image);
  - UVs outside 0 to 1; a blade (a connected piece) whose u leaves its own column, two blades in one column, a blade
    whose v does not run from 0 at its lowest vertices to 1 at its tip;
  - COLOR_0 not float RGBA, alpha not 1, a channel outside 0 to 1; a root vertex whose colour is not the root colour
    times one factor of 0.94 to 1.06; a blade whose colour gets darker upwards; a relative luminance under 0.10;
  - blade shape, the point of this revision, measured on the vertices: a level that is not three vertices (left
    edge, midrib, right edge); a greatest full width (edge to edge) outside 0.7 to 1.2 cm; a length along the
    centre line outside 6 to 11 cm; a widest level above 40 % of the length or at the root; a width that grows
    again above the widest level; a midrib standing more than 0.2 of the local width off the line between the edges;
  - geometry below y = 0 or not touching it, a height outside 6 to 10 cm, a larger horizontal extent outside 10 to
    16 cm.
Reported: sha256, bytes, counts, bounds in the GLB's own axes (x right, y up, z towards the viewer), blades with
their triangle counts, lengths, widths at each level and length over width, colour range in linear light and as
sRGB hex, root points.
"""
import hashlib
import json
import math
import os
import struct
import sys

import numpy as np

PACKET, REPORT = sys.argv[1], sys.argv[2]
REEXPORT = sys.argv[3] if len(sys.argv) > 3 else None
FILES = {"grass_tuft_gu002_a.glb": ("ENV007_GrassTuft_GU002_A", 8),
         "grass_tuft_gu002_b.glb": ("ENV007_GrassTuft_GU002_B", 9),
         "grass_tuft_gu002_c.glb": ("ENV007_GrassTuft_GU002_C", 9)}
MATERIAL = "GU002_Grass"
WIDTH_CM, LENGTH_CM, WIDEST_BELOW, RIDGE_MOST = (0.7, 1.2), (6.0, 11.0), 0.40, 0.2
ROOT_SRGB = (0x5C, 0x76, 0x40)
SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
COMP = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}
LUMA = np.array([0.2126, 0.7152, 0.0722])


def to_linear(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_hex(lin):
    lin = np.clip(np.asarray(lin, float), 0, 1)
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return "%02X%02X%02X" % tuple(int(round(v * 255)) for v in s)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-20)


def check(path, node_name, blades_expected):
    fails = []
    raw = open(path, "rb").read()
    magic, version, total = struct.unpack_from("<4sII", raw, 0)
    jl, jt = struct.unpack_from("<I4s", raw, 12)
    doc = json.loads(raw[20:20 + jl])
    bl, bt = struct.unpack_from("<I4s", raw, 20 + jl)
    blob = raw[28 + jl:28 + jl + bl]
    if not (magic == b"glTF" and version == 2 and total == len(raw) and jt == b"JSON" and bt == b"BIN\0"
            and 28 + jl + bl == len(raw)):
        fails.append("container: not a two-chunk glTF 2 binary of the stated length")
    rep = {"file": os.path.basename(path), "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
           "generator": doc.get("asset", {}).get("generator")}

    def arr(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        if "byteStride" in v or "sparse" in a:
            fails.append("accessor %d is interleaved or sparse" % i)
        n = a["count"] * SIZE[a["type"]]
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, "<" + COMP[a["componentType"]], n, start).reshape(a["count"], SIZE[a["type"]])

    # ---- document
    text = json.dumps(doc)
    absent = {k: k not in doc for k in ("cameras", "skins", "animations", "images", "textures", "samplers",
                                        "extensionsUsed", "extensionsRequired")}
    absent["extras"] = '"extras"' not in text
    absent["extensions"] = '"extensions"' not in text
    rep["absent"] = absent
    if not all(absent.values()):
        fails.append("present but not allowed: " + ", ".join(k for k, v in absent.items() if not v))
    nodes, scenes, meshes, mats = doc.get("nodes", []), doc.get("scenes", []), doc.get("meshes", []), doc.get("materials", [])
    ok_doc = (len(scenes) == 1 and scenes[0]["nodes"] == [0] and len(nodes) == 1 and len(meshes) == 1 and len(mats) == 1
              and len(meshes[0]["primitives"]) == 1)
    node = nodes[0]
    ident = not any(k in node for k in ("translation", "rotation", "scale", "matrix", "children"))
    rep["node"] = {"name": node.get("name"), "identity_and_only_node": bool(ok_doc and ident), "mesh_name": meshes[0].get("name")}
    if not ok_doc or not ident or node.get("name") != node_name or node.get("mesh") != 0 or meshes[0].get("name") != node_name:
        fails.append("document: expected one identity node %s carrying one mesh of that name with one primitive" % node_name)
    m = mats[0]
    pbr = m.get("pbrMetallicRoughness", {})
    rep["material"] = {"name": m.get("name"), "metallicFactor": pbr.get("metallicFactor", 1.0),
                       "roughnessFactor": pbr.get("roughnessFactor", 1.0),
                       "baseColorFactor": pbr.get("baseColorFactor", [1, 1, 1, 1]), "doubleSided": m.get("doubleSided", False),
                       "alphaMode": m.get("alphaMode", "OPAQUE"), "keys": sorted(m), "pbr_keys": sorted(pbr)}
    if (m.get("name") != MATERIAL or pbr.get("metallicFactor", 1.0) != 0 or not 0.9 <= pbr.get("roughnessFactor", 1.0) <= 1.0
            or pbr.get("baseColorFactor", [1, 1, 1, 1]) != [1, 1, 1, 1] or m.get("doubleSided") is not True
            or m.get("alphaMode", "OPAQUE") != "OPAQUE"
            or set(m) - {"name", "pbrMetallicRoughness", "doubleSided"} or set(pbr) - {"metallicFactor", "roughnessFactor"}):
        fails.append("material: " + json.dumps(rep["material"]))

    # ---- arrays
    prim = meshes[0]["primitives"][0]
    at = prim["attributes"]
    if sorted(at) != ["COLOR_0", "NORMAL", "POSITION", "TANGENT", "TEXCOORD_0"] or prim.get("mode", 4) != 4:
        fails.append("primitive: attributes %s, mode %s" % (sorted(at), prim.get("mode", 4)))
    col_acc = doc["accessors"][at["COLOR_0"]]
    if col_acc["componentType"] != 5126 or col_acc["type"] != "VEC4":
        fails.append("COLOR_0 is not float RGBA")
    pos, nrm, tan, uv, col = (arr(at[k]).astype(np.float64) for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0", "COLOR_0"))
    idx = arr(prim["indices"]).astype(np.int64).ravel()
    n = len(pos)
    if not (len(nrm) == len(tan) == len(uv) == len(col) == n):
        fails.append("attribute counts differ")
    if len(idx) % 3 or idx.max() >= n or idx.min() < 0:
        fails.append("indices: not triangles or out of range")
        rep["result"], rep["fails"] = "FAIL", fails
        rep.update({"counts": {"triangles": len(idx) // 3, "vertices": n}, "height_cm": None, "footprint_cm": None})
        return rep
    tri = idx.reshape(-1, 3)
    unused = n - len(np.unique(idx))
    e1, e2 = pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]
    fn = np.cross(e1, e2)
    area = np.linalg.norm(fn, axis=1) / 2
    repeated = len(tri) - len({tuple(sorted(t)) for t in tri.tolist()})
    same_place = n - len(np.unique(np.round(pos, 7), axis=0))
    rep["counts"] = {"triangles": int(len(tri)), "vertices": int(n), "index_values": int(len(idx)),
                     "index_component": COMP[doc["accessors"][prim["indices"]]["componentType"]],
                     "unused_vertices": int(unused), "degenerate_triangles": int((area < 1e-10).sum()),
                     "repeated_triangles": int(repeated), "vertices_sharing_a_position": int(same_place),
                     "surface_cm2": round(float(area.sum()) * 1e4, 2)}
    if unused or (area < 1e-10).any() or repeated or same_place:
        fails.append("indices: " + json.dumps(rep["counts"]))
    if len(tri) > 140:
        fails.append("%d triangles, over the ceiling of 140" % len(tri))
    amin, amax = doc["accessors"][at["POSITION"]]["min"], doc["accessors"][at["POSITION"]]["max"]
    if np.abs(np.array(amin) - pos.min(0)).max() > 1e-6 or np.abs(np.array(amax) - pos.max(0)).max() > 1e-6:
        fails.append("POSITION min or max in the accessor differ from the data")

    # ---- normals: unit, equal to angle-weighted normals from the triangles, winding
    nl = np.linalg.norm(nrm, axis=1)
    acc = np.zeros_like(pos)
    fu = unit(fn)
    for k in range(3):
        a, b, c = tri[:, k], tri[:, (k + 1) % 3], tri[:, (k + 2) % 3]
        u1, u2 = unit(pos[b] - pos[a]), unit(pos[c] - pos[a])
        ang = np.arccos(np.clip((u1 * u2).sum(1), -1, 1))
        np.add.at(acc, a, fu * ang[:, None])
    dev = np.degrees(np.arccos(np.clip((unit(acc) * unit(nrm)).sum(1), -1, 1)))
    against = int(((fu * unit(nrm[tri].sum(1))).sum(1) <= 0).sum())
    rep["normals"] = {"length": [round(float(nl.min()), 6), round(float(nl.max()), 6)],
                      "greatest_angle_from_recomputed_deg": round(float(dev.max()), 4),
                      "triangles_wound_against_normals": against,
                      "pointing_down": int((nrm[:, 1] < 0).sum()),
                      "up_component": [round(float(nrm[:, 1].min()), 4), round(float(np.median(nrm[:, 1])), 4), round(float(nrm[:, 1].max()), 4)]}
    if np.abs(nl - 1).max() > 1e-3 or dev.max() > 0.5 or against:
        fails.append("normals: " + json.dumps(rep["normals"]))

    # ---- tangents: unit, at right angles to the normal, w, direction and handedness from positions and UVs
    tl = np.linalg.norm(tan[:, :3], axis=1)
    duv1, duv2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]
    det = duv1[:, 0] * duv2[:, 1] - duv2[:, 0] * duv1[:, 1]
    tt = (e1 * duv2[:, 1:2] - e2 * duv1[:, 1:2]) / det[:, None]            # dP/du
    bb = (e2 * duv1[:, 0:1] - e1 * duv2[:, 0:1]) / det[:, None]            # dP/dv
    tacc = np.zeros_like(pos)
    for k in range(3):
        np.add.at(tacc, tri[:, k], unit(tt))
    tref = unit(tacc - nrm * (tacc * nrm).sum(1, keepdims=True))
    tdev = np.degrees(np.arccos(np.clip((tref * unit(tan[:, :3])).sum(1), -1, 1)))
    # glTF: bitangent = w * cross(normal, tangent), and it points the way the image's rows go UP. v runs down the
    # image, so the bitangent must point towards decreasing v.
    hand = np.sign((np.cross(fu, unit(tt)) * unit(-bb)).sum(1))
    w_tri = tan[tri, 3]
    rep["tangents"] = {"length": [round(float(tl.min()), 6), round(float(tl.max()), 6)],
                       "greatest_dot_with_normal": round(float(np.abs((unit(tan[:, :3]) * unit(nrm)).sum(1)).max()), 6),
                       "w_values": sorted(set(np.round(tan[:, 3], 3).tolist())),
                       "greatest_angle_from_recomputed_deg": round(float(tdev.max()), 3),
                       "uv_zero_area_triangles": int((np.abs(det) < 1e-12).sum()),
                       "triangles_with_w_against_uv_handedness": int((w_tri != hand[:, None]).any(1).sum())}
    if (np.abs(tl - 1).max() > 1e-3 or rep["tangents"]["greatest_dot_with_normal"] > 1e-3
            or not set(rep["tangents"]["w_values"]) <= {-1.0, 1.0} or tdev.max() > 25
            or rep["tangents"]["uv_zero_area_triangles"] or rep["tangents"]["triangles_with_w_against_uv_handedness"]):
        fails.append("tangents: " + json.dumps(rep["tangents"]))

    # ---- blades: connected pieces
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in tri.tolist():
        parent[find(a)] = find(b)
        parent[find(c)] = find(b)
    label = np.array([find(i) for i in range(n)])
    pieces = sorted(set(label.tolist()))
    k = len(pieces)
    blades, columns, roots = [], [], []
    luma = col[:, :3] @ LUMA
    root_lin = to_linear(ROOT_SRGB)
    root_bad = dark_up = v_bad = shape_bad = 0
    for piece in pieces:
        vs = np.where(label == piece)[0]
        ts = int((label[tri[:, 0]] == piece).sum())
        u, v = uv[vs, 0], uv[vs, 1]
        column = int(math.floor(u.mean() * k))
        columns.append(column)
        if u.min() < column / k - 1e-6 or u.max() > (column + 1) / k + 1e-6:
            v_bad += 1
        low = vs[pos[vs, 1] < 1e-6]
        tip = vs[np.argmax(v)]
        if abs(v.min()) > 1e-6 or abs(v.max() - 1) > 1e-6 or len(low) == 0 or np.abs(uv[low, 1]).max() > 1e-6 \
                or (v > 1 - 1e-6).sum() != 1:
            v_bad += 1
        ground = vs[v < 1e-6]
        ratio = col[ground, :3] / root_lin
        if np.abs(ratio - ratio.mean()).max() > 2e-3 or not 0.94 <= ratio.mean() <= 1.06:
            root_bad += 1
        vr = np.round(v, 6)
        lv = [float(luma[vs[vr == x]].mean()) for x in sorted(set(vr.tolist()))]
        if any(b < a - 1e-6 for a, b in zip(lv, lv[1:])):
            dark_up += 1
        roots.append(pos[ground].mean(0))
        # shape: at each level the left edge, the midrib and the right edge, told apart by u
        places, widths, ridges, centres, shape_ok = [], [], [], [], True
        for x in sorted(set(vr.tolist()))[:-1]:
            lvl = vs[vr == x]
            if len(lvl) != 3:
                shape_ok = False
                break
            lvl = lvl[np.argsort(uv[lvl, 0])]
            left, rib, right = pos[lvl[0]], pos[lvl[1]], pos[lvl[2]]
            places.append(x)
            widths.append(float(np.linalg.norm(right - left)))
            centres.append((left + right) / 2)
            ridges.append(float(np.linalg.norm(rib - (left + right) / 2)) / max(widths[-1], 1e-12))
        if shape_ok:
            centres.append(pos[tip])
            length = float(sum(np.linalg.norm(b - a) for a, b in zip(centres, centres[1:])))
            wi = int(np.argmax(widths))
            falls = all(b <= a + 1e-7 for a, b in zip(widths[wi:], widths[wi + 1:]))
            shape_ok = (WIDTH_CM[0] <= widths[wi] * 100 <= WIDTH_CM[1] and LENGTH_CM[0] <= length * 100 <= LENGTH_CM[1]
                        and 0 < places[wi] <= WIDEST_BELOW and falls and max(ridges) <= RIDGE_MOST)
        else:
            length, wi = 0.0, 0
        shape_bad += not shape_ok
        blades.append({"triangles": ts, "vertices": int(len(vs)), "column": column,
                       "levels": len(set(vr.tolist())) - 1,
                       "length_cm": round(length * 100, 2), "level_places": places,
                       "full_width_cm_at_levels": [round(w * 100, 3) for w in widths],
                       "greatest_full_width_cm": round(max(widths) * 100, 3) if widths else None,
                       "widest_at": places[wi] if places else None,
                       "length_over_width": round(length / max(widths), 2) if widths and shape_ok else None,
                       "midrib_off_the_edge_line_share_of_width": round(max(ridges), 3) if ridges else None,
                       "shape_ok": bool(shape_ok),
                       "tip_cm": (pos[tip] * 100).round(2).tolist(), "value_factor": round(float(ratio.mean()), 3),
                       "tip_colour_srgb": to_hex(col[tip, :3])})
    blades.sort(key=lambda b: b["column"])
    good = [b for b in blades if b["shape_ok"]]
    rep["blades"] = {"count": k, "triangles_each": [b["triangles"] for b in blades],
                     "length_cm_range": [min(b["length_cm"] for b in good), max(b["length_cm"] for b in good)] if good else None,
                     "greatest_full_width_cm_range": [min(b["greatest_full_width_cm"] for b in good),
                                                      max(b["greatest_full_width_cm"] for b in good)] if good else None,
                     "length_over_width_range": [min(b["length_over_width"] for b in good),
                                                 max(b["length_over_width"] for b in good)] if good else None,
                     "blades_off_the_shape_limits": int(shape_bad), "each": blades}
    if shape_bad:
        fails.append("blade shape: %d blades outside the limits: %s" % (shape_bad, json.dumps(
            [{k2: b[k2] for k2 in ("column", "length_cm", "full_width_cm_at_levels", "widest_at",
                                   "midrib_off_the_edge_line_share_of_width")} for b in blades if not b["shape_ok"]])))
    roots = np.array(roots)
    groups = []
    for r in roots:
        if not any(np.linalg.norm(r - g) < 0.006 for g in groups):
            groups.append(r)
    rep["root_points_cm"] = [(g * 100).round(2).tolist() for g in groups]
    rep["uv"] = {"range": [round(float(uv.min()), 5), round(float(uv.max()), 5)], "columns": sorted(columns),
                 "convention": "blade i of n has u in i/n to (i+1)/n; v is 0 at the root and 1 at the tip"}
    if k != blades_expected:
        fails.append("%d blades, expected %d" % (k, blades_expected))
    if uv.min() < 0 or uv.max() > 1 or sorted(columns) != list(range(k)) or v_bad:
        fails.append("uv: range %s, columns %s, blades off their column or off 0 to 1 in v: %d" % (rep["uv"]["range"], sorted(columns), v_bad))

    # ---- colours
    rep["colour"] = {"accessor": "float RGBA", "alpha": [float(col[:, 3].min()), float(col[:, 3].max())],
                     "linear_min": col[:, :3].min(0).round(5).tolist(), "linear_max": col[:, :3].max(0).round(5).tolist(),
                     "relative_luminance": [round(float(luma.min()), 4), round(float(luma.mean()), 4), round(float(luma.max()), 4)],
                     "darkest_srgb": to_hex(col[np.argmin(luma), :3]), "lightest_srgb": to_hex(col[np.argmax(luma), :3]),
                     "mean_srgb_of_vertex_mean": to_hex(col[:, :3].mean(0)), "distinct_colours": int(len(np.unique(np.round(col[:, :3], 5), axis=0))),
                     "root_vertices_off_the_root_colour": root_bad, "blades_getting_darker_upwards": dark_up}
    if (np.abs(col[:, 3] - 1).max() > 1e-6 or col.min() < 0 or col.max() > 1 or root_bad or dark_up or luma.min() < 0.10):
        fails.append("colour: " + json.dumps(rep["colour"]))

    # ---- bounds, in the GLB's axes: x right, y up, z towards the viewer
    mn, mx = pos.min(0), pos.max(0)
    ext = mx - mn
    rep["bounds_m"] = {"min": mn.round(5).tolist(), "max": mx.round(5).tolist(), "size": ext.round(5).tolist()}
    rep["height_cm"] = round(float(mx[1]) * 100, 2)
    rep["footprint_cm"] = {"x": round(float(ext[0]) * 100, 2), "z": round(float(ext[2]) * 100, 2),
                           "greatest_radius_from_pivot": round(float(np.hypot(pos[:, 0], pos[:, 2]).max()) * 100, 2)}
    if abs(mn[1]) > 1e-6:
        fails.append("lowest point is %.6f m, not 0" % mn[1])
    if not 0.06 <= mx[1] <= 0.10:
        fails.append("height %.2f cm outside 6 to 10 cm" % (mx[1] * 100))
    if not 0.10 <= max(ext[0], ext[2]) <= 0.16:
        fails.append("larger horizontal extent %.2f cm outside 10 to 16 cm" % (max(ext[0], ext[2]) * 100))

    if REEXPORT:
        other = open(os.path.join(REEXPORT, os.path.basename(path)), "rb").read()
        rep["re_export"] = {"sha256": hashlib.sha256(other).hexdigest(), "identical": other == raw}
        if other != raw:
            fails.append("the re-export differs from the packet's file")
    rep["result"] = "PASS" if not fails else "FAIL"
    rep["fails"] = fails
    return rep


out = {"packet": "ENV-007 GU002", "files": {}}
for name, (node_name, blades_expected) in FILES.items():
    out["files"][name] = check(os.path.join(PACKET, name), node_name, blades_expected)
mats = {json.dumps(f["material"], sort_keys=True) for f in out["files"].values()}
out["one_material_definition_in_all_three"] = len(mats) == 1
out["triangles_total"] = sum(f["counts"]["triangles"] for f in out["files"].values())
out["result"] = "PASS" if out["one_material_definition_in_all_three"] and all(f["result"] == "PASS" for f in out["files"].values()) else "FAIL"
json.dump(out, open(REPORT, "w"), indent=1)
for name, f in out["files"].items():
    print(name, f["result"], f["counts"]["triangles"], "triangles", f["counts"]["vertices"], "vertices,",
          f["height_cm"], "cm high,", f["footprint_cm"], f["sha256"][:12], f["fails"])
print("CHECK", out["result"])
sys.exit(0 if out["result"] == "PASS" else 1)
