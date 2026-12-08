"""ENV-005 P001 material manifest writer (Fable). Run from anywhere after the build: python3 p001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-005")
raw = open("pine_p001/pine_p001.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
m = {"asset": "pine_p001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"pine_p001_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "pine_p001_normal": {"size": [1024, 1024], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "pine_foliage": {"parts": ["ENV005_Pine_P001_Crown (palms, fingers, leader)"], "baseColorTexture": "pine_p001_albedo",
                          "normalTexture": "pine_p001_normal", "metallic": 0.0, "roughness": 0.70, "specular_blender": 0.30,
                          "source_srgb": {"body_teal": "#2E6650", "lobe_tips": ["#4C8C66", "#488862", "#54926A", "#46845F"]},
                          "paint": "body from source (lobe root teal to lighter tip); short-range AO (0.12 m) mixes 55 % towards recess teal #123631 in finger gaps; long-range AO (1.0 m) mixes 54 % towards it inside the crown and under tiers; down-facing 30 % towards it; up-facing surfaces that see the sky lift up to 55 % towards green #7DB074; lobe-tip rim 20 % towards warm #A9CB7C. No light direction or cast shadow painted in.",
                          "source_relief": "low-contrast lumpy value noise (48 x 48 cells) plus broad noise; no stripes or needle grooves"},
         "pine_bark": {"parts": ["ENV005_Pine_P001_Trunk"], "baseColorTexture": "pine_p001_albedo", "normalTexture": "pine_p001_normal",
                       "metallic": 0.0, "roughness": 0.85, "specular_blender": 0.15,
                       "source_srgb": {"bark": "#7A4A2C", "groove": "#44281A"},
                       "paint": "warm cavity tint (0.78, 0.58, 0.44), floor 0.50, darker inside the crown (long-range AO, floor 0.55), edge 0.30 towards warm light"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts; Cycles bakes of this model only: DIFFUSE colour, AO 0.12 m (128 samples), AO 1.0 m (96 samples), object-space normal, curvature, height, material id; bakes use margin 0 and an 8-texel numpy dilation over texels no face covers (avoids one part's margin painting over another's islands); composed in numpy and stored as sRGB bytes. Tangent-space normal baked from the source normal maps.",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("pine_p001/pine_p001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
