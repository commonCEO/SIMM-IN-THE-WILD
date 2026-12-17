"""ENV-004 T006 editable source (Fable): T005's .blend with T006's colour texture.

  blender -b <tent_t005.blend> --factory-startup --python-exit-code 1 -P t006_blend.py -- <tent_t006_albedo.png> <tent_t006.blend>

Opens tent_t005.blend (geometry, UVs, materials, the packed normal map), renames ENV004_Tent_T005* to
ENV004_Tent_T006*, replaces the packed tent_t005_albedo with the PNG from build_tent_t006.py (packed byte for byte,
renamed tent_t006_albedo) and saves tent_t006.blend. Nothing else is touched. export_glb.py on one thread re-exports it;
t006_packet checks that this export equals tent_t006.glb.
"""
import bpy, sys, os

argv = sys.argv[sys.argv.index("--") + 1:]
png, out = argv[0], argv[1]
for o in bpy.data.objects:
    o.name = o.name.replace("ENV004_Tent_T005", "ENV004_Tent_T006")
old = bpy.data.images["tent_t005_albedo"]
new = bpy.data.images.load(os.path.abspath(png), check_existing=False)
new.colorspace_settings.name = old.colorspace_settings.name
new.alpha_mode = old.alpha_mode
new.pack()
new.filepath = ""
new.filepath_raw = ""
old.user_remap(new)
bpy.data.images.remove(old)
new.name = "tent_t006_albedo"
assert new.packed_file is not None and new.packed_file.size == os.path.getsize(png)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True, copy=False)
print("SAVED", out, [o.name for o in bpy.data.objects], [(i.name, i.packed_file.size) for i in bpy.data.images])
