"""ENV-007 GU002: re-export of the three GLBs from the saved Blender source (Fable).

  blender -t 1 -b <packet_dir>/gu002_tufts.blend --python-exit-code 1 -P export_gu002.py -- <out_dir>

Writes grass_tuft_gu002_a.glb, _b.glb and _c.glb into <out_dir> with the builder's own export settings. Run on one
thread (-t 1), as the builder: the files are then byte-identical to the packet's, which check_gu002.py tests when it
is given <out_dir> as its third argument.
"""
import os
import sys

import bpy

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(OUT, exist_ok=True)
for key in "ABC":
    obj = bpy.data.objects["ENV007_GrassTuft_GU002_" + key]
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = os.path.join(OUT, "grass_tuft_gu002_%s.glb" % key.lower())
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_cameras=False, export_lights=False, export_animations=False,
                              export_extras=False, export_materials="EXPORT", export_texcoords=True,
                              export_normals=True, export_tangents=True, export_colors=True, export_skins=False,
                              export_morph=False)
    print("EXPORTED", path)
