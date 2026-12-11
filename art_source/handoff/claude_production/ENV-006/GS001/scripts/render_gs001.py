"""Blender check renders of GS001. These are Blender images under a stand-in light, not Godot.

  blender -b --python-exit-code 1 -P render_gs001.py -- <packet_dir> <out_dir> [samples] [only]

Opens <packet_dir>/gs001_soil.blend, lays its material GS001_Soil on an 80 m ground plane with UV = world XY / 2.0 m
(the tile then repeats every 2.0 m, 40 by 40 times), and renders with Cycles, Standard view, no denoiser:

  gs001_ref35.png    2048 by 1270, orthographic, 35.7 degrees down, 212 px per metre (the scale of PP001's
                     reference-scale sheet; the 1.35 m stand-in is 261 px tall here, the reference's player 269 px)
  gs001_low.png      1600 by 900, orthographic, 10 degrees down, 6.5 m frame height, exposed 0.8 stops down: at
                     this view angle Blender's rough diffuse surface is about 1.5 times brighter than at 35.7
                     degrees, and at full exposure the red channel clips
  gs001_grazing.png  1024 by 1024, straight down on 4 m by 4 m (2 by 2 tiles), one sun 12 degrees above the ground
  gs001_evening.png  the 35.7 degree frame under a sun 14 degrees above the ground, to show what the relief does late

A 1.35 m stand-in figure (a cylinder and a ball, plain blue-grey) and a 2.0 m ruler with 10 cm bands (one tile span)
lie in the two angle views.

Light of ref35 and low: the numbers Codex recorded for its native E020 light on 8 December (sun colour ffe7bd,
energy 1.45, rotation (-43, -40, 0), angular size 5.5 degrees; ambient energy 0.75). ASSUMED: the ambient colour
c7d6cf; that a Godot sun of energy 1 equals a Blender sun of strength pi; no tone curve. The ambient is a uniform
world, which lights open flat ground like a flat term.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
PACKET, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
ONLY = argv[3].split(",") if len(argv) > 3 else None
TILE_M = 2.0
PPM = 212.0

bpy.ops.wm.open_mainfile(filepath=os.path.join(PACKET, "gs001_soil.blend"))
sc = bpy.context.scene
mat = bpy.data.materials["GS001_Soil"]
bpy.data.objects.remove(bpy.data.objects["GS001_Tile_2m"])


def g2b(x, y, z):
    """Godot (x right, y up, z towards the viewer) to Blender (x right, y away, z up)."""
    return Vector((x, -z, y))


sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
sc.cycles.seed = 0
sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"

# ground: 80 m, UV = world XY / TILE_M
half = 40.0
mesh = bpy.data.meshes.new("ground")
mesh.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [], [(0, 1, 2, 3)])
uv = mesh.uv_layers.new(name="UVMap")
for loop, co in zip(mesh.loops, ((-half, -half), (half, -half), (half, half), (-half, half))):
    uv.data[loop.index].uv = (co[0] / TILE_M, co[1] / TILE_M)
mesh.materials.append(mat)
ground = bpy.data.objects.new("ground", mesh)
sc.collection.objects.link(ground)

world = bpy.data.worlds.new("ambient")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
sc.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sc.collection.objects.link(sun)


def flat(name, colour, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colour, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m


# stand-in figure, 1.35 m, the same build as in ENV-005/scripts/render_pitch_sweep.py
PH = 1.35
HR = 0.21 * PH
props = []
pm = flat("standin", (0.22, 0.27, 0.36))
bpy.ops.mesh.primitive_cylinder_add(radius=0.15 * PH, depth=PH - 2 * HR, location=(0, 0, (PH - 2 * HR) / 2))
props.append(bpy.context.active_object)
bpy.ops.mesh.primitive_uv_sphere_add(radius=HR, location=(0, 0, PH - HR))
props.append(bpy.context.active_object)
for o in props:
    o.data.materials.append(pm)
    bpy.ops.object.shade_smooth()
figure = bpy.data.objects.new("figure", None)
sc.collection.objects.link(figure)
for o in props:
    o.parent = figure

# ruler: 2.0 m long, 5 cm wide, 1 cm thick, bands of 10 cm
ruler = bpy.data.objects.new("ruler", None)
sc.collection.objects.link(ruler)
white, black = flat("ruler_white", (0.85, 0.85, 0.85)), flat("ruler_black", (0.03, 0.03, 0.03))
for i in range(20):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.95 + 0.1 * i, 0, 0.005))
    b = bpy.context.active_object
    b.scale = (0.1, 0.05, 0.01)
    b.data.materials.append(white if i % 2 == 0 else black)
    b.parent = ruler

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam


def e020():
    gd = Matrix.Rotation(math.radians(-40), 3, "Y") @ Matrix.Rotation(math.radians(-43), 3, "X") @ Vector((0, 0, -1))
    sun.rotation_euler = g2b(*gd).to_track_quat("-Z", "Y").to_euler()
    sun.data.color = (1.0, 0.799, 0.509)          # ffe7bd in linear light
    sun.data.energy = 1.45 * math.pi
    sun.data.angle = math.radians(5.5)
    bg.inputs[0].default_value = (0.571, 0.672, 0.624, 1)       # c7d6cf in linear light, ASSUMED
    bg.inputs[1].default_value = 0.75


def low_sun(elev_deg, strength, ambient):
    """The E020 sun's compass direction and colour, lowered to elev_deg above the ground."""
    gd = Matrix.Rotation(math.radians(-40), 3, "Y") @ Matrix.Rotation(math.radians(-elev_deg), 3, "X") @ Vector((0, 0, -1))
    sun.rotation_euler = g2b(*gd).to_track_quat("-Z", "Y").to_euler()
    sun.data.color = (1.0, 0.799, 0.509)
    sun.data.energy = strength
    sun.data.angle = math.radians(5.5)
    bg.inputs[0].default_value = (0.571, 0.672, 0.624, 1)
    bg.inputs[1].default_value = ambient


