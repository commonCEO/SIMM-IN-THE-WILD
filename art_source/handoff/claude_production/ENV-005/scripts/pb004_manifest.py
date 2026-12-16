"""ENV-005 PB004 manifests (Fable). Run from the repo root when the packet is complete:

  python3 pb004_manifest.py <pine_pb004 dir>

Writes two files into <dir>:
  pine_pb004_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                     the build info or the reports
  pb004_manifest.json                every named part of the packet with its role, size and sha256, and the
                                     scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report, the colour comparison or the frames are of
another GLB than the one delivered, if the check compared it with another PP003, PP001 or PB003 than the ones that
stand beside this packet, if the frames or the colour comparison used another PB003, if the colour comparison and
the frames are of different render runs, if the build info does not describe the delivered GLB (triangle counts)
or is of a silhouette trial, if the GLB carries tangents, or if a frame has an unexpected size or is not in the
frame layout, or if core_pb004.json is not of the delivered GLB and the PB003 beside this packet.
pb003_manifest.py with PB003 as the comparison in place of PB002, the rules and the frames of this packet, and
core_pb004.json and the three sheets Codex asked for at 7c3f0d5.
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
    "pine_pb004.glb": "the asset: glTF binary, textures embedded, no tangents",
    "pine_pb004.blend": "editable source as the builder saved it",
    "pine_pb004_build_info.json": "the builder's own counts, parameters, every bough and spray in numbers and the colours it wrote",
    "manifest_pb004.json": "input of verify_prop_no_tangents.py: root, parts, materials, triangle limit",
    "verify_pb004.json": "verify_prop_no_tangents.py report on the re-imported GLB",
    "check_pb004.json": "check_pb004.py report on the GLB with PP003's, PP001's and PB003's GLBs and core_pb004.json beside it: parts, budget, axes, vectors, same, size, trunk, collider, shells, colours, no_side, occlusion, top_down, tuft, sprays, no_rings, all_sides, no_shelves, envelope, core_cover",
    "core_pb004.json": "core_pb004.py report: PB003 and PB004 at Codex's four test transforms from six views, case by case: the visible core under the leader (pixels, largest patch in square centimetres, patches) and the enclosed gaps",
    "pb004_sheet_t_warm.png": "PB003 (left) and PB004 (right) at each test transform from the native view, the comp view, Codex's t1 view (9 down, yaw +45), the mirrored yaw and 19 degrees down, approximate warm light, half size",
    "pb004_sheet_t_clay.png": "the same in clay",
    "pb004_sheet_core.png": "the same 24 cases as core ID frames, PB003 and PB004 side by side, each with its largest core patch and enclosed gaps",
    "pine_pb004_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "PB004_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "pb004_sheet_compare.png": "comparison sheet: PB003 and PB004 at the four test transforms in warm light, clay and as black shapes; the unscaled pair in the native projection and at 35.7 degrees down with yaw 12; the painted pine",
    "pb004_sheet_low.png": "the unscaled pair at 9 and 19 degrees down, yaw +45 and -45, warm and clay",
    "pb004_sheet_detail.png": "close up at 225 px per metre: each tree from the native direction and from the other side, and from 9 degrees down at yaw 45 and 225 for the undersides, warm and clay; PB004's top beside the painted top",
    "colour_compare_pb004.json": "pb004_colour_compare.py report: needle and bark colours by percentile, painting, PB003 and PB004, and the spread over the four test transforms",
    "renders/pb004_frame_layout.json": "scale, size, every tree's pivot pixel and crown box in each frame, the four test transforms, the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The other frames of render_pine_pb004.py are inside the
# three sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_warm_native": ("essential: PB003 (left) and PB004 (right) unscaled in the native projection (39.8 degrees down), colour, approximate warm light", (1000, 560)),
    "pair_clay_native": ("essential: the same in clay", (1000, 560)),
    "pair_warm_comp": ("essential: alternate view (35.7 degrees down, yaw 12), colour, approximate warm light", (1000, 560)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 560)),
    "pair_color_native": ("native projection, colour, neutral light", (1000, 560)),
    "mask_native": ("the native pair as black shapes", (1000, 560)),
    "pair_warm_d9_y45": ("the pair 9 degrees down, yaw +45, approximate warm light", (1000, 560)),
    "pair_clay_d9_y45": ("the same, clay", (1000, 560)),
    "pair_warm_d9_y-45": ("the pair 9 degrees down, yaw -45, approximate warm light", (1000, 560)),
    "pair_clay_d9_y-45": ("the same, clay", (1000, 560)),
    "pair_warm_d19_y45": ("the pair 19 degrees down, yaw +45, approximate warm light", (1000, 560)),
    "pair_clay_d19_y45": ("the same, clay", (1000, 560)),
    "pair_warm_d19_y-45": ("the pair 19 degrees down, yaw -45, approximate warm light", (1000, 560)),
    "pair_clay_d19_y-45": ("the same, clay", (1000, 560)),
    "close_warm_pb004_front": ("close up, 225 px per metre: PB004 from the native direction, approximate warm light", (640, 720)),
    "close_clay_pb004_front": ("the same, clay", (640, 720)),
    "close_warm_pb004_back": ("close up: PB004 from the other side (yaw 180), approximate warm light", (640, 720)),
    "close_clay_pb004_back": ("the same, clay", (640, 720)),
    "under_warm_pb004_y45": ("PB004 from 9 degrees down at yaw 45, 225 px per metre: the undersides, approximate warm light", (760, 760)),
    "under_clay_pb004_y45": ("the same, clay", (760, 760)),
    "under_warm_pb004_y225": ("PB004 from 9 degrees down at yaw 225, approximate warm light", (760, 760)),
    "under_clay_pb004_y225": ("the same, clay", (760, 760)),
    "tpair_warm_t1_d9_y45": ("PB003 (left) and PB004 (right) at test transform t1 from Codex's t1 view (9 degrees down, yaw +45), approximate warm light", (1000, 560)),
    "tpair_clay_t1_d9_y45": ("the same, clay", (1000, 560)),
    "tpair_warm_t2_comp": ("the pair at t2 from the comp view (35.7 degrees down, yaw 12), where PB003's core showed most, approximate warm light", (1000, 560)),
    "tpair_clay_t2_comp": ("the same, clay", (1000, 560)),
    "tpair_warm_t3_native": ("the pair at t3 in the native projection, approximate warm light", (1000, 560)),
    "tpair_clay_t3_native": ("the same, clay", (1000, 560)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_pine_pb004.py": "builder: writes the .blend and the build info",
    "export_glb_no_tangents.py": "one-thread GLB export of the saved .blend, without tangents",
    "verify_prop_no_tangents.py": "re-import verifier (the shared one, less its demand for tangents)",
    "check_pb004.py": "PB004's own check, with PP003's GLB (palette), PP001's GLB (rings), PB003's GLB (same trunk, sprays, shelves) and core_pb004.json as comparisons",
    "core_pb004.py": "the visible core and the gaps at the four test transforms, case by case, for PB003 and PB004",
    "render_pine_pb004.py": "all frames",
    "pb004_colour_compare.py": "colour percentiles of the painted pine and of the native frames",
    "pb004_sheet.py": "the six sheets",
    "pb004_manifest.py": "this script",
}
SELF = ("pine_pb004_material_manifest.json", "pb004_manifest.json")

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

raw = open(os.path.join(D, "pine_pb004.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("pine_pb004_build_info.json"), load("verify_pb004.json"), load("check_pb004.json")
cc, lay = load("colour_compare_pb004.json"), load("renders/pb004_frame_layout.json")
cj = load("core_pb004.json")
for name, rep in (("verify_pb004.json", ver), ("check_pb004.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
if chk["rules"]["colours"].get("detail", {}).get("build_info") != "pine_pb004_build_info.json":
    fails.append("check_pb004.json was made without the build info")
beside = {}
for key, folder in (("pp003", "pine_pp003"), ("pp001", "pine_pp001"), ("pb003", "pine_pb003")):
    p = os.path.join(D, "..", folder, folder + ".glb")
    beside[key] = sha(p) if os.path.isfile(p) else None
if chk.get("palette_compared_with") != "pine_pp003.glb" or chk.get("palette_compared_with_sha256") != beside["pp003"]:
    fails.append("check_pb004.json compared the palette with another GLB than ../pine_pp003/pine_pp003.glb")
if chk.get("rings_compared_with") != "pine_pp001.glb" or chk.get("rings_compared_with_sha256") != beside["pp001"]:
    fails.append("check_pb004.json compared the rings with another GLB than ../pine_pp001/pine_pp001.glb")
if chk.get("revised_tree") != "pine_pb003.glb" or chk.get("revised_tree_sha256") != beside["pb003"]:
    fails.append("check_pb004.json compared the tree with another GLB than ../pine_pb003/pine_pb003.glb")
for name, rep in (("renders/pb004_frame_layout.json", lay), ("colour_compare_pb004.json", cc)):
    if rep.get("glb_sha256", {}).get("pb004") != glb_sha:
        fails.append("%s is of another GLB" % name)
    if rep.get("glb_sha256", {}).get("pb003") != beside["pb003"]:
        fails.append("%s used another PB003" % name)
if cj["trees"]["pb004"]["sha256"] != glb_sha or cj["trees"]["pb003"]["sha256"] != beside["pb003"]:
    fails.append("core_pb004.json is not of the delivered GLB and ../pine_pb003/pine_pb003.glb")
if chk.get("core_measures") != "core_pb004.json" or chk.get("core_measures_sha256") != sha(os.path.join(D, "core_pb004.json")):
    fails.append("check_pb004.json ruled on another core_pb004.json")
if cc.get("samples") != lay.get("samples"):
    fails.append("the colour comparison and the frame layout are of different render runs")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV005_Pine_PB004_Trunk"), tri.get("ENV005_Pine_PB004_Crown")) != (info["trunk_tris"], info["crown_tris"]):
    fails.append("pine_pb004_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["crown_tris"], tri))
if info.get("silhouette_only"):
    fails.append("the build info is of a silhouette trial")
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
R = chk["rules"]
col = R["colours"]["detail"]
material_manifest = {
    "asset": "pine_pb004.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "PB004: the framing pine for the four PP001 positions, to Codex's dispatch at 7c3f0d5. PB003's "
                "boughs, sprays (from the same random draws), tuft, core, trunk, palette and materials; the upper "
                "sprays start at the leader; 44 interior sprays under the first four tiers cover the core between the "
                "boughs; every spray ends in 3 to 5 soft tips of unequal length, one leading and hanging; rims a "
                "little higher and fewer tips turned up. PB003 and every other asset stay as they are.",
    "editable_source": {"file": "pine_pb004.blend", "sha256": sha(os.path.join(D, "pine_pb004.blend")),
                        "note": "exported on one thread with ../scripts/export_glb_no_tangents.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "tangents": "none in the file; the materials have no normal map.",
    "builder": {"script": "../scripts/build_pine_pb004.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "fans": info["fan_tris"], "sprays": info["spray_tris"],
                        "tuft": info["tuft_tris"], "interior_sprays": info["interior_tris"], "core_and_leader": info["sleeve_tris"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground on the trunk's axis, as PP001's and PP003's; identity root; glTF +Y up; metres. The "
             "paint has no side, so the tree may be turned to any yaw.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "wood_and_foliage": "two meshes with one opaque material each, so that the crown can be faded or cut on its own",
    "test_transforms": lay["test_transforms"],
    "trunk": {"profile_m": info["trunk"]["profile_m"], "sides": info["trunk"]["sides"],
              "lean_m_per_m": info["trunk"]["lean_m_per_m"], "ridges_at_the_foot": len(info["trunk"]["ridges"]),
              "collider_radius_m": info["collider_radius_m"], "measured_cuts": R["trunk"]["detail"]["cuts"],
              "collider": R["collider"]["detail"]},
    "axes_read_from_the_file": R["axes"]["detail"],
    "vectors_read_from_the_file": R["vectors"]["detail"],
    "kept_from_pp003_and_pb003": R["same"]["detail"],
    "core_cover": R["core_cover"]["detail"],
    "size": R["size"]["detail"],
    "shells": R["shells"]["detail"],
    "paint_has_no_side": R["no_side"]["detail"],
    "occlusion": R["occlusion"]["detail"],
    "top_to_bottom": R["top_down"]["detail"],
    "tuft_measured": R["tuft"]["detail"],
    "sprays_measured": R["sprays"]["detail"],
    "no_shelves_measured": R["no_shelves"]["detail"],
    "no_rings": R["no_rings"]["detail"],
    "all_sides_native_projection": R["all_sides"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "reported_not_ruled": chk["reported"],
    "crown": {"fans": info["fan_count"], "boughs": info["boughs"], "sprays": info["sprays"], "tuft_fans": info["tuft_fans"],
              "sprays_per_tier": info["sprays_per_tier"], "sprays_per_row": info["sprays_per_row"],
              "sprays_by_tips": info["sprays_by_tips"], "sprays_turned_up": info["sprays_turned_up"],
              "interior_sprays": info["interior_sprays"], "interior_plan": info["interior_plan"], "tuck": info["tuck"],
              "tips_plan": info["tips_plan"],
              "spray_plan": info["spray_plan"], "bough_lines": info["bough_lines"], "hooks": info["hooks"],
              "tuft": info["tuft"], "tuft_pitch_deg": info["tuft_pitch_deg"], "tuft_lobe_splay_deg": info["tuft_lobe_splay_deg"],
              "tuft_grid_share": info["tuft_grid_share"], "loose_m": info["loose_m"], "lobes": info["lobes"],
              "tiers": info["tiers"], "lifted_boughs": info["breakers"], "grid_m": info["grid_m"], "fan_rows": info["fans"],
              "core": info["core"], "sleeve_m": info["sleeve_m"],
              "leader_profile_m": info["leader_profile_m"], "lowest_m": info["crown_lowest_m"], "size_m": info["crown_size_m"]},
    "materials": {
        "pine_pb004_bark": {"parts": ["ENV005_Pine_PB004_Trunk (one lathe: the foot's bell, the column, the stem inside the crown)"],
                            "gltf": mats["pine_pb004_bark"], "blender": {"roughness": 0.86, "specular": 0.15},
                            "source_srgb": info["bark"]["colours"], "image_mean_srgb": col["bark_mean"],
                            "paint": "warm dark brown with a soft grain along the trunk, earthier at the ground and "
                                     "darker up the stem. No light, shadow or ambient occlusion painted in.",
                            "uv": {"tiles_round_the_trunk": info["bark"]["u_repeats"],
                                   "metres_of_trunk_the_image_spans": info["bark"]["v_span_m"]}},
        "pine_pb004_foliage": {"parts": ["ENV005_Pine_PB004_Crown (%d sprays, %d tuft fans, the core and the leader in one mesh)" % (info["sprays"], info["tuft_fans"])],
                               "gltf": mats["pine_pb004_foliage"], "blender": {"roughness": 0.80, "specular": 0.25},
                               "palette_cool_row_srgb": info["palette_cool"], "palette_warm_row_srgb": info["palette_warm"],
                               "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                               "light_parameters": info["light"],
                               "paint": "one 32 by 8 palette image, PP003's. A vertex's place in it is its authored "
                                        "light: value along the image, warmth across it. Both come from rays cast "
                                        "against the tree itself (open surroundings, open sky all round, the "
                                        "zenith), from the place along the bough and from the height, and are smoothed "
                                        "over the mesh; a spray's tips take PB002's finger paint. Interior sprays take "
                                        "the plain paint and are left out of the rays, so they cast no shade on the "
                                        "rest. No key light and no side. No image detail: the sprays and tips carry "
                                        "the detail."}},
    "colour_encoding": "the images hold sRGB values as authored; check rule colours compares every palette texel "
                       "of the GLB with the builder's record.",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script. No third-party mesh, texture, "
                  "scan, generator output or purchased asset is in the file. The approved reference was looked "
                  "at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_pb004.json": ver["result"], "check_pb004.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "pine_pb004_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "pb004_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "pine_pb004_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-005 pine PB004", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "pb004_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
