"""ENV-003 O007 material manifest writer (Fable). python3 o007_material_manifest.py <oak_o007_dir>"""
import json, hashlib, struct, sys

d = sys.argv[1]
raw = open(f"{d}/oak_o007.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open(f"{d}/oak_o007_build_info.json"))
m = {"asset": "oak_o007.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {
         "oak_o007_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of oak_foliage and oak_twig"},
         "oak_o007_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of oak_foliage and oak_twig",
                             "convention": "tangent space, OpenGL +Y (glTF)"},
         "oak_bark_grain": {"size": [256, 256], "colorspace": "sRGB", "use": "baseColorTexture of oak_bark (O006, unchanged)"},
         "oak_bark_moss": {"size": [128, 128], "colorspace": "sRGB", "use": "baseColorTexture of oak_bark_moss (O006, unchanged)"}},
     "materials": {
         "oak_foliage": {"parts": ["ENV003_Oak_O007_Foliage (leaves, hidden clump cores, lobe interior volumes)"],
                         "baseColorTexture": "oak_o007_albedo", "normalTexture": "oak_o007_normal",
                         "metallic": 0.0, "roughness": 0.78, "specular_blender": 0.28, "backface_culling": True,
                         "ramp_srgb": {"0.00": "#21461F", "0.25": "#3E7A2A", "0.50": "#6FA836", "0.75": "#A9CF45", "1.00": "#DDE562"},
                         "hidden_volumes_srgb": {"clump_core": "#1E3D1C", "lobe_interior": "#183318"},
                         "paint": "one light value per texel, then one colour ramp. Light = ring in the rosette (1.00, 0.80, 0.56, 0.34, 0.18 from the middle outwards; inner dark leaves 0.13) x clump tone (0.66 + 0.30 x height of the clump in the crown + 0.10 x how far its axis points up), shaped along the blade (base darker, tip a little lighter), across it (rims 10 % darker) and 42 % darker on the underside; pulled down by large AO (0.45 m, the valleys between clumps) and small AO (0.05 m, under a neighbouring leaf); + 0.09 on faces open to the sky; +-7 % leaf to leaf, and a calm 10 % warm drift by region (about 0.9 m). No sun direction, no emission.",
                         "source_relief": "soft noise bump (scale 30, 0.5 mm) baked into the normal map: leaf skin only, no veins"},
         "oak_twig": {"parts": ["ENV003_Oak_O007_Twigs"], "baseColorTexture": "oak_o007_albedo",
                      "normalTexture": "oak_o007_normal", "metallic": 0.0, "roughness": 0.90, "specular_blender": 0.20,
                      "source_srgb": {"bark": "#6A4526"},
                      "paint": "warm brown, darker by large and small AO where a twig runs inside the crown",
                      "source_relief": "faint bark noise bump (scale 60, 1.2 mm)"},
         "oak_bark": {"parts": ["ENV003_Oak_O007_Trunk"], "note": "O006 material and texture, unchanged: roughness 0.90, specular 0.22, no normal map"},
         "oak_bark_moss": {"parts": ["ENV003_Oak_O007_Trunk"], "note": "O006 material and texture, unchanged: roughness 0.95, specular 0.18, no normal map"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over Foliage and Twigs: one rectangular cell per leaf (the section unrolled, seam under the midrib), per clump core, per interior volume and per twig, shelf-packed, 1 texel clear inside each cell edge. Cycles bakes of this model only, with the trunk in the scene as an occluder: AO 0.05 m (16 samples) and AO 0.45 m (24 samples), both smoothed after the bake, object-space normal, tangent normal, position. Bake margin 0, then a 6-texel dilation over uncovered texels only. Each texel's kind (leaf, core, interior, twig), ring, clump and place on the blade come from the cell grid, not from a baked ID.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_2048": info["uv_overlap_px"],
     "atlas_px_per_m_along_full_leaf": info["atlas_px_per_m_along_full_leaf"], "atlas_cells": info["atlas_cells"],
     "emissive": "none",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open(f"{d}/oak_o007_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], m["glb_material_names"], m["glb_image_names"])
