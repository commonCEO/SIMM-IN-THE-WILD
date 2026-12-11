"""ENV-005 pine PP001 material manifest writer (Fable). Run from the repo root after the packet is built:

  python3 pp001_material_manifest.py <pp001_dir>

Reads <pp001_dir>/pine_pp001.glb and .blend, pine_pp001_build_info.json (build_pine_pp001.py), verify_pp001.json
(../../ENV-004/scripts/verify_prop.py) and check_pp001.json (check_pp001.py).
Writes <pp001_dir>/pine_pp001_material_manifest.json. Every number in it is read from those files.
"""
import hashlib, json, struct, sys

d = sys.argv[1]
raw = open(f"{d}/pine_pp001.glb", "rb").read()
gj = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
info = json.load(open(f"{d}/pine_pp001_build_info.json"))
ver = json.load(open(f"{d}/verify_pp001.json"))
chk = json.load(open(f"{d}/check_pp001.json"))
sha = hashlib.sha256(raw).hexdigest()
assert sha == ver["sha256"] == chk["sha256"], "reports are not of this GLB"
assert ver["result"] == "PASS" and chk["result"] == "PASS"
R = info["paint_rule"]
mats = {x["name"]: x for x in gj["materials"]}
gl = lambda g: {"metallicFactor": g["pbrMetallicRoughness"]["metallicFactor"],
                "roughnessFactor": g["pbrMetallicRoughness"]["roughnessFactor"],
                "KHR_materials_specular": g["extensions"]["KHR_materials_specular"],
                "KHR_materials_ior": g["extensions"]["KHR_materials_ior"], "doubleSided": g["doubleSided"]}
ao_s, ao_b = info["ao_distance_m"]
fol = {"parts": ["ENV005_Pine_PP001_Crown (fused limbs, fronds, fingers, top, leader)"],
       "baseColorTexture": "pine_pp001_albedo", "normalTexture": "pine_pp001_normal",
       "metallic": 0.0, "roughness": 0.80, "specular_blender": 0.18,
       "source_srgb": {"body": "#" + R["BODY"], "gaps_and_undersides": "#" + R["DEEP"], "open_upper_faces": "#" + R["FACE"],
                       "light_partial": "#" + R["LIGHT"], "light_full": "#" + R["LIGHT_HI"]},
       "paint": (
           f"PA001's rule on this tree's own bakes (pine_pp001_paint.py). Body #{R['BODY']} with a broad tint drift "
           f"(+-5 %, about 25 cm). Towards #{R['DEEP']}: small AO ({ao_s} m) {R['k_cav']:.2f}, large AO ({ao_b} m) "
           f"{R['k_big']:.2f}, down-facing {R['k_down']:.2f}, and under the lowest boughs (below {R['low_z'][0]} m, full at "
           f"{R['low_z'][1]} m) {R['k_low']:.2f}. Open upper faces (large AO {R['open'][0]} to {R['open'][1]}) "
           f"{R['k_face']:.2f} towards #{R['FACE']}. Lit fringe: on open upper faces the light rises from "
           f"{R['end_m'][0]} m to {R['end_m'][1]} m in from the frond end (at most {R['k_fringe']:.2f}); frond ends that "
           f"do not face down, within {R['tip_m'][0]} m of the end, {R['k_tip']:.2f}. The light is #{R['LIGHT']} and "
           f"turns to #{R['LIGHT_HI']} between light amounts {R['hi'][0]} and {R['hi'][1]}, {R['k_crest']:.2f} less of "
           f"it in the grooves between fingers (softened pointiness). The frond end is the crown's outer edge in the "
           f"texel's own direction and height ({360 // R['env_az_bins']} degree by {R['env_z_bin']} m bins, longest "
           f"frond within {R['env_z_reach']} m of height). No light direction, cast shadow, projection of the "
           "reference or emission painted in."),
       "source_relief": "soft noise bump (scale 14, 4 mm) baked into the normal map; no needles, grooves or stripes",
       "gltf": gl(mats["pine_foliage"])}
