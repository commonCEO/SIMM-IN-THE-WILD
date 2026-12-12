"""Opens tu001_turf.blend again and writes what it holds to verify_tu001_blend.json. Exits 1 on a failed rule.

  blender -b --factory-startup --python-exit-code 1 -P verify_tu001_blend.py -- <packet_dir>

Rules
  parts     exactly one object (TU001_Tile_2m, a mesh), one mesh, one material (TU001_Turf) and four images, each
            name once; no light, camera, armature, action, world, text block or other object.
  images    each of the four maps is linked by a path relative to the blend, exists beside it, is 2048 px square,
            has the stated colour space and the sha256 that tu001_build_info.json records.
  material  Principled BSDF with metallic 0 and specular 0.5; base colour, roughness and normal fed by the right
            map; the normal through a tangent-space Normal Map node at strength 1; the height map's node has no
            link; nothing feeds emission, alpha or the material's displacement output; every map repeats.
  tile      the plane is 2.0 m by 2.0 m at the origin, faces +Z, and its UV runs 0 to 1 across the tile.
"""
import hashlib
import json
import os
import sys

import bpy

PACKET = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.open_mainfile(filepath=os.path.join(PACKET, "tu001_turf.blend"))
info = json.load(open(os.path.join(PACKET, "tu001_build_info.json")))
report, failed = {}, []


