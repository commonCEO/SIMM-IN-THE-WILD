"""ENV-005 pine PP001: independent packet check (Fable). Plain python3 with numpy and PIL; no Blender.

  python3 check_pp001.py <pine_pp001.glb> <report.json>

Shares no code with build_pine_pp001.py: everything is read from the GLB file itself. Exit 1 on a failure.

Fails on:
  - a camera, skin, animation, light, script or extras block; an external image; a root that is not one identity
    node; a part or material name that is not PP001's; metallic above 0; emission;
  - a mesh without NORMAL, TANGENT or TEXCOORD_0; normals or tangents that are not unit length; tangent w not +-1;
    indices out of range; UVs outside 0 to 1;
  - a height outside 2.8 to 3.0 m, a crown width outside 1.7 to 2.0 m on its wider axis, or geometry below the ground;
  - any albedo texel a trunk triangle touches that is not bark-coloured, or any texel a crown triangle touches
    (and no trunk triangle within two texels) that is bark-coloured;
  - trunk and crown UV footprints that share a texel; the empty fill colour within 4 texels of a texel that lies
    wholly inside the triangles (the dilation ring would be missing); more than 0.2 % of a part's surface on
    triangles that read the fill colour; more than 3 vertices of a part with a zero tangent.
Reported: sha256, bytes, triangles and vertices per part, bounds, the PNG of each image (sha256, bytes, size), atlas
coverage, UV overlap inside each part (the sum of the UV triangle areas against the texels they cover), the trunk's
radius at the ground and at four heights against the camp's 0.32 m collider radius, and the crown's lowest point.
"""
import colorsys, hashlib, io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw

GLB, REPORT = sys.argv[1:3]
SIZE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
COLLIDER_R = 0.32
ZERO_TANGENT_MAX = 3            # vertices per part; P005 as held has 15 in its crown
FILL_AREA_SHARE_MAX = 0.002     # share of a part's surface that may read the empty fill colour
ROOT, TRUNK, CROWN = "ENV005_Pine_PP001", "ENV005_Pine_PP001_Trunk", "ENV005_Pine_PP001_Crown"
fails = []

raw = open(GLB, "rb").read()
magic, version, total = struct.unpack_from("<4sII", raw, 0)
assert magic == b"glTF" and version == 2 and total == len(raw)
jl, jt = struct.unpack_from("<I4s", raw, 12)
doc = json.loads(raw[20:20 + jl])
bl, bt = struct.unpack_from("<I4s", raw, 20 + jl)
blob = raw[28 + jl:28 + jl + bl]


def arr(i):
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    assert "byteStride" not in v and "sparse" not in a
    code, w = COMP[a["componentType"]]
    n = a["count"] * SIZE[a["type"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(blob, "<" + code, n, start).reshape(a["count"], SIZE[a["type"]])


def image(name):
    im = [x for x in doc["images"] if x.get("name") == name]
    assert len(im) == 1, name
    v = doc["bufferViews"][im[0]["bufferView"]]
    return blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]


def footprint(uv, tri, n, grow=0, solid=False):
    """Texels under UV triangles (image rows top down), drawn at 4 n and reduced.
    solid=False: every texel a triangle touches (fill and outline, any of the 16 subsamples).
    solid=True: texels wholly inside the triangles (fill only, all 16 subsamples), which a bake that samples texel
    centres covers for certain; a UV island thinner than a texel has none."""
    k = 4
    big = Image.new("1", (n * k, n * k), 0)
    dr = ImageDraw.Draw(big)
    p = np.stack([uv[:, 0], uv[:, 1]], 1) * (n * k)             # glTF UV origin is the top left, as image rows
    for a, b, c in tri:
        dr.polygon([tuple(p[a]), tuple(p[b]), tuple(p[c])], fill=1, outline=None if solid else 1)
    sub = np.asarray(big, bool).reshape(n, k, n, k)
    m = sub.all((1, 3)) if solid else sub.any((1, 3))
    for _ in range(grow):
        q = np.pad(m, 1)
        m = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:] | q[:-2, :-2] | q[:-2, 2:] | q[2:, :-2] | q[2:, 2:]
    return m


