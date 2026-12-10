"""ENV-003 oak study after O007 (Fable): a painted bark on the held trunk mesh. Render aid only, not a delivery.

Imports a GLB, gives the trunk one unique UV atlas (smart projection) and one painted albedo, and writes a scratch GLB
for the render scripts. The paint uses the R003 method: bakes of the model itself (AO with the crown as an occluder,
object normal, position), margin 0 then dilation, one warm ramp, soft vertical grooves from stretched noise, a mossy
foot. No sun direction, no emission. The held O006 trunk mesh and bark are not changed anywhere; a real bark pass
would need its own dispatch, because it replaces the trunk's UVs and materials.

  blender -b --factory-startup --python-exit-code 1 -P o007_bark_paint_study.py -- <in.glb> <scratch_out.glb>
"""
import bpy, sys, math
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
N, LAT = 1024, 32


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def vnoise(p, freq, seed):
    L = np.random.RandomState(seed).uniform(-1, 1, (LAT, LAT, LAT)).astype(np.float32)
    q = p * freq + 17.3
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    i %= LAT
    j = (i + 1) % LAT
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + L[(j if dx else i)[:, 0], (j if dy else i)[:, 1], (j if dz else i)[:, 2]] * w
    return out


def dilate(a, cov, steps):
    a, cov = a.copy(), cov.copy()
    for _ in range(steps):
        acc = np.zeros_like(a)
        w = np.zeros(cov.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(a * cov[..., None], (dy, dx), (0, 1))
            w += np.roll(cov, (dy, dx), (0, 1))
        new = (~cov) & (w > 0)
        a[new] = acc[new] / w[new][:, None]
        cov = cov | new
    return a


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene
trunk = next(o for o in bpy.data.objects if o.name.endswith("_Trunk"))
me = trunk.data
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name="paint")
for o in bpy.data.objects:
    o.select_set(False)
trunk.select_set(True)
bpy.context.view_layer.objects.active = trunk
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006)
bpy.ops.object.mode_set(mode="OBJECT")

mat = bpy.data.materials.new("oak_bark_painted_study")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.90
bsdf.inputs["Specular"].default_value = 0.22
tex = nt.nodes.new("ShaderNodeTexImage")
me.materials.clear()
me.materials.append(mat)
for p in me.polygons:
    p.material_index = 0

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.seed = 0
scene.world = bpy.data.worlds.new("bake_world")
scene.world.light_settings.distance = 0.6
nt.nodes.active = tex
tex.select = True


def bake(kind, samples, **kw):
    img = bpy.data.images.new("bake_" + kind + str(len(bpy.data.images)), N, N, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    tex.image = img
    scene.cycles.samples = samples
    bpy.ops.object.bake(type=kind, margin=0, use_clear=True, **kw)
    return np.array(img.pixels[:], dtype=np.float32).reshape(N, N, 4)[..., :3]


ao = bake("AO", 48)
nobj = bake("NORMAL", 1, normal_space="OBJECT") * 2.0 - 1.0
out = nt.nodes["Material Output"]
geo = nt.nodes.new("ShaderNodeNewGeometry")
add = nt.nodes.new("ShaderNodeVectorMath")
add.operation = "ADD"
add.inputs[1].default_value = (10.0, 10.0, 10.0)
em = nt.nodes.new("ShaderNodeEmission")
nt.links.new(geo.outputs["Position"], add.inputs[0])
nt.links.new(add.outputs[0], em.inputs["Color"])
nt.links.new(em.outputs[0], out.inputs["Surface"])
pos = bake("EMIT", 1)
nt.links.new(bsdf.outputs[0], out.inputs["Surface"])

cov = pos[..., 2] > 1.0
ao, nobj, pos = (dilate(x, cov, 8) for x in (ao, nobj, pos))
P = (pos.reshape(-1, 3) - 10.0).astype(np.float32)
h = P[:, 2].reshape(N, N)
occ = np.clip(ao[..., 0], 0, 1)
for _ in range(2):                                        # soften the low-sample AO
    pd = np.pad(occ, 1, mode="edge")
    occ = sum(pd[1 + dy:N + 1 + dy, 1 + dx:N + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
sky = sstep(-0.3, 0.8, nobj[..., 2])
S = P * np.array([1.0, 1.0, 0.14], np.float32)            # stretched along the trunk: long soft vertical grooves
groove = sstep(0.10, 0.55, vnoise(S, 9.0, 31).reshape(N, N))
fine = sstep(0.15, 0.6, vnoise(S, 22.0, 37).reshape(N, N))
broad = vnoise(P, 1.3, 41).reshape(N, N)
light = (0.42 + 0.58 * occ ** 1.15) * (0.82 + 0.18 * sky) * (1.0 - 0.30 * groove) * (1.0 - 0.09 * fine) * (1.0 + 0.06 * broad)
STOPS, RAMP = (0.0, 0.35, 0.62, 0.85, 1.0), np.array([lin(c) for c in ("2C180B", "56301A", "7E4B26", "9C6234", "B27A44")])
lt = np.clip(light * 0.98, 0, 1)
col = np.stack([np.interp(lt, STOPS, RAMP[:, k]) for k in range(3)], axis=-1)
moss = sstep(0.42, 0.08, h) * sstep(-0.05, 0.55, nobj[..., 2] + 0.35 * vnoise(P, 7.0, 43).reshape(N, N))
col = col * (1 - 0.8 * moss[..., None]) + (lin("5E6A2A") * (0.55 + 0.45 * occ[..., None])) * 0.8 * moss[..., None]
col = np.clip(col, 0, 1)
col = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(col, 1 / 2.4) - 0.055)
img = bpy.data.images.new("oak_bark_painted_study", N, N, alpha=False)
img.pixels.foreach_set(np.concatenate([col, np.ones((N, N, 1))], axis=2).astype(np.float32).ravel())
img.update()
img.pack()
for n in (geo, add, em):
    nt.nodes.remove(n)
tex.image = img
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
print("BARK_PAINT coverage", round(float(cov.mean()), 3), "islands uv layer", me.uv_layers[0].name)
for o in bpy.data.objects:
    o.select_set(False)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
print("WROTE", dst)
