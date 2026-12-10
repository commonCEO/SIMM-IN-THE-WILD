"""ENV-003 O008 material manifest writer (Fable). python3 o008_material_manifest.py <oak_o008_dir>"""
import json, hashlib, struct, sys

d = sys.argv[1]
raw = open(f"{d}/oak_o008.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open(f"{d}/oak_o008_build_info.json"))
m = {"asset": "oak_o008.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {
         "oak_o008_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of oak_foliage and oak_twig"},
         "oak_o008_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of oak_foliage and oak_twig",
                             "convention": "tangent space, OpenGL +Y (glTF)"},
         "oak_bark_grain": {"size": [256, 256], "colorspace": "sRGB", "use": "baseColorTexture of oak_bark (O006, unchanged)"},
         "oak_bark_moss": {"size": [128, 128], "colorspace": "sRGB", "use": "baseColorTexture of oak_bark_moss (O006, unchanged)"}},
     "materials": {
         "oak_foliage": {"parts": ["ENV003_Oak_O008_Foliage (leaves, hidden clump cores, lobe interior volumes)"],
                         "baseColorTexture": "oak_o008_albedo", "normalTexture": "oak_o008_normal",
                         "metallic": 0.0, "roughness": 0.78, "specular_blender": 0.28, "backface_culling": True,
                         "ramp_srgb": {"0.00": "#203612", "0.22": "#365A1C", "0.40": "#568424", "0.54": "#92AC2C", "0.67": "#C6D03A", "0.80": "#E6E24E", "0.94": "#F6F07C"},
                         "hidden_volumes_srgb": {"clump_core_size": "0.48 of the clump radius (O007: 0.60)", "clump_core": "same ramp at light = clump tone x (0.22 + 0.40 towards the outward pole), so the middle of a rosette is mid green and not a dark hole", "lobe_interior": "#264218"},
                         "paint": "one light value per texel, then one colour ramp. Unchanged from O007 except for one new term: a leaf of the inner tier (the belt at 0.74 of the clump radius) takes 0.60 of the light an outer leaf would have at the same place. Light = place on the clump (1.06, 0.88, 0.66, 0.42, 0.24 at 7, 27, 52, 79 and 106 degrees from the clump's pole, read between those angles now that leaves sit on a spiral and not on rings; inner dark leaves 0.13) x clump tone (0.58 + 0.38 x height of the clump in the crown + 0.10 x how far its axis points up, +-0.05). Along the blade the light runs on from the rosette's middle: 1.08 near the base down to 0.88 at the tip, so the falloff from the middle of a clump is continuous and not a step per leaf; rims 20 % darker across the blade; underside 42 % darker. Then x (0.58 + 0.42 x how far the face is open to the sky: an even sky, no sun direction), x (0.44 + 0.56 x large AO ^ 1.3) for the valleys between clumps (0.45 m), x (0.72 + 0.28 x small AO) under a neighbouring leaf (0.05 m); +-7 % leaf to leaf and a calm 10 % warm drift by region (about 0.9 m). Ramp chosen so the neutral-rig render at the reference view matches the reference crown's brightness and hue by band (see ../oak_o007/O007_NOTES.md; the ramp and every factor are O007's). No emission, no baked cast shadow.",
                         "source_relief": "soft noise bump (scale 30, 0.5 mm) baked into the normal map: leaf skin only, no veins"},
         "oak_twig": {"parts": ["ENV003_Oak_O008_Twigs"], "baseColorTexture": "oak_o008_albedo",
                      "normalTexture": "oak_o008_normal", "metallic": 0.0, "roughness": 0.90, "specular_blender": 0.20,
                      "source_srgb": {"bark": "#6A4526"},
                      "paint": "warm brown, darker by large and small AO where a twig runs inside the crown",
                      "source_relief": "faint bark noise bump (scale 60, 1.2 mm)"},
         "oak_bark": {"parts": ["ENV003_Oak_O008_Trunk"], "note": "O006 material and texture, unchanged: roughness 0.90, specular 0.22, no normal map"},
         "oak_bark_moss": {"parts": ["ENV003_Oak_O008_Trunk"], "note": "O006 material and texture, unchanged: roughness 0.95, specular 0.18, no normal map"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over Foliage and Twigs: one rectangular cell per leaf (the section unrolled, seam under the midrib), per clump core, per interior volume and per twig, shelf-packed, 1 texel clear inside each cell edge. Cycles bakes of this model only, with the trunk in the scene as an occluder: AO 0.05 m (16 samples) and AO 0.45 m (24 samples), both smoothed after the bake, object-space normal, tangent normal, position. Bake margin 0, then a 6-texel dilation over uncovered texels only. Each texel's kind (leaf, core, interior, twig), ring, clump and place on the blade come from the cell grid, not from a baked ID.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_2048": info["uv_overlap_px"],
     "atlas_px_per_m_along_full_leaf": info["atlas_px_per_m_along_full_leaf"], "atlas_cells": info["atlas_cells"],
     "emissive": "none",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open(f"{d}/oak_o008_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], m["glb_material_names"], m["glb_image_names"])
