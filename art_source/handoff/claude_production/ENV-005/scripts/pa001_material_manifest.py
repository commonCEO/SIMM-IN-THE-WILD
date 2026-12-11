"""ENV-005 pine PA001 material manifest writer (Fable). Run from the repo root after the packet is built:

  python3 pa001_material_manifest.py <pa001_dir> <p005_dir>

Reads <pa001_dir>/pine_p005_pa001.glb and .blend, preservation_pa001.json (paint_pine_pa001.py),
verify_pa001_preservation.json (check_pa001_preservation.py), verify_pa001.json (verify_prop.py),
blend_check_pa001.json (pa001_blend.py) and <p005_dir>/pine_p005_material_manifest.json.
Writes <pa001_dir>/pine_p005_pa001_material_manifest.json. Every number in it is read from those files.
"""
import hashlib, json, struct, sys

d, d5 = sys.argv[1], sys.argv[2]
raw = open(f"{d}/pine_p005_pa001.glb", "rb").read()
gj = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
pres = json.load(open(f"{d}/preservation_pa001.json"))
ind = json.load(open(f"{d}/verify_pa001_preservation.json"))
ver = json.load(open(f"{d}/verify_pa001.json"))
bl = json.load(open(f"{d}/blend_check_pa001.json"))
m5 = json.load(open(f"{d5}/pine_p005_material_manifest.json"))
sha = hashlib.sha256(raw).hexdigest()
assert sha == pres["sha256"] == ind["pa001"]["sha256"] == ver["sha256"], "reports are not of this GLB"
assert pres["source"]["sha256"] == m5["sha256"] == ind["p005"]["sha256"], "reports are not against the held P005"
assert pres["held"]["all_held"] and ind["result"] == "PASS" and ver["result"] == "PASS" and bl["all_held"]
R = pres["rule"]
mats = {x["name"]: x for x in gj["materials"]}
ch = pres["changed"]

fol = dict(m5["materials"]["pine_foliage"])
fol["source_srgb"] = {"body": "#" + R["BODY"], "gaps_and_undersides": "#" + R["DEEP"], "open_upper_faces": "#" + R["FACE"],
                      "light_partial": "#" + R["LIGHT"], "light_full": "#" + R["LIGHT_HI"]}
fol["paint"] = (
    f"PA001. Body #{R['BODY']} with P005's broad tint drift (+-5 %). Towards #{R['DEEP']}: small AO (0.10 m) "
    f"{R['k_cav']:.2f}, large AO (0.90 m) {R['k_big']:.2f}, down-facing {R['k_down']:.2f}, and under the lowest tier "
    f"(below {R['low_z'][0]} m, full at {R['low_z'][1]} m) {R['k_low']:.2f}. Open upper faces (large AO "
    f"{R['open'][0]} to {R['open'][1]}) {R['k_face']:.2f} towards #{R['FACE']}. Lit fringe: on open upper faces the "
    f"light rises from {R['end_m'][0]} m to {R['end_m'][1]} m in from the frond end (at most {R['k_fringe']:.2f}); "
    f"frond ends that do not face down, within {R['tip_m'][0]} m of the end, {R['k_tip']:.2f}. The light is "
    f"#{R['LIGHT']} and turns to #{R['LIGHT_HI']} between light amounts {R['hi'][0]} and {R['hi'][1]}, "
    f"{R['k_crest']:.2f} less of it in the grooves between fingers (softened pointiness). The frond end is the "
    f"crown's outer edge in the texel's own direction and height ({360 // R['env_az_bins']} degree by "
    f"{R['env_z_bin']} m bins, longest frond within {R['env_z_reach']} m of height). "
    "No light direction, cast shadow, projection of the reference or emission painted in.")
fol["paint_changed_from_p005"] = True
bark = dict(m5["materials"]["pine_bark"])
bark["paint_changed_from_p005"] = False
for name, e in (("pine_foliage", fol), ("pine_bark", bark)):
    g = mats[name]
    e["gltf"] = {"metallicFactor": g["pbrMetallicRoughness"]["metallicFactor"],
                 "roughnessFactor": g["pbrMetallicRoughness"]["roughnessFactor"],
                 "KHR_materials_specular": g["extensions"]["KHR_materials_specular"],
                 "KHR_materials_ior": g["extensions"]["KHR_materials_ior"], "doubleSided": g["doubleSided"],
                 "equal_to_p005": ind["json_sections_equal"]["materials"]}