rep = {"file": GLB.split("/")[-1], "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}

# ---- document
rep["absent"] = {k: (k not in doc) for k in ("cameras", "skins", "animations")}
rep["absent"]["lights_extension"] = "KHR_lights_punctual" not in json.dumps(doc)
rep["absent"]["extras"] = '"extras"' not in json.dumps(doc)
rep["absent"]["external_image_uri"] = not any("uri" in x for x in doc.get("images", []))
if not all(rep["absent"].values()):
    fails.append("camera, skin, animation, light, extras or external image present: " + json.dumps(rep["absent"]))
nodes = doc["nodes"]
roots = [nodes[i] for i in doc["scenes"][doc.get("scene", 0)]["nodes"]]
ident = len(roots) == 1 and roots[0].get("name") == ROOT and not any(k in roots[0] for k in ("translation", "rotation", "scale", "matrix"))
rep["root"] = {"name": roots[0].get("name"), "identity": ident,
               "children": [nodes[i]["name"] for i in roots[0].get("children", [])]}
if not ident:
    fails.append("root is not one identity node named " + ROOT)
mesh_nodes = {n["name"]: n for n in nodes if "mesh" in n}
if sorted(mesh_nodes) != sorted([TRUNK, CROWN]):
    fails.append("mesh nodes " + str(sorted(mesh_nodes)))
if any(k in n for n in mesh_nodes.values() for k in ("translation", "rotation", "scale", "matrix")):
    fails.append("a part has its own transform")
rep["materials"] = {}
for m in doc["materials"]:
    pbr = m["pbrMetallicRoughness"]
    rep["materials"][m["name"]] = {"metallicFactor": pbr.get("metallicFactor", 1.0), "roughnessFactor": pbr.get("roughnessFactor", 1.0),
                                   "baseColorFactor": pbr.get("baseColorFactor", [1, 1, 1, 1]),
                                   "normalScale": m.get("normalTexture", {}).get("scale", 1.0),
                                   "emissiveFactor": m.get("emissiveFactor", [0, 0, 0]),
                                   "base_colour_image": doc["images"][doc["textures"][pbr["baseColorTexture"]["index"]]["source"]]["name"],
                                   "normal_image": doc["images"][doc["textures"][m["normalTexture"]["index"]]["source"]]["name"],
                                   "extensions": sorted(m.get("extensions", {}))}
    if pbr.get("metallicFactor", 1.0) > 0 or any(m.get("emissiveFactor", [0, 0, 0])) or "emissiveTexture" in m:
        fails.append("metallic or emission on " + m["name"])
if sorted(rep["materials"]) != ["pine_bark", "pine_foliage"]:
    fails.append("materials " + str(sorted(rep["materials"])))

# ---- meshes
parts, geo = {}, {}
for name, want in ((TRUNK, "pine_bark"), (CROWN, "pine_foliage")):
    prims = doc["meshes"][mesh_nodes[name]["mesh"]]["primitives"]
    if len(prims) != 1 or doc["materials"][prims[0]["material"]]["name"] != want:
        fails.append(f"{name}: expected one primitive with {want}")
    at = prims[0]["attributes"]
    for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"):
        if k not in at:
            fails.append(f"{name}: no {k}")
    pos, nrm, tan, uv = (arr(at[k]).astype(np.float64) for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"))
    idx = arr(prims[0]["indices"]).astype(np.int64).reshape(-1, 3)
    nl, tl = np.linalg.norm(nrm, axis=1), np.linalg.norm(tan[:, :3], axis=1)
    e = {"triangles": int(len(idx)), "vertices": int(len(pos)),
         "normal_length": [round(float(nl.min()), 5), round(float(nl.max()), 5)],
         "tangent_length": [round(float(tl.min()), 5), round(float(tl.max()), 5)],
         "tangent_w_values": sorted(set(np.round(tan[:, 3], 3).tolist())),
         "uv_range": [round(float(uv.min()), 5), round(float(uv.max()), 5)],
         "index_max": int(idx.max()), "degenerate_triangles": int((np.linalg.norm(np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]]), axis=1) < 1e-12).sum())}
    zero_t = tl < 1e-6
    e["zero_tangent_vertices"] = int(zero_t.sum())
    if abs(nl - 1).max() > 1e-3 or abs(tl[~zero_t] - 1).max() > 1e-3:
        fails.append(f"{name}: normal or tangent not unit length")
    if zero_t.sum() > ZERO_TANGENT_MAX:
        fails.append(f"{name}: {int(zero_t.sum())} vertices with a zero tangent (more than {ZERO_TANGENT_MAX})")
    if not set(e["tangent_w_values"]) <= {-1.0, 1.0}:
        fails.append(f"{name}: tangent w not +-1")
    if idx.max() >= len(pos) or uv.min() < 0 or uv.max() > 1:
        fails.append(f"{name}: index or UV out of range")
    area3 = np.linalg.norm(np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]]), axis=1) / 2
    e["surface_m2"] = round(float(area3.sum()), 4)
    parts[name], geo[name] = e, (pos, uv, idx, area3)
