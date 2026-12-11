"""ENV-005 pine PA001 editable source (Fable): P005's blend with only the packed albedo image replaced.

  blender -t 1 -b <pine_p005.blend> --python-exit-code 1 -P pa001_blend.py -- <pine_p005_pa001_albedo.png> <out.blend> <check.json>

Opens P005's blend read only, packs the PA001 albedo PNG (the file's own bytes) into the image `pine_p005_albedo`,
and saves a copy as <out.blend>. P005's blend is never saved. Image, material and object names are kept, so that the
blend exports the same glTF JSON as P005 apart from the buffer layout.
The check reopens the saved copy and compares it with what was read from P005's blend before the change:
every mesh's vertex coordinates, loop vertex indices, polygon sizes, UVs and material slots (sha256 of the raw arrays),
every object's name, parent and matrix, every material's node tree (node types, sockets' default values, links) and
the packed normal map bytes. The packed albedo must equal the PNG file byte for byte.
"""
import bpy, sys, json, hashlib
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
PNG, OUT, CHECK = argv[0], argv[1], argv[2]
SRC = bpy.data.filepath
sha = lambda b: hashlib.sha256(bytes(b)).hexdigest()


def arr(coll, attr, n, dtype):
    a = np.empty(len(coll) * n, dtype)
    coll.foreach_get(attr, a)
    return sha(a.tobytes())


def sock(v):
    try:
        return [round(float(x), 7) for x in v]
    except TypeError:
        return round(float(v), 7) if isinstance(v, (int, float)) else str(v)


def state():
    s = {"objects": {}, "meshes": {}, "materials": {}, "images": {}}
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        s["objects"][o.name] = {"type": o.type, "parent": o.parent.name if o.parent else None,
                                "matrix_world": [round(v, 7) for row in o.matrix_world for v in row],
                                "data": o.data.name if o.data else None}
    for m in sorted(bpy.data.meshes, key=lambda m: m.name):
        e = {"vertices": len(m.vertices), "loops": len(m.loops), "polygons": len(m.polygons),
             "co": arr(m.vertices, "co", 3, np.float32), "loop_vertex_index": arr(m.loops, "vertex_index", 1, np.int32),
             "polygon_loop_total": arr(m.polygons, "loop_total", 1, np.int32),
             "polygon_use_smooth": arr(m.polygons, "use_smooth", 1, bool),
             "materials": [mm.name if mm else None for mm in m.materials],
             "has_custom_normals": bool(m.has_custom_normals)}
        for uv in m.uv_layers:
            e["uv:" + uv.name] = arr(uv.data, "uv", 2, np.float32)
        s["meshes"][m.name] = e
    for mat in sorted(bpy.data.materials, key=lambda m: m.name):
        nt = mat.node_tree
        nodes = {}
        for n in nt.nodes:
            nodes[n.name] = {"type": n.bl_idname, "image": n.image.name if getattr(n, "image", None) else None,
                             "inputs": {i.identifier: sock(i.default_value) for i in n.inputs if hasattr(i, "default_value")}}
        links = sorted(f"{l.from_node.name}.{l.from_socket.identifier}->{l.to_node.name}.{l.to_socket.identifier}" for l in nt.links)
        s["materials"][mat.name] = sha(json.dumps({"nodes": nodes, "links": links}, sort_keys=True).encode())
    for im in sorted(bpy.data.images, key=lambda i: i.name):
        if im.packed_file:
            s["images"][im.name] = {"size": list(im.size), "colorspace": im.colorspace_settings.name,
                                    "packed_bytes": im.packed_file.size, "packed_sha256": sha(im.packed_file.data)}
    return s


before = state()
raw = open(PNG, "rb").read()
im = bpy.data.images["pine_p005_albedo"]
im.pack(data=raw, data_len=len(raw))
im.reload()
assert tuple(im.size) == (2048, 2048), tuple(im.size)
bpy.context.preferences.filepaths.save_version = 0            # no .blend1 beside the output
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, check_existing=False, relative_remap=False)
assert bpy.data.filepath == SRC                               # a copy was written; the open file is still P005's

bpy.ops.wm.open_mainfile(filepath=OUT)
after = state()
alb = after["images"]["pine_p005_albedo"]
res = {"source_blend": SRC.split("/")[-1], "saved": OUT.split("/")[-1], "blender": bpy.app.version_string,
       "objects_equal": before["objects"] == after["objects"], "meshes_equal": before["meshes"] == after["meshes"],
       "materials_equal": before["materials"] == after["materials"],
       "normal_image_equal": before["images"]["pine_p005_normal"] == after["images"]["pine_p005_normal"],
       "albedo_packed_equals_png_file": alb["packed_sha256"] == sha(raw) and alb["packed_bytes"] == len(raw),
       "albedo_packed_sha256": {"p005": before["images"]["pine_p005_albedo"]["packed_sha256"], "pa001": alb["packed_sha256"]},
       "normal_packed_sha256": after["images"]["pine_p005_normal"]["packed_sha256"],
       "meshes": {k: {kk: v[kk] for kk in ("vertices", "loops", "polygons")} for k, v in after["meshes"].items()}}
res["all_held"] = all(res[k] for k in ("objects_equal", "meshes_equal", "materials_equal", "normal_image_equal",
                                       "albedo_packed_equals_png_file"))
json.dump(res, open(CHECK, "w"), indent=1)
print("PA001_BLEND", json.dumps(res))
if not res["all_held"]:
    raise SystemExit("blend check failed")
