"""On-screen size of a GLB from the close camera's direction, in metres and in player heights (Fable).

  blender -b --factory-startup --python-exit-code 1 -P screen_extent.py -- <pitch_degrees> <glb> [<glb> ...]

No render: every vertex is projected on the camera's right and up axes (orthographic, the azimuth of Codex's close
camera, the given pitch). Width is the extent along the camera's right axis, height along its up axis. A player
height is the on-screen height of the plain 1.35 m stand-in figure of render_pitch_sweep.py at the same pitch
(1.267 m at 35.7 degrees, 195 px at 1000 px over 6.5 m); 1.35 m is the player's height in Codex's game manifest.
"""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PITCH = math.radians(float(argv[0]))
D = Vector((4, -12, 11.5 - 2.4))                      # close camera position minus its target, Blender axes
AZ = math.atan2(D.y, D.x)
view = -Vector((math.cos(PITCH) * math.cos(AZ), math.cos(PITCH) * math.sin(AZ), math.sin(PITCH)))
right = view.cross(Vector((0, 0, 1))).normalized()
up = right.cross(view).normalized()


def extent(points):
    xs = [p.dot(right) for p in points]
    ys = [p.dot(up) for p in points]
    return max(xs) - min(xs), max(ys) - min(ys)


ph, hr = 1.35, 0.21 * 1.35                            # the stand-in figure: cylinder radius 0.15 h, ball radius 0.21 h
fig = [Vector((0.15 * ph * math.cos(a), 0.15 * ph * math.sin(a), 0)) for a in [i * math.pi / 32 for i in range(64)]]
fig += [Vector((0, 0, ph - hr)) + hr * Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
        for t in [i * math.pi / 32 for i in range(33)] for a in [i * math.pi / 32 for i in range(64)]]
PLAYER = extent(fig)[1]
print(f"PLAYER height on screen {PLAYER:.3f} m at pitch {math.degrees(PITCH):.1f}")
for glb in argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]
    w, h = extent(pts)
    print(f"EXTENT {glb.split('/')[-1]}: width {w:.2f} m, height {h:.2f} m on screen; {w / PLAYER:.2f} by {h / PLAYER:.2f} player heights")
