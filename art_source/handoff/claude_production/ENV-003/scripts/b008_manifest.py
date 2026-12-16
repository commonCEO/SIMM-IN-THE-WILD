"""ENV-003 B008 manifests (Fable). Run from the repo root when the packet is complete:

  python3 b008_manifest.py <birch_b008 dir>

Writes two files into <dir>:
  birch_b008_material_manifest.json  materials, images, counts, bounds, the bark mapping and build facts, each read
                                     from the GLB, the build info or the reports
  b008_manifest.json                 every named part of the packet with its role, size and sha256, and the scripts
                                     that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS or a check rule failed, if a report, the frames or the
reproducibility record are of another GLB than the one delivered, if the frames or the check used another B004 than
B004's packet holds, if the build info does not describe the delivered GLB (triangle counts), if a frame has an
unexpected size, or if the GLB itself does not hold each named part (the root, the trunk with birch_bark, the
foliage with birch_foliage) exactly once, without a transform and with nothing else beside them (no other node,
material, animation, skin or camera).
damage_b008.py damages copies of the packet and confirms that this script catches each case.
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
B004_GLB = os.path.join(HERE, "..", "birch_b004", "birch_b004_review.glb")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
load = lambda n: json.load(open(os.path.join(D, n)))

PARTS = {
    "birch_b008.glb": "the asset: glTF binary, textures embedded",
    "birch_b008.blend": "editable source as the builder saved it",
    "birch_b008_build_info.json": "the builder's own counts, parameters and per-segment tile lengths of the bark mapping",
    "manifest_b008.json": "input of verify_tree.py: root, parts, materials, triangle limit, target bounds",
    "verify_b008.json": "verify_tree.py report on the re-imported GLB",
    "check_b008.json": "check_b008.py report on both GLBs read raw: everything but the wood's texture coordinates is "
                       "B004's, and U and V spans, density and stretch by height band before and after",
    "reproducibility_b008.json": "a second build into an empty folder and two re-exports: the same GLB byte for byte, "
                                 "and the export settings give B004's GLB from B004's .blend",
    "B008_NOTES.md": "notes: what was asked, the cause, what changed, measurements, checks, open points",
    "b008_sheet_views.png": "the comparison sheet: the painted birch beside B004 and B008 in the native, composition, "
                            "reverse and low views at 112.5 px per metre",
    "b008_sheet_close.png": "the lower 1.6 m of B004 and B008 at 300 px per metre from six sides beside the painted trunk",
    "b008_sheet_uv.png": "the check grid through both trees' texture coordinates, the limbs, the whole wood and the bark tile",
    "renders/b008_frame_layout.json": "scale, size, every tree's pivot pixel and foliage box in each of the 48 frames, "
                                      "the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The other frames of render_birch_b008.py are inside the
# three sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: B004 and B008 in the native projection (39.8 degrees down), colour, neutral light", (1000, 680)),
    "pair_clay_native": ("essential: the same in clay", (1000, 680)),
    "pair_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour, neutral light", (1000, 680)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 680)),
    "pair_warm_native": ("native projection, colour, approximate warm light", (1000, 680)),
    "close_warm_native_b4": ("B004's lower 1.6 m, foliage hidden, 300 px per metre, native direction, warm", (720, 600)),
    "close_warm_native_b8": ("B008's lower 1.6 m, the same", (720, 600)),
    "grid_close_native_b8": ("B008's lower 1.6 m with the check grid through its texture coordinates, native direction", (720, 600)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_birch_b008.py": "builder: appends B004's three objects from birch_b004_review.blend, rebuilds B004's skeleton "
                           "from build_birch_b004.py (hash-checked), writes new wood texture coordinates, the .blend, "
                           "the GLB and the build info",
    "export_birch_b008.py": "one-thread GLB export of a saved .blend with B004's export settings (no tangents)",
    "verify_tree.py": "re-import verifier (unchanged, as B004 used it)",
    "check_b008.py": "B008's own check (self-contained; shares no code with the builder)",
    "render_birch_b008.py": "all frames",
    "b008_sheet.py": "the three sheets",
    "b008_manifest.py": "this script",
    "damage_b008.py": "damages copies of the packet and confirms that this script catches each case",
}
SELF = ("birch_b008_material_manifest.json", "b008_manifest.json")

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

raw = open(os.path.join(D, "birch_b008.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
b4_sha = sha(B004_GLB)
info, ver, chk = load("birch_b008_build_info.json"), load("verify_b008.json"), load("check_b008.json")
lay = load("renders/b008_frame_layout.json")
rpr = load("reproducibility_b008.json")
for name, rep, got in (("verify_b008.json", ver, ver.get("sha256")), ("check_b008.json", chk, chk["glb"]["b008"]["sha256"])):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if got != glb_sha:
        fails.append("%s is a report of another GLB" % name)
for rule, r in chk["rules"].items():
    if not r["pass"]:
        fails.append("check rule %s is not PASS" % rule)
if chk["glb"]["b004"]["sha256"] != b4_sha or lay["glb_sha256"].get("b004") != b4_sha:
    fails.append("the check or the frames used another B004 than ../birch_b004/birch_b004_review.glb")
if lay["glb_sha256"].get("b008") != glb_sha:
    fails.append("the frames are of another GLB")
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or \
        rpr.get("re_export_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_b008.json does not show this GLB built twice")
if rpr.get("b004_re_export_glb_sha256") != b4_sha:
    fails.append("reproducibility_b008.json does not show the export settings giving B004's GLB")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Birch_B008_Trunk"), tri.get("ENV003_Birch_B008_Foliage")) != (info["wood_triangles"], info["foliage_triangles"]):
    fails.append("birch_b008_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["wood_triangles"], info["foliage_triangles"], tri))
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
# the named parts, read from the GLB itself: each exactly once, with its own material, and nothing else
NAMED = {"ENV003_Birch_B008": None, "ENV003_Birch_B008_Trunk": "birch_bark", "ENV003_Birch_B008_Foliage": "birch_foliage"}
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
if sorted(m["name"] for m in gj["materials"]) != ["birch_bark", "birch_foliage"]:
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
P = info["params"]
material_manifest = {
    "asset": "birch_b008.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "B008: B004's background birch with new texture coordinates on the wood, to Codex's dispatch at "
                "26989aa. Everything else is B004's: the foliage and both images byte for byte, every wood "
                "triangle's corners and normals, materials, nodes, pivot and bounds. B004, B005, B007 and every other "
                "asset stay as they are.",
    "editable_source": {"file": "birch_b008.blend", "sha256": sha(os.path.join(D, "birch_b008.blend")),
                        "note": "exported on one thread with ../scripts/export_birch_b008.py it gives this GLB byte for "
                                "byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_birch_b008.py", "from": info["from"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver.get("bounds_godot_yup_m"),
    "pivot": ver["pivot"] + "; identity root and parts; metres. B004's pivot, transforms and dimensions.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script", "tangents (B004 has none)"],
    "frozen_against_b004": {k: R[k]["detail"] for k in ("structure_same", "images_same_bytes", "foliage_same_bytes",
                                                         "wood_corners_same", "wood_bounds_same")},
    "bark_mapping": {
        "rule": "every wood face takes its nearest skeleton segment within its own piece (the skinned trunk, stems and "
                "roots, or one branch or twig tube); u runs round that segment's axis from a frame carried along the "
                "chain without twist, v runs along it; one tile is as long as it is wide round the wood, so the marks "
                "keep their shape on thick and thin wood; u drifts half a tile per tile of v so rows of marks "
                "alternate; a face that looks along its axis, lies near it, or stretches the bark over 3 times where "
                "laid flat stretches it less, is laid flat in its own plane at the same scale",
        "parameters": P,
        "faces": {k: info[k] for k in ("faces", "faces_mapped_flat", "junction_faces_flat_by_lower_stretch",
                                       "corners_on_axis_mean_u")},
        "checks": {k: R[k]["detail"] for k in ("samplers_repeat", "no_wrap_jumps", "few_stretched", "density_even")},
        "by_height_band": chk["uv_by_band"],
        "units": chk["units"]},
    "wood_open_edges": chk["wood_open_edges"],
    "materials": {
        "birch_bark": {"parts": ["ENV003_Birch_B008_Trunk (B004's wood; new texture coordinates only)"],
                       "gltf": mats["birch_bark"],
                       "paint": "B004's bark image birch_bark_marks, 256 by 256, byte for byte."},
        "birch_foliage": {"parts": ["ENV003_Birch_B008_Foliage (B004's foliage, byte for byte)"],
                          "gltf": mats["birch_foliage"],
                          "paint": "B004's 16 by 8 palette image birch_foliage_palette, byte for byte."}},
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. The "
                  "meshes, materials and images are B004's, appended from birch_b004_review.blend; the skeleton the "
                  "new texture coordinates follow is B004's, rebuilt by running build_birch_b004.py's own skeleton "
                  "code (hash-checked); the texture coordinates are computed by the script. No third-party mesh, "
                  "texture, scan, generator output or purchased asset is in the file. The approved reference was "
                  "looked at; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_b008.json": ver["result"], "check_b008.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "birch_b008_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
rows.append({"part": "birch_b008_material_manifest.json",
             "role": "materials, images, counts, bounds and the bark mapping (written by this script)",
             "bytes": os.path.getsize(os.path.join(D, "birch_b008_material_manifest.json")),
             "sha256": sha(os.path.join(D, "birch_b008_material_manifest.json"))})
if fails:
    os.remove(os.path.join(D, "birch_b008_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 birch B008", "glb_sha256": glb_sha, "b004_glb_sha256": b4_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "b008_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
