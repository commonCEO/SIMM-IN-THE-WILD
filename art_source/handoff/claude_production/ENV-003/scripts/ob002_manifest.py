"""ENV-003 OB002 manifests (Fable). Run from the repo root when the packet is complete:

  python3 ob002_manifest.py <oak_ob002 dir>

Writes two files into <dir>:
  oak_ob002_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  ob002_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report, the overlap measure, the frames or the
reproducibility record are of another GLB than the one delivered, if the frames and the overlap measure used other
OB001 or OP004 files than the wood check, if the build info does not describe the delivered GLB (triangle counts),
if a frame has an unexpected size, or if the coverage pass shows more of the supporting volume than CORE_MAX in any
view.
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
    "oak_ob002.glb": "the asset: glTF binary, textures embedded",
    "oak_ob002.blend": "editable source as the builder saved it",
    "oak_ob002_build_info.json": "the builder's own counts, parameters and the colours it wrote",
    "manifest_ob002.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_ob002.json": "verify_prop.py report on the re-imported GLB",
    "check_ob002.json": "check_ob002.py report on the re-imported GLB: OB001's rules, the wood against OB001's GLB, the palette against OB001's",
    "reproducibility_ob002.json": "a second build from the script into an empty folder: the same GLB byte for byte",
    "oak_ob002_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OB002_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "ob002_sheet_views.png": "the comparison sheet: the reference's background oaks beside OB001, OB002 and OP004 in the native, composition, reverse and low views, and the back rows",
    "ob002_sheet_overlap.png": "OB001's overlap test with OP004 in the primary slot: OB001 and OB002 as the neighbours, warm and clay, and the ID renders",
    "ob002_sheet_detail.png": "the lower front of OB001 and OB002 at 300 px per metre in three lights, and the wood proof",
    "colour_compare_ob002.json": "ob002_colour_compare.py report: leaf and bark colours by percentile, reference and native frames",
    "overlap/overlap_ob002.json": "ob002_overlap.py report: how much of OP004 shows with OB001 and with OB002 as neighbours, two cameras",
    "overlap/overlap_id_native_ob1.png": "ID render, native projection, OB001 as neighbours: OP004 foliage green, wood red, neighbours blue",
    "overlap/overlap_id_native_ob2.png": "ID render, native projection, OB002 as neighbours",
    "overlap/overlap_id_composition_ob1.png": "ID render, composition view, OB001 as neighbours",
    "overlap/overlap_id_composition_ob2.png": "ID render, composition view, OB002 as neighbours",
    "renders/ob002_frame_layout.json": "scale, size, every tree's pivot pixel and foliage box in each of the 32 frames, the samples and the GLBs' hashes",
    "coverage/ob002_cover.json": "birch_cover_pass.py report: leaf, volume, wood and see-through pixels in three views",
    "coverage/ob002_cover_front.png": "ID map, front view: leaves green, supporting volume magenta, see-through red, wood brown",
    "coverage/ob002_cover_ref.png": "ID map, 42 degrees down",
    "coverage/ob002_cover_alt.png": "ID map, alternate view",
}
# The coverage pass counts an island of 30 triangles or more as core: here that is the supporting volume of each of
# the sixteen clusters, shown on purpose in the creases between groups (the dark soft joins Codex asked for). The
# limits were set after this build was measured and guard a later build against showing more of it. For scale,
# the same pass on OP004 gives 0.161 front, 0.122 ref and 0.110 alt, and on OB001 0.064, 0.037 and 0.057.
CORE_MAX = {"ref": 0.17, "front": 0.19, "alt": 0.19}
# The packet holds the frames a review needs on their own. The other frames of render_oak_ob002.py are inside the
# three sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "trio_color_native": ("essential: OB001, OB002, OP004 in the native projection (39.8 degrees down), colour, neutral light", (1200, 680)),
    "trio_clay_native": ("essential: the same in clay", (1200, 680)),
    "trio_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour, neutral light", (1200, 680)),
    "trio_clay_comp": ("essential: alternate view, clay", (1200, 680)),
    "trio_warm_native": ("native projection, colour, approximate warm light", (1200, 680)),
    "overlap_warm_native_ob1": ("the overlap test with OB001 as neighbours of OP004, native projection, warm", (1000, 680)),
    "overlap_warm_native_ob2": ("the overlap test with OB002 as neighbours of OP004, native projection, warm", (1000, 680)),
    "row_warm_native_ob2": ("the back row: five OB002 at five yaws, native projection, warm", (1760, 620)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_oak_ob002.py": "builder: writes the .blend and the build info; appends OB001's wood from oak_ob001.blend",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_ob002.py": "OB002's own check (OB001's rules carried over, self-contained)",
    "birch_cover_pass.py": "coverage pass (the script that measured the birches, OP001, OP002 and OB001)",
    "render_oak_ob002.py": "all frames",
    "ob002_overlap.py": "the overlap measure and its ID renders",
    "ob002_sheet.py": "the three sheets",
    "ob002_colour_compare.py": "colour percentiles of the reference's background oaks and of the native frames",
    "ob002_manifest.py": "this script",
}
SELF = ("oak_ob002_material_manifest.json", "ob002_manifest.json")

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

raw = open(os.path.join(D, "oak_ob002.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("oak_ob002_build_info.json"), load("verify_ob002.json"), load("check_ob002.json")
cov = load("coverage/ob002_cover.json")
ovl = load("overlap/overlap_ob002.json")
lay = load("renders/ob002_frame_layout.json")
rpr = load("reproducibility_ob002.json")
for view, row in cov["views"].items():
    if row["core_share"] > CORE_MAX[view]:
        fails.append("coverage %s: the volume is %.3f of visible foliage, over %.2f" % (view, row["core_share"], CORE_MAX[view]))
if cov.get("glb") != "oak_ob002.glb":
    fails.append("coverage/ob002_cover.json is a report of %s" % cov.get("glb"))
# every leaf is one island of the foliage mesh (8 or 14 triangles) and every cluster's volume is one (over 30)
want_isl = (info["leaves"], len(info["volumes"]))
if (cov["foliage"]["leaf_islands"], cov["foliage"]["core_islands"]) != want_isl:
    fails.append("coverage/ob002_cover.json counts %d small and %d large islands; the build has %d leaves and %d volumes"
                 % (cov["foliage"]["leaf_islands"], cov["foliage"]["core_islands"], *want_isl))
for name, rep in (("verify_ob002.json", ver), ("check_ob002.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
if "build_info" not in chk["rules"]["colours"]["detail"]:
    fails.append("check_ob002.json was made without the build info")
for rule in ("wood_frozen", "palette_same"):
    if not chk["rules"][rule]["pass"]:
        fails.append("check rule %s is not PASS" % rule)
ob1_sha = chk["rules"]["wood_frozen"]["detail"]["ob001_glb_sha256"]
for name, rep in (("overlap/overlap_ob002.json", ovl), ("renders/ob002_frame_layout.json", lay)):
    if rep.get("glb_sha256", {}).get("ob002") != glb_sha:
        fails.append("%s is of another GLB" % name)
    if rep.get("glb_sha256", {}).get("ob001") != ob1_sha:
        fails.append("%s used another OB001 than the wood check" % name)
if lay["glb_sha256"].get("op004") != ovl["glb_sha256"].get("op004"):
    fails.append("the frames and the overlap measure used different OP004 files")
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_ob002.json does not show this GLB built twice")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OB002_Trunk"), tri.get("ENV003_Oak_OB002_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_ob002_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["foliage_tris"], tri))
if info.get("look", {}).get("side_gain") != 0.0:
    fails.append("the build info is not of a build without a side term")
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
                       "doubleSided": m.get("doubleSided", False),
                       "normalTexture": None, "occlusionTexture": None, "emissive": None,
                       "extensions": m.get("extensions", {})}
R = chk["rules"]
col = R["colours"]["detail"]
P = info["params"]
material_manifest = {
    "asset": "oak_ob002.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OB002: OB001's background oak with a new crown of foliage, to Codex's brief at ae431fc. The wood is "
                "OB001's, appended unchanged; the layout, light, palette and material settings are OB001's. OB001, "
                "OP004 and every other asset stay as they are.",
    "editable_source": {"file": "oak_ob002.blend", "sha256": sha(os.path.join(D, "oak_ob002.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_ob002.py", "seed": info["seed"], "wood_from": info["wood_from"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground under the trunk's foot, which stands on the pivot's axis; identity root; glTF +Y up; "
             "metres. The tree has no front: its light is authored without a side and the slots may turn it. "
             "OB001's pivot, transforms and dimensions.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "wood_frozen": R["wood_frozen"]["detail"]["equal"],
    "palette_same_as_ob001": {k: R["palette_same"]["detail"][k] for k in ("factors_equal", "worst_texel_difference")},
    "clearance": R["clearance"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "wood_seen_native_projection": R["wood_seen"]["detail"],
    "light_without_a_side": R["any_yaw"]["detail"],
    "shading_normals": R["normals"]["detail"],
    "overlap_beside_op004": ovl["views"],
    "reported_not_ruled": chk["reported"],
    "crown": {"masses": info["masses"], "lobes": info["lobes"], "twigs": info["twigs"],
              "volumes": info["volumes"], "volume_triangles": info["volume_tris"],
              "leaves": info["leaves"], "leaves_with_underside": info["leaves_with_underside"],
              "leaves_on_outline": info["leaves_on_outline"], "leaves_on_face": info["leaves_on_face"],
              "units": info["units"], "fill_leaves": info["fill_leaves"], "overlap_leaves": info["overlap_leaves"],
              "leaves_left_out": info["leaves_left_out"],
              "coverage": {"script": "../scripts/birch_cover_pass.py", "views": cov["views"],
                           "note": "core share = supporting volume pixels / (leaf + volume pixels) in a flat ID render"},
              "leaf_triangles": info["leaf_tris"], "leaf_triangles_each": info["leaf_tris_each"],
              "parameters": P},
    "materials": {
        "oak_ob002_bark": {"parts": ["ENV003_Oak_OB002_Trunk (OB001's trunk, roots, limbs, leader, boughs and twigs, unchanged)"],
                           "gltf": mats["oak_ob002_bark"], "blender": {"roughness": 0.88, "specular": 0.20},
                           "image_mean_srgb": col["bark_mean"],
                           "paint": "OB001's bark image, unchanged."},
        "oak_ob002_foliage": {"parts": ["ENV003_Oak_OB002_Foliage (leaves and the sixteen supporting volumes in one mesh)"],
                              "gltf": mats["oak_ob002_foliage"], "blender": {"roughness": 0.74, "specular": 0.30},
                              "palette_stops_srgb": info["palette_stops"],
                              "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                              "light_parameters": info["look"],
                              "paint": "OB001's 16 by 8 palette image and encoding. A leaf's column is its authored "
                                       "light (OB001's terms, none of which knows a compass direction); a volume "
                                       "sits %.2f under the leaves' light and %.2f further where two lobes meet."
                                       % (P["volume_dark"], P["crease_dark"]),
                              "normals": "custom: each leaf vertex leans %.2f towards its form's normal, which is "
                                         "the lobe's normal with %.2f of the cluster's"
                                         % (info["look"]["normal_form"], info["look"]["normal_mass"])}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours, kept from OP001).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "The wood and bark image are OB001's, appended from oak_ob001.blend; the foliage and palette are "
                  "computed by the script. No third-party mesh, texture, scan, generator output or purchased asset "
                  "is in the file. The approved reference was looked at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_ob002.json": ver["result"], "check_ob002.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "oak_ob002_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "ob002_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_ob002_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OB002", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "ob002_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