m = {"asset": "pine_p005_pa001.glb", "sha256": sha, "bytes": len(raw),
     "revision": "PA001: paint only on the held P005. The foliage albedo texels are the only change.",
     "source_asset": {"asset": "pine_p005.glb", "sha256": m5["sha256"], "bytes": m5["bytes"]},
     "editable_source": {"file": "pine_p005_pa001.blend",
                         "sha256": hashlib.sha256(open(f"{d}/pine_p005_pa001.blend", "rb").read()).hexdigest(),
                         "note": "P005's blend with the packed albedo replaced; exported on one thread with "
                                 "../../ENV-004/scripts/export_glb.py it gives this GLB byte for byte. A blend file "
                                 "is not byte-reproducible between saves; the GLB is."},
     "nodes": [n["name"] for n in gj["nodes"]],
     "names_kept_from_p005": "node, mesh, material and image names are P005's, so that the glTF JSON is equal to "
                             "P005's outside the buffer layout",
     "triangles": {k: v["triangles"] for k, v in ver["parts"].items()} | {"total": ver["triangles_total"]},
     "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
     "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
     "pivot": ver["pivot"],
     "images": {"pine_p005_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials",
                                     "changed_from_p005": True, "png_sha256": ch["images"]["pine_p005_albedo"]["png_sha256"],
                                     "png_bytes": ch["images"]["pine_p005_albedo"]["png_bytes"]},
                "pine_p005_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)", "changed_from_p005": False,
                                     "png_sha256": pres["held"]["normal_map_png_sha256"]["pa001"]}},
     "materials": {"pine_foliage": fol, "pine_bark": bark},
     "paint_rule": R,
     "atlas": {"paint_coverage": m5["paint_coverage"], "albedo_texels": ch["albedo_texels"],
               "albedo_texels_total": ch["albedo_texels_total"], "albedo_texels_changed": ch["albedo_texels_changed_total"],
               "dilation_texels": ch["dilation_texels"], "empty_fill_srgb": ch["empty_fill_srgb"],
               "ring": "the composed colour carried out from the foliage coverage by P005's dilation (8 steps, each the "
                       "mean of the covered 4-neighbours); beyond it the mean foliage colour. P005 composed its ring "
                       "from dilated inputs smoothed after the dilation, which faded to its dark fill.",
               "held": "bark mask of P005's bake and every texel the trunk's UV triangles touch, grown by 3 texels: not written"},
     "painted_bake": "none new. Inputs are P005's own bakes (AO 0.10 m, AO 0.90 m, object-space normal, pointiness, "
                     "position, material id), dumped from the unchanged P005 builder by p006_p005_paint_dump.py; "
                     "composed in numpy by paint_pine_pa001.py and stored as sRGB bytes.",
     "preservation": {"script_check": "preservation_pa001.json", "independent_check": "verify_pa001_preservation.json",
                      "mesh_buffers_equal": all(v["equal"] for p in ind["parts"].values() for v in p.values() if isinstance(v, dict)),
                      "normal_map_bytes_equal": ind["images"]["pine_p005_normal"]["equal_bytes"],
                      "gltf_json_equal_outside_buffer_layout": pres["held"]["gltf_json_equal_outside_buffer_layout"],
                      "albedo_texels_under_trunk_uv_changed": ind["albedo_texels"]["under_trunk_uv_grown_2"]["changed"],
                      "blend_meshes_objects_materials_normal_equal": bl["all_held"]},
     "glb_material_names": [x["name"] for x in gj["materials"]], "glb_image_names": [x["name"] for x in gj["images"]],
     "not_in_the_glb": "colliders, cameras, lights, rig, animations, scripts",
     "status": "REVIEW packet for Codex's native check. Not tested in Godot, not accepted, no parity claim."}
json.dump(m, open(f"{d}/pine_p005_pa001_material_manifest.json", "w"), indent=1)
print("MM", sha[:12], m["editable_source"]["sha256"][:12])
