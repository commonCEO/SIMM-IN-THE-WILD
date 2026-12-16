"""ENV-005 PB005 manifests (Fable). Run from the repo root when the packet is complete:

  python3 pb005_manifest.py <pine_pb005 dir>

Writes two files into <dir>:
  pine_pb005_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                     the build info or the reports
  pb005_manifest.json                every named part of the packet with its role, size and sha256, and the
                                     scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report, the colour comparison or the frames are of
another GLB than the one delivered, if the check compared it with another PB004 or another check_pb004.json than
the ones in ../pine_pb004, if the frames or the colour comparison used another PB004, if the colour comparison
and the frames are of different render runs, if the build info does not describe the delivered GLB (triangle
counts) or is of a silhouette trial, if the GLB carries tangents, or if a frame has an unexpected size or is not
in the frame layout. pb004_manifest.py with PB004 as the comparison and this packet's parts.
"""
import hashlib
import io
import json
import os
import struct
import sys

from PIL import Image

D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
load = lambda n: json.load(open(os.path.join(D, n)))

PARTS = {
    "pine_pb005.glb": "the asset: glTF binary, textures embedded, no tangents",
    "pine_pb005.blend": "editable source as the builder saved it",
    "pine_pb005_build_info.json": "the builder's own counts and parameters, every bough and spray, the colours it wrote and, under shoulders, which boughs and sprays took light and how much",
    "manifest_pb005.json": "input of verify_prop_no_tangents.py: root, parts, materials, triangle limit",
    "verify_pb005.json": "verify_prop_no_tangents.py report on the re-imported GLB",
    "check_pb005.json": "check_pb005.py report on the GLB with PB004's GLB and check_pb004.json beside it: uv_only, pb004_check, parts, no_side, occlusion, top_down, tuft_light, shoulders",
    "colour_compare_pb005.json": "pb005_colour_compare.py report: masked crown luma (p10, median, p90, share over 120) of PB004 and PB005 in every pair, test-transform and row frame, the painted pine's window, colours by percentile and the light by height",
    "pine_pb005_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "PB005_NOTES.md": "notes: what was asked, what was changed, measurements, checks, open points",
    "pb005_sheet_compare.png": "comparison sheet: PB004 and PB005 at the four test transforms, warm and neutral; the unscaled pair in the native projection, warm, neutral and clay, and at 35.7 degrees down with yaw 12; the painted pine; the measured figures",
    "pb005_sheet_t_warm.png": "PB004 (left) and PB005 (right) at each test transform from the native view, the comp view, 9 degrees down at yaw +45 and -45 and 19 degrees down at yaw +45 and -45, approximate warm light, half size",
    "pb005_sheet_low.png": "the unscaled pair at 9 and 19 degrees down, yaw +45 and -45, approximate warm light",
    "pb005_sheet_detail.png": "close up at 225 px per metre: each tree from the native direction and from the other side; the painted pine",
    "pb005_sheet_light.png": "where the light was added: PB004 and PB005 cut from four pair frames and PB005's luma less PB004's",
    "renders/pb005_frame_layout.json": "scale, size, every tree's pivot pixel and crown box in each frame, the four test transforms, the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The other frames of render_pine_pb005.py are inside the
# sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_warm_native": ("essential: PB004 (left) and PB005 (right) unscaled in the native projection (39.8 degrees down), colour, approximate warm light", (1000, 560)),
    "pair_clay_native": ("essential: the same in clay (one shape: the geometry is PB004's)", (1000, 560)),
    "pair_warm_comp": ("essential: alternate view (35.7 degrees down, yaw 12), colour, approximate warm light", (1000, 560)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 560)),
    "pair_color_native": ("native projection, colour, neutral light", (1000, 560)),
    "crownmask_pair_warm_native": ("the crown mask of pair_warm_native: crowns black, the rest white (the luma measures' mask)", (1000, 560)),
    "pair_warm_d9_y45": ("the pair 9 degrees down, yaw +45, approximate warm light", (1000, 560)),
    "tpair_warm_t1_d9_y45": ("PB004 (left) and PB005 (right) at test transform t1 from Codex's t1 view (9 degrees down, yaw +45), approximate warm light", (1000, 560)),
    "tpair_warm_t2_comp": ("the pair at t2 from the comp view, approximate warm light", (1000, 560)),
    "tpair_warm_t3_native": ("the pair at t3 in the native projection, approximate warm light", (1000, 560)),
    "tpair_warm_t4_native": ("the pair at t4 in the native projection, approximate warm light", (1000, 560)),
    "four_warm_pb004": ("PB004 at the four test transforms, native projection, approximate warm light", (1380, 480)),
    "four_warm_pb005": ("PB005 at the four test transforms, the same camera and light", (1380, 480)),
    "close_warm_pb004_front": ("close up, 225 px per metre: PB004 from the native direction, approximate warm light", (640, 720)),
    "close_warm_pb005_front": ("the same, PB005", (640, 720)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_pine_pb005.py": "builder: PB004's with the shoulder paint stage; writes the .blend and the build info",
    "export_glb_no_tangents.py": "one-thread GLB export of the saved .blend, without tangents",
    "verify_prop_no_tangents.py": "re-import verifier (the shared one, less its demand for tangents)",
    "check_pb005.py": "PB005's own check, with PB004's GLB and check_pb004.json as comparisons",
    "render_pine_pb005.py": "all frames and their crown masks",
    "pb005_colour_compare.py": "masked crown luma and colours of the painted pine and of the frames",
    "pb005_sheet.py": "the five sheets",
    "pb005_manifest.py": "this script",
}
SELF = ("pine_pb005_material_manifest.json", "pb005_manifest.json")

