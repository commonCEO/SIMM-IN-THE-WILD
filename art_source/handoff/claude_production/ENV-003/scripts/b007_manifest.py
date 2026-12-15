"""ENV-003 B007 manifests (Fable). Run from the repo root when the packet is complete:

  python3 b007_manifest.py <birch_b007 dir>

Writes two files into <dir>:
  birch_b007_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                     the build info or the reports
  b007_manifest.json                 every named part of the packet with its role, size and sha256, and the
                                     scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report, the stem and gap measure, the frames or the
reproducibility record are of another GLB than the one delivered, if the frames and the stem and gap measure used
another B006 file than the wood check, if the build info does not describe the delivered GLB (triangle and leaf
counts), or if a frame has an unexpected size.
"""
import hashlib
import io
import json
import os
import struct
import sys

from PIL import Image

D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
load = lambda n: json.load(open(os.path.join(D, n)))

PARTS = {
    "birch_b007.glb": "the asset: glTF binary, textures embedded",
    "birch_b007.blend": "editable source as the builder saved it",
    "birch_b007_build_info.json": "the builder's own counts, parameters, groups and the colours it wrote",
    "manifest_b007.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_b007.json": "verify_prop.py report on the re-imported GLB",
    "check_b007.json": "check_b007.py report on the re-imported GLB and the GLB files: B006's rules on the wood, the wood, the foliage material and the palette texels against B006's GLB, budget, size, the brief's height and left-edge limits, wood seen",
    "reproducibility_b007.json": "a second build from the script into an empty folder: the same GLB byte for byte",
    "birch_b007_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "B007_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "b007_sheet_views.png": "the comparison sheet: the reference's twin birch beside B006 and B007, then the two under one camera in the native, composition, reverse, side and low views",
    "b007_sheet_detail.png": "the crown, tips and low bunches of B006 and B007 at 300 px per metre, both from behind, and the wood proof",
    "b007_sheet_cover.png": "stems, windows, the upper outline's dip, coverage maps and leaf colours against the reference",
    "colour_compare_b007.json": "b007_colour_compare.py report: leaf colours by percentile, reference birch, B006 and B007",
    "stem_gap/stem_gap_b007.json": "b007_stem_gap.py report: wood by height, both stems, windows, open upper crown, outline dip, exposed wood ends; B006 and B007, two views",
    "flow_b007.json": "b007_flow.py report: free-hanging leaves, ladder columns, chains, leaf angles, low bunches' joins to the crown, height profile and tip clearance; B006 and B007, from the GLB files",
    "stem_gap/stem_gap_native_b006.png": "ID map, native projection, B006: wood red, foliage green, windows blue",
    "stem_gap/stem_gap_native_b007.png": "ID map, native projection, B007",
    "stem_gap/stem_gap_composition_b006.png": "ID map, composition view, B006",
    "stem_gap/stem_gap_composition_b007.png": "ID map, composition view, B007",
    "renders/b007_frame_layout.json": "scale, size and every tree's pivot pixel in each frame of render_birch_b007.py, the samples and the GLBs' hashes",
    "coverage/b007_cover.json": "birch_cover_pass.py report (B006's box): leaf, core, wood and see-through pixels in three views",
    "coverage/b007_cover_front.png": "ID map, front view",
    "coverage/b007_cover_ref.png": "ID map, 42 degrees down",
    "coverage/b007_cover_alt.png": "ID map, alternate view",
}
# The packet holds the frames a review needs on their own; the other frames of render_birch_b007.py are inside the
# three sheets and are not stored a second time. The full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: B006 and B007 in the native projection (39.8 degrees down), colour, neutral light", (1000, 600)),
    "pair_clay_native": ("essential: the same in clay", (1000, 600)),
    "pair_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour", (1000, 600)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 600)),
    "pair_warm_native": ("native projection, approximate warm light", (1000, 600)),
    "b007_color_comp": ("B007 alone at the reference's scale (212 px per metre), composition view, neutral (colour compare input)", (760, 800)),
    "b007_warm_comp": ("the same, warm (colour compare input)", (760, 800)),
    "detail_color_b007": ("B007's crown, tips and low bunches at 300 px per metre, neutral", (900, 660)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_birch_b007.py": "builder: writes the .blend and the build info; appends B005's wood from birch_b005.blend, as B006 did",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_b007.py": "B007's own check (self-contained)",
    "birch_cover_pass.py": "coverage pass (the script that measured B003, B004 and B006)",
    "b007_stem_gap.py": "stems, windows, the upper outline and exposed wood ends, with its ID maps",
    "b007_flow.py": "leaf flow and tip clearance from the GLB files",
    "render_birch_b007.py": "all frames",
    "b007_colour_compare.py": "leaf colour percentiles of the reference's twin birch and of the frames",
    "b007_sheet.py": "the three sheets",
    "b007_manifest.py": "this script",
}
SELF = ("birch_b007_material_manifest.json", "b007_manifest.json")