rep["parts"] = parts
rep["triangles_total"] = sum(p["triangles"] for p in parts.values())

# ---- bounds (glTF is Y up: x right, y up, z towards the viewer)
allp = np.concatenate([geo[n][0] for n in geo])
mn, mx = allp.min(0), allp.max(0)
rep["bounds_godot_yup_m"] = {"min": mn.round(4).tolist(), "max": mx.round(4).tolist(), "size": (mx - mn).round(4).tolist()}
cp = geo[CROWN][0]
cw = cp.max(0) - cp.min(0)
rep["crown"] = {"width_x_m": round(float(cw[0]), 3), "depth_z_m": round(float(cw[2]), 3),
                "lowest_point_m": round(float(cp[:, 1].min()), 3),
                "greatest_radius_m": round(float(np.hypot(cp[:, 0], cp[:, 2]).max()), 3)}
if not 2.8 <= mx[1] - mn[1] <= 3.0:
    fails.append("height outside 2.8 to 3.0 m")
if not 1.7 <= max(cw[0], cw[2]) <= 2.0:
    fails.append("crown width outside 1.7 to 2.0 m")
if mn[1] < -1e-4:
    fails.append("geometry below the ground")

# ---- trunk against the collider
tp = geo[TRUNK][0]
tr = np.hypot(tp[:, 0], tp[:, 2])
ground = tr[(tp[:, 1] < 1e-5) & (tr > 0.05)]          # the rim of the ground ring, without the cap's centre vertex
rings = {}
for y in sorted(set(np.round(tp[:, 1], 3).tolist())):
    r = tr[(np.abs(tp[:, 1] - y) < 1e-3) & (tr > 0.05)]
    if len(r) >= 16 and y in (0.0, 0.15, 0.26, 0.54, 0.9, 1.12):
        rings[f"{y:.2f}"] = {"min": round(float(r.min()), 3), "mean": round(float(r.mean()), 3), "max": round(float(r.max()), 3)}
rep["trunk"] = {"radius_by_height_m": rings, "camp_collider_radius_m": COLLIDER_R,
                "ground_footprint": {"greatest_radius_m": round(float(ground.max()), 3), "mean_radius_m": round(float(ground.mean()), 3),
                                     "least_radius_m": round(float(ground.min()), 3),
                                     "greatest_over_collider": round(float(ground.max()) / COLLIDER_R, 3),
                                     "vertices_outside_collider": int((ground > COLLIDER_R).sum()), "vertices": int(len(ground))}}

# ---- images and atlas
alb_png, nrm_png = image("pine_pp001_albedo"), image("pine_pp001_normal")
alb = np.asarray(Image.open(io.BytesIO(alb_png)).convert("RGB"))
nim = Image.open(io.BytesIO(nrm_png))
n = alb.shape[0]
rep["images"] = {"pine_pp001_albedo": {"png_sha256": hashlib.sha256(alb_png).hexdigest(), "png_bytes": len(alb_png), "size": list(alb.shape[1::-1])},
                 "pine_pp001_normal": {"png_sha256": hashlib.sha256(nrm_png).hexdigest(), "png_bytes": len(nrm_png), "size": list(nim.size)}}
na = np.asarray(nim.convert("RGB")).astype(np.float64) / 255 * 2 - 1
rep["images"]["pine_pp001_normal"]["mean_z"] = round(float(na[..., 2].mean()), 4)
rep["images"]["pine_pp001_normal"]["share_z_positive"] = round(float((na[..., 2] > 0).mean()), 5)
ft, fc = footprint(geo[TRUNK][1], geo[TRUNK][2], n), footprint(geo[CROWN][1], geo[CROWN][2], n)
st, sc = footprint(geo[TRUNK][1], geo[TRUNK][2], n, solid=True), footprint(geo[CROWN][1], geo[CROWN][2], n, solid=True)
uniq, inv = np.unique(alb.reshape(-1, 3), axis=0, return_inverse=True)
hsv = np.array([colorsys.rgb_to_hsv(*c) for c in (uniq / 255)])
hue = (hsv[:, 0] * 360)[inv.ravel()].reshape(n, n)
sat = hsv[:, 1][inv.ravel()].reshape(n, n)
brown = (hue < 50) & (sat > 0.15)
ft2 = footprint(geo[TRUNK][1], geo[TRUNK][2], n, 2)
outside = ~(ft | fc)
vals, counts = np.unique(alb[outside].reshape(-1, 3), axis=0, return_counts=True)
fill = vals[counts.argmax()]
is_fill = (alb == fill).all(-1)
near = st | sc
for _ in range(4):
    q = np.pad(near, 1)
    near = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
