"""ENV-003 B008 deterministic GLB export (Fable). Re-exports a saved birch .blend with B004's own export settings.

  blender -t 1 -b <birch>.blend --python-exit-code 1 -P export_birch_b008.py -- <birch>.glb

../../ENV-004/scripts/export_glb.py with one setting changed: no tangents, as B004 was exported (its materials have no
normal map). Run on birch_b004_review.blend it gives birch_b004_review.glb byte for byte; run on birch_b008.blend it
gives birch_b008.glb byte for byte. Both are recorded in reproducibility_b008.json.
"""
import bpy, sys

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_animations=False, export_extras=False,
                          export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=False,
                          export_colors=False, export_skins=False, export_morph=False)
print("EXPORTED", out)
