"""ENV-004 deterministic GLB export (Fable). Re-exports a builder's saved .blend as the delivery GLB.

  blender -t 1 -b <asset>.blend --python-exit-code 1 -P export_glb.py -- <asset>.glb

Why: Blender computes export tangents on several threads, and the float sums then vary in the last bit from run to run
(seen on the W003 frame: 251 tangent values differing by about 1e-7, everything else identical). Single-threaded
(-t 1) the GLB is byte-identical. The builders keep their multi-threaded Cycles bakes; only this export runs on one
thread. Settings are the builders' own export settings.
"""
import bpy, sys

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_animations=False, export_extras=False,
                          export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=True,
                          export_colors=False, export_skins=False, export_morph=False)
print("EXPORTED", out)