def rule(name, ok, detail):
    report[name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        failed.append(name)


# ---- parts
names = {
    "objects": sorted(o.name for o in bpy.data.objects),
    "object_types": sorted(o.type for o in bpy.data.objects),
    "meshes": sorted(m.name for m in bpy.data.meshes),
    "materials": sorted(m.name for m in bpy.data.materials),
    "images": sorted(i.name for i in bpy.data.images),
    "lights": len(bpy.data.lights), "cameras": len(bpy.data.cameras), "armatures": len(bpy.data.armatures),
    "actions": len(bpy.data.actions), "worlds": len(bpy.data.worlds), "texts": len(bpy.data.texts),
    "node_groups": len(bpy.data.node_groups), "collections": sorted(c.name for c in bpy.data.collections),
}
WANT_IMAGES = ["tu001_basecolor", "tu001_height", "tu001_normal", "tu001_roughness"]
rule("parts", names["objects"] == ["TU001_Tile_2m"] and names["object_types"] == ["MESH"]
     and names["meshes"] == ["TU001_Tile_2m"] and names["materials"] == ["TU001_Turf"]
     and names["images"] == WANT_IMAGES
     and not any(names[k] for k in ("lights", "cameras", "armatures", "actions", "worlds", "texts", "node_groups")), names)

# ---- images
SPACE = {"tu001_basecolor": "sRGB", "tu001_normal": "Non-Color", "tu001_roughness": "Non-Color", "tu001_height": "Non-Color"}
imgs, ok = {}, True
for im in bpy.data.images:
    real = bpy.path.abspath(im.filepath)
    file = os.path.basename(real)
    exists = os.path.isfile(real)
    sha = hashlib.sha256(open(real, "rb").read()).hexdigest() if exists else None
    rec = {"filepath": im.filepath, "relative": im.filepath.startswith("//"), "beside_the_blend": os.path.dirname(real) == PACKET,
           "exists": exists, "size": list(im.size), "colour_space": im.colorspace_settings.name, "packed": im.packed_file is not None,
           "sha256": sha, "matches_build_info": sha is not None and sha == info["files"].get(file, {}).get("sha256")}
    imgs[im.name] = rec
    ok = ok and rec["relative"] and rec["beside_the_blend"] and exists and rec["size"] == [info["size_px"]] * 2 \
        and rec["colour_space"] == SPACE.get(im.name) and rec["matches_build_info"] and not rec["packed"]
rule("images", ok, imgs)

# ---- material
mat = bpy.data.materials.get("TU001_Turf")
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")


def source(sock):
    """The node feeding a socket, or None."""
    return sock.links[0].from_node if sock.is_linked else None


def image_of(node):
    return node.image.name if node is not None and node.type == "TEX_IMAGE" and node.image else None


nmap = source(bsdf.inputs["Normal"])
height_nodes = [n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name == "tu001_height"]
m = {
    "metallic": bsdf.inputs["Metallic"].default_value, "metallic_linked": bsdf.inputs["Metallic"].is_linked,
    "specular": bsdf.inputs["Specular"].default_value, "specular_linked": bsdf.inputs["Specular"].is_linked,
    "base_color_from": image_of(source(bsdf.inputs["Base Color"])),
    "roughness_from": image_of(source(bsdf.inputs["Roughness"])),
    "normal_through": nmap.type if nmap is not None else None,
    "normal_map_space": nmap.space if nmap is not None and nmap.type == "NORMAL_MAP" else None,
    "normal_map_strength": nmap.inputs["Strength"].default_value if nmap is not None and nmap.type == "NORMAL_MAP" else None,
    "normal_from": image_of(source(nmap.inputs["Color"])) if nmap is not None and nmap.type == "NORMAL_MAP" else None,
    "height_nodes": len(height_nodes),
    "height_node_links": sum(len(o.links) for n in height_nodes for o in n.outputs),
    "emission_linked": bsdf.inputs["Emission"].is_linked,
    "emission_strength": bsdf.inputs["Emission Strength"].default_value,
    "emission_colour": list(bsdf.inputs["Emission"].default_value)[:3],
    "alpha": bsdf.inputs["Alpha"].default_value, "alpha_linked": bsdf.inputs["Alpha"].is_linked,
    "displacement_output_linked": out.inputs["Displacement"].is_linked,
    "surface_from": source(out.inputs["Surface"]).type if out.inputs["Surface"].is_linked else None,
    "image_nodes": {n.image.name: {"extension": n.extension, "interpolation": n.interpolation, "label": n.label}
                    for n in nt.nodes if n.type == "TEX_IMAGE" and n.image},
    "nodes": sorted(n.type for n in nt.nodes), "links": len(nt.links),
    "blend_method": mat.blend_method,
}
rule("material", m["metallic"] == 0.0 and not m["metallic_linked"] and abs(m["specular"] - 0.5) < 1e-6 and not m["specular_linked"]
     and m["base_color_from"] == "tu001_basecolor" and m["roughness_from"] == "tu001_roughness"
     and m["normal_through"] == "NORMAL_MAP" and m["normal_map_space"] == "TANGENT" and abs(m["normal_map_strength"] - 1.0) < 1e-6
     and m["normal_from"] == "tu001_normal" and m["height_nodes"] == 1 and m["height_node_links"] == 0
     and not m["emission_linked"] and (m["emission_strength"] == 0.0 or max(m["emission_colour"]) == 0.0)
     and m["alpha"] == 1.0 and not m["alpha_linked"] and not m["displacement_output_linked"] and m["surface_from"] == "BSDF_PRINCIPLED"
     and all(v["extension"] == "REPEAT" for v in m["image_nodes"].values()) and len(m["image_nodes"]) == 4
     and m["links"] == 5, m)

# ---- tile
obj = bpy.data.objects.get("TU001_Tile_2m")
me = obj.data
xs = [obj.matrix_world @ v.co for v in me.vertices]
uvs = [tuple(round(c, 6) for c in me.uv_layers[0].data[lp].uv) for lp in range(len(me.loops))]
pairs = sorted((round(xs[me.loops[lp].vertex_index].x, 6), round(xs[me.loops[lp].vertex_index].y, 6), uvs[lp][0], uvs[lp][1])
               for lp in range(len(me.loops)))
normal = obj.matrix_world.to_3x3() @ me.polygons[0].normal
t = {
    "vertices": len(me.vertices), "faces": len(me.polygons), "uv_layers": [u.name for u in me.uv_layers],
    "x_m": [min(v.x for v in xs), max(v.x for v in xs)], "y_m": [min(v.y for v in xs), max(v.y for v in xs)],
    "z_m": [min(v.z for v in xs), max(v.z for v in xs)], "face_normal": [round(c, 6) for c in normal],
    "corner_x_y_u_v": pairs, "location": list(obj.location), "rotation": list(obj.rotation_euler), "scale": list(obj.scale),
    "material_slots": [s.material.name if s.material else None for s in obj.material_slots],
    "modifiers": len(obj.modifiers), "parent": obj.parent.name if obj.parent else None,
    "custom_properties": sorted(k for k in obj.keys() if not k.startswith("_")),
}
rule("tile", t["vertices"] == 4 and t["faces"] == 1 and t["x_m"] == [-1.0, 1.0] and t["y_m"] == [-1.0, 1.0] and t["z_m"] == [0.0, 0.0]
     and t["face_normal"] == [0.0, 0.0, 1.0]
     and pairs == [(-1.0, -1.0, 0.0, 0.0), (-1.0, 1.0, 0.0, 1.0), (1.0, -1.0, 1.0, 0.0), (1.0, 1.0, 1.0, 1.0)]
     and t["location"] == [0.0, 0.0, 0.0] and t["rotation"] == [0.0, 0.0, 0.0] and t["scale"] == [1.0, 1.0, 1.0]
     and t["material_slots"] == ["TU001_Turf"] and t["modifiers"] == 0 and t["parent"] is None and not t["custom_properties"], t)

blend = open(os.path.join(PACKET, "tu001_turf.blend"), "rb").read()
result = {"blend": {"file": "tu001_turf.blend", "sha256": hashlib.sha256(blend).hexdigest(), "bytes": len(blend),
                    "blender": bpy.app.version_string},
          "rules": report, "result": "FAIL" if failed else "PASS", "failed": failed}
json.dump(result, open(os.path.join(PACKET, "verify_tu001_blend.json"), "w"), indent=1)
print(json.dumps({k: v["pass"] for k, v in report.items()}), result["result"])
if failed:
    raise SystemExit(1)
