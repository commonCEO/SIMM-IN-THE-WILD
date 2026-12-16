"""ENV-003 OB003 manifests (Fable). Run from the repo root when the packet is complete:

  python3 ob003_manifest.py <oak_ob003 dir>

Writes two files into <dir>:
  oak_ob003_material_manifest.json  materials, images, counts, bounds, roots and build facts, each read from the GLB,
                                    the build info or the reports
  ob003_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS, if a report, the measurements, the frames or the
reproducibility record are of another GLB than the one delivered, if the measurements or the frames used another
OB002 file than the check, if the build info does not describe the delivered GLB (triangle counts), if the new wood
has a face that points into the wood, if a frame has an unexpected size, or if the GLB itself does not hold each
named part (the root, the trunk with oak_ob003_bark, the foliage with oak_ob003_foliage) exactly once, without a
transform and with nothing else beside them (no other node, material, animation, skin or camera).
damage_ob003.py damages copies of the packet and confirms that this script catches each case.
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
    "oak_ob003.glb": "the asset: glTF binary, textures embedded",
    "oak_ob003.blend": "editable source as the builder saved it",
    "oak_ob003_build_info.json": "the builder's own counts, parameters and radial bounds of the new wood",
    "manifest_ob003.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_ob003.json": "verify_prop.py report on the re-imported GLB",
    "check_ob003.json": "check_ob003.py report on the re-imported GLB: roots, contact, OB002's rules, the kept wood, frozen foliage and same materials against OB002's GLB",
    "reproducibility_ob003.json": "a second build from the script into an empty folder and a second export: the same GLB byte for byte",
    "ob003_measurements.json": "ob003_measure.py report: OB002's and OB003's lower wood every 0.05 m up to 1.40 m (solid pieces, area, middle, outline radius, furthest vertex), roots, footprint at the ground, foliage hashes",
    "oak_ob003_material_manifest.json": "materials, images, counts, bounds and roots (written by this script)",
    "OB003_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "ob003_sheet_views.png": "the comparison sheet: three painted oaks' feet beside OB002 and OB003 in the native, composition, reverse and low views",
    "ob003_sheet_close.png": "the lower 1.4 m of OB002 and OB003 at 300 px per metre in five views and three lights, and the wood proof",
    "ob003_sheet_bases.png": "three OB003 bases turned by 0, 125 and 250 degrees on flat ground in four views against OB002's, and the back rows",
    "renders/ob003_frame_layout.json": "scale, size, every tree's pivot pixel and foliage box in each of the 43 frames, the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The other frames of render_oak_ob003.py are inside the
# three sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: OB002 and OB003 in the native projection (39.8 degrees down), colour, neutral light", (1000, 680)),
    "pair_clay_native": ("essential: the same in clay", (1000, 680)),
    "pair_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour, neutral light", (1000, 680)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 680)),
    "pair_warm_native": ("native projection, colour, approximate warm light", (1000, 680)),
    "close_warm_native_ob3": ("OB003's lower 1.4 m, wood only, 300 px per metre, native direction, warm", (720, 600)),
    "bases_warm_native_ob3": ("three OB003 bases turned by 0, 125 and 250 degrees, wood only, native direction, warm", (1200, 520)),
    "row_warm_native_ob3": ("the back row: five OB003 at five yaws, native projection, warm", (1760, 620)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_oak_ob003.py": "builder: writes the .blend and the build info; appends OB002's two objects from oak_ob002.blend",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_ob003.py": "OB003's own check (self-contained; shares no code with the builder)",
    "ob003_measure.py": "the measurements of OB002's and OB003's lower wood",
    "render_oak_ob003.py": "all frames",
    "ob003_sheet.py": "the three sheets",
    "ob003_manifest.py": "this script",
    "damage_ob003.py": "damages copies of the packet and confirms that this script catches each case",
}
SELF = ("oak_ob003_material_manifest.json", "ob003_manifest.json")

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

raw = open(os.path.join(D, "oak_ob003.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("oak_ob003_build_info.json"), load("verify_ob003.json"), load("check_ob003.json")
mea = load("ob003_measurements.json")
lay = load("renders/ob003_frame_layout.json")
rpr = load("reproducibility_ob003.json")
for name, rep in (("verify_ob003.json", ver), ("check_ob003.json", chk)):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
if "build_info" not in chk["rules"]["colours"]["detail"]:
    fails.append("check_ob003.json was made without the build info")
for rule in ("roots", "contact", "wood_kept", "foliage_frozen", "materials_same"):
    if not chk["rules"][rule]["pass"]:
        fails.append("check rule %s is not PASS" % rule)
ob2_sha = chk["rules"]["wood_kept"]["detail"]["ob002_glb_sha256"]
if mea["ob003"]["sha256"] != glb_sha or lay["glb_sha256"].get("ob003") != glb_sha:
    fails.append("the measurements or the frames are of another GLB")
if mea["ob002"]["sha256"] != ob2_sha or lay["glb_sha256"].get("ob002") != ob2_sha:
    fails.append("the measurements or the frames used another OB002 than the check")
if not mea["foliage"]["identical"]:
    fails.append("ob003_measurements.json finds the foliage changed")
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_ob003.json does not show this GLB built twice")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OB003_Trunk"), tri.get("ENV003_Oak_OB003_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_ob003_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["foliage_tris"], tri))
if info["new_wood"]["faces_against_the_field"] != 0:
    fails.append("the new wood has %d faces that point into the wood" % info["new_wood"]["faces_against_the_field"])
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
# the named parts, read from the GLB itself: each exactly once, with its own material, and nothing else
NAMED = {"ENV003_Oak_OB003": None, "ENV003_Oak_OB003_Trunk": "oak_ob003_bark",
         "ENV003_Oak_OB003_Foliage": "oak_ob003_foliage"}
names = [n.get("name") for n in gj["nodes"]]
for part, mat in NAMED.items():
    if names.count(part) != 1:
        fails.append("part %s found %d times in the GLB" % (part, names.count(part)))
extra = [n for n in names if n not in NAMED]
if extra:
    fails.append("extra nodes in the GLB: %s" % extra)
for n in gj["nodes"]:
    want = NAMED.get(n.get("name"), "")
    if "mesh" in n:
        got = sorted({gj["materials"][p["material"]]["name"] for p in gj["meshes"][n["mesh"]]["primitives"]})
        if got != [want]:
            fails.append("node %s has materials %s, not [%r]" % (n.get("name"), got, want))
    elif want:
        fails.append("node %s has no mesh" % n.get("name"))
    if any(k in n for k in ("translation", "rotation", "scale", "matrix")):
        fails.append("node %s has a transform" % n.get("name"))
for k in ("animations", "skins", "cameras"):
    if gj.get(k):
        fails.append("the GLB holds %s" % k)
if sorted(m["name"] for m in gj["materials"]) != ["oak_ob003_bark", "oak_ob003_foliage"]:
    fails.append("materials %s" % sorted(m["name"] for m in gj["materials"]))
if fails:
    print("\n".join(fails))
    sys.exit(1)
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
    "asset": "oak_ob003.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OB003: OB002's background oak with a new lower trunk and five roots, to Codex's dispatch at 9ffd03b. "
                "The foliage, the palette, the fork and the wood above about 1.2 m are OB002's; the wood below is "
                "new and meets the kept wood in a stitched seam from 0.92 m to 1.39 m. OB002, OP004 and every other "
                "asset stay as they are.",
    "editable_source": {"file": "oak_ob003.blend", "sha256": sha(os.path.join(D, "oak_ob003.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_ob003.py", "from": info["from"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "new_wood": info["new_wood"]["triangles"],
                        "kept_wood": info["kept_wood"]["triangles"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground at the centre of the trunk's foot; identity root; glTF +Y up; metres. The tree has no "
             "front and the slots may turn it. OB002's pivot, transforms and dimensions.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "roots": {"at_0_03_m": R["roots"]["detail"], "contact": R["contact"]["detail"],
              "authored": P["roots"],
              "note": "authored directions are Blender plan angles from +X anticlockwise where a root leaves the "
                      "trunk; each turns by turn_deg towards its toe. An authored reach is the toe's tip; the toe "
                      "sinks under the ground, so the reach measured 3 cm up is shorter."},
    "lower_wood_by_height": mea["ob003"]["by_height"],
    "ob002_lower_wood_by_height": mea["ob002"]["by_height"],
    "wood_kept": R["wood_kept"]["detail"],
    "foliage_frozen": R["foliage_frozen"]["detail"]["equal"],
    "materials_same_as_ob002": R["materials_same"]["detail"],
    "trunk": R["trunk"]["detail"],
    "clearance": R["clearance"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "wood_seen_native_projection": R["wood_seen"]["detail"],
    "shading_normals": R["normals"]["detail"],
    "bark_mapping": R["bark_uv"]["detail"],
    "reported_not_ruled": chk["reported"],
    "parameters": P,
    "materials": {
        "oak_ob003_bark": {"parts": ["ENV003_Oak_OB003_Trunk (OB002's wood above about 1.2 m, unchanged; new lower trunk and five roots)"],
                           "gltf": mats["oak_ob003_bark"], "image_mean_srgb": col["bark_mean"],
                           "paint": "OB002's bark image, unchanged (renamed). The new wood is mapped by OB002's "
                                    "convention: v is wood length along OB001's trunk chain over 5.6 m, u three "
                                    "tiles round the axis with the wrap line at the back."},
        "oak_ob003_foliage": {"parts": ["ENV003_Oak_OB003_Foliage (OB002's foliage, byte for byte)"],
                              "gltf": mats["oak_ob003_foliage"],
                              "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                              "paint": "OB002's 16 by 8 palette image, unchanged (renamed)."}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours, kept from OP001).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "The foliage, the upper wood, the bark image and the palette are OB002's, appended from "
                  "oak_ob002.blend; the lower wood is computed by the script from a distance field (a trunk about a "
                  "moving axis and five tapered root tubes, joined smoothly), meshed by surface nets and reduced. No "
                  "third-party mesh, texture, scan, generator output or purchased asset is in the file. The approved "
                  "reference was looked at; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_ob003.json": ver["result"], "check_ob003.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "oak_ob003_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "ob003_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
rows.append({"part": "oak_ob003_material_manifest.json", "role": "materials, images, counts, bounds and roots (written by this script)",
             "bytes": os.path.getsize(os.path.join(D, "oak_ob003_material_manifest.json")),
             "sha256": sha(os.path.join(D, "oak_ob003_material_manifest.json"))})
if fails:
    os.remove(os.path.join(D, "oak_ob003_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OB003", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "ob003_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
