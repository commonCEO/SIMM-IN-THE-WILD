"""ENV-005 PP006 manifests (Fable). Run from the repo root when the packet is complete:

  python3 pp006_manifest.py <pine_pp006 dir>

Writes two files into <dir>:
  pine_pp006_material_manifest.json  materials, images, counts, bounds and build facts, each read from the GLB,
                                     the build info or the reports
  pp006_manifest.json                every named part of the packet with its role, size and sha256, and the
                                     scripts that made it
Stops with exit 1, writing neither file, if a named part is missing, if a file in the packet has no name here, if
two parts hold the same bytes, if verify is not PASS, if the check fails a rule other than those named in
DECLARED_MISSES (a declared miss is recorded under "misses" with the check's own figures and limits, which stay as
declared), if a report, the colour comparison or the frames are of another GLB than the one delivered, if the check
compared it with another PP003 or PP005 than the ones that stand beside this packet, if the colour comparison or
the frames used another PP005, if the build info does not describe the delivered GLB (triangle
counts) or is of a silhouette trial, if the GLB carries tangents, or if a frame has an unexpected size.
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
    "pine_pp006.glb": "the asset: glTF binary, textures embedded, no tangents",
    "pine_pp006.blend": "editable source as the builder saved it",
    "pine_pp006_build_info.json": "the builder's own counts, parameters, every fan in numbers and the colours it wrote",
    "manifest_pp006.json": "input of verify_prop_no_tangents.py: root, parts, materials, triangle limit",
    "verify_pp006.json": "verify_prop_no_tangents.py report on the re-imported GLB",
    "check_pp006.json": "check_pp006.py report on the GLB with PP003's and PP005's GLBs beside it: parts, budget, axes, vectors, same, size, trunk, collider, foot, clearance, shells, colours, light, footprint, exposure, envelope, fringe, tips, backings, liners, hooks, sweep, ends",
    "pine_pp006_material_manifest.json": "materials, images, counts and bounds (written by this script)",
    "PP006_NOTES.md": "notes: what was asked, what was built, measurements, checks, open points",
    "pp006_sheet_compare.png": "comparison sheet: the painted pine at gameplay size and at its own scale, PP005 and PP006 as black shapes at gameplay size from four views, and the pair in the native, composition, side, reverse and low views, warm, neutral and clay",
    "pp006_sheet_detail.png": "close up, native direction: PP005 beside PP006 beside the painted pine, warm, neutral and clay; the two tops beside the painted top",
    "pp006_sheet_angles.png": "close up from the composition, side, reverse and low views: PP005 beside PP006, warm and clay",
    "pp006_sheet_clearance.png": "the trunk and lowest boughs with the 1.35 m figure at 0.579 m, level and native",
    "colour_compare_pp006.json": "pp006_colour_compare.py report: needle and bark colours by percentile, painting, PP005 and PP006",
    "renders/pp006_frame_layout.json": "scale, size, every tree's pivot pixel and crown box in each of the 46 frames, the samples and the GLBs' hashes",
}
# The packet holds the frames a review needs on their own. The other frames of render_pine_pp006.py are inside the
# four sheets and are not stored a second time; the full set is committed when Codex accepts a version as a baseline.
FRAMES = {
    "pair_color_native": ("essential: PP005 and PP006 in the native projection (39.8 degrees down), colour, neutral light", (1000, 560)),
    "pair_clay_native": ("essential: the same in clay", (1000, 560)),
    "pair_color_comp": ("essential: alternate view (35.7 degrees down, 12 degrees of yaw towards +X), colour, neutral light", (1000, 560)),
    "pair_clay_comp": ("essential: alternate view, clay", (1000, 560)),
    "pair_warm_native": ("native projection, colour, approximate warm light", (1000, 560)),
    "pair_warm_comp": ("alternate view, colour, approximate warm light", (1000, 560)),
    "mask_native": ("the pair as black shapes at gameplay size, native projection", (1000, 560)),
    "pair_warm_side90": ("side view (39.8 degrees down from Godot +X), colour, approximate warm light", (1000, 560)),
    "pair_warm_reverse": ("reverse view (39.8 degrees down from Godot -Z), colour, approximate warm light", (1000, 560)),
    "pair_clay_side90": ("side view, clay", (1000, 560)),
    "pair_clay_reverse": ("reverse view, clay", (1000, 560)),
    "pair_color_low": ("low view (10 degrees down), colour, neutral light", (1000, 560)),
    "pair_clay_low": ("low view (10 degrees down), clay", (1000, 560)),
    "detail_warm_pp005": ("close up, 300 px per metre: PP005 alone, approximate warm light", (900, 760)),
    "detail_warm_pp006": ("close up: PP006 under the same camera and light", (900, 760)),
    "detail_clay_pp005": ("close up: PP005 in clay", (900, 760)),
    "detail_clay_pp006": ("close up: PP006 in clay", (900, 760)),
    "clear_color_side": ("level view: trunk and lowest boughs with the figure at 0.579 m, colour", (900, 700)),
}
PARTS.update({"renders/%s.png" % k: v[0] for k, v in FRAMES.items()})
SCRIPTS = {
    "build_pine_pp006.py": "builder: writes the .blend and the build info",
    "export_glb_no_tangents.py": "one-thread GLB export of the saved .blend, without tangents",
    "verify_prop_no_tangents.py": "re-import verifier (the shared one, less its demand for tangents)",
    "check_pp006.py": "PP006's own check, with PP003's and PP005's GLBs as the comparisons",
    "render_pine_pp006.py": "all frames",
    "pp006_colour_compare.py": "colour percentiles of the painted pine and of the native frames",
    "pp006_sheet.py": "the four sheets",
    "pp006_manifest.py": "this script",
}
SELF = ("pine_pp006_material_manifest.json", "pp006_manifest.json")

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

raw = open(os.path.join(D, "pine_pp006.glb"), "rb").read()
glb_sha = hashlib.sha256(raw).hexdigest()
info, ver, chk = load("pine_pp006_build_info.json"), load("verify_pp006.json"), load("check_pp006.json")
cc, lay = load("colour_compare_pp006.json"), load("renders/pp006_frame_layout.json")
# Declared before the build (coordination/claude_production.md, PP006 ticket) and missed by the delivered build.
# The check's limits are not moved: the miss is recorded here with the check's figures.
DECLARED_MISSES = {"warm_share": "the warm native frame's needles over luminance 120 against the declared 12.9 %; "
                                 "PP005 missed it at 12.2 % and PP006 keeps PP005's light (colour_compare_pp006.json, declared)"}
for name, rep in (("verify_pp006.json", ver), ("check_pp006.json", chk)):
    if rep.get("sha256") != glb_sha:
        fails.append("%s is a report of another GLB" % name)
if ver.get("result") != "PASS":
    fails.append("verify_pp006.json is not PASS")
failed_rules = sorted(k for k, v in chk["rules"].items() if not v["pass"])
for k in failed_rules:
    if k not in DECLARED_MISSES:
        fails.append("check_pp006.json fails rule %s, which is not a declared miss" % k)
if (chk.get("result") == "PASS") != (not failed_rules):
    fails.append("check_pp006.json's result does not agree with its rules")
cc_rule = cc.get("declared", {}).get("warm_native_needles_over_luminance_120")
if cc_rule is None:
    fails.append("colour_compare_pp006.json has no declared warm share")
elif not cc_rule["pass"]:
    failed_rules.append("warm_share")
    if "warm_share" not in DECLARED_MISSES:
        fails.append("the warm native frame's share over luminance 120 is under the declared limit and not a declared miss")
if "build_info" not in chk["rules"]["colours"].get("detail", {}):
    fails.append("check_pp006.json was made without the build info")
pp005 = os.path.join(D, "..", "pine_pp005", "pine_pp005.glb")
pp005_sha = sha(pp005) if os.path.isfile(pp005) else None
pp003 = os.path.join(D, "..", "pine_pp003", "pine_pp003.glb")
pp003_sha = sha(pp003) if os.path.isfile(pp003) else None
if chk.get("compared_with") != "pine_pp003.glb" or chk.get("compared_with_sha256") != pp003_sha:
    fails.append("check_pp006.json compared with another GLB than ../pine_pp003/pine_pp003.glb")
if chk.get("also_compared_with") != "pine_pp005.glb" or chk.get("also_compared_with_sha256") != pp005_sha:
    fails.append("check_pp006.json compared with another GLB than ../pine_pp005/pine_pp005.glb")
for name, rep in (("renders/pp006_frame_layout.json", lay), ("colour_compare_pp006.json", cc)):
    if rep.get("glb_sha256", {}).get("pp006") != glb_sha:
        fails.append("%s is of another GLB" % name)
    if rep.get("glb_sha256", {}).get("pp005") != pp005_sha:
        fails.append("%s used another PP005" % name)
if cc.get("samples") != lay.get("samples"):
    fails.append("the colour comparison and the frame layout are of different render runs")
tri = {k: v["triangles"] for k, v in ver["parts"].items()}
if (tri.get("ENV005_Pine_PP006_Trunk"), tri.get("ENV005_Pine_PP006_Crown")) != (info["trunk_tris"], info["crown_tris"]):
    fails.append("pine_pp006_build_info.json counts %d and %d triangles; the GLB has %s"
                 % (info["trunk_tris"], info["crown_tris"], tri))
if info.get("silhouette_only"):
    fails.append("the build info is of a silhouette trial")
for k, (role, size) in FRAMES.items():
    im = Image.open(os.path.join(D, "renders", k + ".png"))
    if im.size != size:
        fails.append("renders/%s.png has size %s, not %s" % (k, im.size, size))
    if k not in lay["frames"]:
        fails.append("renders/%s.png is not in the frame layout" % k)

jl = struct.unpack_from("<I", raw, 12)[0]
gj = json.loads(raw[20:20 + jl])
bin0 = 20 + jl + 8
with_tangents = [m.get("name") for m in gj["meshes"] for p in m["primitives"] if "TANGENT" in p["attributes"]]
if with_tangents:
    fails.append("the GLB carries tangents on %s" % with_tangents)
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
    "asset": "pine_pp006.glb", "sha256": glb_sha, "bytes": len(raw),
    "revision": "PP006: one revision of PP005, to Codex's dispatch at e5d5585. Three fans next to the side and "
                "reverse sightline gaps (tier 1 boughs 3 and 5, tier 2 bough 2) turn their outer part sideways into "
                "the gaps; tier 1 bough 5's turned part is held inside PP003's footprint. The twelve central front sprays of tiers 1 to 3 keep PP005's tips in place with new "
                "lengths: each fan's tips get longer towards one side, so its ends form one diagonal row and the "
                "longest tip is an outer one; no tip reaches further along the fan than PP005's furthest; the tier 2 "
                "and 3 fans beside the trunk have notches cut between their tips; in the fans well to the side the tips that "
                "reach furthest are lifted, which takes out PP005's long middle toe at the lower left. Every other "
                "fan, the backings, liners, bell, half tiers, hooks, trunk, bark image, palette, the light's weights "
                "and direction and the material factors are PP005's. PP003, PP005 and every other asset stay as "
                "they are.",
    "misses": {k: {"why": DECLARED_MISSES.get(k, ""), "check": chk["rules"][k]["detail"] if k in chk["rules"] else cc_rule}
               for k in failed_rules},
    "editable_source": {"file": "pine_pp006.blend", "sha256": sha(os.path.join(D, "pine_pp006.blend")),
                        "note": "exported on one thread with ../scripts/export_glb_no_tangents.py it gives this GLB "
                                "byte for byte. A blend file is not byte-reproducible between saves; the GLB is."},
    "tangents": "none in the file, as PP005; the materials have no normal map.",
    "builder": {"script": "../scripts/build_pine_pp006.py", "seed": info["seed"]},
    "nodes": [n["name"] for n in gj["nodes"]],
    "triangles": tri | {"total": ver["triangles_total"], "fans": info["fan_tris"], "backings": info["backing"]["triangles"],
                        "bell": info["bell"]["triangles"], "liners": info["liner_tris"], "sleeve": info["sleeve_tris"]},
    "vertices_gltf": {k: v["vertices"] for k, v in ver["parts"].items()},
    "bounds_blender_zup_m": ver["bounds_blender_zup_m"], "bounds_godot_yup_m": ver["bounds_godot_yup_m"],
    "pivot": "on the ground on the trunk's axis, as PP005's; identity root; glTF +Y up; metres; front towards "
             "Godot +Z. The authored light belongs to this orientation: light at the upper left front.",
    "contains_none_of": ["camera", "light", "collider", "rig", "animation", "script"],
    "wood_and_foliage": "two meshes with one material each, so that the crown can be faded on its own",
    "trunk": {"profile_m": info["trunk"]["profile_m"], "sides": info["trunk"]["sides"],
              "lean_m_per_m": info["trunk"]["lean_m_per_m"], "ridges_at_the_foot": len(info["trunk"]["ridges"]),
              "collider_radius_m": info["collider_radius_m"], "measured_cuts": R["trunk"]["detail"]["cuts"],
              "collider": R["collider"]["detail"], "foot": R["foot"]["detail"]},
    "axes_read_from_the_file": R["axes"]["detail"],
    "vectors_read_from_the_file": R["vectors"]["detail"],
    "kept_from_pp003": R["same"]["detail"],
    "tips": R["tips"]["detail"], "backings_at_the_outline": R["backings"]["detail"], "liners_low_view": R["liners"]["detail"],
    "hooks": R["hooks"]["detail"], "warm_share_declared": cc_rule,
    "sweep": R["sweep"]["detail"], "ends": R["ends"]["detail"], "swing_built": info["swing"], "sweep_built": info["sweep"],
    "footprint": R["footprint"]["detail"],
    "exposure": R["exposure"]["detail"],
    "clearance": R["clearance"]["detail"],
    "envelope_native_projection": R["envelope"]["detail"],
    "fringe_native_projection": R["fringe"]["detail"],
    "shells": R["shells"]["detail"],
    "authored_light_measured": R["light"]["detail"],
    "reported_not_ruled": chk["reported"],
    "crown": {"fans": info["fan_count"], "boughs": info["boughs"], "palms": info["palms"], "spray_fans": info["spray_fans"],
              "half_tier_fans": info["half_tier_fans"], "fans_with_tips": info["fingered_fans"], "tips": info["tips"],
              "hero": info["hero"], "no_tips": info["no_fingers"], "half_tiers": info["half_tiers"],
              "bell": info["bell"], "backing": info["backing"], "keep": info["keep"], "tip_drop_m": info["tip_drop_m"],
              "tip_drop_front": info["tip_drop_front"], "liner_out_share_of_reach": info["liner_out_share_of_reach"],
              "crown_triangle_ranges": info["crown_triangle_ranges"],
              "tip_drop_tiers": info["tip_drop_tiers"], "hang_m": info["hang_m"],
              "boughs_as_sprays": info["boughs_as_sprays"], "spray": info["spray"],
              "hooks": info["hooks"], "back_grid_factor": info["back_grid_factor"],
              "lobes": info["lobes"], "tiers": info["tiers"], "lifted_fans": info["breakers"],
              "fan_shape": info["fan_shape"], "grid_m": info["grid_m"], "fan_rows": info["fans"],
              "liners": info["liners"], "sleeve_m": info["sleeve_m"], "leader_profile_m": info["leader_profile_m"],
              "lowest_m": info["crown_lowest_m"], "size_m": info["crown_size_m"]},
    "materials": {
        "pine_pp006_bark": {"parts": ["ENV005_Pine_PP006_Trunk (one lathe: the foot's bell, the column, the stem inside the crown)"],
                            "gltf": mats["pine_pp006_bark"], "blender": {"roughness": 0.86, "specular": 0.15},
                            "source_srgb": info["bark"]["colours"], "image_mean_srgb": col["bark_mean"],
                            "paint": "warm dark brown with a soft grain along the trunk, earthier at the ground and "
                                     "darker up the stem. No light, shadow or ambient occlusion painted in.",
                            "uv": {"tiles_round_the_trunk": info["bark"]["u_repeats"],
                                   "metres_of_trunk_the_image_spans": info["bark"]["v_span_m"]}},
        "pine_pp006_foliage": {"parts": ["ENV005_Pine_PP006_Crown (%d fans, %d backings, the bell, five liners and the sleeve in one mesh)" % (info["fan_count"], info["backing"]["pieces"])],
                               "gltf": mats["pine_pp006_foliage"], "blender": {"roughness": 0.80, "specular": 0.25},
                               "palette_cool_row_srgb": info["palette_cool"], "palette_warm_row_srgb": info["palette_warm"],
                               "palette_darkest_and_lightest_texel": [col["palette_darkest"], col["palette_lightest"]],
                               "light_parameters": info["light"],
                               "paint": "one 32 by 8 palette image. A vertex's place in it is its authored light: "
                                        "value along the image, warmth across it. Both come from rays cast against "
                                        "the tree itself (open surroundings, sky, a key light from the upper left "
                                        "front, the zenith) and are smoothed over the mesh. No image detail: the "
                                        "form's ribs and lobes carry the detail."}},
    "colour_encoding": "the images hold sRGB values as authored; check rule colours compares every palette texel "
                       "of the GLB with the builder's record.",
    "images": images,
    "provenance": "Built by the Claude production session with the Blender 3.5.1 script named under builder. "
                  "Geometry, bark image and palette are computed by that script. No third-party mesh, texture, "
                  "scan, generator output or purchased asset is in the file. The approved reference was looked "
                  "at and measured; no pixel of it is in the asset.",
    "licence": "Original work made for this project; it carries the repository's terms and no third-party licence.",
    "reports": {"verify_pp006.json": ver["result"], "check_pp006.json": chk["result"],
                "check_rules_failed": failed_rules, "declared_misses": DECLARED_MISSES},
}
json.dump(material_manifest, open(os.path.join(D, "pine_pp006_material_manifest.json"), "w"), indent=1)

rows, seen = [], {}
for n, role in PARTS.items():
    if n == "pp006_manifest.json":
        continue
    p = os.path.join(D, n)
    h = sha(p)
    if h in seen:
        fails.append("%s and %s hold the same bytes" % (n, seen[h]))
    seen[h] = n
    rows.append({"part": n, "role": role, "bytes": os.path.getsize(p), "sha256": h})
if fails:
    os.remove(os.path.join(D, "pine_pp006_material_manifest.json"))
    print("\n".join(fails))
    sys.exit(1)
json.dump({"packet": "ENV-005 pine PP006", "glb_sha256": glb_sha, "parts": rows,
           "scripts": [{"script": n, "role": r, "sha256": sha(os.path.join(HERE, n))} for n, r in SCRIPTS.items()]},
          open(os.path.join(D, "pp006_manifest.json"), "w"), indent=1)
print("MANIFEST OK", len(rows), "parts,", len(SCRIPTS), "scripts")