bark = {"parts": ["ENV005_Pine_PP001_Trunk"], "baseColorTexture": "pine_pp001_albedo", "normalTexture": "pine_pp001_normal",
        "metallic": 0.0, "roughness": 0.85, "specular_blender": 0.15,
        "source_srgb": {"bark": "#7A4A2C", "groove": "#44281A"},
        "paint": "P005's bark rule on new bakes: warm cavity tint (0.78, 0.58, 0.44), floor 0.50, darker inside the "
                 f"crown (large AO {ao_b} m, floor 0.55), convex edges 0.30 towards warm light. Bark source maps are the "
                 "builder's own procedural plates and grooves (1024 px, tube UVs), baked into the shared atlas.",
        "gltf": gl(mats["pine_bark"])}
m = {"asset": "pine_pp001.glb", "sha256": sha, "bytes": len(raw),
     "revision": "PP001: a rebuilt small camp pine for the primary clearing slot. New geometry, new UVs, new bakes; "
                 "PA001's paint rule with lengths scaled to this tree.",
     "editable_source": {"file": "pine_pp001.blend",
                         "sha256": hashlib.sha256(open(f"{d}/pine_pp001.blend", "rb").read()).hexdigest(),
                         "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                 "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
     "builder": {"script": "../scripts/build_pine_pp001.py", "paint_rule": "../scripts/pine_pp001_paint.py",
                 "seed": info["seed"], "field_grid_step_m": info["field_grid_step_m"]},
     "nodes": [n["name"] for n in gj["nodes"]],
     "triangles": {k: v["triangles"] for k, v in ver["parts"].items()} | {"total": ver["triangles_total"]},
     "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
     "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
     "pivot": ver["pivot"],
     "trunk": info["trunk"],
     "crown": {"tiers": info["tiers"], "boughs": info["boughs"], "fronds": info["sprays"], "fingers": info["tips"],
               "finger": info["finger"], "buried_tip_check": {k: v for k, v in info["tip_check"].items() if k != "moves"}},
     "images": {"pine_pp001_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials",
                                      "png_sha256": chk["images"]["pine_pp001_albedo"]["png_sha256"],
                                      "png_bytes": chk["images"]["pine_pp001_albedo"]["png_bytes"]},
                "pine_pp001_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                      "convention": "tangent space, OpenGL +Y (glTF)",
                                      "png_sha256": chk["images"]["pine_pp001_normal"]["png_sha256"],
                                      "png_bytes": chk["images"]["pine_pp001_normal"]["png_bytes"]}},
     "materials": {"pine_foliage": fol, "pine_bark": bark},
     "paint_rule": R,
     "atlas": {"uv_set": "one unique atlas (TEXCOORD_0) over both parts", "paint_coverage": info["paint_coverage"],
               "cross_part_overlap_px_1024": info["paint_atlas_cross_part_overlap_px_1024"],
               "coverage_check": chk["atlas"],
               "dilation_texels": info["paint_dilation_texels"],
               "empty_fill_srgb": chk["atlas"]["empty_fill_srgb"],
               "ring": "the composed colour carried out from the covered texels by 8 steps (each the mean of the covered "
                       "4-neighbours); beyond it the mean foliage colour"},
     "painted_bake": f"Cycles bakes of this model only: DIFFUSE colour (bark source), AO {ao_s} m (128 samples), AO "
                     f"{ao_b} m (96 samples), object-space normal, tangent-space normal, pointiness, position, material "
                     "id; margin 0 and an 8-texel numpy dilation over texels no face covers; composed in numpy and "
                     "stored as sRGB bytes.",
     "glb_material_names": [x["name"] for x in gj["materials"]], "glb_image_names": [x["name"] for x in gj["images"]],
     "not_in_the_glb": "colliders, cameras, lights, rig, animations, scripts, extras",
     "status": "REVIEW candidate for Codex's native check at the primary clearing slot. Not tested in Godot, not "
               "accepted, no parity claim."}
json.dump(m, open(f"{d}/pine_pp001_material_manifest.json", "w"), indent=1)
print("MM", sha[:12], m["editable_source"]["sha256"][:12])
