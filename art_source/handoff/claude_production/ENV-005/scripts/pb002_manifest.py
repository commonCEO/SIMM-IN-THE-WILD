"""ENV-005 PB002 manifests (Fable). Run from the repo root when the packet is complete:

  python3 pb002_manifest.py <pine_pb002 dir>

Writes two files into <dir>:
  pine_pb002_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                     the build info or the reports
  pb002_manifest.json                every named part of the packet with its role, size and sha256, and the
                                     scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report, the colour comparison or the frames are of
another GLB than the one delivered, if the check compared it with another PP003, PP001 or PB001 than the ones that
stand beside this packet, if the frames or the colour comparison used another PB001, if the colour comparison and
the frames are of different render runs, if the build info does not describe the delivered GLB (triangle counts)
or is of a silhouette trial, if the GLB carries tangents, or if a frame has an unexpected size or is not in the
frame layout. pb001_manifest.py with PB001 as the comparison in place of PP001, the fingers rule and the frames
of this packet.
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
    "pine_pb002.glb": "the asset: glTF binary, textures embedded, no tangents",
    "pine_pb002.blend": "editable source as the builder saved it",
    "pine_pb002_build_info.json": "the builder's own counts, parameters, every fan and finger in numbers and the colours it wrote",
    "manifest_pb002.json": "input of verify_prop_no_tangents.py: root, parts, materials, triangle limit",
    "verify_pb002.json": "verify_prop_no_tangents.py report on the re-imported GLB",
    "check_pb002.json": "check_pb002.py report on the GLB with PP003's, PP001's and PB001's GLBs beside it: parts, budget, axes, vectors, same, size, trunk, collider, shells, colours, no_side, occlusion, top_down, tuft, slim_ends, fingers, no_rings, all_sides, envelope",
    "pine_pb002_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "PB002_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "pb002_sheet_compare.png": "comparison sheet: PB001 and PB002 at the four test transforms in warm light, neutral light, clay and as black shapes; the unscaled pair in the native projection and the low view; the painted pine",
    "pb002_sheet_detail.png": "close up at 225 px per metre: PB002 and PB001 at the four test transforms in warm light, both in clay at the second, PB002 in neutral light; the top beside the painted top",
    "colour_compare_pb002.json": "pb002_colour_compare.py report: needle and bark colours by percentile, painting, PB001 and PB002, and the spread over the four test transforms",
    "renders/pb002_frame_layout.json": "scale, size, every tree's pivot pixel and crown box in each frame, the four test transforms, the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The other frames of render_pine_pb002.py are inside the
# two sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: PB001 and PB002 unscaled in the native projection (39.8 degrees down), colour, neutral light", (1000, 560)),
    "pair_clay_native": ("essential: the same in clay", (1000, 560)),
    "pair_color_low": ("essential: alternate view (10 degrees down), colour, neutral light", (1000, 560)),
    "pair_clay_low": ("essential: alternate view, clay", (1000, 560)),
    "pair_warm_native": ("native projection, colour, approximate warm light", (1000, 560)),
    "four_warm_pb002": ("PB002 at the four test transforms, native projection, 112.5 px per metre, approximate warm light", (1380, 480)),
    "four_color_pb002": ("the same, neutral light", (1380, 480)),
    "four_clay_pb002": ("the same, clay", (1380, 480)),
    "four_warm_pb001": ("PB001 at the four test transforms under the same camera and light, approximate warm light", (1380, 480)),
    "four_color_pb001": ("the same, neutral light", (1380, 480)),
    "four_clay_pb001": ("the same, clay", (1380, 480)),
    "mask_four_pb002": ("PB002 at the four test transforms as black shapes at gameplay size", (1380, 480)),
    "mask_four_pb001": ("PB001 the same", (1380, 480)),
    "close_warm_t2": ("close up, 225 px per metre: PB002 at the second test transform (yaw 2.77), approximate warm light", (640, 720)),
    "close_color_t2": ("the same, neutral light", (640, 720)),
    "close_clay_t2": ("the same, clay", (640, 720)),
    "close_warm_pb001_t2": ("close up: PB001 at the second test transform, approximate warm light", (640, 720)),
    "close_clay_pb001_t2": ("the same, clay", (640, 720)),
    "close_warm_t1": ("close up: PB002 at the first test transform, approximate warm light", (640, 720)),
    "close_clay_t1": ("the same, clay", (640, 720)),
    "top_warm_pb002": ("PB002's top at 600 px per metre, approximate warm light", (560, 520)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_pine_pb002.py": "builder: writes the .blend and the build info",
    "export_glb_no_tangents.py": "one-thread GLB export of the saved .blend, without tangents",
    "verify_prop_no_tangents.py": "re-import verifier (the shared one, less its demand for tangents)",
    "check_pb002.py": "PB002's own check, with PP003's GLB (palette), PP001's GLB (rings) and PB001's GLB (fingers) as comparisons",
    "render_pine_pb002.py": "all frames",
    "pb002_colour_compare.py": "colour percentiles of the painted pine and of the native frames",
    "pb002_sheet.py": "the two sheets",
    "pb002_manifest.py": "this script",
}
SELF = ("pine_pb002_material_manifest.json", "pb002_manifest.json")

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

raw = open(os.path.join(D, "pine_pb002.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("pine_pb002_build_info.json"), load("verify_pb002.json"), load("check_pb002.json")
cc, lay = load("colour_compare_pb002.json"), load("renders/pb002_frame_layout.json")
for name, rep in (("verify_pb002.json", ver), ("check_pb002.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
if chk["rules"]["colours"].get("detail", {}).get("build_info") != "pine_pb002_build_info.json":
    fails.append("check_pb002.json was made without the build info")
beside = {}
for key, folder in (("pp003", "pine_pp003"), ("pp001", "pine_pp001"), ("pb001", "pine_pb001")):
    p = os.path.join(D, "..", folder, folder + ".glb")
    beside[key] = sha(p) if os.path.isfile(p) else None
if chk.get("palette_compared_with") != "pine_pp003.glb" or chk.get("palette_compared_with_sha256") != beside["pp003"]:
    fails.append("check_pb002.json compared the palette with another GLB than ../pine_pp003/pine_pp003.glb")
if chk.get("rings_compared_with") != "pine_pp001.glb" or chk.get("rings_compared_with_sha256") != beside["pp001"]:
    fails.append("check_pb002.json compared the rings with another GLB than ../pine_pp001/pine_pp001.glb")
if chk.get("fingers_compared_with") != "pine_pb001.glb" or chk.get("fingers_compared_with_sha256") != beside["pb001"]:
    fails.append("check_pb002.json compared the fingers with another GLB than ../pine_pb001/pine_pb001.glb")
for name, rep in (("renders/pb002_frame_layout.json", lay), ("colour_compare_pb002.json", cc)):
    if rep.get("glb_sha256", {}).get("pb002") != glb_sha:
        fails.append("%s is of another GLB" % name)
    if rep.get("glb_sha256", {}).get("pb001") != beside["pb001"]:
        fails.append("%s used another PB001" % name)
if cc.get("samples") != lay.get("samples"):
    fails.append("the colour comparison and the frame layout are of different render runs")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV005_Pine_PB002_Trunk"), tri.get("ENV005_Pine_PB002_Crown")) != (info["trunk_tris"], info["crown_tris"]):
    fails.append("pine_pb002_build_info.json counts %d and %d triangles; the GLB has %s"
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
    "asset": "pine_pb002.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "PB002: the framing pine for the four PP001 positions, to Codex's dispatch at aba0d66. PB001's five "
                "tiers, tuft, low boughs, trunk, palette and materials; the broad fans end in the comb study's separate "
                "fingers, now tapered, rounded, unequal in length and unevenly spaced; the seven slim ends narrowed. "
                "PB001, the comb study, PP001, PP002, PP003, PA001 and every other asset stay as they are.",
    "editable_source": {"file": "pine_pb002.blend", "sha256": sha(os.path.join(D, "pine_pb002.blend")),
                        "note": "exported on one thread with ../scripts/export_glb_no_tangents.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "tangents": "none in the file; the materials have no normal map.",
    "builder": {"script": "../scripts/build_pine_pb002.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "fans": info["fan_tris"], "liners": info["liner_tris"],
                        "sleeve_and_leader": info["sleeve_tris"]},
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
    "kept_from_pp003": R["same"]["detail"],
    "size": R["size"]["detail"],
    "shells": R["shells"]["detail"],
    "paint_has_no_side": R["no_side"]["detail"],
    "occlusion": R["occlusion"]["detail"],
    "top_to_bottom": R["top_down"]["detail"],
    "tuft_measured": R["tuft"]["detail"],
    "slim_ends_measured": R["slim_ends"]["detail"],
    "fingers_measured": R["fingers"]["detail"],
    "no_rings": R["no_rings"]["detail"],
    "all_sides_native_projection": R["all_sides"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "reported_not_ruled": chk["reported"],
    "crown": {"fans": info["fan_count"], "boughs": info["boughs"], "palms": info["palms"], "spray_fans": info["spray_fans"],
              "slim_ends": info["slim_ends"], "tuft_fans": info["tuft_fans"], "boughs_as_sprays": info["boughs_as_sprays"],
              "spray": info["spray"], "slim_end": info["slim_end"], "fingers": info["fingers"], "hooks": info["hooks"], "tuft": info["tuft"],
              "tuft_pitch_deg": info["tuft_pitch_deg"], "tuft_lobe_splay_deg": info["tuft_lobe_splay_deg"],
              "tuft_grid_share": info["tuft_grid_share"], "palm_grid_factor": info["palm_grid_factor"],
              "loose_m": info["loose_m"], "lobes": info["lobes"], "tiers": info["tiers"], "lifted_fans": info["breakers"],
              "fan_shape": info["fan_shape"], "grid_m": info["grid_m"], "fan_rows": info["fans"],
              "liners": info["liners"], "sleeve_m": info["sleeve_m"], "leader_profile_m": info["leader_profile_m"],
              "lowest_m": info["crown_lowest_m"], "size_m": info["crown_size_m"]},
    "materials": {
        "pine_pb002_bark": {"parts": ["ENV005_Pine_PB002_Trunk (one lathe: the foot's bell, the column, the stem inside the crown)"],
                            "gltf": mats["pine_pb002_bark"], "blender": {"roughness": 0.86, "specular": 0.15},
                            "source_srgb": info["bark"]["colours"], "image_mean_srgb": col["bark_mean"],
                            "paint": "warm dark brown with a soft grain along the trunk, earthier at the ground and "
                                     "darker up the stem. No light, shadow or ambient occlusion painted in.",
                            "uv": {"tiles_round_the_trunk": info["bark"]["u_repeats"],
                                   "metres_of_trunk_the_image_spans": info["bark"]["v_span_m"]}},
        "pine_pb002_foliage": {"parts": ["ENV005_Pine_PB002_Crown (%d fans, five liners, the sleeve and the leader in one mesh)" % info["fan_count"]],
                               "gltf": mats["pine_pb002_foliage"], "blender": {"roughness": 0.80, "specular": 0.25},
                               "palette_cool_row_srgb": info["palette_cool"], "palette_warm_row_srgb": info["palette_warm"],
                               "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                               "light_parameters": info["light"],
                               "paint": "one 32 by 8 palette image, PP003's. A vertex's place in it is its authored "
                                        "light: value along the image, warmth across it. Both come from rays cast "
                                        "against the tree itself (open surroundings, open sky all round, the "
                                        "zenith), from the place along the fan and from the height, and are smoothed "
                                        "over the mesh. No key light and no side. No image detail: the form's ribs "
                                        "and lobes carry the detail."}},
    "colour_encoding": "the images hold sRGB values as authored; check rule colours compares every palette texel "
                       "of the GLB with the builder's record.",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script. No third-party mesh, texture, "
                  "scan, generator output or purchased asset is in the file. The approved reference was looked "
                  "at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_pb002.json": ver["result"], "check_pb002.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "pine_pb002_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "pb002_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "pine_pb002_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-005 pine PB002", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "pb002_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
