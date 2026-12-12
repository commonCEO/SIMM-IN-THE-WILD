"""ENV-003 OP001 manifests (Fable). Run from the repo root when the packet is complete:

  python3 op001_manifest.py <oak_op001 dir>

Writes two files into <dir>:
  oak_op001_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  op001_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report is of another GLB than the one delivered, if
the build info does not describe the delivered GLB (triangle counts), if a frame has an unexpected size, or if the
coverage pass shows more bare core than CORE_MAX in any view.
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
    "oak_op001.glb": "the asset: glTF binary, textures embedded",
    "oak_op001.blend": "editable source as the builder saved it",
    "oak_op001_build_info.json": "the builder's own counts, parameters and the colours it wrote",
    "manifest_op001.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_op001.json": "verify_prop.py report on the re-imported GLB",
    "check_op001.json": "check_op001.py report on the re-imported GLB",
    "oak_op001_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OP001_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "op001_sheet_views.png": "comparison sheet: reference beside OP001 in both review views, clay and colour",
    "op001_sheet_gameplay.png": "silhouette study and gameplay size: reference, stand-ins, the BK001 baseline",
    "op001_sheet_bark.png": "bark: reference trunk, delivered bark, UV checker, bark image",
    "colour_compare_op001.json": "op001_colour_compare.py report: leaf and bark colours by percentile, reference and frames",
    "silhouette/oak_op001_silhouette.glb": "the silhouette study: the crown's lobes at full radius and the wood",
    "silhouette/oak_op001_silhouette_build_info.json": "every lobe and the wood's skeleton in numbers",
    "renders/op001_frame_layout.json": "where the tree, the stand-ins and BK001 stand in each of the 19 frames, and the samples",
    "coverage/op001_cover.json": "birch_cover_pass.py report: leaf, core, wood and see-through pixels in three views",
    "coverage/op001_cover_front.png": "ID map, front view: leaves green, bare core magenta, see-through red, wood brown",
    "coverage/op001_cover_ref.png": "ID map, 42 degrees down",
    "coverage/op001_cover_alt.png": "ID map, alternate view",
}
CORE_MAX = 0.06   # bare core as a share of visible foliage, per view; B005's limit. This build measures 0.038 to 0.052
# The packet holds the five frames a review needs on their own. The other fourteen frames of render_oak_op001.py
# (warm low, rear, silhouette, slot, baseline pair and bark frames) are inside the three sheets and are not stored
# a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "op001_color_close": "essential: reference view (35.7 degrees down), colour, neutral light",
    "op001_clay_close": "essential: reference view, clay",
    "op001_color_low": "essential: alternate view (10 degrees down), colour, neutral light",
    "op001_clay_low": "essential: alternate view, clay",
    "op001_warm_close": "reference view, colour, approximate warm light",
}
PARTS.update({"renders/%s.png" % k: v for k, v in FRAMES.items()})
SCRIPTS = {
    "build_oak_op001.py": "builder: writes the .blend and the build info",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_op001.py": "OP001's own check",
    "birch_cover_pass.py": "coverage pass (the script that measured the birches)",
    "render_oak_op001.py": "all frames",
    "op001_sheet.py": "the three sheets",
    "op001_colour_compare.py": "colour percentiles of the reference's oak and of OP001's close frames",
    "embedded_colours.py": "prints the colours an embedded image holds (the encoding evidence in the notes)",
    "op001_manifest.py": "this script",
}
SELF = ("oak_op001_material_manifest.json", "op001_manifest.json")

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

raw = open(os.path.join(D, "oak_op001.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("oak_op001_build_info.json"), load("verify_op001.json"), load("check_op001.json")
cov = load("coverage/op001_cover.json")
sil = load("silhouette/oak_op001_silhouette_build_info.json")
for view, row in cov["views"].items():
    if row["core_share"] > CORE_MAX:
        fails.append("coverage %s: bare core is %.3f of visible foliage, over %.2f" % (view, row["core_share"], CORE_MAX))
# every leaf and every lobe core is one island of the foliage mesh (a core cut down to under 30 triangles by its
# neighbours is counted with the leaves), so the two counts tie the coverage report to this build
if cov["foliage"]["leaf_islands"] + cov["foliage"]["core_islands"] != info["leaves"] + info["lobes"]:
    fails.append("coverage/op001_cover.json counts %d islands; the build has %d leaves and %d lobe cores"
                 % (cov["foliage"]["leaf_islands"] + cov["foliage"]["core_islands"], info["leaves"], info["lobes"]))
for name, rep in (("verify_op001.json", ver), ("check_op001.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OP001_Trunk"), tri.get("ENV003_Oak_OP001_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_op001_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["foliage_tris"], tri))
if not sil.get("silhouette_only") or sil.get("seed") != info["seed"] or len(sil.get("lobe_list", [])) != info["lobes"]:
    fails.append("the silhouette study is not of this build (seed or lobe count differs)")
for n, im in ((n, Image.open(os.path.join(D, n))) for n in PARTS if n.endswith(".png")):
    if n.startswith("renders/") and im.size != (900, 760):
        fails.append("%s has size %s" % (n, im.size))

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
    "asset": "oak_op001.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OP001: one purpose-made hero oak for the interactive slot left of the tent. New geometry, new "
                "bark image and UVs, new crown. O008 and BK001 stay as they are.",
    "editable_source": {"file": "oak_op001.blend", "sha256": sha(os.path.join(D, "oak_op001.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_op001.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground under the trunk's axis; identity root; glTF +Y up; front towards Godot +Z; metres. "
             "The crown reaches further to the right (+X) than to the left (see bounds).",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "trunk": {"skin_radius_at_knee_m": info["trunk_skin_radius_knee_m"],
              "measured_width_at_0_45_m": R["trunk"]["detail"]["width_at_knee_m"],
              "measured_slices": R["trunk"]["detail"]["slices"],
              "player_collision_cylinder_across_m": R["trunk"]["detail"]["player_collision_cylinder_across_m"],
              "roots": R["roots"]["detail"], "fork": R["fork"]["detail"],
              "wood_collapse_ratio": info["wood_collapse_ratio"]},
    "envelope_close_view": R["envelope"]["detail"],
    "wood_seen": R["wood_seen"]["detail"],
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
        "oak_op001_bark": {"parts": ["ENV003_Oak_OP001_Trunk (trunk, six roots, three limbs, nine boughs, twigs)"],
                           "gltf": mats["oak_op001_bark"], "blender": {"roughness": 0.86, "specular": 0.22},
                           "source_srgb": info["bark"]["colours"], "image_mean_srgb": col["bark_mean"],
                           "paint": "warm brown with a soft grain along the wood, a little darker and earthier "
                                    "on the roots and gently darker at the two forks. No light, shadow or "
                                    "ambient occlusion painted in.",
                           "uv": {"tiles_round_a_ring": info["bark"]["u_repeats"],
                                  "metres_of_wood_the_image_spans": info["bark"]["v_span_m"],
                                  "longest_path_of_wood_m": info["bark"]["longest_path_m"],
                                  "measured": R["bark_uv"]["detail"]}},
        "oak_op001_foliage": {"parts": ["ENV003_Oak_OP001_Foliage (leaves and lobe cores in one mesh)"],
                              "gltf": mats["oak_op001_foliage"], "blender": {"roughness": 0.72, "specular": 0.32},
                              "palette_stops_srgb": info["palette_stops"],
                              "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                              "paint": "one 16 by 8 palette image. A leaf's column is its authored light: its "
                                       "height on its puff and on its cluster, a small share for facing, and its "
                                       "cluster's offset (the two inner masses and the clusters away from the "
                                       "native sun are darker). This is authored shade and assumes the tree "
                                       "stands as delivered, front towards Godot +Z.",
                              "normals": "custom: each leaf vertex leans 0.62 towards its puff's normal"}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours). The palette-built packets "
                       "before this one wrote linear values into sRGB images; see OP001_NOTES.md.",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script. No third-party mesh, texture, "
                  "scan, generator output or purchased asset is in the file. The approved reference was looked "
                  "at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_op001.json": ver["result"], "check_op001.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "oak_op001_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "op001_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_op001_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OP001", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "op001_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
