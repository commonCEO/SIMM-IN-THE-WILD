"""ENV-007 BR002 matched leaf detail (Fable). Renders one BR001 leaf and one BR002 leaf side by side in clay, under
the same camera and light, so the change in curvature shows. Each leaf is made by its own builder's leaf code (the
leaf section is read from build_berry_bush_br001.py and build_berry_bush_br002.py and run as is), at the same length,
with the middle of the shape ranges that builder ships:
  BR001  L 0.20, W 0.64 L, cup 0.27, fold 0.095, bend -0.02, twist 0, thickness 9.5 mm (5 x 5 grid)
  BR002  L 0.20, W 0.70 L, cup 0.22, fold 0.05, bend -0.02, twist 0, thickness 8 mm, curl 0.30 (outer leaf, 7 rings)
Both smooth shaded, as in the GLBs. Views: three-quarter (about 40 degrees down) and grazing (about 20
degrees down), with a low sun from the left so the cups model. The true cross-sections are plotted from the
same vertices by br002_sheet.py.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P br002_leaf_detail.py -- <out_dir> [res] [samples]
Writes <out_dir>/leaf_{three_quarter,grazing}.png (both leaves in each frame: BR001 left, BR002 right).
"""
import bpy, math, os, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(argv[0]); os.makedirs(OUT, exist_ok=True)
RES = int(argv[1]) if len(argv) > 1 else 900
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
HERE = os.path.dirname(os.path.abspath(__file__))


def leaf_code(path, start, end):
    src = open(path).read()
    ns = {"np": np, "math": math}
    exec("def sstep(e0, e1, x):\n    t = np.clip((x - e0) / (e1 - e0), 0, 1)\n    return t * t * (3 - 2 * t)\n", ns)
    exec(src[src.index(start):src.index(end)], ns)
    return ns


old = leaf_code(HERE + "/build_berry_bush_br001.py", "ROWS = (", "def place(")
new = leaf_code(HERE + "/build_berry_bush_br002.py", "RINGS = {", "def place(")
L = 0.20
V1, F1 = old["leaf_mesh"](L, 0.64 * L, 0.27, 0.095, -0.02, 0.0, 0.0095)
V2, F2 = new["leaf_mesh"](L, 0.70 * L, 0.22, 0.05, -0.02, 0.0, 0.008, curl=0.30, res="full")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
clay = bpy.data.materials.new("clay")
clay.use_nodes = True
b = clay.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.42, 0.42, 0.40, 1)
b.inputs["Roughness"].default_value = 0.6


def add(name, V, F, dx):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(clay)
    ob.location = (dx, 0, 0.05)
    ob.rotation_euler = (0, 0, math.radians(90))          # blade along +y, away from the camera
    return ob


add("BR001_leaf", V1, F1, -0.09)
add("BR002_leaf", V2, F2, 0.09)

bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
sc.render.engine = "CYCLES"
sc.cycles.samples = SAMPLES
sc.cycles.seed = 1
sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 0.6)
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.60, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(62), math.radians(0), math.radians(-70))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {"three_quarter": ((0.10, -0.26, 0.30), 0.42),
         "grazing": ((0.16, -0.30, 0.15), 0.42)}      # low, about 20 degrees, across the cups
from mathutils import Vector
for name, (loc, size) in VIEWS.items():
    cam.location = loc
    tgt = Vector((0, 0.10, 0.06))
    cam.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size
    sc.render.filepath = f"{OUT}/leaf_{name}.png"
    bpy.ops.render.render(write_still=True)
print("LEAF_DETAIL", len(V1), len(V2))