ring_missing = int((is_fill & near).sum())


def uv_area_px(uv, idx, *_):
    a, b, c = (uv[idx[:, k]] * n for k in range(3))
    return float(np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])).sum() / 2)


def reads_fill(pos, uv, idx, area3):
    """Triangles whose three corners and centre all land on a texel that holds the empty fill colour: their UV island
    is thinner than a texel and lies more than the ring's width from any baked texel."""
    pts = [uv[idx[:, k]] for k in range(3)]
    pts.append((pts[0] + pts[1] + pts[2]) / 3)
    hit = np.ones(len(idx), bool)
    for q in pts:
        x = np.clip((q[:, 0] * n).astype(int), 0, n - 1)
        y = np.clip((q[:, 1] * n).astype(int), 0, n - 1)
        hit &= is_fill[y, x]
    return {"triangles": int(hit.sum()), "surface_cm2": round(float(area3[hit].sum()) * 1e4, 3),
            "share_of_part_surface": round(float(area3[hit].sum() / area3.sum()), 6)}


rf = {TRUNK: reads_fill(*geo[TRUNK]), CROWN: reads_fill(*geo[CROWN])}
rep["atlas"] = {"texels": n * n, "trunk_footprint_texels": int(ft.sum()), "crown_footprint_texels": int(fc.sum()),
                "trunk_solid_texels": int(st.sum()), "crown_solid_texels": int(sc.sum()),
                "coverage_share": round(float((ft | fc).mean()), 4),
                "trunk_crown_shared_texels": int((ft & fc).sum()),
                "trunk_texels_not_bark_coloured": int((ft & ~brown).sum()),
                "crown_texels_bark_coloured_away_from_trunk": int((fc & ~ft2 & brown).sum()),
                "uv_triangle_area_px": {"trunk": round(uv_area_px(*geo[TRUNK][1:]), 1), "crown": round(uv_area_px(*geo[CROWN][1:]), 1)},
                "empty_fill_srgb": "%02X%02X%02X" % tuple(int(c) for c in fill),
                "empty_fill_texels": int((is_fill & outside).sum()),
                "fill_texels_within_4_of_a_solid_texel": ring_missing,
                "touched_texels_holding_fill": int((is_fill & (ft | fc)).sum()),
                "triangles_reading_fill": rf}
rep["atlas"]["notes"] = [
    "footprint: every texel a triangle touches, so it is larger than the summed triangle area by the island borders; "
    "a part whose summed area exceeded its footprint would have overlapping UVs",
    "solid: texels wholly inside the triangles, which a centre-sampling bake covers for certain; the ring test is made round these",
    "triangles_reading_fill: UV islands thinner than a texel that no baked texel is near; they show the fill, which is "
    "the mean foliage colour"]
for part, fp in ((TRUNK, ft), (CROWN, fc)):
    if rep["atlas"]["uv_triangle_area_px"]["trunk" if part == TRUNK else "crown"] > fp.sum():
        fails.append(f"{part}: UV triangles overlap (summed area above footprint)")
    if rf[part]["share_of_part_surface"] > FILL_AREA_SHARE_MAX:
        fails.append(f"{part}: more than {FILL_AREA_SHARE_MAX:.1%} of the surface reads the empty fill colour")
if rep["atlas"]["trunk_crown_shared_texels"]:
    fails.append("trunk and crown UV footprints share texels")
if rep["atlas"]["trunk_texels_not_bark_coloured"]:
    fails.append("a texel under the trunk's UVs is not bark-coloured")
if rep["atlas"]["crown_texels_bark_coloured_away_from_trunk"]:
    fails.append("a texel under the crown's UVs is bark-coloured")
if ring_missing:
    fails.append("empty fill colour within 4 texels of a solidly covered texel (dilation ring missing)")

rep["result"] = "PASS" if not fails else "FAIL"
rep["fails"] = fails
json.dump(rep, open(REPORT, "w"), indent=1)
print("CHECK_PP001", rep["result"], fails, rep["triangles_total"], rep["bounds_godot_yup_m"]["size"])
sys.exit(1 if fails else 0)
