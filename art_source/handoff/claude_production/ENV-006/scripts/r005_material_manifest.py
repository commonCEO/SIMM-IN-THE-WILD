"""ENV-006 R005 material manifest writer (Fable). Run from anywhere after the build: python3 r005_material_manifest.py"""
import json, hashlib, struct, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
raw = open("rock_r005/rock_r005.glb", "rb").read(); cl = struct.unpack_from("<I", raw, 12)[0]; j = json.loads(raw[20:20 + cl])
info = json.load(open("rock_r005/rock_r005_build_info.json"))
CHANGES = ("stone: R004's one lopsided dome (R003 had three domes) with 13 unequal soft planes in two tiers in place of "
           "R003's six, so the stone steps out in staggered rounded shoulders; five of the planes look up; six narrow "
           "seams cut between the planes; "
           "moss: seated clumps with cushion and tuft relief in place of R003's one smooth shell; a cap whose edge is "
           "broken by the stone shoulders and comes down to about half the height round the back and sides; a broad "
           "diagonal band of two staggered rows in place of R003's straight run; moss in parts of the seams; two thin "
           "islands; a dense front-right foot cushion; flat cushions and fragments on the ground at the foot; "
           "paint: the same bake method; the stone lighter and warmer on faces that look up, a warm reflected tint low "
           "on steep faces, dark seams; the moss in three tones, warm yellow-green tops, olive half tones and deep "
           "recesses; PBR values as R003.")
m = {"asset": "rock_r005.glb", "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
     "images": {"rock_r005_albedo": {"size": [2048, 2048], "colorspace": "sRGB", "use": "baseColorTexture of both materials"},
                "rock_r005_normal": {"size": [2048, 2048], "colorspace": "Non-Color", "use": "normalTexture of both materials",
                                     "convention": "tangent space, OpenGL +Y (glTF)"}},
     "materials": {
         "rock_stone": {"parts": ["ENV006_Rock_R005_Stone (one boulder with 13 soft planes and six seams, and three small grounded stones)"],
                        "baseColorTexture": "rock_r005_albedo", "normalTexture": "rock_r005_normal",
                        "metallic": 0.0, "roughness": 0.88, "specular_blender": 0.22,
                        "paint_srgb": {"warm_grey": "#A39C91", "cool_grey": "#858A8F", "sun_facing": "#D2CBBD",
                                       "reflected_warm": "#A7957C", "cavity": "#54514C", "worn_edge": "#C8C2B5",
                                       "seam": "#45423D"},
                        "paint": "warm and cool grey mixed by broad 3D value noise and by how far the face looks up; faces that look up move up to 65 % towards the light warm grey and are lighter; a warm reflected tint up to 40 % low on steep faces (below about 0.2 m, from the ground, no direction); short-range AO (0.05 m) mixes up to 45 % towards the cavity grey; long-range AO (0.30 m) darkens to 80 % in valleys and at the foot; down-facing 22 % darker; convex edges that see the sky 40 % towards the worn-edge grey; the seams 80 % towards the seam grey. No light direction or cast shadow painted in.",
                        "source_relief": "Blender noise bump on object coordinates (scale 9, 1.5 mm), baked into the normal map: very restrained"},
         "rock_moss": {"parts": ["ENV006_Rock_R005_Moss (clumps seated in the stone: the cap and its lower ring, the diagonal band and its fragments, the seam patches, two islands, the foot cushions and the ground fragments)"],
                       "baseColorTexture": "rock_r005_albedo", "normalTexture": "rock_r005_normal",
                       "metallic": 0.0, "roughness": 0.97, "specular_blender": 0.08,
                       "paint_srgb": {"olive_mid": "#737E2A", "warm_lit": "#C6CA4E", "deep": "#2F3C16"},
                       "paint": "olive mid tone with clump-to-clump value change (3D value noise, about 15 cm, 0.86 to 1.10); the creases of the cushion relief (the field the geometry uses) 36 % towards the deep green and each tuft's base 22 %; faces that look up and are open lift up to 78 % towards the warm yellow-green, most on cushion and tuft tops; steep sides and the lip a little deeper; short-range AO mixes up to 65 % towards the deep green under the lip; long-range AO darkens to 76 % in valleys; moss in the seams 50 % towards the deep green.",
                       "source_relief": "Blender noise bump on object coordinates (scale 60, 5 mm), baked into the normal map: small lumps, a soft fuzz at play size"}},
     "painted_bake": "one unique UV atlas (TEXCOORD_0) over both parts (smart project 80 degrees per part, islands scaled to their 3D area, packed together); Cycles bakes of this model only: AO 0.05 m (128 samples), AO 0.30 m (96 samples), object-space normal, tangent-space normal, curvature and material id, object position; bakes use margin 0 and an 8-texel numpy dilation over texels no face covers; paint style chosen per texel by the nearest material id; composed in numpy and stored as sRGB bytes.",
     "paint_coverage": info["paint_coverage"], "uv_overlap_px_1024": info["uv_overlap_px_1024"],
     "glb_material_names": [x["name"] for x in j["materials"]], "glb_image_names": [x["name"] for x in j["images"]]}
m["r005_changes_from_r003"] = CHANGES
json.dump(m, open("rock_r005/rock_r005_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
