"""ENV-006 R001 material manifest writer (Fable). Run from anywhere after the build: python3 r001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-006")
raw = open("rock_r001/rock_r001.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("rock_r001/rock_r001_build_info.json"))
m = {"asset": "rock_r001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"rock_r001_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "rock_r001_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "rock_stone": {"parts": ["ENV006_Rock_R001_Stone (three masses and the small grounded stones)"],
                        "baseColorTexture": "rock_r001_albedo", "normalTexture": "rock_r001_normal",
                        "metallic": 0.0, "roughness": 0.88, "specular_blender": 0.22,
                        "paint_srgb": {"warm_grey": "#948F87", "cool_grey": "#868B8F", "cavity": "#55534F", "worn_edge": "#B8B4AA"},
                        "paint": "warm and cool grey mixed by broad 3D value noise (features of tens of centimetres, soft blend); 7 % lighter facing up; short-range AO (0.05 m) mixes up to 55 % towards the cavity grey; long-range AO (0.30 m) darkens to 70 % in valleys and at the foot; down-facing 25 % darker; convex edges that see the sky 30 % towards the worn-edge grey. No light direction or cast shadow painted in, no fine speckle.",
                        "source_relief": "Blender noise bump on object coordinates (scale 9, 1.5 mm), baked into the normal map: very restrained"},
         "rock_moss": {"parts": ["ENV006_Rock_R001_Moss (one shell, 7 to 30 mm thick)"],
                       "baseColorTexture": "rock_r001_albedo", "normalTexture": "rock_r001_normal",
                       "metallic": 0.0, "roughness": 0.97, "specular_blender": 0.08,
                       "paint_srgb": {"mid": "#6E8133", "lit": "#8FA247", "deep": "#2E4219"},
                       "paint": "mid green with clump-to-clump value change (3D value noise, about 15 cm, 0.80 to 1.15); up-facing open surfaces lift up to 35 % towards the lit green; steep sides and the lip a quarter deeper; short-range AO mixes up to 65 % towards the deep green under the lip and between clumps; long-range AO darkens to 70 % in valleys. Muted, no fuzz, no speckle.",
                       "source_relief": "Blender noise bump on object coordinates (scale 34, 4 mm), baked into the normal map: soft lumps of a few centimetres"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts (smart project 80 degrees per part, islands scaled to their 3D area, packed together); Cycles bakes of this model only: AO 0.05 m (128 samples), AO 0.30 m (96 samples), object-space normal, tangent-space normal, curvature and material id, object position; bakes use margin 0 and an 8-texel numpy dilation over texels no face covers; paint style chosen per texel by the nearest material id; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("rock_r001/rock_r001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
