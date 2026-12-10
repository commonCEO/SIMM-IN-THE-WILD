"""ENV-005 P006 material manifest writer. Run from anywhere after the build: python3 p006_material_manifest.py"""
import json, hashlib, struct, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
raw = open("pine_p006/pine_p006.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("pine_p006/pine_p006_build_info.json"))
pp = info["paint"]
m = {"asset": "pine_p006.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"pine_p006_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "pine_p006_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "pine_foliage": {"parts": ["ENV005_Pine_P006_Crown (fused limbs, frond ribs, lobes, top)"], "baseColorTexture": "pine_p006_albedo",
                          "normalTexture": "pine_p006_normal", "metallic": 0.0, "roughness": 0.80, "specular_blender": 0.18,
                          "source_srgb": {"body_teal": "#" + pp["body"], "tips": "#" + pp["tip"], "recess": "#" + pp["recess"],
                                          "sky_lift": "#" + pp["sun"], "ridge_rim": "#" + pp["rim"]},
                          "paint": pp["recipe"], "source_relief": "soft noise bump (scale 14, 4 mm) baked into the normal map; no needles, grooves or stripes"},
         "pine_bark": {"parts": ["ENV005_Pine_P006_Trunk"], "baseColorTexture": "pine_p006_albedo", "normalTexture": "pine_p006_normal",
                       "metallic": 0.0, "roughness": 0.85, "specular_blender": 0.15,
                       "source_srgb": {"bark": "#7A4A2C", "groove": "#44281A"},
                       "paint": "as P005: warm cavity tint (0.78, 0.58, 0.44), floor 0.50, darker inside the crown (long-range AO, floor 0.55), convex edges 0.30 towards warm light"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts; Cycles bakes of this model only: DIFFUSE colour (bark source), AO 0.10 m (128 samples), AO 0.90 m (96 samples), object-space normal, pointiness, position, material id, UV island id; margin 0; " + info["paint_smoothing"] + "; background: " + info["paint_background"] + "; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_islands": info["uv_islands"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
m["p006_changes_from_p005"] = pp["changes_from_p005"]
json.dump(m, open("pine_p006/pine_p006_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
