"""ENV-005 P003 material manifest writer (Fable). Run from anywhere after the build: python3 p003_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-005")
raw = open("pine_p003/pine_p003.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("pine_p003/pine_p003_build_info.json"))
m = {"asset": "pine_p003.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"pine_p003_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "pine_p003_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "pine_foliage": {"parts": ["ENV005_Pine_P003_Crown (fused boughs, fingers, tuft, leader)"], "baseColorTexture": "pine_p003_albedo",
                          "normalTexture": "pine_p003_normal", "metallic": 0.0, "roughness": 0.80, "specular_blender": 0.18,
                          "source_srgb": {"body_teal": "#2E6650", "tips": "#4C8C5C"},
                          "paint": "body teal mixing up to 45 % towards the tip green on the outer finger tips (radial position against the crown cone); broad tint drift of about 40 cm (+-5 %); short-range AO (0.10 m) mixes 65 % towards recess teal #0F2F2A between fingers and under the lips; long-range AO (0.90 m) mixes 54 % towards it inside the crown and under tiers; down-facing 30 % towards it; up-facing open surfaces lift up to 62 % towards #5E9F55; convex ridges 28 % towards #8FBF68. No light direction or cast shadow painted in.",
                          "source_relief": "soft noise bump (scale 14, 4 mm) baked into the normal map; no needles, grooves or stripes"},
         "pine_bark": {"parts": ["ENV005_Pine_P003_Trunk"], "baseColorTexture": "pine_p003_albedo", "normalTexture": "pine_p003_normal",
                       "metallic": 0.0, "roughness": 0.85, "specular_blender": 0.15,
                       "source_srgb": {"bark": "#7A4A2C", "groove": "#44281A"},
                       "paint": "P002's: warm cavity tint (0.78, 0.58, 0.44), floor 0.50, darker inside the crown (long-range AO, floor 0.55), convex edges 0.30 towards warm light"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts; Cycles bakes of this model only: DIFFUSE colour (bark source), AO 0.10 m (128 samples), AO 0.90 m (96 samples), object-space normal, pointiness, position, material id; margin 0 and an 8-texel numpy dilation over texels no face covers; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
m["p003_changes_from_p002"] = "foliage no longer uses a source finger-band texture (the crown is one fused mesh with smart-project UVs); tip tint from position instead; recess 55 % to 65 %, lit lift 50 % to 62 %, rim 16 % to 28 %; normal map 1024 to 2048. Roughness, specular and bark unchanged."
json.dump(m, open("pine_p003/pine_p003_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
