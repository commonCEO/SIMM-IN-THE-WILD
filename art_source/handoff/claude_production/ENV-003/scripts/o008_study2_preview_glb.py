"""ENV-003 oak whole-tree preview GLB (Fable): a study crown (foliage and twigs) set on BK001's trunk, for a
preview render only. The output goes to a scratch folder; it is not an asset and is not stored in the repository.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P o008_study2_preview_glb.py -- \
      <study.glb> <oak_bark_bk001.glb> <scratch_out.glb> <shorten> <wide> <flare>

<shorten> <wide> <flare> = 0 0 0: the two parts as they are.
Otherwise a proportion check by smooth deformation of the existing trunk mesh, not a designed trunk:
  shorten: metres taken out of the bole between 0.25 m and the fork at 1.50 m; everything above, and the crown,
           moves down by the same amount;
  wide:    the bole's horizontal scale is 1 + wide below 1.3 m, back to 1 at 2.3 m;
  flare:   a further horizontal scale of flare at the ground, falling off over about 0.3 m of height.
The bark texture stretches with the mesh and the root stubs stay blocky: it shows a direction and nothing more.
"""
import bpy, sys, math
import numpy as np
study, bk, out, SH, WD, FL = sys.argv[sys.argv.index("--") + 1:]
SH, WD, FL = float(SH), float(WD), float(FL)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=study)
a = set(bpy.data.objects)
for o in list(a):
    if o.name.endswith("_Trunk"):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=bk)
for o in [o for o in bpy.data.objects if o not in a]:
    if "Foliage" in o.name or "Twigs" in o.name:
        bpy.data.objects.remove(o, do_unlink=True)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


Z0, ZF = 0.25, 1.50                                   # bole between the root zone and the fork
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    me = o.data
    M = np.array(o.matrix_world)
    n = len(me.vertices)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    w = co @ M[:3, :3].T + M[:3, 3]                   # world, Blender Z up
    z = w[:, 2].copy()
    if o.name.endswith("_Trunk"):
        k = 1.0 - SH / (ZF - Z0)
        zn = np.where(z <= Z0, z, np.where(z < ZF, Z0 + (z - Z0) * k, z - SH))
        s = 1.0 + WD * (1.0 - sstep(1.3, 2.3, z)) + FL * np.exp(-(z / 0.30) ** 2)
        w[:, 0] *= s; w[:, 1] *= s; w[:, 2] = zn
        print("TRUNK z %.2f..%.2f -> %.2f..%.2f, widest scale %.2f" % (z.min(), z.max(), zn.min(), zn.max(), s.max()))
    else:
        w[:, 2] -= SH
    Mi = np.linalg.inv(M)
    co2 = (w - M[:3, 3]) @ Mi[:3, :3].T
    me.vertices.foreach_set("co", co2.ravel()); me.update()
for o in bpy.data.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_cameras=False, export_lights=False, export_animations=False, export_extras=False,
                          export_materials="EXPORT", export_texcoords=True, export_normals=True, export_tangents=True)
print("COMBINED", out)
