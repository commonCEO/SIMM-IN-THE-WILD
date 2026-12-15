"""ENV-003 OP003 manifests (Fable). Run from the repo root when the packet is complete:

  python3 op003_manifest.py <oak_op003 dir>

Writes two files into <dir>:
  oak_op003_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                    the build info or the reports
  op003_manifest.json               every named part of the packet with its role, size and sha256, and the
                                    scripts that made it
Stops with exit 1, writing neither file, if a named part is missing or appears twice, if a file in the packet has no
name here, if two parts hold the same bytes, if a report is not PASS or is of another GLB, if the build info does
not describe the delivered GLB (triangle counts), if the wood is not OP002's (check rule wood_frozen, and the two
wood frames must not differ by one pixel), if the two recorded builds differ, or if a frame has an unexpected size.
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
    "oak_op003.glb": "the asset: glTF binary, textures embedded",
    "oak_op003.blend": "editable source as the builder saved it",
    "oak_op003_build_info.json": "the builder's own counts, parameters and the colours it wrote",
    "manifest_op003.json": "input of verify_prop.py: root, parts, materials, triangle limit",
    "verify_op003.json": "verify_prop.py report on the re-imported GLB",
    "check_op003.json": "check_op003.py report on the re-imported GLB and on the GLB files: OP002's rules, frozen wood, tangents",
    "reproducibility_op003.json": "two separate builds and exports and the sha256 of each GLB",
    "op003_measures.json": "op003_sheet.py measures: foliage colour, fine contrast and broad light, wood frames, envelope",
    "oak_op003_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "OP003_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "op003_comparison.png": "comparison sheet: reference, OP002 and OP003 at native size and magnified, warm and clay",
    "op003_views.png": "OP002 against OP003: composition view, from behind, low view; colour, clay, warm",
    "op003_close.png": "the lowest front cluster at 600 px per metre: native direction and leaf profile, OP002 against OP003",
    "op003_wood_clearance.png": "OP002's and OP003's wood under one camera with their difference; clearance frames",
    "renders/op003_frame_layout.json": "where the tree and the stand-ins stand in each frame, and the samples",
}
FRAMES = {}
for tree in ("op002", "op003"):
    for view in ("native", "comp"):
        for kind in ("clay", "color", "warm"):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s view" % (tree.upper(), kind, view), (900, 600))
    for view in ("reverse", "low"):
        for kind in ("clay", "color"):
            FRAMES["%s_%s_%s" % (tree, kind, view)] = ("%s, %s, %s view" % (tree.upper(), kind, view), (900, 600))
    FRAMES["mask_%s_native" % tree] = ("%s, native: wood red, foliage green (for the measures)" % tree.upper(), (900, 600))
    for kind in ("clay", "color", "warm"):
        for view in ("native", "profile"):
            FRAMES["close_%s_%s_%s" % (tree, kind, view)] = ("%s, lowest front cluster, %s, %s, 600 px per metre" % (tree.upper(), kind, view), (640, 480))
    FRAMES["wood_%s" % tree] = ("%s's wood alone, low direction, 300 px per metre" % tree.upper(), (600, 800))
FRAMES["clear_front"] = ("clearance: level camera from the front, check figures at contact right and left", (900, 660))
FRAMES["clear_side"] = ("clearance: level camera from the side, check figures at contact back and front", (900, 660))
ESSENTIAL = ("op003_clay_native", "op003_color_native", "op003_clay_comp", "op003_color_comp")
for k, (role, size) in FRAMES.items():
    PARTS["renders/%s.png" % k] = ("essential: " if k in ESSENTIAL else "") + role
SCRIPTS = {
    "build_oak_op003.py": "builder: writes the .blend and the build info (OP002's layout code copied without a change)",
    "build_oak_op002.py": "OP002's builder: the source of the copied layout code and of the wood",
    "../../ENV-004/scripts/export_glb.py": "one-thread GLB export of the saved .blend",
    "../../ENV-004/scripts/verify_prop.py": "re-import verifier",
    "check_op003.py": "OP003's own check",
    "render_oak_op003.py": "all frames",
    "op003_sheet.py": "measures and the four sheets",
    "op003_manifest.py": "this script",
}
SELF = ("oak_op003_material_manifest.json", "op003_manifest.json")

fails = []
have = sorted(os.path.relpath(os.path.join(r, f), D) for r, _, fs in os.walk(D) for f in fs)
for n in PARTS:
    if n not in have and n not in SELF:
        fails.append("missing part %s" % n)
for n in have:
    if n not in PARTS and n not in SELF:
        fails.append("file without a name in the manifest: %s" % n)
for n in SCRIPTS:
    if not os.path.isfile(os.path.join(HERE, n)):
        fails.append("missing script %s" % n)
if fails:
    print("\n".join(fails))
    sys.exit(1)

raw = open(os.path.join(D, "oak_op003.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk, meas, rep = (load("oak_op003_build_info.json"), load("verify_op003.json"), load("check_op003.json"),
                             load("op003_measures.json"), load("reproducibility_op003.json"))
for name, r_ in (("verify_op003.json", ver), ("check_op003.json", chk)):
    if r_.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if r_.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Oak_OP003_Trunk"), tri.get("ENV003_Oak_OP003_Foliage")) != (info["trunk_tris"], info["foliage_tris"]):
    fails.append("oak_op003_build_info.json counts %d and %d triangles; the GLB has %s" % (info["trunk_tris"], info["foliage_tris"], tri))
if not chk["rules"].get("wood_frozen", {}).get("pass"):
    fails.append("check rule wood_frozen did not pass")
if meas["wood_frames"]["pixels_that_differ"] != 0:
    fails.append("the two wood frames differ in %d pixels" % meas["wood_frames"]["pixels_that_differ"])
if len({b["glb_sha256"] for b in rep["builds"]}) != 1 or rep["builds"][0]["glb_sha256"] != glb_sha:
    fails.append("the recorded builds differ, or are not of the delivered GLB")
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
material_manifest = {
    "asset": "oak_op003.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "OP003: a new crown for the interactive hero oak left of the tent, after Codex's native review at "
                "c3e0d41. The wood is OP002's object as it is; the leaf layout is OP002's; the foliage is new. OP002 "
                "and every other asset stay as they are.",
    "editable_source": {"file": "oak_op003.blend", "sha256": sha(os.path.join(D, "oak_op003.blend")),
                        "note": "exported on one thread with ../../ENV-004/scripts/export_glb.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_oak_op003.py", "seed": info["seed"], "wood_from": info["wood_from"]},
    "reproducibility": rep,
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "OP002's: on the ground under the trunk's foot; identity root; glTF +Y up; front towards Godot +Z; "
             "metres. The crown reaches further to the left (-X) than to the right, away from the tent.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "wood_frozen": R["wood_frozen"]["detail"],
    "wood_frames": meas["wood_frames"],
    "trunk": {"measured_slices": R["trunk"]["detail"]["slices"], "roots": R["roots"]["detail"], "fork": R["fork"]["detail"]},
    "clearance": R["clearance"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "tent_gap_native_projection": R["tent_gap"]["detail"],
    "wood_seen_native_projection": R["wood_seen"]["detail"],
    "tangents": R["tangents"]["detail"],
    "reported_not_ruled": chk["reported"],
    "crown": {"masses": info["masses"], "volumes": info["volumes"], "lobes": info["lobes"], "twigs": info["twigs"],
              "leaves": info["leaves"], "cap_leaves": info["cap_leaves"], "leaves_left_out": info["leaves_left_out"],
              "leaf_triangles": info["leaf_tris"], "volume_triangles": info["volume_tris"],
              "volume_triangles_dropped_inside_other_clusters": info["volume_tris_dropped_inside_other_clusters"],
              "parameters": info["params"]},
    "materials": {
        "oak_op003_bark": {"parts": ["ENV003_Oak_OP003_Trunk (OP002's wood: trunk, six roots, three limbs, ten boughs, twigs)"],
                           "gltf": mats["oak_op003_bark"], "image_mean_srgb": col["bark_mean"],
                           "note": "OP002's material and bark image, renamed; the image's bytes are OP002's (rule wood_frozen)"},
        "oak_op003_foliage": {"parts": ["ENV003_Oak_OP003_Foliage (leaves and the clusters' supporting volumes in one mesh)"],
                              "gltf": mats["oak_op003_foliage"], "blender": {"roughness": 0.72, "specular": 0.32},
                              "palette_stops_srgb": info["palette_stops"],
                              "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                              "encoding": "OP002's: one 16 by 8 palette image, the same texels. A leaf's column is its "
                                          "authored light (one column per leaf); its row runs from the leaf's base "
                                          "(row 0) to its tip (row 7). The supporting volumes use row 2 and a "
                                          "fractional column per vertex, so their light runs as a gradient.",
                              "light_parameters": info["look"],
                              "paint": "authored shade: height on the cluster and on the cushion, a small share for "
                                       "facing, the crown's rise towards the top and the left, the cluster's offset, "
                                       "darker where tucked between lobes; on the volumes darker again in the creases "
                                       "between lobes. It assumes the tree stands as delivered, front towards Godot +Z.",
                              "normals": "custom: a leaf vertex leans %.2f towards its cushion's form normal (the lobe's "
                                         "normal with %.2f of the cluster's); a volume vertex takes the form normal of "
                                         "the volume's own surface" % (info["look"]["normal_form"], info["look"]["normal_mass"])}},
    "colour_encoding": "the images hold sRGB values as authored (check rule colours, kept from OP001 and OP002).",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 scripts named under builder. The wood "
                  "is OP002's object, appended from oak_op002.blend; geometry of the foliage and the palette are "
                  "computed by build_oak_op003.py. No third-party mesh, texture, scan, generator output or purchased "
                  "asset is in the file. The approved reference was looked at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_op003.json": ver["result"], "check_op003.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "oak_op003_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "op003_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "oak_op003_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 oak OP003", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "op003_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