fails = []
have = sorted(os.path.relpath(os.path.join(r, f), D) for r, _, fs in os.walk(D) for f in fs)
for n in PARTS:
    if n not in have and n not in SELF:
        fails.append("missing part %s" % n)
for n in have:
    if n not in PARTS and n not in SELF:
        fails.append("file without a name in the manifest: %s" % n)
for n, role in SCRIPTS.items():
    if not os.path.isfile(os.path.join(HERE, n)):
        fails.append("missing script %s" % n)
if fails:
    print("\n".join(fails))
    sys.exit(1)

raw = open(os.path.join(D, "birch_b007.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("birch_b007_build_info.json"), load("verify_b007.json"), load("check_b007.json")
cov, sgp = load("coverage/b007_cover.json"), load("stem_gap/stem_gap_b007.json")
lay, rpr = load("renders/b007_frame_layout.json"), load("reproducibility_b007.json")
for name, rep in (("verify_b007.json", ver), ("check_b007.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
for rule in ("wood_frozen", "material", "budget", "near_b006", "limits"):
    if not chk["rules"][rule]["pass"]:
        fails.append("check rule %s is not PASS" % rule)
if "build_info" not in chk["rules"]["material"]["detail"]["palette"]:
    fails.append("check_b007.json was made without the build info")
b5_sha = chk["rules"]["wood_frozen"]["detail"]["b006_glb_sha256"]
for name, rep in (("stem_gap/stem_gap_b007.json", sgp), ("renders/b007_frame_layout.json", lay)):
    if rep.get("glb_sha256", {}).get("b007") != glb_sha:
        fails.append("%s is of another GLB" % name)
    if rep.get("glb_sha256", {}).get("b006") != b5_sha:
        fails.append("%s used another B006 than the wood check" % name)
flw = load("flow_b007.json")
if flw["b007"]["glb_sha256"] != glb_sha or flw["b006"]["glb_sha256"] != b5_sha:
    fails.append("flow_b007.json is of other GLBs")
if cov.get("glb") != "birch_b007.glb":
    fails.append("coverage/b007_cover.json is a report of %s" % cov.get("glb"))
if cov["foliage"]["leaf_islands"] != info["leaves"]:
    fails.append("the coverage pass counts %d leaves; the build has %d" % (cov["foliage"]["leaf_islands"], info["leaves"]))
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_b007.json does not show this GLB built twice")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Birch_B007_Trunk"), tri.get("ENV003_Birch_B007_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("birch_b007_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["foliage_tris"], tri))
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
images = {}
for im in gj["images"]:
    bv = gj["bufferViews"][im["bufferView"]]
    b = raw[bin0 + bv.get("byteOffset", 0):bin0 + bv.get("byteOffset", 0) + bv["byteLength"]]
    pil = Image.open(io.BytesIO(b))
    images[im["name"]] = {"size": list(pil.size), "mode": pil.mode, "mime": im.get("mimeType"),
                          "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "embedded": True}
mats = {}
for m in gj["materials"]:
    pbr = m["pbrMetallicRoughness"]
    tex = gj["textures"][pbr["baseColorTexture"]["index"]]
    mats[m["name"]] = {"baseColorTexture": gj["images"][tex["source"]]["name"],
                       "metallicFactor": pbr.get("metallicFactor", 1.0),
                       "roughnessFactor": round(pbr.get("roughnessFactor", 1.0), 4),
                       "doubleSided": m.get("doubleSided", False), "alphaMode": m.get("alphaMode", "OPAQUE"),
                       "normalTexture": None, "occlusionTexture": None, "emissive": None,
                       "extensions": m.get("extensions", {})}
R = chk["rules"]
P = info["params"]
material_manifest = {
    "asset": "birch_b007.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "B007: B006's twin birch with new leaf tips, crests and puffs, to Codex's brief at ceff052. The "
                "wood is B005's as in B006, appended unchanged; the two-mesh split, the materials' names and "
                "settings, the palette, the pivot and transforms are B006's. B006, the 13 B004 background birches "
                "and every other asset stay as they are.",
    "editable_source": {"file": "birch_b007.blend", "sha256": sha(os.path.join(D, "birch_b007.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_birch_b007.py", "seed": info["seed"], "wood_from": info["wood_from"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground midway between the two feet; identity root; glTF +Y up; metres; front towards Godot +Z. "
             "B006's pivot and transforms.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "wood_frozen": R["wood_frozen"]["detail"]["equal"],
    "near_b006": R["near_b006"]["detail"],
    "limits": R["limits"]["detail"],
    "flow": {"b007": {k: v for k, v in flw["b007"].items() if k != "glb_sha256"},
             "b006": {k: v for k, v in flw["b006"].items() if k != "glb_sha256"}},
    "wood_seen": R["wood_seen"]["detail"],
    "reported_not_ruled": chk["reported"],
    "stems_and_gaps": sgp["views"],
    "crown": {"groups": info["groups"], "named_groups": info["main_groups"], "leaves": info["leaves"],
              "spray_leaves": info["spray_leaves"], "fill_leaves": info["fill_leaves"],
              "tips": info["tips"], "tip_leaves": info["tip_leaves"], "crest_tips": info["crest_tips"],
              "crest_leaves": info["crest_leaves"], "link_sprays": info["link_sprays"],
              "link_leaves": info["link_leaves"], "tip_reach_m": info["tip_reach_m"],
              "limit_hits": info["limit_hits"],
              "core_triangles": info["core_tris"], "leaf_triangles": info["leaf_tris"],
              "leaf_triangles_each": info["leaf_tris_each"], "cascades": info["cascades"],
              "wood_ends_inside_crown": info["wood_ends_inside_crown"],
              "coverage": {"script": "../scripts/birch_cover_pass.py", "views": cov["views"],
                           "note": "core share = core pixels / (leaf + core pixels) in a flat ID render; an island "
                                   "of 30 triangles or more counts as core"},
              "parameters": P},
    "materials": {
        "birch_bark": {"parts": ["ENV003_Birch_B007_Trunk (B006's two trunks, roots, branches and twigs, unchanged)"],
                       "gltf": mats["birch_bark"], "blender": {"roughness": 0.82, "specular": 0.25},
                       "paint": "B005's bark image birch_bark_b005, unchanged (as in B006)."},
        "birch_foliage": {"parts": ["ENV003_Birch_B007_Foliage (leaves, tips and the groups' cores in one mesh)"],
                          "gltf": mats["birch_foliage"], "blender": {"roughness": 0.72, "specular": 0.32},
                          "palette_stops_srgb": info["palette_stops"], "palette_encoding": info["palette_encoding"],
                          "palette_darkest_and_lightest_texel": [R["material"]["detail"]["palette"]["darkest"],
                                                                 R["material"]["detail"]["palette"]["lightest"]],
                          "paint": "B006's 16 by 8 palette image, texel for texel: a leaf's column is its authored "
                                   "light (height on its group and on its cascade, and a lift of %.2f on a puff's "
                                   "crown; no term knows a compass direction), its row the place along the leaf; an "
                                   "underside sits %.1f columns lower, a tip starts %.2f lighter than its group and "
                                   "darkens by %.2f to its end, a core sits %.2f under the leaves."
                                   % (P["puff_light"], P["under_dark_columns"], P["tip_lift"], P["tip_dark"], P["core_dark"]),
                          "normals": "custom: each leaf vertex leans %.2f towards its form's normal, which is the "
                                     "normal of the group's puffed surface with %.2f of the cascade's; the top and the underside of a leaf "
                                     "have their own corners, and each side's normal leans at least to %.2f cosine "
                                     "towards that side" % (P["normal_form"], P["normal_cascade"], P["normal_side_min_cos"])}},
    "colour_encoding": "the palette holds sRGB values as authored, as in B006; the bark image is B005's and unchanged.",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "The wood and bark image are B005's, appended from birch_b005.blend as in B006; the foliage and "
                  "palette are computed by the script. No third-party mesh, texture, scan, generator output or purchased asset "
                  "is in the file. The approved reference was looked at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_b007.json": ver["result"], "check_b007.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "birch_b007_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "b007_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "birch_b007_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 birch B007", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "b007_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
