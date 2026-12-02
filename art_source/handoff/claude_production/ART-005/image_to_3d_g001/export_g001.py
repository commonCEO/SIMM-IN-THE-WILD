# ART-005 G001 game export: SimmRig + SIMM_G001_BODY + hand_r_socket with idle/walk/gather, textures downscaled to
# 2048 px (from the generator's 4096 px) in memory only. Run on the saved G001 blend:
#   blender -b <simm_g001.blend> --python export_g001.py -- <abs out .glb>
import bpy, sys, os
OUT = sys.argv[sys.argv.index("--") + 1]
assert OUT.startswith("/") and OUT.endswith(".glb") and not os.path.exists(OUT)
arm = bpy.data.objects["SimmRig"]; body = bpy.data.objects["SIMM_G001_BODY"]
for im in bpy.data.images:
    if im.size[0] > 2048: im.scale(2048, 2048)
ad = arm.animation_data
for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
for name in ("idle", "walk", "gather"):           # one NLA track per action so the exporter writes all three
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 0, bpy.data.actions[name]); tr.mute = True
ad.action = None
for p in arm.pose.bones: p.location = (0, 0, 0); p.rotation_euler = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0)
for n in ("simm", "hand_r_socket"):              # no stray object animations on the root or the socket
    bpy.data.objects[n].animation_data_clear()
keep = {"simm", "SimmRig", "SIMM_G001_BODY", "hand_r_socket"}
for o in bpy.context.view_layer.objects:
    o.hide_set(False); o.select_set(o.name in keep)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                          export_animations=True, export_nla_strips=True, export_skins=True, export_cameras=False,
                          export_lights=False, export_image_format='AUTO')
print("G001 exported", OUT, os.path.getsize(OUT))
# Blender 3.5's exporter also writes static object animations named "simm" and "hand_r_socket". Drop them from the
# GLB's JSON so it carries exactly idle/walk/gather; the binary chunk is untouched (unused accessors are valid glTF).
import json, struct
raw = open(OUT, "rb").read(); jl = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20 + jl]); rest = raw[20 + jl:]
J["animations"] = [a for a in J.get("animations", []) if a["name"] in ("idle", "walk", "gather")]
js = json.dumps(J, separators=(",", ":")).encode(); js += b" " * ((4 - len(js) % 4) % 4)
blob = struct.pack("<I", len(js)) + b"JSON" + js + rest
open(OUT, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(blob)) + blob)
print("G001 animations", [a["name"] for a in J["animations"]], "bytes", os.path.getsize(OUT))
