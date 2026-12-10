"""ENV-003 oak study after O007 (Fable): what a warmer, lighter bark would do. Render aid only, not a delivery.

Imports a GLB, multiplies the two bark textures in linear light so their mean lands on a target colour (the grain is
kept, only gained), and writes a scratch GLB for the render scripts. The O006 bark itself is not touched anywhere.

  blender -b --factory-startup --python-exit-code 1 -P o007_bark_study.py -- <in.glb> <scratch_out.glb>
"""
import bpy, sys
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
TARGET = {"oak_bark_grain": "7C5330", "oak_bark_moss": "5E6A2A"}   # sRGB means read off the reference trunk and its mossy foot


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for img in bpy.data.images:
    key = next((k for k in TARGET if img.name.startswith(k)), None)
    if key is None:
        continue
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    rgb = px[:, :3].astype(np.float64)
    rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    gain = lin(TARGET[key]) / rgb.mean(0)
    rgb = np.clip(rgb * gain, 0, 1)
    rgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
    px[:, :3] = rgb
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()
    print("BARK_STUDY", img.name, "gain", gain.round(2).tolist())
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
print("WROTE", dst)
