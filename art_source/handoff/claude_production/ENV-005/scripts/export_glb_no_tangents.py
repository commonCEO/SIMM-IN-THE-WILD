"""ENV-005 deterministic GLB export without tangents (Fable). Re-exports a builder's saved .blend as the delivery GLB.

  blender -t 1 -b <asset>.blend --python-exit-code 1 -P export_glb_no_tangents.py -- <asset>.glb

The same settings as ../../ENV-004/scripts/export_glb.py, except that no tangents are written. Why: PP002's GLB
carried one zero tangent (crown vertex 41329, found by Codex at b86c4a4). The pine's two materials have no normal
map, so a tangent is never read; leaving the attribute out removes the fault and makes the file smaller.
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
