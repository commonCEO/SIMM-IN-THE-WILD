# Re-import a G001 GLB into an empty scene and report parts, counts, bounds, bones, animations and texture sizes.
import bpy, sys, mathutils, json, struct
GLB = sys.argv[sys.argv.index("--") + 1]
raw = open(GLB, "rb").read(); J = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
r = {"objects": sorted((o.name, o.type) for o in bpy.data.objects)}
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
r["bones"] = sorted(b.name for b in arms[0].data.bones) if arms else []
r["animations"] = sorted(a["name"] for a in J.get("animations", []))   # names as stored in the GLB
r["triangles"] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
r["bounds_zup"] = [[round(min(p[i] for p in pts), 3) for i in range(3)], [round(max(p[i] for p in pts), 3) for i in range(3)]]
r["images"] = sorted((i.name, list(i.size)) for i in bpy.data.images)
r["skinned"] = all(any(m.type == 'ARMATURE' for m in o.modifiers) for o in meshes)
need = {"SimmRig", "SIMM_G001_BODY", "hand_r_socket"}; names = [o.name for o in bpy.data.objects]
r["parts_ok"] = need <= set(names) and all(names.count(n) == 1 for n in need) and len(r["bones"]) == 17 \
    and sorted(r["animations"]) == ["gather", "idle", "walk"]
print("G001VERIFY", json.dumps(r))
