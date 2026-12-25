"""Simm G002 with livelier eyes, a blink and warmer skin. G002's meshes, rig and actions stay byte for byte; the colour picture is graded on the skin only
and two small meshes on the head bone are added.
Run: python3 build_simm_eyes.py <simm_g002_game.glb> <out.glb>"""
import sys
from clay import *
import io
from PIL import Image
import eyes
import grade
from meshio import image

j, b = read_glb(sys.argv[1])
g = Glb()
g.j, g.b = json.loads(json.dumps(j)), bytearray(b)
mesh_node = next(i for i, n in enumerate(j['nodes']) if 'mesh' in n)
parent = next(i for i, n in enumerate(j['nodes']) if mesh_node in n.get('children', []))
joints = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]
GAIN = np.array([1.05, 0.88, 0.68])                    # the painted skin is a warm orange
prim = j['meshes'][j['nodes'][mesh_node]['mesh']]['primitives'][0]
tex = j['textures'][j['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
im = np.asarray(Image.open(io.BytesIO(image(j, b, tex))).convert('RGB')) / 255.0
m = grade.skin_mask(im)
coat = grade.yellow_cloth(im) * (1 - m)
out = grade.warm(grade.warm(im, m, GAIN), coat, (1.02, 0.97, 0.52))     # the painted jacket is a deep amber yellow
g.j['images'][tex]['bufferView'], g.j['images'][tex]['mimeType'] = g.view(png_bytes(out, 94)), 'image/jpeg'
print('jacket texels', int((coat > 0.5).sum()))
print('skin texels', int((m > 0.5).sum()), 'of', m.size, 'picture', im.shape)
specs = [dict(c=(-0.0785, 1.0415, 0.1712), n=(-0.31, 0.05, 0.95), shift=0.004, a=0.0300, b=0.0385, h=0.0200, sink=0.0125),
         dict(c=(0.0765, 1.0420, 0.1718), n=(0.28, 0.06, 0.95), shift=0.004, a=0.0300, b=0.0385, h=0.0200, sink=0.0125)]
n = eyes.add(g, specs, joints.index('head'), 0, parent, 'simm', eyes.picture(wide=0.95, pupil=0.58, skin=tuple(np.array((0.77, 0.585, 0.475)) * GAIN)))
g.save(sys.argv[2])
j2, b2 = read_glb(sys.argv[2])
assert b2[:len(b)] == b, 'the original buffer changed'
print('simm with eyes:', n, 'triangles added, original buffer kept byte for byte, colour picture replaced')
