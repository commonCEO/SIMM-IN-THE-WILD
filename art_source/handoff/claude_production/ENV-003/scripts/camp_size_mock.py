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
MOCK_LIGHT=e020 builds a rig from the numbers Codex recorded for its native E020 light on 8 December (sun colour
ffe7bd, energy 1.45, rotation (-43, -40, 0), angular size 5.5; ambient energy 0.75; a weak short screen-space
occlusion of radius 0.35), on the warm rig's mock ground. It is an approximation with assumptions, listed where the
rig is built below, and it was not compared with a Godot frame. MOCK_AO=<radius>,<strength> and
MOCK_TONEMAP=filmic|linear change two of them.
MOCK_SHADOW_PROXY=<kind>,<kind>... tests one way of lighting foliage: the foliage mesh of those kinds casts no
shadow, and a hull built here from that mesh (a voxel shell of MOCK_PROXY=<voxel size>,<shrink> metres, 0.06 and
0.05 by default), which the camera does not see, casts the shadow in its place. Leaves then do not shade each
other, and each clump still has a lit side and a shaded side. The hull exists only in this render.

What this is not: a game scene, a lighting study or an asset. The ground is two flat colours, the three people are
plain stand-in figures (a cylinder and a ball, no likeness), and nothing here was run in Godot.
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix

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

LIGHT = os.environ.get("MOCK_LIGHT", "neutral")
if LIGHT not in ("neutral", "warm", "e020"):
    raise SystemExit("MOCK_LIGHT must be neutral, warm or e020")
E020 = LIGHT == "e020"
WARM = LIGHT in ("warm", "e020")                 # the e020 rig stands on the warm rig's mock ground


def envf(name, default):
    return [float(v) for v in os.environ.get(name, default).split(",")]


