"""Camp size mock (Fable): the held environment assets dropped on the approved reference's layout. Evidence only.

  blender -b --factory-startup --python-exit-code 1 -P camp_size_mock.py -- <out.png> <res_x> <samples> <kind>=<glb>@<scale> ...

Kinds: oak, pine, birch, birch2, tent, bench, rock, bush. Each kind is imported once and placed wherever the reference
shows one, at <scale> times the layout's own factor (the reference has smaller pines and bushes beside the main
ones). The frame has the reference's aspect (2048 by 1270). The camera is orthographic at the close camera's pitch
(35.7 degrees) and azimuth, and it is sized so that a 1.35 m player stands as tall in the frame as the player
does in the reference (269 of 1270 pixel rows). Every position is the reference pixel where the object meets the
ground, read by eye, mapped to the ground plane with that camera.

The reference's birch has two trunks. birch stands at the left trunk and birch2 at the right one: pass the same
single-trunk birch as both, or pass only birch for a tree that has both trunks itself (its second trunk on +X; a
MOCK_YAW_BIRCH of 18.4 turns +X onto the camera's right axis).

Optional: MOCK_YAW_TENT, MOCK_YAW_BENCH, MOCK_YAW_ROCK and MOCK_YAW_BIRCH turn that kind by so many degrees.
MOCK_LIGHT=warm swaps the neutral rig for a warm one (a warm, wider sun, a green-yellow fill, a patchy grass and a
lighter sand), tuned in Blender against the reference's lit and shaded ground. It is a light study for the notes,
not a Godot setting. The default (neutral) is the rig of the other render scripts.

What this is not: a game scene, a lighting study or an asset. The ground is two flat colours, the three people are
plain stand-in figures (a cylinder and a ball, no likeness), and nothing here was run in Godot.
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, RES_X, SAMPLES = argv[0], int(argv[1]), int(argv[2])
KINDS = {}
for a in argv[3:]:
    kind, rest = a.split("=", 1)
    path, scale = rest.rsplit("@", 1)
    KINDS[kind] = (path, float(scale))

REF_W, REF_H = 2048, 1270
PLAYER_M = 1.35
PITCH = math.radians(35.7)
# on-screen height of the stand-in figure of height h (head radius 0.21 h, body radius 0.15 h): the ball's top is at
# (h - head radius) * cos(pitch) + head radius, the near rim of the base is body radius * sin(pitch) below the foot
PLAYER_SCREEN = PLAYER_M * ((1 - 0.21) * math.cos(PITCH) + 0.21 + 0.15 * math.sin(PITCH))
PPM = 269.0 / PLAYER_SCREEN                      # reference pixels per metre on screen


def g2b(x, y, z):
    return Vector((x, -z, y))


D = g2b(4, 11.5, 12) - g2b(0, 2.4, 0)            # the close camera's direction
AZ = math.atan2(D.y, D.x)
TO_CAM = Vector((math.cos(PITCH) * math.cos(AZ), math.cos(PITCH) * math.sin(AZ), math.sin(PITCH)))
RIGHT = (-TO_CAM).cross(Vector((0, 0, 1))).normalized()
FWD = Vector((-TO_CAM.x, -TO_CAM.y, 0)).normalized()


def ground(px, py):
    """Reference pixel (full resolution) of a point on the ground -> position on the ground plane."""
    a = (px - REF_W / 2) / PPM
    b = (REF_H / 2 - py) / PPM / math.sin(PITCH)
    return RIGHT * a + FWD * b


# kind, reference pixel of the foot (full resolution), yaw in degrees, the layout's own size factor
LAYOUT = [
    ("oak", 220, 637, 0, 1.0),          # left oak, the one the oak studies measure
    ("oak", 107, 1153, 140, 1.0),       # front left oak
    ("oak", 1493, 357, 250, 0.82),      # upper right oak, drawn smaller than the left one
    ("oak", 767, 180, 75, 0.80),        # top centre oak
    ("oak", 427, 167, 200, 0.90),       # top left oak, crown above the frame
    ("oak", 1867, 1667, 310, 1.0),      # crown that enters from the bottom right
    ("pine", 1787, 593, 0, 1.0),        # right pine, the one the pine studies measure
    ("pine", 969, 253, 120, 0.75),      # top centre pine
    ("pine", 1780, 287, 240, 0.95),     # pine behind the right pine
    ("pine", 2080, 1173, 60, 1.75),     # the large pine on the right edge
    ("pine", 1333, 1200, 180, 0.65),    # small pine at the bottom centre
    ("pine", 407, 1347, 300, 0.80),     # small pine at the bottom left
    ("birch", 1613, 1227, 0, 1.0),      # the reference's birch has two trunks: left trunk
    ("birch2", 1673, 1220, 150, 0.95),  # right trunk, only placed when a birch2 is given
    ("tent", 587, 587, 0, 1.0),
    ("bench", 1107, 527, 0, 1.0),
    ("rock", 1313, 680, 0, 1.0),
    ("bush", 453, 813, 0, 1.0),
    ("bush", 640, 887, 130, 0.86),
    ("bush", 1749, 660, 250, 0.53),
]
YAW = {k: float(os.environ.get("MOCK_YAW_" + k.upper(), d)) for k, d in (("tent", 0), ("bench", 0), ("rock", 0), ("birch", 0))}
# stand-in figures: reference pixel of the feet, height in metres, colour
PEOPLE = [
    (893, 780, 1.35, (0.80, 0.52, 0.10, 1)),     # the player; 1.35 m is the height in the game manifest
    (740, 433, 1.50, (0.75, 0.25, 0.10, 1)),     # the gardener, 1.5 m in the manifest
    (1440, 673, 1.46, (0.35, 0.20, 0.10, 1)),    # the smith as tall as drawn (290 px against the player's 269)
]
# outline of the paved yard in reference pixels (full resolution)
YARD = [(573, 667), (640, 387), (1333, 380), (1533, 640), (1467, 800), (1267, 933), (827, 933), (587, 787)]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.render.resolution_x = RES_X
sc.render.resolution_y = round(RES_X * REF_H / REF_W)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

WARM = os.environ.get("MOCK_LIGHT", "neutral") == "warm"


def envf(name, default):
    return [float(v) for v in os.environ.get(name, default).split(",")]


# sun colour and energy, sun angle (softness), fill colour and strength, grass dark and light, sand
SUN_COL, SUN_E = envf("MOCK_SUN", "1.0,0.86,0.62,3.4" if WARM else "1.0,0.98,0.95,2.4")[:3], envf("MOCK_SUN", "1.0,0.86,0.62,3.4" if WARM else "1.0,0.98,0.95,2.4")[3]
SUN_ANGLE = envf("MOCK_SUN_ANGLE", "10" if WARM else "4")[0]
FILL = envf("MOCK_FILL", "0.50,0.55,0.40,0.60" if WARM else "0.42,0.44,0.47,0.55")
GRASS_A = envf("MOCK_GRASS_A", "0.17,0.22,0.05" if WARM else "0.19,0.30,0.045")
GRASS_B = envf("MOCK_GRASS_B", "0.50,0.50,0.11" if WARM else "0.19,0.30,0.045")
SAND = envf("MOCK_SAND", "0.80,0.62,0.36" if WARM else "0.62,0.46,0.25")
world = bpy.data.worlds.new("warm" if WARM else "neutral")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (FILL[0], FILL[1], FILL[2], 1)
world.node_tree.nodes["Background"].inputs[1].default_value = FILL[3]
sc.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = SUN_E
sun.data.angle = math.radians(SUN_ANGLE)
sun.data.color = SUN_COL
sun.rotation_euler = (math.radians(42), 0, math.radians(-35))
sc.collection.objects.link(sun)


def flat(name, colour):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = colour
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    return m


def patchy(name, dark, light):
    """Two greens mixed by a soft noise, so the grass has lighter and darker patches as the reference's does."""
    m = flat(name, (*dark, 1))
    nt = m.node_tree
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.45
    nz.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (*light, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(patchy("grass", GRASS_A, GRASS_B) if GRASS_A != GRASS_B
                                                else flat("grass", (*GRASS_A, 1)))
pts = [ground(x, y) + Vector((0, 0, 0.004)) for x, y in YARD]
me = bpy.data.meshes.new("yard")
me.from_pydata([tuple(p) for p in pts], [], [tuple(range(len(pts)))[::-1]])
yard = bpy.data.objects.new("yard", me)
sc.collection.objects.link(yard)
me.materials.append(flat("sand", (*SAND, 1)))

for px, py, h, colour in PEOPLE:
    base = ground(px, py)
    hr = 0.21 * h
    pm = flat("person", colour)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15 * h, depth=h - 2 * hr, location=(base.x, base.y, (h - 2 * hr) / 2))
    bpy.context.active_object.data.materials.append(pm)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=hr, location=(base.x, base.y, h - hr))
    bpy.context.active_object.data.materials.append(pm)
    bpy.ops.object.shade_smooth()

