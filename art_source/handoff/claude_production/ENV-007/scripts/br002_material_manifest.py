"""ENV-007 BR002 material manifest writer (Fable). Run from anywhere after the build: python3 br002_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-007")
raw = open("berry_bush_br002/berry_bush_br002.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("berry_bush_br002/berry_bush_br002_build_info.json"))
m = {"asset": "berry_bush_br002.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"berry_bush_br002_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of all three materials"},
                "berry_bush_br002_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of all three materials",
                                            "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "bush_leaf": {"parts": ["ENV007_BerryBush_BR002_Foliage (leaves and the hidden inner core)"],
                       "baseColorTexture": "berry_bush_br002_albedo", "normalTexture": "berry_bush_br002_normal",
                       "metallic": 0.0, "roughness": 0.72, "specular_blender": 0.25,
                       "source_srgb": {"mid": "#78A834", "lit": "#C2DB5A", "rim": "#D8E67E", "deep": "#26451A"},
                       "paint": "mid green varied leaf to leaf (+-15 %, about 11 cm) and drifting 10 % towards #7FA431 over the bush; faces open to the sky and the front (short and long AO) up to 70 % towards warm yellow-green #C2DB5A; convex rims 25 % towards #D8E67E; down-facing undersides 30 % darker; inside the bush and between the groups (short x long AO) up to 62 % towards deep green #26451A. No light direction or cast shadow painted in.",
                       "source_relief": "soft noise bump (scale 40, 0.4 mm) baked into the normal map: leaf skin only, no veins or fuzz"},
         "bush_berry": {"parts": ["ENV007_BerryBush_BR002_Berries"], "baseColorTexture": "berry_bush_br002_albedo",
                        "normalTexture": "berry_bush_br002_normal", "metallic": 0.0, "roughness": 0.50, "specular_blender": 0.30,
                        "source_srgb": {"blue": "#3A5FC4", "bloom": "#7086BC", "top": "#8EA8E4", "deep": "#16245E"},
                        "paint": "blue with 12 % grey-blue bloom over all; up-facing open tops 30 % towards #8EA8E4 (a broad soft lift, not a highlight); the calyx dimple and where berries sit in the leaves up to 75 % towards deep blue #16245E; up to 28 % darker deeper in the bush (long AO). No specular highlight painted; the soft highlight comes from roughness 0.50.",
                        "source_relief": "almost smooth (noise bump 0.2 mm)"},
         "bush_stem": {"parts": ["ENV007_BerryBush_BR002_Stems"], "baseColorTexture": "berry_bush_br002_albedo",
                       "normalTexture": "berry_bush_br002_normal", "metallic": 0.0, "roughness": 0.90, "specular_blender": 0.15,
                       "source_srgb": {"bark": "#6E4628", "dark": "#33200F"},
                       "paint": "warm brown bark, up to 60 % towards #33200F where the twigs enter the bush (short x long AO)",
                       "source_relief": "faint bark noise bump (scale 60, 1.2 mm)"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over the three parts; Cycles bakes of this model only: AO 0.03 m (128 samples), AO 0.20 m (96 samples), object-space normal, tangent normal, pointiness, position, material id; margin 0 and an 8-texel numpy dilation over texels no face covers; paint style chosen per texel by the nearest material id; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("berry_bush_br002/berry_bush_br002_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
