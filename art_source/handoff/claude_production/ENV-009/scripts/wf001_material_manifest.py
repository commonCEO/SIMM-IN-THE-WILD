"""ENV-009 WF001 material manifest writer (Fable). Run from anywhere after the build: python3 wf001_material_manifest.py"""
import json, hashlib, struct, os
os.chdir("/home/user/SIMM-IN-THE-WILD/art_source/handoff/claude_production/ENV-009")
raw = open("wildflowers_wf001/wildflowers_wf001.glb", "rb").read()
cl = struct.unpack_from("<I", raw, 12)[0]
j = json.loads(raw[20:20 + cl])
info = json.load(open("wildflowers_wf001/wildflowers_wf001_build_info.json"))
pbr = {m["name"]: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.get("pbrMetallicRoughness", {}).items()}
       for m in j["materials"]}
P = info["palette_srgb"]
PARTS = ["WF001_Cream", "WF001_Blush", "WF001_Gold", "WF001_Blue"]
m = {"asset": "wildflowers_wf001.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"wildflowers_wf001_albedo": {"size": [info["paint_atlas_px"]] * 2, "colorspace": "sRGB",
                                             "use": "baseColorTexture of the one material, all four pieces"}},
     "materials": {
         "wf001_wildflowers": {
             "parts": PARTS, "opaque": True,
             "baseColorTexture": "wildflowers_wf001_albedo", "normalTexture": "none (smooth vertex normals only)",
             "metallic": 0.0, "roughness": info["roughness"], "specular_blender": info["specular"],
             "source_srgb": {"petals": {sp: {k: "#" + v for k, v in d.items()} for sp, d in P["petals"].items()},
                             "greens": {k: "#" + v for k, v in P["greens"].items()}},
             "paint": ("Heads, front: the petal colour from base (inner half) through middle to a lighter rounded end "
                       "(last third), each head x 0.95 to 1.05 in value, a fine noise of 4 %; a warm centre dome "
                       "(centre colour) with a darker ring round it (ring colour) over the inner fifth; x 0.86 to "
                       "1.0 by short AO inside the cup. Heads, back: the paler back colour, x 0.88 to 1.0 by short "
                       "AO, green calyx (#" + P["greens"]["calyx"] + ") over the inner 22 to 42 % round the stem. "
                       "Buds: calyx green, the petal middle colour x 0.92 over the last 20 to 50 %. Stems: from "
                       "stem_low at the foot to stem_top. Leaves: leaf green, each leaf x 0.88 to 1.12 in value and "
                       "up to 40 % towards leaf_alt; the first 45 % of each leaf up to 30 % towards leaf_shade; open "
                       "faces that look up up to 45 % towards leaf_lit; faces that look down up to 25 % towards "
                       "leaf_shade. Stems and leaves: soft local depth up to 45 % towards deep where the short and "
                       "long AO are low. A broad soft noise (6 per metre) takes up to 6 % off everything. Floor: no "
                       "texel darker than 0.92 x deep. No light direction or cast shadow is painted.")}},
     "glb_pbr": pbr,
     "note_specular": "The exporter writes KHR_materials_specular from Blender's Specular input; Godot's glTF importer "
                      "may not read that extension. Roughness 0.85 keeps the look matte either way.",
     "painted_bake": ("one unique UV atlas (TEXCOORD_0) over the four pieces (smart UV project 66 degrees, islands "
                      "averaged and packed with margin 0.004), baked with the pieces moved 1.5 m apart along x so "
                      "no piece shades another: Cycles AO 0.03 m and 0.25 m (96 samples each), object-space normal, "
                      "two per-vertex records (place along the part, per-part draw, kind; species, skin, petal "
                      "middle line) and object position; margin 0 and a 10-texel numpy dilation over texels no face "
                      "covers; composed in numpy and stored as sRGB bytes"),
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "emissive": "none", "alpha": "none (opaque)",
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
json.dump(m, open("wildflowers_wf001/wildflowers_wf001_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12], pbr)
