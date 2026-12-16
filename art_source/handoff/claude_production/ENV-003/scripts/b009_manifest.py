"""ENV-003 B009 manifests (Fable). Run from the repo root when the packet is complete:

  python3 b009_manifest.py <birch_b009 dir>

Writes two files into <dir>:
  birch_b009_material_manifest.json  materials, images, counts, bounds, the junction and the bark image, each read
                                     from the GLB, the build info or the reports
  b009_manifest.json                 every named part of the packet with its role, size and sha256, and the scripts
                                     that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if a report is not PASS or a check rule failed, if a report, the frames or the
reproducibility record are of another GLB than the one delivered, if the check or the frames used another B008 than
B008's packet holds, if the build info does not describe the delivered GLB (triangle counts, bark image hash), if the
bark PNG is not the image inside the GLB, if a frame has an unexpected size, or if the GLB itself does not hold each
named part (the root, the trunk with birch_bark, the foliage with birch_foliage) exactly once, without a transform and
with nothing else beside them (no other node, material, animation, skin or camera).
damage_b009.py damages copies of the packet and confirms that this script catches each case.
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
B008_GLB = os.path.join(HERE, "..", "birch_b008", "birch_b008.glb")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
load = lambda n: json.load(open(os.path.join(D, n)))

PARTS = {
    "birch_b009.glb": "the asset: glTF binary, textures embedded",
    "birch_b009.blend": "editable source as the builder saved it",
    "birch_b009_bark.png": "the new bark image as the builder wrote it (the same bytes are embedded in the GLB)",
    "birch_b009_build_info.json": "the builder's own counts, the junction's rings, crotch, relaxation and checks, and "
                                  "the bark image's colours and marks",
    "manifest_b009.json": "input of verify_tree.py: root, parts, materials, triangle limit, target bounds",
    "verify_b009.json": "verify_tree.py report on the re-imported GLB",
    "check_b009.json": "check_b009.py report on B009, B008 and the foreground B005 read raw: what stayed B008's, the "
                       "closed fork, winding, the bark mapping by height band, and the three bark images",
    "reproducibility_b009.json": "a second build into an empty folder and a one-thread re-export: the same GLB, "
                                 "build info and bark image byte for byte",
    "B009_NOTES.md": "notes: what was asked, what changed, measurements, checks, open points",
    "b009_sheet_views.png": "the comparison sheet: the painted birches beside B008 and B009 in the native, "
                            "composition, reverse and low views at 112.5 px per metre",
    "b009_sheet_fork.png": "the fork of B008 and B009 at 300 px per metre from five sides and the four oblique corners "
                           "against the grass, clay from three, and the check grid",
    "b009_sheet_bark.png": "the bark images of B008, B009 and B005 alone and tiled, the lower 1.6 m from six sides, the "
                           "root collar from the four oblique corners, the limbs and all the wood",
    "renders/b009_frame_layout.json": "scale, size, every tree's pivot pixel and foliage box in each of the 76 frames, "
                                      "the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The three sheets show 64 of render_birch_b009.py's 76
# frames; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: B008 and B009 in the native projection (39.8 degrees down), colour, neutral light", (1000, 680)),
    "pair_clay_native": ("essential: the same in clay", (1000, 680)),
    "pair_color_comp": ("essential: alternate view, the composition view (35.7 degrees down, 12 degrees of yaw), colour, neutral light", (1000, 680)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 680)),
    "pair_warm_native": ("native projection, colour, approximate warm light", (1000, 680)),
    "fork_color_ob045_b8": ("B008's fork, foliage hidden, 300 px per metre, oblique 20 degrees down from yaw 45: the hole shows grass", (720, 600)),
    "fork_color_ob045_b9": ("B009's fork, the same", (720, 600)),
    "fork_clay_ob045_b9": ("B009's fork, the same in clay", (720, 600)),
    "fork_color_native_b9": ("B009's fork from the native direction", (720, 600)),
    "root_color_ob045_b9": ("B009's root collar, 300 px per metre, oblique from yaw 45", (720, 600)),
    "close_warm_native_b9": ("B009's lower 1.6 m, native direction, approximate warm light", (720, 600)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_birch_b009.py": "builder: runs build_birch_b008.py (hash-checked) up to its export, rebuilds the wood "
                           "between three of its rings as one rounded surface, maps the new faces by B008's rule, "
                           "paints the new bark image, writes the .blend, the GLB, the PNG and the build info",
    "build_birch_b008.py": "B008's builder, run by the B009 builder up to its export (unchanged)",
    "export_birch_b008.py": "one-thread GLB export of a saved .blend with B004's export settings (no tangents; unchanged)",
    "verify_tree.py": "re-import verifier (unchanged, as B004 used it)",
    "check_b009.py": "B009's own check (self-contained; shares no code with the builder)",
    "render_birch_b009.py": "all frames",
    "b009_sheet.py": "the three sheets",
    "b009_manifest.py": "this script",
    "damage_b009.py": "damages copies of the packet and confirms that this script catches each case",
}
SELF = ("birch_b009_material_manifest.json", "b009_manifest.json")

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

raw = open(os.path.join(D, "birch_b009.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
b8_sha = sha(B008_GLB)
png_sha = sha(os.path.join(D, "birch_b009_bark.png"))
info, ver, chk = load("birch_b009_build_info.json"), load("verify_b009.json"), load("check_b009.json")
lay = load("renders/b009_frame_layout.json")
rpr = load("reproducibility_b009.json")
for name, rep, got in (("verify_b009.json", ver, ver.get("sha256")), ("check_b009.json", chk, chk["glb"]["b009"]["sha256"])):
    if rep.get("result") != "PASS":
        fails.append("%s is not PASS" % name)
    if got != glb_sha:
        fails.append("%s is a report of another GLB" % name)
for rule, r in chk["rules"].items():
    if not r["pass"]:
        fails.append("check rule %s is not PASS" % rule)
if chk["glb"]["b008"]["sha256"] != b8_sha or lay["glb_sha256"].get("b008") != b8_sha:
    fails.append("the check or the frames used another B008 than ../birch_b008/birch_b008.glb")
if lay["glb_sha256"].get("b009") != glb_sha:
    fails.append("the frames are of another GLB")
if rpr.get("glb_sha256") != glb_sha or rpr.get("second_build_glb_sha256") != glb_sha or \
        rpr.get("re_export_glb_sha256") != glb_sha or not rpr.get("identical"):
    fails.append("reproducibility_b009.json does not show this GLB built twice")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV003_Birch_B009_Trunk"), tri.get("ENV003_Birch_B009_Foliage")) != (info["wood_triangles"], info["foliage_triangles"]):
    fails.append("birch_b009_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["wood_triangles"], info["foliage_triangles"], tri))
if info["bark_image"]["png_sha256"] != png_sha:
    fails.append("birch_b009_build_info.json names another bark image than birch_b009_bark.png")
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
# the named parts, read from the GLB itself: each exactly once, with its own material, and nothing else
NAMED = {"ENV003_Birch_B009": None, "ENV003_Birch_B009_Trunk": "birch_bark", "ENV003_Birch_B009_Foliage": "birch_foliage"}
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
if images.get(info["bark_image"]["name"], {}).get("sha256") != png_sha:
    fails.append("the bark image inside the GLB is not birch_b009_bark.png")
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
J = info["junction"]
material_manifest = {
    "asset": "birch_b009.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "B009: B008's background birch with the fork rebuilt as one rounded surface between 0.95 and 1.89 m "
                "and a new bark image in the same material, to Codex's dispatch at 9d54c5a. Everything else is "
                "B008's: the foliage and the palette byte for byte, every wood triangle outside the junction with its "
                "corners and texture coordinates bit for bit, the material settings, nodes, pivot and bounds. B004, "
                "B005, B007, B008 and every other asset stay as they are.",
    "editable_source": {"file": "birch_b009.blend", "sha256": sha(os.path.join(D, "birch_b009.blend")),
                        "note": "exported on one thread with ../scripts/export_birch_b008.py it gives this GLB byte for "
                                "byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "builder": {"script": "../scripts/build_birch_b009.py", "from": info["from"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver.get("bounds_godot_yup_m"),
    "pivot": ver["pivot"] + "; identity root and parts; metres. B008's (and B004's) pivot, transforms and dimensions.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script", "tangents (B004 has none)"],
    "kept_from_b008": {k: R[k]["detail"] for k in ("structure_same", "palette_same_bytes", "foliage_same_bytes",
                                                    "wood_kept_outside_junction", "wood_bounds_same")},
    "junction": {"build": J,
                 "checks": {k: R[k]["detail"] for k in ("closed_above_ground", "junction_wound_right",
                                                         "junction_bark_even", "no_wrap_jumps", "few_stretched",
                                                         "density_even")},
                 "checks_in_builder": info["checks_in_builder"],
                 "wood_topology": chk["wood_topology"]},
    "bark_image": {"build": info["bark_image"], "check": R["bark_softer"]["detail"], "stats": chk["bark_image"]},
    "uv_by_band": chk["uv_by_band"], "units": chk["units"],
    "materials": {
        "birch_bark": {"parts": ["ENV003_Birch_B009_Trunk (B008's wood with the fork rebuilt)"],
                       "gltf": mats["birch_bark"],
                       "paint": "the new bark image %s, 256 by 256, painted by the builder; the material's settings "
                                "are B008's." % info["bark_image"]["name"]},
        "birch_foliage": {"parts": ["ENV003_Birch_B009_Foliage (B008's foliage, byte for byte)"],
                          "gltf": mats["birch_foliage"],
                          "paint": "B004's 16 by 8 palette image birch_foliage_palette, byte for byte."}},
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. The "
                  "meshes, materials and palette are B008's (B004's), made by running build_birch_b008.py "
                  "(hash-checked) up to its export; the new junction faces are computed by the script from B004's "
                  "skeleton and the three kept rings; the bark image is painted by the script from fixed numbers and a "
                  "seeded random generator. No third-party mesh, texture, scan, generator output or purchased asset is "
                  "in the file. The approved reference was looked at; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_b009.json": ver["result"], "check_b009.json": chk["result"]},
}
json.dump(material_manifest, open(os.path.join(D, "birch_b009_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
rows.append({"part": "birch_b009_material_manifest.json",
             "role": "materials, images, counts, bounds, the junction and the bark image (written by this script)",
             "bytes": os.path.getsize(os.path.join(D, "birch_b009_material_manifest.json")),
             "sha256": sha(os.path.join(D, "birch_b009_material_manifest.json"))})
if fails:
    os.remove(os.path.join(D, "birch_b009_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-003 birch B009", "glb_sha256": glb_sha, "b008_glb_sha256": b8_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "b009_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
