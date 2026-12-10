"""ENV-005 pine colour study (Fable): P005 with its green albedo texels re-banded towards the reference pine.
Render aid only, not a delivery; P005 is not changed.

The band table in coordination/claude_production.md (10 Dec) shows P005's middle bands lighter than the reference
pine's. This multiplies each green texel by a factor that depends on its luma rank among the green texels (six
ranks, the ratio reference band / P005 band), and turns the middle ranks a few degrees towards blue-green.

  blender -b --factory-startup --python-exit-code 1 -P p005_colour_study.py -- <in.glb> <scratch_out.glb>
"""
import bpy, sys, colorsys
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
RANK = (0.0, 0.05, 0.175, 0.375, 0.625, 0.825, 0.95, 1.0)
GAIN = (0.91, 0.91, 0.76, 0.63, 0.61, 0.70, 0.90, 0.95)      # reference band luma / P005 band luma
HUE = (0.0, 0.0, 4.0, 9.0, 10.0, 6.0, 0.0, 0.0)              # degrees towards blue-green

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for img in bpy.data.images:
    if "albedo" not in img.name.lower() and "paint" not in img.name.lower() and "color" not in img.name.lower():
        continue
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    rgb = px[:, :3].astype(np.float64)
    green = (rgb[:, 1] > rgb[:, 0] * 1.05) & (rgb[:, 1] > rgb[:, 2] * 0.95) & (rgb.max(1) > 0.04)
    if green.sum() < 1000:
        continue
    g = rgb[green]
    lum = 0.2126 * g[:, 0] + 0.7152 * g[:, 1] + 0.0722 * g[:, 2]
    key = np.round(g * 255).astype(np.int64)                 # the atlas fill is one flat colour: leave it out of the ranks
    key = key[:, 0] * 65536 + key[:, 1] * 256 + key[:, 2]
    vals, counts = np.unique(key, return_counts=True)
    real = key != vals[np.argmax(counts)]
    ref_l = np.sort(lum[real])
    rank = np.searchsorted(ref_l, lum) / max(len(ref_l) - 1, 1)
    print("PINE_STUDY fill share", round(1 - float(real.mean()), 3))
    gain = np.interp(rank, RANK, GAIN)
    turn = np.interp(rank, RANK, HUE) / 360.0
    mx, mn = g.max(1), g.min(1)
    d = np.maximum(mx - mn, 1e-9)
    hue = np.where(mx == g[:, 0], ((g[:, 1] - g[:, 2]) / d) % 6,
                   np.where(mx == g[:, 1], (g[:, 2] - g[:, 0]) / d + 2, (g[:, 0] - g[:, 1]) / d + 4)) / 6.0
    sat = d / np.maximum(mx, 1e-9)
    hue = (hue + turn) % 1.0
    val = mx * gain
    i = np.floor(hue * 6).astype(int) % 6
    f = hue * 6 - np.floor(hue * 6)
    p, q, t = val * (1 - sat), val * (1 - f * sat), val * (1 - (1 - f) * sat)
    out = np.choose(i[:, None], [np.stack(c, 1) for c in ((val, t, p), (q, val, p), (p, val, t), (p, q, val), (t, p, val), (val, p, q))])
    rgb[green] = np.clip(out, 0, 1)
    px[:, :3] = rgb
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()
    print("PINE_STUDY", img.name, int(green.sum()), "green texels of", w * h)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
print("WROTE", dst)
