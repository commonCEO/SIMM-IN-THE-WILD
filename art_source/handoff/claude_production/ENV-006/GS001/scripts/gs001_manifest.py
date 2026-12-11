"""Writes gs001_material_manifest.json from the files in the packet. Fails on a missing map or a wrong size or mode.

  python3 gs001_manifest.py <packet_dir>
"""
import hashlib
import json
import os
import sys

from PIL import Image

D = sys.argv[1]
info = json.load(open(os.path.join(D, "gs001_build_info.json")))
check = json.load(open(os.path.join(D, "check_gs001.json")))
N = info["size_px"]


def rec(name, mode):
    path = os.path.join(D, name)
    if not os.path.isfile(path):
        raise SystemExit("missing " + name)
    im = Image.open(path)
    if im.size != (N, N) or im.mode != mode:
        raise SystemExit("%s is %s %s, expected %d px %s" % (name, im.size, im.mode, N, mode))
    data = open(path, "rb").read()
    return {"file": name, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "size_px": [N, N]}


blend = open(os.path.join(D, "gs001_soil.blend"), "rb").read()
rough = check["rules"]["roughness"]["detail"]
angle = check["rules"]["normal"]["detail"]["angle_from_flat_deg"]
manifest = {
    "asset": "ENV-006 GS001 clearing soil material",
    "status": "REVIEW candidate. Blender checks only, not tested in Godot.",
    "tile": {
        "span_m": info["tile_span_m"],
        "size_px": N,
        "texel_m": info["texel_m"],
        "uv": "1 UV unit = 2.0 m on both axes. For a ground in Godot's world coordinates: uv = (world x, world z) / 2.0.",
        "seamless": "all four maps wrap on both axes; wrap mode repeat",
    },
    "material": {
        "metallic": 0.0,
        "specular": 0.5,
        "roughness": "from the roughness map, factor 1.0",
        "normal_strength": 1.0,
        "emission": "none",
        "alpha": "opaque; no map has an alpha channel",
    },
    "maps": {
        "base_color": dict(rec("gs001_basecolor.png", "RGB"), colour_space="sRGB", bits_per_channel=8, channels="RGB",
                           mean_srgb_hex=check["rules"]["base"]["detail"]["mean_srgb_hex"],
                           note="no light, shadow or occlusion is painted in"),
        "normal": dict(rec("gs001_normal.png", "RGB"), colour_space="linear (non-colour)", bits_per_channel=8, channels="RGB = XYZ",
                       space="tangent", convention="OpenGL: +X along u (image right), +Y along v (image up, green up), +Z out of the ground",
                       flat_value=[128, 128, 255],
                       scale="true to the height map in metres at a 2.0 m tile span, strength 1.0",
                       angle_from_flat_deg=angle),
        "roughness": dict(rec("gs001_roughness.png", "L"), colour_space="linear (non-colour)", bits_per_channel=8, channels="one grey channel",
                          min=rough["min"], mean=rough["mean"], max=rough["max"]),
        "height": dict(rec("gs001_height.png", "I;16"), colour_space="linear (non-colour)", bits_per_channel=16, channels="one grey channel",
                       use="OPTIONAL source input. Not a runtime displacement map. The normal map was derived from it.",
                       black_m=info["height_m"]["black"], white_m=info["height_m"]["white"]),
    },
    "editable_source": {
        "generator": "scripts/build_gs001.py",
        "seed": info["seed"],
        "run_with": {"python": info["python"], "numpy": info["numpy"], "pillow": info["pillow"]},
        "blend": {"file": "gs001_soil.blend", "sha256": hashlib.sha256(blend).hexdigest(), "bytes": len(blend),
                  "holds": "material GS001_Soil on the 2.0 m plane GS001_Tile_2m; the four maps linked by relative path; "
                           "no light, camera, collider, script or animation",
                  "note": "a blend file is not byte-reproducible between saves; the four maps are (two builds gave the same bytes)"},
    },
    "provenance": "Drawn by scripts/build_gs001.py from seeded random numbers. No pixel of the approved reference or of any "
                  "other image was read, copied or projected. No generator service, no purchased or downloaded asset. "
                  "The palette was picked by hand against mean colours measured in the reference's lit soil.",
    "check": check["result"],
}
json.dump(manifest, open(os.path.join(D, "gs001_material_manifest.json"), "w"), indent=1)
print(json.dumps(manifest, indent=1))
