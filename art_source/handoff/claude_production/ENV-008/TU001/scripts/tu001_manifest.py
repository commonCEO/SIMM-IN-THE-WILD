"""Writes tu001_material_manifest.json from the files in the packet.

  python3 tu001_manifest.py <packet_dir>

Stops with exit 1 and writes nothing when
  a named part (one of the four maps, the blend, a script, a report, a sheet or a check render) is missing;
  a map has the wrong size or mode, or its sha256 differs from the one tu001_build_info.json records;
  two named parts have the same bytes (one map stored under two names);
  the renders folder holds a file that is not named here;
  check_tu001.json or verify_tu001_blend.json does not say PASS, or the blend's sha256 differs from the verified one.
"""
import hashlib
import json
import os
import sys

from PIL import Image

D = sys.argv[1]
info = json.load(open(os.path.join(D, "tu001_build_info.json")))
check = json.load(open(os.path.join(D, "check_tu001.json")))
verify = json.load(open(os.path.join(D, "verify_tu001_blend.json")))
N = info["size_px"]
seen = {}


def sha_of(rel):
    path = os.path.join(D, rel)
    if not os.path.isfile(path):
        raise SystemExit("missing part " + rel)
    data = open(path, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    if sha in seen:
        raise SystemExit("duplicate part: %s has the same bytes as %s" % (rel, seen[sha]))
    seen[sha] = rel
    return sha, len(data)


def rec(name, mode):
    sha, size = sha_of(name)
    im = Image.open(os.path.join(D, name))
    if im.size != (N, N) or im.mode != mode:
        raise SystemExit("%s is %s %s, expected %d px %s" % (name, im.size, im.mode, N, mode))
    if sha != info["files"][name]["sha256"]:
        raise SystemExit(name + " is not the file tu001_build_info.json records")
    return {"file": name, "sha256": sha, "bytes": size, "size_px": [N, N]}


def listed(rels, image=False):
    out = []
    for rel in rels:
        sha, size = sha_of(rel)
        item = {"file": rel, "sha256": sha, "bytes": size}
        if image:
            item["size_px"] = list(Image.open(os.path.join(D, rel)).size)
        out.append(item)
    return out


if check["result"] != "PASS":
    raise SystemExit("check_tu001.json says " + check["result"])
if verify["result"] != "PASS":
    raise SystemExit("verify_tu001_blend.json says " + verify["result"])

base_d = check["rules"]["base"]["detail"]
rough = check["rules"]["roughness"]["detail"]
normal_d = check["rules"]["normal"]["detail"]
relief = check["rules"]["relief"]["detail"]
scales = check["rules"]["scales"]["detail"]

maps = {
    "base_color": dict(rec("tu001_basecolor.png", "RGB"), colour_space="sRGB", bits_per_channel=8, channels="RGB",
                       mean_srgb_hex=base_d["mean_srgb_hex"], mean_linear=base_d["mean_linear"],
                       darkest_1_percent_mean_hex=base_d["darkest_1_percent_mean_hex"],
                       lightest_1_percent_mean_hex=base_d["lightest_1_percent_mean_hex"],
                       note="no directional light, cast shadow or emission is painted in; blade roots and the infill "
                            "between clumps are a deeper olive than the tips, see the notes"),
    "normal": dict(rec("tu001_normal.png", "RGB"), colour_space="linear (non-colour)", bits_per_channel=8, channels="RGB = XYZ",
                   space="tangent", convention="OpenGL: +X along u (image right), +Y along v (image up, green up), +Z out of the ground",
                   flat_value=[128, 128, 255],
                   scale="true to the height map in metres at a 2.0 m tile span, strength 1.0",
                   angle_from_flat_deg=normal_d["angle_from_flat_deg"]),
    "roughness": dict(rec("tu001_roughness.png", "L"), colour_space="linear (non-colour)", bits_per_channel=8, channels="one grey channel",
                      min=rough["min"], mean=rough["mean"], max=rough["max"]),
    "height": dict(rec("tu001_height.png", "I;16"), colour_space="linear (non-colour)", bits_per_channel=16, channels="one grey channel",
                   use="OPTIONAL source input. Not a runtime displacement map. The normal map was derived from it.",
                   black_m=info["height_m"]["black"], white_m=info["height_m"]["white"], range_mm=info["height_m"]["range_mm"],
                   local_span_mm_in_9_by_9_texels=relief["height_span_mm_in_9_by_9_texels"], slope_deg=relief["slope_deg"]),
}

blend_sha, blend_bytes = sha_of("tu001_turf.blend")
if blend_sha != verify["blend"]["sha256"]:
    raise SystemExit("tu001_turf.blend is not the file verify_tu001_blend.json describes; run verify_tu001_blend.py again")

SCRIPTS = ["build_tu001.py", "check_tu001.py", "make_tu001_blend.py", "verify_tu001_blend.py", "render_tu001.py",
           "tu001_sheet.py", "turf_contrast.py", "tu001_manifest.py"]
FRAMES = ["tu001_flat_ref35_neutral", "tu001_flat_ref35_warm", "tu001_flat_low_neutral", "tu001_flat_grazing",
          "tu001_patch_ref35_neutral", "plain_patch_ref35_neutral", "tu001_patch_ref35_warm", "plain_patch_ref35_warm",
          "tu001_patch_ref35_neutral_x2", "tu001_patch_low_neutral", "plain_patch_low_neutral",
          "tu001_native_neutral", "plain_native_neutral", "tu001_native_warm"]
RENDER_DATA = ["tu001_patch_layout.json"]
SHEETS = ["tu001_sheet_views.png", "tu001_sheet_flat.png", "tu001_sheet_maps.png", "tu001_sheet_repeat.png"]
extra = sorted(set(os.listdir(os.path.join(D, "renders"))) - {f + ".png" for f in FRAMES} - set(RENDER_DATA))
if extra:
    raise SystemExit("renders holds files that are not named in the manifest: %s" % extra)

manifest = {
    "asset": "ENV-008 TU001 short-turf underlay material",
    "status": "REVIEW candidate. Blender checks only, not tested in Godot.",
    "tile": {
        "span_m": info["tile_span_m"],
        "size_px": N,
        "texel_m": info["texel_m"],
        "uv": "1 UV unit = 2.0 m on both axes. For a ground in Godot's world coordinates: uv = (world x, world z) / 2.0.",
        "seamless": "all four maps wrap on both axes; wrap mode repeat",
        "pivot_and_axes": "a material has no pivot. The blend's plane TU001_Tile_2m is centred on the origin, 2.0 m by 2.0 m, "
                          "normal +Z in Blender (+Y in Godot), u along Blender +X, v along Blender +Y.",
    },
    "material": {
        "metallic": 0.0,
        "specular": 0.5,
        "roughness": "from the roughness map, factor 1.0",
        "normal_strength": 1.0,
        "emission": "none",
        "alpha": "opaque; no map has an alpha channel",
        "filtering": "meant for trilinear mipmaps with anisotropic filtering; not tested in the engine",
    },
    "maps": maps,
    "numbers": {
        "relative_luma_contrast": {"at_1_to_1": scales["relative_luma_contrast_at_1_to_1"],
                                   "after_box_reduction": scales["relative_luma_contrast_after_box_reduction"],
                                   "note": scales["note"]},
        "share_of_luma_variance_by_step": scales["share_of_luma_variance_by_step"],
        "blades": info["blades"],
        "coverage": info["coverage"],
    },
    "editable_source": {
        "generator": "scripts/build_tu001.py",
        "seed": info["seed"],
        "run_with": {"python": info["python"], "numpy": info["numpy"], "pillow": info["pillow"]},
        "settings": "every palette colour, strength, shape and height parameter is in tu001_build_info.json",
        "blend": {"file": "tu001_turf.blend", "sha256": blend_sha, "bytes": blend_bytes, "written_with_blender": verify["blend"]["blender"],
                  "holds": "material TU001_Turf on the 2.0 m plane TU001_Tile_2m; the four maps linked by relative path; "
                           "no light, camera, collider, script or animation",
                  "verified": "verify_tu001_blend.json: " + verify["result"],
                  "note": "a blend file is not byte-reproducible between saves; the four maps are (two builds gave the same bytes)"},
    },
    "parts": {
        "scripts": listed(["scripts/" + s for s in SCRIPTS]),
        "reports": listed(["tu001_build_info.json", "check_tu001.json", "verify_tu001_blend.json", "tu001_frame_numbers.json"]),
        "sheets": listed(SHEETS, image=True),
        "check_renders": listed(["renders/" + f + ".png" for f in FRAMES], image=True),
        "render_data": listed(["renders/" + f for f in RENDER_DATA]),
        "essential_frames": {
            "reference_view_clay": "renders/tu001_flat_grazing.png (a flat material has no clay form; the grazing light shows the relief alone)",
            "reference_view_colour": "renders/tu001_patch_ref35_neutral.png",
            "alternate_view_clay": "tu001_sheet_maps.png (normal and height, the relief without colour)",
            "alternate_view_colour": "renders/tu001_patch_low_neutral.png",
            "comparison_sheet": "tu001_sheet_views.png",
        },
    },
    "provenance": "Drawn by scripts/build_tu001.py from seeded random numbers. No pixel of the approved reference or of any "
                  "other image was read, copied or projected. No generator service, no purchased or downloaded asset. "
                  "The palette was picked by hand, starting from the guide value 7A8440 in the dispatch. "
                  "Made for this project; no third-party licence applies.",
    "check": check["result"],
}
json.dump(manifest, open(os.path.join(D, "tu001_material_manifest.json"), "w"), indent=1)
print("wrote tu001_material_manifest.json:", len(seen), "named parts, check", manifest["check"])
