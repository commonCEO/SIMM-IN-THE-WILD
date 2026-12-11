"""ENV-003 oak trunk proportion study, preview GLB (Fable): a study crown (foliage and twigs) lowered and set on a
study trunk, for a preview render only. The output goes to a scratch folder; it is not an asset and is not stored in
the repository.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P o008_trunk_study_preview_glb.py -- \
      <study_crown.glb> <study_trunk.glb> <scratch_out.glb> <drop> <flat>

The crown's foliage and twigs are moved by z' = ZU + (z - ZU) * flat - drop (ZU = 1.8 m, about the crown's
underside): the same drop and flat as given to o008_trunk_study_blend.py, so the crown meets the moved limbs.
With flat below 1 the leaves are squashed a little in height and their normals are not rebuilt: a proportion check
of the crown, not a rebuilt crown. The trunk is taken as it is.
"""
import bpy, sys
from mathutils import Vector
study, trunk_glb, out, DROP, FLAT = sys.argv[sys.argv.index("--") + 1:]
DROP, FLAT, ZU = float(DROP), float(FLAT), 1.8
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=study)
a = set(bpy.data.objects)
for o in list(a):
    if o.name.endswith("_Trunk"):
        bpy.data.objects.remove(o, do_unlink=True)
a = set(bpy.data.objects)
for o in a:
    if o.type == "MESH":
        M, Mi = o.matrix_world, o.matrix_world.inverted()
        for v in o.data.vertices:
            w = M @ v.co
            w.z = ZU + (w.z - ZU) * FLAT - DROP
            v.co = Mi @ w
        o.data.update()
bpy.ops.import_scene.gltf(filepath=trunk_glb)
for o in [o for o in bpy.data.objects if o not in a]:
    if "Foliage" in o.name or "Twigs" in o.name:
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_animations=False, export_extras=False,
                          export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=True)
print("COMBINED", out)
