"""ENV-003 OP002 manifests (Fable). Run from the repo root when the packet is complete:

  python3 op002_manifest.py <oak_op002 dir>

Writes two files into <dir>:
  oak_op002_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  op002_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report is of another GLB than the one delivered, if
the build info does not describe the delivered GLB (triangle counts), if a frame has an unexpected size, if the
silhouette study is of another build, or if the coverage pass shows more bare core than CORE_MAX in any view.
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
    "oak_op002.glb": "the asset: glTF binary, textures embedded",
    "oak_op002.blend": "editable source as the builder saved it",
    "oak_op002_build_info.json": "the builder's own counts, parameters and the colours it wrote",
    "manifest_op002.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_op002.json": "verify_prop.py report on the re-imported GLB",
    "check_op002.json": "check_op002.py report on the re-imported GLB: clearance, native envelope, colours and more",
    "oak_op002_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OP002_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "op002_sheet_views.png": "comparison sheet: reference beside OP002 in the native, composition and low views, clay and colour",
    "op002_sheet_compare.png": "OP001 beside OP002 under one camera: native projection (colour, warm, clay) and low view",
    "op002_sheet_clearance.png": "clearance frames with the check figure, the bark with a UV checker, the bark image, the reference trunk",
    "colour_compare_op002.json": "op002_colour_compare.py report: leaf and bark colours by percentile, reference and native frames",
    "silhouette/oak_op002_silhouette.glb": "the silhouette study: the crown's lobes at full radius and the wood",
    "silhouette/oak_op002_silhouette_build_info.json": "every lobe and the wood's skeleton in numbers",
    "renders/op002_frame_layout.json": "where the trees and the stand-ins stand in each of the 18 frames, and the samples",
    "coverage/op002_cover.json": "birch_cover_pass.py report: leaf, core, wood and see-through pixels in three views",
    "coverage/op002_cover_front.png": "ID map, front view: leaves green, bare core magenta, see-through red, wood brown",
    "coverage/op002_cover_ref.png": "ID map, 42 degrees down",
    "coverage/op002_cover_alt.png": "ID map, alternate view",
}
CORE_MAX = 0.06   # bare core as a share of visible foliage, per view; the limit of B005 and OP001
# The packet holds the frames a review needs on their own. The other eleven frames of render_oak_op002.py
# (composition view, warm low, silhouette, OP001 pairs and bark frames) are inside the three sheets and are not
# stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "scene_color_native": ("essential: native projection (39.8 degrees down), colour, neutral light", (900, 600)),
    "scene_clay_native": ("essential: native projection, clay", (900, 600)),
    "scene_color_low": ("essential: alternate view (10 degrees down), colour, neutral light", (900, 600)),
    "scene_clay_low": ("essential: alternate view, clay", (900, 600)),
    "scene_warm_native": ("native projection, colour, approximate warm light", (900, 600)),
    "clear_front": ("clearance: level camera from the front, check figures at contact right and left", (900, 660)),
    "clear_side": ("clearance: level camera from the side, check figures at contact back and front", (900, 660)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_oak_op002.py": "builder: writes the .blend and the build info",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_op002.py": "OP002's own check",
    "birch_cover_pass.py": "coverage pass (the script that measured the birches and OP001)",
    "render_oak_op002.py": "all frames",
    "op002_sheet.py": "the three sheets",
    "op002_colour_compare.py": "colour percentiles of the reference's oak and of OP002's native frames",
    "embedded_colours.py": "prints the colours an embedded image holds (the encoding evidence in the notes)",
    "op002_manifest.py": "this script",
}
SELF = ("oak_op002_material_manifest.json", "op002_manifest.json")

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

raw = open(os.path.join(D, "oak_op002.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("oak_op002_build_info.json"), load("verify_op002.json"), load("check_op002.json")
cov = load("coverage/op002_cover.json")
sil = load("silhouette/oak_op002_silhouette_build_info.json")
for view, row in cov["views"].items():
    if row["core_share"] > CORE_MAX:
        fails.append("coverage %s: bare core is %.3f of visible foliage, over %.2f" % (view, row["core_share"], CORE_MAX))
if cov.get("glb") != "oak_op002.glb":
    fails.append("coverage/op002_cover.json is a report of %s" % cov.get("glb"))
# Every leaf is one island of the foliage mesh, and so is every piece of a lobe core (its neighbours can cut a core
# into pieces). The coverage pass counts an island of 30 triangles or more as core and a smaller one as leaf; the
# builder counts the same two classes, so the counts tie the coverage report to this build.
want_isl = (info["leaves"] + info["core_pieces_under_30_tris"], info["core_pieces_30_tris_or_more"])
if (cov["foliage"]["leaf_islands"], cov["foliage"]["core_islands"]) != want_isl:
    fails.append("coverage/op002_cover.json counts %d small and %d large islands; the build has %d leaves, %d small "
                 "and %d large core pieces" % (cov["foliage"]["leaf_islands"], cov["foliage"]["core_islands"],
                                               info["leaves"], info["core_pieces_under_30_tris"],
                                               info["core_pieces_30_tris_or_more"]))
for name, rep in (("verify_op002.json", ver), ("check_op002.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OP002_Trunk"), tri.get("ENV003_Oak_OP002_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_op002_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["foliage_tris"], tri))
if not sil.get("silhouette_only") or sil.get("seed") != info["seed"] or len(sil.get("lobe_list", [])) != info["lobes"]:
    fails.append("the silhouette study is not of this build (seed or lobe count differs)")
if sil.get("look") != info.get("look") or sil.get("palette_stops") != info.get("palette_stops"):
    fails.append("the silhouette study is not of this build (parameters differ)")
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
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
                       "doubleSided": m.get("doubleSided", False),
                       "normalTexture": None, "occlusionTexture": None, "emissive": None,
                       "extensions": m.get("extensions", {})}
R = chk["rules"]
col = R["colours"]["detail"]
material_manifest = {
    "asset": "oak_op002.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OP002: the interactive hero oak left of the tent, second version, after Codex's native review of "
                "OP001 at e72c8a4. New geometry, bark image, UVs and crown. OP001, O008 and BK001 stay as they are.",
    "editable_source": {"file": "oak_op002.blend", "sha256": sha(os.path.join(D, "oak_op002.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_op002.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground under the trunk's foot; identity root; glTF +Y up; front towards Godot +Z; metres. "
             "The crown reaches further to the left (-X) than to the right (see bounds), away from the tent.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "trunk": {"fork_height_m": info["fork_height_m"], "limbs": info["limbs"],
              "measured_width_at_0_45_m": R["trunk"]["detail"]["width_at_knee_m"],
              "op001_width_at_0_45_m": R["trunk"]["detail"]["op001_width_at_knee_m"],
              "measured_slices": R["trunk"]["detail"]["slices"],
              "player_collision_cylinder_across_m": R["trunk"]["detail"]["player_collision_cylinder_across_m"],
              "roots": R["roots"]["detail"], "fork": R["fork"]["detail"],
              "wood_collapse_ratio": info["wood_collapse_ratio"]},
    "clearance": R["clearance"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "tent_gap_native_projection": R["tent_gap"]["detail"],
    "wood_seen_native_projection": R["wood_seen"]["detail"],
    "reported_not_ruled": chk["reported"],
    "crown": {"masses": info["masses"], "lobes": info["lobes"], "main_branches": info["main_branches"],
              "twigs": info["twigs"], "leaves": info["leaves"], "sprays": info["sprays"],
              "fill_leaves": info["fill_leaves"],
              "coverage": {"script": "../scripts/birch_cover_pass.py", "views": cov["views"],
                           "note": "core share = bare core pixels / (leaf + core pixels) in a flat ID render"},
              "leaf_triangles": info["leaf_tris"], "leaf_length_m": info["leaf_len_m"],
              "leaf_width_over_length": info["leaf_width_over_length"], "feather": info["feather"],
              "core_triangles": info["core_tris"], "core_depth": info["core_depth"]},
    "materials": {
        "oak_op002_bark": {"parts": ["ENV003_Oak_OP002_Trunk (trunk, six roots, three limbs, ten boughs, twigs)"],
                           "gltf": mats["oak_op002_bark"], "blender": {"roughness": 0.86, "specular": 0.22},
                           "source_srgb": info["bark"]["colours"], "image_mean_srgb": col["bark_mean"],
                           "paint": "warm brown with a soft grain along the wood, a little darker and earthier "
                                    "on the roots, calmer and gently darker at the two forks. No light, shadow "
                                    "or ambient occlusion painted in.",
                           "uv": {"tiles_round_a_ring": info["bark"]["u_repeats"],
                                  "metres_of_wood_the_image_spans": info["bark"]["v_span_m"],
                                  "longest_path_of_wood_m": info["bark"]["longest_path_m"],
                                  "measured": R["bark_uv"]["detail"]}},
        "oak_op002_foliage": {"parts": ["ENV003_Oak_OP002_Foliage (leaves and lobe cores in one mesh)"],
                              "gltf": mats["oak_op002_foliage"], "blender": {"roughness": 0.72, "specular": 0.32},
                              "palette_stops_srgb": info["palette_stops"],
                              "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                              "light_parameters": info["look"],
                              "paint": "one 16 by 8 palette image. A leaf's column is its authored light: its "
                                       "height on its cluster and on its puff, a small share for facing, the "
                                       "crown's rise towards the top and the left, its cluster's offset, and a "
                                       "darkening where it is tucked between puffs. This is authored shade and "
                                       "assumes the tree stands as delivered, front towards Godot +Z.",
                              "normals": "custom: each leaf vertex leans %.2f towards its form's normal, which is "
                                         "the puff's normal with %.2f of the cluster's"
                                         % (info["look"]["normal_lobe"], info["look"]["normal_mass"])}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours, kept from OP001).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script. No third-party mesh, texture, "
                  "scan, generator output or purchased asset is in the file. The approved reference was looked "
                  "at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_op002.json": ver["result"], "check_op002.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "oak_op002_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "op002_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_op002_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OP002", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "op002_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