def aim(pos, target):
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
    return (target - pos).to_track_quat("-Z", "Y") @ Vector((1, 0, 0))


def place(right, figure_at, ruler_at):
    """Positions are metres along the camera's right axis and towards the camera on the ground."""
    r = Vector((right.x, right.y, 0)).normalized()
    near = Vector((-r.y, r.x, 0))
    if near.dot(cam.location) < 0:
        near = -near
    figure.location = r * figure_at[0] + near * figure_at[1]
    ruler.location = r * ruler_at[0] + near * ruler_at[1]
    ruler.rotation_euler = (0, 0, math.atan2(r.y, r.x))
    figure.hide_render = ruler.hide_render = False
    for o in list(figure.children) + list(ruler.children):
        o.hide_render = False


def hide_props():
    for o in list(figure.children) + list(ruler.children):
        o.hide_render = True


def render(name, w, h):
    if ONLY and name not in ONLY:
        return
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, "gs001_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, w, h, "ortho scale %.4f m" % cam.data.ortho_scale)


os.makedirs(OUT, exist_ok=True)
CLOSE_DIR = g2b(4, 11.5, 12) - g2b(0, 2.4, 0)     # the close camera's offset from its target: 35.7 degrees down
LOW_DIR = g2b(4, 4, 8) - g2b(0, 2.4, 0)           # the low camera's offset: 10 degrees down

# 35.7 degrees down at the reference's scale
cam.data.ortho_scale = 2048 / PPM
right = aim(CLOSE_DIR.normalized() * 60, Vector((0, 0, 0)))
place(right, (-2.6, 0.4), (1.6, 1.9))
e020()
render("ref35", 2048, 1270)
low_sun(14, 1.45 * math.pi * 1.6, 0.45)
render("evening", 2048, 1270)

# 10 degrees down, 6.5 m frame height
cam.data.ortho_scale = 6.5 * 1600 / 900
right = aim(LOW_DIR.normalized() * 120 + Vector((0, 0, 1.2)), Vector((0, 0, 1.2)))
place(right, (-2.6, 0.0), (1.8, 2.5))
e020()
sc.view_settings.exposure = -0.8
render("low", 1600, 900)
sc.view_settings.exposure = 0.0

# straight down on 2 by 2 tiles, sun 12 degrees above the ground, no props
hide_props()
cam.data.ortho_scale = 4.0
cam.location = (0, 0, 50)
cam.rotation_euler = (0, 0, 0)
low_sun(12, 1.45 * math.pi * 2.6, 0.30)
render("grazing", 1024, 1024)
