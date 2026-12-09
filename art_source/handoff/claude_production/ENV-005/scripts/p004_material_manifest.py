"""ENV-005 P004 material manifest writer (Fable). Run from anywhere after the build: python3 p004_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-005")
raw = open("pine_p004/pine_p004.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("pine_p004/pine_p004_build_info.json"))
m = {"asset": "pine_p004.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"pine_p004_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "pine_p004_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "pine_foliage": {"parts": ["ENV005_Pine_P004_Crown (fused limbs, sprays, tips, top, leader)"], "baseColorTexture": "pine_p004_albedo",
                          "normalTexture": "pine_p004_normal", "metallic": 0.0, "roughness": 0.80, "specular_blender": 0.18,
                          "source_srgb": {"body_teal": "#2A6150", "tips": "#4C8C5C"},
                          "paint": "body teal mixing up to 45 % towards the tip green on the outer tips (radial position against the crown cone); broad tint drift of about 40 cm (+-5 %); short-range AO (0.10 m) mixes 65 % towards recess teal #0B2A27 between tips and sprays; long-range AO (0.90 m) mixes 54 % towards it inside the crown and under tiers; down-facing 30 % towards it; up-facing open surfaces lift up to 50 % towards yellow-green #6A9E57; convex ridge crests (more where they face up) 40 % towards #A6C66C. No light direction or cast shadow painted in.", "source_relief": "soft noise bump (scale 14, 4 mm) baked into the normal map; no needles, grooves or stripes"},
         "pine_bark": {"parts": ["ENV005_Pine_P004_Trunk"], "baseColorTexture": "pine_p004_albedo", "normalTexture": "pine_p004_normal",
                       "metallic": 0.0, "roughness": 0.85, "specular_blender": 0.15,
                       "source_srgb": {"bark": "#7A4A2C", "groove": "#44281A"},
                       "paint": "P002's: warm cavity tint (0.78, 0.58, 0.44), floor 0.50, darker inside the crown (long-range AO, floor 0.55), convex edges 0.30 towards warm light"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts; Cycles bakes of this model only: DIFFUSE colour (bark source), AO 0.10 m (128 samples), AO 0.90 m (96 samples), object-space normal, pointiness, position, material id; margin 0 and an 8-texel numpy dilation over texels no face covers; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
m["p004_changes_from_p003"] = "paint only: body #2E6650 to #2A6150, recess #0F2F2A to #0B2A27, lit lift 62 % towards #5E9F55 to 50 % towards #6A9E57, ridge crests 28 % towards #8FBF68 to 40 % towards #A6C66C weighted by facing up. Bake method, maps, roughness, specular and bark unchanged."
json.dump(m, open("pine_p004/pine_p004_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
