"""ENV-004 canvas paint check (Fable, added for T002). Flags canvas faces whose painted albedo is not canvas-like
(saturation above 0.30 or bluer than red), samples at the corners and centre of each face in the delivered GLB, and
lists those of 0.5 cm2 or more on the exposed +X side panel above the hem (x > 0.4, z > 0.08). T001: 8 such faces,
T002 first build (6 px bake margin): 35, T002 delivered (margin 0 plus dilation): 0. Small rim strips and the ground
sheet are flagged elsewhere by design and are not listed.

  blender -b --factory-startup --python-exit-code 1 -P check_canvas_paint.py -- <glb>
"""
import bpy, sys, numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
img = [i for i in bpy.data.images if i.name.endswith("_albedo")][0]
W, H = img.size
P = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[..., :3]
def samp(uv):
    x = min(W - 1, max(0, int(uv.x * W))); y = min(H - 1, max(0, int(uv.y * H)))
    return P[y, x]
for o in bpy.data.objects:
    if not o.name.endswith("Canvas"): continue
    me = o.data; uvl = me.uv_layers.active.data
    bad = []
    for p in me.polygons:
        cs = [samp(uvl[li].uv) for li in p.loop_indices]
        cu = sum((uvl[li].uv for li in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
        cs.append(samp(cu))
        c = np.mean(cs, axis=0)
        # canvas paint is pale and low-saturation; flag saturated orange or blue-green texels
        sat = c.max() - c.min()
        if sat > 0.30 or c[2] > c[0] + 0.02:
            bad.append((round(p.area*1e4,1), p.index, tuple(np.round(c, 2)), tuple(round(v, 2) for v in o.matrix_world @ p.center)))
    print("FACECHECK", o.name, "faces", len(me.polygons), "flagged", len(bad))
    big=[b for b in bad if b[3][0]>0.4 and b[3][2]>0.08 and b[0]>=0.5]
    print('  side panel, 0.5 cm2 or more:', len(big))
    for b in sorted(big, reverse=True)[:15]: print('  ', b)