# sun colour and energy, sun angle (softness), fill colour and strength, grass dark and light, sand
# The e020 rig, and what each number stands on:
#   sun colour ffe7bd in linear light; Godot energy 1.45 times pi, because a Godot sun of energy 1 lights a white
#   surface to 1 at normal incidence and a Blender sun needs a strength of pi for that (from memory of Godot's
#   renderer, not checked in a build); angular size 5.5 degrees; direction from rotation_degrees (-43, -40, 0);
#   ambient as a flat term that no geometry shades: colour c7d6cf is an ASSUMPTION (it is the camp script's value
#   on Codex's branch; the E020 note gives only the energy, 0.75);
#   the screen-space occlusion (0.4 at radius 0.35 in the note) is stood in for by a ray-traced occlusion of the
#   ambient over MOCK_AO's radius at MOCK_AO's strength, a GUESS at 0.2;
#   no bounce light (the note's screen-space indirect term of 0.35 is left out);
#   tonemap filmic with white 1.0 is an ASSUMPTION (the camp script's mode on Codex's branch; the curve is Godot's
#   published filmic curve as I remember it).
SUN_DEF = "1.0,0.799,0.509,4.555" if E020 else ("1.0,0.86,0.62,3.4" if WARM else "1.0,0.98,0.95,2.4")
SUN_COL, SUN_E = envf("MOCK_SUN", SUN_DEF)[:3], envf("MOCK_SUN", SUN_DEF)[3]
SUN_ANGLE = envf("MOCK_SUN_ANGLE", "5.5" if E020 else ("10" if WARM else "4"))[0]
FILL = envf("MOCK_FILL", "0.571,0.672,0.624,0.75" if E020 else ("0.50,0.55,0.40,0.60" if WARM else "0.42,0.44,0.47,0.55"))
AO_R, AO_K = envf("MOCK_AO", "0.35,0.2")
TONEMAP = os.environ.get("MOCK_TONEMAP", "filmic" if E020 else "linear")
GRASS_A = envf("MOCK_GRASS_A", "0.17,0.22,0.05" if WARM else "0.19,0.30,0.045")
GRASS_B = envf("MOCK_GRASS_B", "0.50,0.50,0.11" if WARM else "0.19,0.30,0.045")
SAND = envf("MOCK_SAND", "0.80,0.62,0.36" if WARM else "0.62,0.46,0.25")
world = bpy.data.worlds.new("warm" if WARM else "neutral")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (FILL[0], FILL[1], FILL[2], 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.0 if E020 else FILL[3]
sc.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = SUN_E
sun.data.angle = math.radians(SUN_ANGLE)
sun.data.color = SUN_COL
sun.rotation_euler = (math.radians(42), 0, math.radians(-35))
if E020:
    # a Godot light shines along its own -Z. Godot composes rotation_degrees (-43, -40, 0) as Y times X times Z, so
    # the light is pitched down 43 degrees first and then turned -40 degrees about the world's up axis
    gd = Matrix.Rotation(math.radians(-40), 3, "Y") @ Matrix.Rotation(math.radians(-43), 3, "X") @ Vector((0, 0, -1))
    sun.rotation_euler = g2b(*gd).to_track_quat("-Z", "Y").to_euler()
    sc.cycles.diffuse_bounces = 0
    sc.cycles.glossy_bounces = 0
    print("E020 sun travels along Godot (%.3f, %.3f, %.3f)" % tuple(gd))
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

PROXY = [k for k in os.environ.get("MOCK_SHADOW_PROXY", "").split(",") if k]
PROXY_VOXEL, PROXY_IN = envf("MOCK_PROXY", "0.06,0.05")


def shadow_proxies(objs):
    """For every foliage mesh: stop it casting shadows and return a shrunken voxel hull of it that only casts them."""
    made = []
    for o in objs:
        if o.type != "MESH" or not any(m and "foliage" in m.name for m in o.data.materials):
            continue
        o.visible_shadow = False
        hull = o.copy()
        hull.data = o.data.copy()
        hull.name = o.name + "_shadow_hull"
        sc.collection.objects.link(hull)
        md = hull.modifiers.new("voxel", "REMESH")
        md.mode = "VOXEL"
        md.voxel_size = PROXY_VOXEL
        me = bpy.data.meshes.new_from_object(hull.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        hull.modifiers.clear()
        hull.data = me
        me.materials.clear()
        for v in me.vertices:
            v.co -= v.normal * PROXY_IN
        hull.visible_camera = False
        hull.visible_diffuse = False
        hull.visible_glossy = False
        hull.visible_transmission = False
        hull.visible_shadow = True
        print("PROXY %s: hull of %d triangles (voxel %.3f m, shrunk %.3f m)" % (
            o.name, sum(len(f.vertices) - 2 for f in me.polygons), PROXY_VOXEL, PROXY_IN))
        made.append(hull)
    return made


SRC = {}
for kind, (path, _) in KINDS.items():
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    SRC[kind] = [o for o in sc.objects if o not in before]
    if kind in PROXY:
        SRC[kind] += shadow_proxies(SRC[kind])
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


def flat_ambient(m):
    """Godot's ambient light: albedo times the ambient colour on every surface, with no shading by geometry except
    a short occlusion. Added to the camera's view of the surface only, so it lights nothing else."""
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None) if nt else None
    if bsdf is None:
        return False
    base = bsdf.inputs["Base Color"]
    mul = nt.nodes.new("ShaderNodeMixRGB")
    mul.blend_type = "MULTIPLY"
    mul.inputs["Fac"].default_value = 1.0
    if base.is_linked:
        nt.links.new(base.links[0].from_socket, mul.inputs["Color1"])
    else:
        mul.inputs["Color1"].default_value = base.default_value[:]
    mul.inputs["Color2"].default_value = (FILL[0], FILL[1], FILL[2], 1)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = AO_R
    ao.samples = 8
    keep = nt.nodes.new("ShaderNodeMath")            # 1 - k + k * open share
    keep.operation = "MULTIPLY_ADD"
    keep.inputs[1].default_value = AO_K
    keep.inputs[2].default_value = 1.0 - AO_K
    nt.links.new(ao.outputs["AO"], keep.inputs[0])
    lp = nt.nodes.new("ShaderNodeLightPath")
    cam_only = nt.nodes.new("ShaderNodeMath")
    cam_only.operation = "MULTIPLY"
    nt.links.new(keep.outputs[0], cam_only.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], cam_only.inputs[1])
    amount = nt.nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    amount.inputs[1].default_value = FILL[3]
    nt.links.new(cam_only.outputs[0], amount.inputs[0])
    nt.links.new(mul.outputs["Color"], bsdf.inputs["Emission"])
    nt.links.new(amount.outputs[0], bsdf.inputs["Emission Strength"])
    return True


if not E020:
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
else:
    done = [m.name for m in bpy.data.materials if flat_ambient(m)]
    print("E020 flat ambient on %d materials; occlusion radius %.2f m at %.2f; tonemap %s" % (len(done), AO_R, AO_K, TONEMAP))
    exr = os.path.splitext(OUT)[0] + "_linear.exr"
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_depth = "32"
    sc.render.filepath = exr
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(exr)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    rgb = np.clip(px.reshape(-1, 4)[:, :3].astype(np.float64), 0, None)
    if TONEMAP == "filmic":
        A, B, C, D, E, F = 0.22 * 4, 0.30 * 2, 0.10, 0.20, 0.01, 0.30      # exposure bias 2 folded in, as in Godot

        def film(x):
            return (x * (A * x + C * B) + D * E) / (x * (A * x + B) + D * F) - E / F

        rgb = film(rgb) / film(1.0)                                         # white 1.0
    elif TONEMAP != "linear":
        raise SystemExit("MOCK_TONEMAP must be filmic or linear")
    rgb = np.clip(rgb, 0, 1)
    enc = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.maximum(rgb, 1e-12) ** (1 / 2.4) - 0.055)
    res = bpy.data.images.new("mock_out", w, h, alpha=False)                # a byte image holds sRGB encoded values
    res.pixels.foreach_set(np.concatenate([enc, np.ones((len(enc), 1))], 1).astype(np.float32).ravel())
    res.filepath_raw = OUT
    res.file_format = "PNG"
    res.save()
    os.remove(exr)
    print("Saved: '%s'" % OUT)
