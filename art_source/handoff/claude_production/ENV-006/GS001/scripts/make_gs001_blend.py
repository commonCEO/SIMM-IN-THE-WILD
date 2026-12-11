"""Writes gs001_soil.blend: the GS001 material on one 2 m tile, with the four maps linked by relative path.

  blender -b --factory-startup --python-exit-code 1 -P make_gs001_blend.py -- <packet_dir>

The packet folder must already hold gs001_basecolor.png, gs001_normal.png, gs001_roughness.png and
gs001_height.png. The blend holds:
  material GS001_Soil   Principled BSDF: base colour from the sRGB map, roughness from the linear map, normal from
                        the tangent-space map through a Normal Map node at strength 1 (OpenGL +Y, the convention
                        Blender, glTF and Godot share), metallic 0, specular 0.5. The height map sits in the node
                        tree as a labelled, unconnected node: it is an optional source input, not displacement.
  object GS001_Tile_2m  a 2.0 m by 2.0 m plane at the origin, +Z up, UV 0 to 1 across the tile, so 1 UV unit = 2.0 m.
No light, camera, collider, script or animation is stored.
"""
import os
import sys

import bpy

PACKET = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
TILE_M = 2.0

for block in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras,
              bpy.data.images, bpy.data.worlds):
    for item in list(block):
        block.remove(item)

bpy.context.preferences.filepaths.save_version = 0      # no .blend1 backup beside the file
path = os.path.join(PACKET, "gs001_soil.blend")
bpy.ops.wm.save_as_mainfile(filepath=path)        # the file needs a place before relative paths mean anything


def image(name, colourspace):
    img = bpy.data.images.load(os.path.join(PACKET, name))
    img.name = os.path.splitext(name)[0]
    img.colorspace_settings.name = colourspace
    img.filepath = "//" + name
    return img


mat = bpy.data.materials.new("GS001_Soil")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Metallic"].default_value = 0.0
bsdf.inputs["Specular"].default_value = 0.5


def tex(name, colourspace, label, x, y):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = image(name, colourspace)
    n.extension = "REPEAT"
    n.interpolation = "Linear"
    n.label = label
    n.location = (x, y)
    return n


base = tex("gs001_basecolor.png", "sRGB", "base colour (sRGB)", -700, 300)
rough = tex("gs001_roughness.png", "Non-Color", "roughness (linear)", -700, 0)
normal = tex("gs001_normal.png", "Non-Color", "normal (tangent space, OpenGL +Y)", -700, -300)
height = tex("gs001_height.png", "Non-Color", "height (optional source input, NOT connected)", -700, -600)
nmap = nt.nodes.new("ShaderNodeNormalMap")
nmap.space = "TANGENT"
nmap.inputs["Strength"].default_value = 1.0
nmap.location = (-350, -300)
nt.links.new(base.outputs["Color"], bsdf.inputs["Base Color"])
nt.links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
nt.links.new(normal.outputs["Color"], nmap.inputs["Color"])
nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

half = TILE_M / 2.0
mesh = bpy.data.meshes.new("GS001_Tile_2m")
mesh.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [], [(0, 1, 2, 3)])
uv = mesh.uv_layers.new(name="UVMap")
for loop, co in zip(mesh.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    uv.data[loop.index].uv = co
mesh.materials.append(mat)
mesh.update()
obj = bpy.data.objects.new("GS001_Tile_2m", mesh)
bpy.context.scene.collection.objects.link(obj)

bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
print("images", [(i.name, i.filepath, i.colorspace_settings.name, tuple(i.size)) for i in bpy.data.images])
print("Saved", path)
