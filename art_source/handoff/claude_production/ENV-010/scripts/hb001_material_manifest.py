"""ENV-010 HB001 material manifest writer (Fable). Run from anywhere after the build: python3 hb001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-010")
raw = open("herbs_hb001/herbs_hb001.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open("herbs_hb001/herbs_hb001_build_info.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
P = info["palette_srgb"]
PARTS = ["HB001_A", "HB001_B", "HB001_C"]
m = {"asset": "herbs_hb001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"herbs_hb001_albedo": {"size": [info["paint_atlas_px"]] * 2, "colorspace": "sRGB",
                                        "use": "baseColorTexture of the one material, all three herbs"}},
     "materials": {
         "hb001_herb": {
             "parts": PARTS, "opaque": True,
             "baseColorTexture": "herbs_hb001_albedo", "normalTexture": "none (smooth vertex normals only)",
             "metallic": 0.0, "roughness": info["roughness"], "specular_blender": info["specular"],
             "source_srgb": {"petals": {k: "#" + v for k, v in P["petals"].items()},
                             "greens": {k: "#" + v for k, v in P["greens"].items()}},
             "petal_hue_source": info["petal_hue_source"],
             "paint": ("Blooms, front: petal base colour near the centre, mid colour from 18 to 55 % of the radius, "
                       "end colour on the rounded ends from 66 %; along each notch between two petals (beyond 35 % "
                       "of the radius) up to 55 % towards the notch colour, so the five petals separate at play "
                       "scale; a small gold centre (7 to 13 % of the radius) with a deeper gold ring, blended into "
                       "the petals by 20 %; a 4 % fine mottle and up to 14 % soft local depth. Backs: the paler back "
                       "colour, turning to calyx green towards the stalk. Buds: calyx green with the petal colour "
                       "showing at the tip. Stems: green, darker at the foot. Leaves: a slightly deeper, cooler green "
                       "than the meadow, darker at the base, up to 45 % lighter on open faces that look up, up to 25 % "
                       "shade on faces that look down; soft local depth up to 45 % towards deep on all greens. A 6 % "
                       "broad tone change, floor 0.92 x deep. No light direction, ground or cast shadow is painted.")}},
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input; Godot's glTF importer "
                      "may not read that extension. Roughness 0.85 keeps the look matte either way.",
     "painted_bake": ("one unique UV atlas (TEXCOORD_0) over the three herbs (smart UV project 66 degrees, islands "
                      "averaged and packed with margin 0.006), baked with the herbs moved 1.2 m apart along x so "
                      "no herb shades another: Cycles AO 0.03 m and 0.25 m (96 samples each), object-space normal, "
                      "per-vertex records (part kind, place along the part, skin, petal middle line) and object "
                      "position; composed in numpy over the painted texels, dilated 10 texels into the texels no "
                      "face covers, stored as sRGB bytes"),
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none", "alpha": "none (opaque)",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("herbs_hb001/herbs_hb001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