fails = []
have = sorted(os.path.relpath(os.path.join(r, f), D) for r, _, fs in os.walk(D) for f in fs)
for n in PARTS:
    if n not in have and n not in SELF:
        fails.append("missing part %s" % n)
for n in have:
    if n not in PARTS and n not in SELF:
        fails.append("file without a name in the manifest: %s" % n)
for n, role in SCRIPTS.items():
    if not os.path.isfile(os.path.join(HERE, n)):
        fails.append("missing script %s" % n)
if fails:
    print("\n".join(fails))
    sys.exit(1)

raw = open(os.path.join(D, "pine_pb005.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("pine_pb005_build_info.json"), load("verify_pb005.json"), load("check_pb005.json")
cc, lay = load("colour_compare_pb005.json"), load("renders/pb005_frame_layout.json")
for name, rep in (("verify_pb005.json", ver), ("check_pb005.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
if chk.get("build_info") != "pine_pb005_build_info.json" or chk.get("build_info_sha256") != sha(os.path.join(D, "pine_pb005_build_info.json")):
    fails.append("check_pb005.json was made with another build info")
p4 = os.path.join(D, "..", "pine_pb004", "pine_pb004.glb")
c4 = os.path.join(D, "..", "pine_pb004", "check_pb004.json")
pb004_sha = sha(p4) if os.path.isfile(p4) else None
if chk.get("compared_with") != "pine_pb004.glb" or chk.get("compared_with_sha256") != pb004_sha:
    fails.append("check_pb005.json compared the tree with another GLB than ../pine_pb004/pine_pb004.glb")
if chk.get("pb004_check") != "check_pb004.json" or chk.get("pb004_check_sha256") != (sha(c4) if os.path.isfile(c4) else None):
    fails.append("check_pb005.json read another check_pb004.json than ../pine_pb004/check_pb004.json")
for name, rep in (("renders/pb005_frame_layout.json", lay), ("colour_compare_pb005.json", cc)):
    if rep.get("glb_sha256", {}).get("pb005") != glb_sha:
        fails.append("%s is of another GLB" % name)
    if rep.get("glb_sha256", {}).get("pb004") != pb004_sha:
        fails.append("%s used another PB004" % name)
if cc.get("samples") != lay.get("samples"):
    fails.append("the colour comparison and the frame layout are of different render runs")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV005_Pine_PB005_Trunk"), tri.get("ENV005_Pine_PB005_Crown")) != (info["trunk_tris"], info["crown_tris"]):
    fails.append("pine_pb005_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["crown_tris"], tri))
if info.get("silhouette_only"):
    fails.append("the build info is of a silhouette trial")
if info.get("shoulders", {}).get("light_cache_used"):
    fails.append("the build info is of a build that read the light cache")
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))
    if k not in lay["frames"]:
        fails.append("renders/%s.png is not in the frame layout" % k)

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
with_tangents = [m.get("name") for m in gj["meshes"] for p in m["primitives"] if "TANGENT" in p["attributes"]]
if with_tangents:
    fails.append("the GLB carries tangents on %s" % with_tangents)
images = {}
for im in gj["images"]:
    bv = gj["bufferViews"][im["bufferView"]]
    b = raw[bin0 + bv.get("byteOffset", 0):bin0 + bv.get("byteOffset", 0) + bv["byteLength"]]
    pil = Image.open(io.BytesIO(b))
    images[im["name"]] = {"size": list(pil.size), "mode": pil.mode, "mime": im.get("mimeType"),
                          "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "embedded": True}
mats = {}
for m in gj["materials"]:
    pbr = m["pbrMetallicRoughness"]
    tex = gj["textures"][pbr["baseColorTexture"]["index"]]
    mats[m["name"]] = {"baseColorTexture": gj["images"][tex["source"]]["name"],
                       "metallicFactor": pbr.get("metallicFactor", 1.0),
                       "roughnessFactor": round(pbr.get("roughnessFactor", 1.0), 4),
                       "doubleSided": m.get("doubleSided", False), "alphaMode": m.get("alphaMode", "OPAQUE"),
                       "normalTexture": None, "occlusionTexture": None, "emissive": None,
                       "extensions": m.get("extensions", {})}
Rr = chk["rules"]
material_manifest = {
    "asset": "pine_pb005.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "PB005: a colour study of PB004 to Codex's dispatch at 3974e03. PB004's geometry, normals, "
                "topology, trunk, images, material inputs and transforms; only the crown's place on the existing "
                "palette changes: some upward-facing outer shoulders of t2, t3 and t4 take a broad soft light. "
                "PB004 and every other asset stay as they are. A study for native review, not a production promotion.",
    "editable_source": {"file": "pine_pb005.blend", "sha256": sha(os.path.join(D, "pine_pb005.blend")),
                        "note": "exported on one thread with ../scripts/export_glb_no_tangents.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "tangents": "none in the file; the materials have no normal map.",
    "builder": {"script": "../scripts/build_pine_pb005.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "fans": info["fan_tris"], "sprays": info["spray_tris"],
                        "tuft": info["tuft_tris"], "interior_sprays": info["interior_tris"], "core_and_leader": info["sleeve_tris"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground on the trunk's axis, as PB004's; identity root; glTF +Y up; metres. The paint has no "
             "side, so the tree may be turned to any yaw.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "wood_and_foliage": "two meshes with one opaque material each, as PB004",
    "test_transforms": lay["test_transforms"],
    "same_as_pb004_except_crown_uvs": Rr["uv_only"]["detail"],
    "pb004_rules_carried": Rr["pb004_check"]["detail"],
    "paint_has_no_side": Rr["no_side"]["detail"],
    "occlusion": Rr["occlusion"]["detail"],
    "top_to_bottom": Rr["top_down"]["detail"],
    "tuft_light": Rr["tuft_light"]["detail"],
    "shoulders": Rr["shoulders"]["detail"],
    "reported_not_ruled": chk["reported"],
    "shoulder_paint_record": {k: v for k, v in info["shoulders"].items() if k != "spray_strength"},
    "masked_crown_luma": {"native_window_against_the_painting": cc["native_window_against_the_painting"],
                          "four_placements_all_six_views_mean": cc["four_placements_all_six_views_mean"]},
    "materials": {
        "pine_pb005_bark": {"parts": ["ENV005_Pine_PB005_Trunk"], "gltf": mats["pine_pb005_bark"],
                            "blender": {"roughness": 0.86, "specular": 0.15}, "source_srgb": info["bark"]["colours"],
                            "paint": "PB004's bark image, byte for byte (rule uv_only)."},
        "pine_pb005_foliage": {"parts": ["ENV005_Pine_PB005_Crown"], "gltf": mats["pine_pb005_foliage"],
                               "blender": {"roughness": 0.80, "specular": 0.25},
                               "palette_cool_row_srgb": info["palette_cool"], "palette_warm_row_srgb": info["palette_warm"],
                               "light_parameters": info["light"],
                               "paint": "PB004's 32 by 8 palette image, byte for byte. A vertex's place in it is its "
                                        "authored light: value along the image, warmth across it. PB004's places, "
                                        "then on the sprays the builder selects in t2, t3 and t4, value and warmth "
                                        "moved towards a light, warm place by a weight that is soft over each spray "
                                        "(see shoulder_paint_record). No key light and no side."}},
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script (they are PB004's). No third-party "
                  "mesh, texture, scan, generator output or purchased asset is in the file. The approved reference "
                  "was looked at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_pb005.json": ver["result"], "check_pb005.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "pine_pb005_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "pb005_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "pine_pb005_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-005 pine PB005", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "pb005_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
