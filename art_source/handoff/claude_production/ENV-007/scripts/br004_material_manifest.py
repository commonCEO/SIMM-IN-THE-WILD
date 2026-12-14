"""ENV-007 BR004 material manifest writer (Fable). Run from anywhere after the build: python3 br004_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-007")
raw = open("berry_bush_br004/berry_bush_br004.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("berry_bush_br004/berry_bush_br004_build_info.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
m = {"asset": "berry_bush_br004.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"berry_bush_br004_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of all three materials"},
                "berry_bush_br004_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of all three materials",
                                            "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "bush_leaf": {"parts": ["ENV007_BerryBush_BR004_Foliage (leaves and the hidden inner core)"],
                       "baseColorTexture": "berry_bush_br004_albedo", "normalTexture": "berry_bush_br004_normal",
                       "metallic": 0.0, "roughness": 0.72, "specular_blender": 0.25,
                       "source_srgb": {"mid": "#78A834", "lit": "#C2DB5A", "rim": "#D8E67E", "deep": "#26451A"},
                       "paint": "BR003's leaf paint, unchanged in BR004: BR002's leaf paint with two changes. (1) Deep shade between sprays: the short-AO term is raised to the power 1.25 before it is combined with the long AO, so partly closed gaps between sprays go deeper (BR002 power 1). (2) The crease between two domes: where a texel is about as close to one group's ellipsoid surface as to the next (normalised radii within 0.18 of each other, the nearer under 1.45), the open-face lift is halved and the leaf is taken a further 40 % towards deep green #26451A. Both come from bakes of this model and the group shapes; no light direction or cast shadow is painted in.",
                       "source_relief": "soft noise bump (scale 40, 0.4 mm) baked into the normal map: leaf skin only, no veins or fuzz"},
         "bush_berry": {"parts": ["ENV007_BerryBush_BR004_Berries"], "baseColorTexture": "berry_bush_br004_albedo",
                        "normalTexture": "berry_bush_br004_normal", "metallic": 0.0, "roughness": pbr["bush_berry"].get("roughnessFactor"),
                        "specular_blender": 0.30,
                        "source_srgb": {"blue": "#3A5FC4", "bloom": "#7086BC", "top": "#93ACE6", "deep": "#16245E",
                                        "variation_light": "#4C78D6", "variation_deep": "#3A4FB8"},
                        "paint": "blue with 12 % grey-blue bloom over all; per berry, value x 0.93 to 1.07 and up to 25 % towards a lighter (#4C78D6) or a deeper (#3A4FB8) blue (seeded, each texel takes the nearest berry's draw); up-facing open tops up to 40 % towards #93ACE6 over a broader band than BR002 (up 0.10 to 0.85; BR002 30 % over 0.15 to 0.90), a soft lift and not a spot; the calyx dimple and where berries sit in the leaves up to 75 % towards deep blue #16245E; up to 28 % darker deeper in the bush (long AO). No white dots or directional glints painted; the brighter highlight comes from roughness 0.35 (BR002 0.50; BR003 0.35, which the BR003 manifest text wrongly gave as 0.40). Paint unchanged from BR003.",
                        "source_relief": "almost smooth (noise bump 0.2 mm)"},
         "bush_stem": {"parts": ["ENV007_BerryBush_BR004_Stems"], "baseColorTexture": "berry_bush_br004_albedo",
                       "normalTexture": "berry_bush_br004_normal", "metallic": 0.0, "roughness": 0.90, "specular_blender": 0.15,
                       "source_srgb": {"bark": "#6E4628", "dark": "#33200F"},
                       "paint": "warm brown bark, up to 60 % towards #33200F where the twigs enter the bush (short x long AO); BR004's fruit stalks (rachis and pedicels) are part of this mesh and take the same bark paint",
                       "source_relief": "faint bark noise bump (scale 60, 1.2 mm)"}},
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input. Godot's glTF importer may not read that extension, so the berry highlight was set through roughness, which every importer reads.",
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over the three parts; Cycles bakes of this model only: AO 0.03 m (128 samples), AO 0.20 m (96 samples), object-space normal, tangent normal, pointiness, position, material id; margin 0 and an 8-texel numpy dilation over texels no face covers; paint style chosen per texel by the nearest material id; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("berry_bush_br004/berry_bush_br004_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
