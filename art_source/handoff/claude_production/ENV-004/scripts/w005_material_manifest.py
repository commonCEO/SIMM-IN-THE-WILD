"""ENV-004 W005 material manifest writer (Fable). W004's manifest with names and hashes updated and the W005 paint
described; materials, PBR values and the normal map are W004's unchanged.

  python3 w005_material_manifest.py <workbench_w004_dir> <workbench_w005_dir>
"""
import hashlib, json, struct, sys
d4, d5 = sys.argv[1], sys.argv[2]
m = json.load(open(f"{d4}/workbench_w004_material_manifest.json"))
s = json.dumps(m).replace("workbench_w004", "workbench_w005").replace("ENV004_Workbench_W004", "ENV004_Workbench_W005")
m = json.loads(s)
raw = open(f"{d5}/workbench_w005.glb", "rb").read()
j = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
m["asset"], m["sha256"], m["bytes"] = "workbench_w005.glb", hashlib.sha256(raw).hexdigest(), len(raw)
m["glb_material_names"] = [x["name"] for x in j["materials"]]
m["glb_image_names"] = [x["name"] for x in j["images"]]
m["images"]["workbench_w005_normal"]["note"] = "pixel-identical to workbench_w004_normal (bake_check_w005.json)"
m["w005_paint"] = (
    "W005 changes only the albedo atlas (w005_paint.py, called by build_workbench_w005.py). The colour bake reads a "
    "broad-grain wood texture (soft bands about 7 cm apart along each board, one darker line per band, no pores) in a "
    "deeper amber; the AO and normal bakes keep W004's texture, so the normal map is unchanged. One more emission bake "
    "gives position and part index per texel. Wood groups by part and position, each a gain on the baked colour "
    "(linear) and a share of grain kept: top planks (1.00, 1.08, 1.10), legs (0.80, 0.74, 0.68), tray (0.82, 0.75, "
    "0.68), aprons and stretchers (0.30, 0.23, 0.17), cleats under the top the same, tool handles (0.55, 0.40, 0.30) "
    "with 35 % of the grain; a tone step between the four planks (1.00, 0.91, 1.05, 0.95); plank joints darkened to "
    "(0.45, 0.30, 0.20) over 1.6 cm either side of each joint on the upper bevels. Every material: AO cavity floor and "
    "warm tint (wood 0.16 and (0.80, 0.50, 0.32), metal 0.30 and (0.70, 0.76, 0.88), cloth 0.42 and (0.88, 0.62, "
    "0.44)); wood up-facing lift 0.25 and underside drop 0.30; rolled-edge highlights (pointiness) at strength 0.65 for "
    "wood, kept off the plank joints and out of crevices. Metal: base 0.50 of the baked grey, sides at 0.42, tops up to "
    "1.22, undersides lower, worn highlights (0.80, 0.82, 0.84) on the sharpest edges at strength 0.80. Cloth: warmer "
    "(1.00, 0.95, 0.84), a warm shadow (0.80, 0.56, 0.38) at the bend over the front edge (strength 0.45) and in "
    "concave folds (0.35). The 8-texel margin is grown from the finished paint of covered texels and texels beyond it "
    "take a push-pull fill (W004: margin painted from the dilated passes, black beyond). No light direction "
    "and no outline in the paint.")
json.dump(m, open(f"{d5}/workbench_w005_material_manifest.json", "w"), indent=1)
print("MM", m["sha256"][:12])
