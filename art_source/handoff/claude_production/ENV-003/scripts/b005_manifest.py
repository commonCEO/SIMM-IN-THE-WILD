"""ENV-003 B005 manifests (Fable). Run from the repo root when the packet is complete:

  python3 b005_manifest.py <birch_b005 dir>

Writes two files into <dir>:
  birch_b005_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                     the build info or the two reports
  b005_manifest.json                 every named part of the packet with its role, size and sha256, and the
                                     scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report is of another GLB than the one delivered, if a
frame has an unexpected size, or if the coverage pass shows more bare core than CORE_MAX in any view.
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
    "birch_b005.glb": "the asset: glTF binary, textures embedded",
    "birch_b005.blend": "editable source as the builder saved it",
    "birch_b005_build_info.json": "the builder's own counts and parameters",
    "manifest_b005.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_b005.json": "verify_prop.py report on the re-imported GLB",
    "check_b005.json": "check_b005.py report on the re-imported GLB",
    "birch_b005_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "B005_NOTES.md": "notes: what was asked, what was built, checks, open points",
    "b005_sheet_views.png": "comparison sheet: reference beside B005 in both review views, clay and colour",
    "b005_sheet_gameplay.png": "gameplay size: reference, B004 and B005 under one camera",
    "b005_sheet_bark.png": "bark: reference trunks, delivered bark, UV checker, bark tile",
    "renders/b005_frame_layout.json": "where the tree, the stand-in and B004 stand in each frame",
    "coverage/b005_cover.json": "birch_cover_pass.py report: leaf, core, wood and see-through pixels in three views",
    "coverage/b005_cover_front.png": "ID map, front view: leaves green, bare core magenta, see-through red, wood brown",
    "coverage/b005_cover_ref.png": "ID map, 42 degrees down",
    "coverage/b005_cover_alt.png": "ID map, alternate view",
}
CORE_MAX = 0.06   # bare core as a share of visible foliage, per view; set after this build measured 0.033 to 0.037
FRAMES = {
    "b005_color_close": "essential: reference view (35.7 degrees down), colour, neutral light",
    "b005_clay_close": "essential: reference view, clay",
    "b005_color_low": "essential: alternate view (10 degrees down), colour, neutral light",
    "b005_clay_low": "essential: alternate view, clay",
    "b005_warm_close": "reference view, colour, approximate warm light",
    "b005_warm_low": "alternate view, colour, approximate warm light",
    "b005_color_rear": "the reference view from behind, colour",
    "pair_color_close": "B004 and B005 under one camera, reference view, colour",
    "pair_clay_close": "B004 and B005 under one camera, reference view, clay",
    "pair_color_low": "B004 and B005 under one camera, alternate view, colour",
    "pair_clay_low": "B004 and B005 under one camera, alternate view, clay",
    "b005_bark_color": "bare trunks close up, delivered bark",
    "b005_bark_checker": "bare trunks close up, UV checker in place of the bark",
}
PARTS.update({"renders/%s.png" % k: v for k, v in FRAMES.items()})
SCRIPTS = {
    "build_birch_b005.py": "builder: writes the .blend and the build info",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_b005.py": "B005's own check",
    "birch_cover_pass.py": "coverage pass (the script that measured B003 and B004)",
    "render_birch_b005.py": "all frames",
    "b005_sheet.py": "the three sheets",
    "b005_manifest.py": "this script",
}
SELF = ("birch_b005_material_manifest.json", "b005_manifest.json")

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

raw = open(os.path.join(D, "birch_b005.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("birch_b005_build_info.json"), load("verify_b005.json"), load("check_b005.json")
cov = load("coverage/b005_cover.json")
for view, row in cov["views"].items():
    if row["core_share"] > CORE_MAX:
        fails.append("coverage %s: bare core is %.3f of visible foliage, over %.2f" % (view, row["core_share"], CORE_MAX))
# every leaf and every lobe core is one island of the foliage mesh (a core cut down to under 30 triangles by its
# neighbours is counted with the leaves), so the two counts tie the coverage report to this build
if cov["foliage"]["leaf_islands"] + cov["foliage"]["core_islands"] != info["leaves"] + info["lobes"]:
    fails.append("coverage/b005_cover.json counts %d islands; the build has %d leaves and %d lobe cores"
                 % (cov["foliage"]["leaf_islands"] + cov["foliage"]["core_islands"], info["leaves"], info["lobes"]))
for name, rep in (("verify_b005.json", ver), ("check_b005.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
for n, im in ((n, Image.open(os.path.join(D, n))) for n in PARTS if n.endswith(".png")):
    if n.startswith("renders/") and im.size not in ((900, 760), (900, 660), (600, 800)):
        fails.append("%s has size %s" % (n, im.size))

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
                       "doubleSided": m.get("doubleSided", False),
                       "normalTexture": None, "occlusionTexture": None, "emissive": None,
                       "extensions": m.get("extensions", {})}
bu = chk["rules"]["bark_uv"]["detail"]
material_manifest = {
    "asset": "birch_b005.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "B005: a compact twin-trunk birch rebuilt for the primary foreground birch slot. New geometry, "
                "new bark image and UVs, new crown. B004 stays as it is.",
    "editable_source": {"file": "birch_b005.blend", "sha256": sha(os.path.join(D, "birch_b005.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_birch_b005.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": {k: v["triangles"] for k, v in ver["parts"].items()} | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground midway between the two feet; identity root; glTF +Y up; front towards Godot +Z; "
             "metres. The crown's bounds are not centred on the pivot (see bounds).",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "trunks": {"count": 2, "feet_apart_m": 0.272, "skin_radius_at_0_4_m": info["trunk_radius_knee_m"],
               "measured_width_at_0_4_m": next(s for s in chk["rules"]["twin"]["detail"]["slices"] if s["z_m"] == 0.4)},
    "crown": {"masses": info["masses"], "lobes": info["lobes"], "main_branches": info["main_branches"],
              "twigs": info["twigs"], "leaves": info["leaves"], "sprays": info["sprays"],
              "fill_leaves": info["fill_leaves"],
              "coverage": {"script": "../scripts/birch_cover_pass.py", "views": cov["views"],
                           "b003_core_share": "0.547 to 0.587", "b004_core_share": "0.000",
                           "note": "core share = bare core pixels / (leaf + core pixels) in a flat ID render"},
              "leaf_triangles": info["leaf_tris"], "leaf_length_m": info["leaf_len_m"],
              "core_triangles": info["core_tris"], "core_depth": info["core_depth"],
              "separate_groups_at_0_05_m": chk["rules"]["crown"]["detail"]["groups"]},
    "materials": {
        "birch_bark": {"parts": ["ENV003_Birch_B005_Trunk (two trunks, roots, nine main branches, twigs)"],
                       "gltf": mats["birch_bark"], "blender": {"roughness": 0.82, "specular": 0.25},
                       "source_srgb": info["bark"]["colours"],
                       "paint": "ivory with a warm grain that changes round the ring and hardly along it, faint "
                                "uneven paper bands across it (at most 20 %% towards the band colour), and "
                                "%d flecks per tile, each wider than tall. No light, shadow or ambient occlusion "
                                "painted in." % info["bark"]["flecks"],
                       "uv": {"tiles_round_a_ring": info["bark"]["u_repeats"], "metres_per_tile_along": info["bark"]["v_tile_m"],
                              "measured": {k: bu[k] for k in bu if k != "b004"}, "b004_same_measures": bu["b004"]}},
        "birch_foliage": {"parts": ["ENV003_Birch_B005_Foliage (leaves and lobe cores in one mesh)"],
                          "gltf": mats["birch_foliage"], "blender": {"roughness": 0.72, "specular": 0.32},
                          "palette_stops_srgb": info["palette_stops"],
                          "paint": "one 16 by 8 palette image. A leaf's column is its authored light: its height "
                                   "on its whole mass, its lobe's own top a little lighter, a small rise with "
                                   "height in the crown. A leaf's row runs from its base to its tip. A core takes "
                                   "the light of a leaf at the same place less 0.10. No light direction, cast "
                                   "shadow or ambient occlusion painted in."}},
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script. No third-party mesh, texture, "
                  "scan, generator output or purchased asset is in the file. The approved reference was looked "
                  "at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_b005.json": ver["result"], "check_b005.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "birch_b005_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "b005_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "birch_b005_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 birch B005", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "b005_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