SRC = {}
for kind, (path, _) in KINDS.items():
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    SRC[kind] = [o for o in sc.objects if o not in before]
    for o in SRC[kind]:
        o.hide_render = True
for kind, px, py, yaw, factor in LAYOUT:
    if kind not in SRC:
        continue
    s = KINDS[kind][1] * factor
    e = bpy.data.objects.new("at_%s_%d_%d" % (kind, px, py), None)
    sc.collection.objects.link(e)
    e.location = ground(px, py)
    e.rotation_euler = (0, 0, math.radians(yaw + YAW.get(kind, 0)))
    e.scale = (s, s, s)
    copies = {}
    for o in SRC[kind]:
        c = o.copy()
        c.hide_render = False
        sc.collection.objects.link(c)
        copies[o] = c
    for o, c in copies.items():
        c.parent = copies[o.parent] if o.parent in copies else e
    print("PLACED %s scale %.2f at %.2f %.2f" % (kind, s, e.location.x, e.location.y))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 300
cam.data.ortho_scale = REF_W / PPM
cam.location = TO_CAM * 60
cam.rotation_euler = (-TO_CAM).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
print("FRAME %.2f m wide, %.2f m tall on screen; %.1f reference px per metre" % (REF_W / PPM, REF_H / PPM, PPM))
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
