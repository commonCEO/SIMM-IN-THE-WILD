# NPC-001 Leina L001 game export: leina > leina_rig > leina_skinned_character + hand_l/hand_r sockets, animations
# exactly idle and talk. Run on the saved L001 blend:
#   blender -b <leina_l001.blend> --python export_leina_l001.py -- <abs out .glb>
import bpy, sys, os, json, struct
OUT = sys.argv[sys.argv.index("--") + 1]
assert OUT.startswith("/") and OUT.endswith(".glb") and not os.path.exists(OUT)
arm = bpy.data.objects["leina_rig"]; ad = arm.animation_data
for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
for name in ("idle", "talk"):
    tr = ad.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, bpy.data.actions[name]); tr.mute = True
ad.action = None
for p in arm.pose.bones: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
keep = {"leina", "leina_rig", "leina_skinned_character", "hand_l_socket", "hand_r_socket"}
for o in bpy.data.objects:
    if o.name in keep and o.type != 'ARMATURE' and o.animation_data: o.animation_data_clear()
for o in bpy.context.view_layer.objects: o.hide_set(False); o.select_set(o.name in keep)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                          export_animations=True, export_nla_strips=True, export_skins=True, export_cameras=False,
                          export_lights=False, export_image_format='AUTO')
raw = open(OUT, "rb").read(); jl = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + jl]); rest = raw[20 + jl:]
J["animations"] = [x for x in J.get("animations", []) if x["name"] in ("idle", "talk")]
js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * ((4 - len(js) % 4) % 4)
blob = struct.pack("<I", len(js)) + b"JSON" + js + rest
open(OUT, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(blob)) + blob)
print("L001 exported", OUT, os.path.getsize(OUT), [x["name"] for x in J["animations"]])
