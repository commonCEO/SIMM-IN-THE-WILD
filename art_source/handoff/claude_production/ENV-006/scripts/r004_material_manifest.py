"""ENV-006 R004 material manifest writer (Fable). Run from anywhere after the build: python3 r004_material_manifest.py"""
import json, hashlib, struct, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
raw = open("rock_r004/rock_r004.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("rock_r004/rock_r004_build_info.json"))
MOSS_SRGB = {"mid": "#838C31", "lit": "#B2B94A", "deep": "#37461B"}
CHANGES = ("stone: one dominant dome with a lower front-left lobe and a fuller right shoulder, joined with wide blends, and eight unequal soft planes at varied angles (six on the front and shoulders, two on the back) in place of the three domes and six planes; "
           "moss: built from seated clumps with cushion relief instead of one smooth shell, with a diagonal front run, most of the back left bare, and clumped foot tufts in place of the flat foot patches; "
           "paint: same recipe and bake method, the stone value and warm/cool split tied more to how far a face looks up, stone greys and moss greens lifted modestly (moss towards yellow-green); PBR values unchanged.")
m = {"asset": "rock_r004.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"rock_r004_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "rock_r004_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "rock_stone": {"parts": ["ENV006_Rock_R004_Stone (one boulder with eight soft planes, and three small grounded stones)"],
                        "baseColorTexture": "rock_r004_albedo", "normalTexture": "rock_r004_normal",
                        "metallic": 0.0, "roughness": 0.88, "specular_blender": 0.22,
                        "paint_srgb": {"warm_grey": "#9C958A", "cool_grey": "#84898D", "cavity": "#55534F", "worn_edge": "#BCB7AB"},
                        "paint": "warm and cool grey mixed by broad 3D value noise (features of tens of centimetres, soft blend) and by how far the face looks up (upper planes warmer, steep and lower planes cooler); value 0.78 on steep faces rising to 1.12 on faces that look up; short-range AO (0.05 m) mixes up to 55 % towards the cavity grey; long-range AO (0.30 m) darkens to 70 % in valleys and at the foot; down-facing 25 % darker; convex edges that see the sky 42 % towards the worn-edge grey. No light direction or cast shadow painted in, no fine speckle.",
                        "source_relief": "Blender noise bump on object coordinates (scale 9, 1.5 mm), baked into the normal map: very restrained"},
         "rock_moss": {"parts": ["ENV006_Rock_R004_Moss (clumps seated in the stone: the cap, the diagonal front run, the front-right foot mass, a short back run, two back patches and the foot tufts)"],
                       "baseColorTexture": "rock_r004_albedo", "normalTexture": "rock_r004_normal",
                       "metallic": 0.0, "roughness": 0.97, "specular_blender": 0.08,
                       "paint_srgb": MOSS_SRGB,
                       "paint": "mid yellow-green with clump-to-clump value change (3D value noise, about 15 cm, 0.84 to 1.10); the creases of the cushion relief (the same field the geometry uses) 34 % towards the deep green; up-facing open surfaces lift up to 55 % towards the lit green, most on cushion tops; steep sides and the lip about a third deeper; short-range AO mixes up to 65 % towards the deep green under the lip; long-range AO darkens to 70 % in valleys. No fuzz, no speckle.",
                       "source_relief": "Blender noise bump on object coordinates (scale 34, 4 mm), baked into the normal map: soft lumps of a few centimetres"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts (smart project 80 degrees per part, islands scaled to their 3D area, packed together); Cycles bakes of this model only: AO 0.05 m (128 samples), AO 0.30 m (96 samples), object-space normal, tangent-space normal, curvature and material id, object position; bakes use margin 0 and an 8-texel numpy dilation over texels no face covers; paint style chosen per texel by the nearest material id; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
m["r004_changes_from_r003"] = CHANGES
json.dump(m, open("rock_r004/rock_r004_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
