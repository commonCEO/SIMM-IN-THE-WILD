"""Foliage tone study (Fable): one albedo image of a scratch GLB with its foliage texels re-banded. Render aid for
the camp light mock, proposal evidence only. It reads one GLB and writes another into a scratch directory; no
delivered asset is read in place or changed.

  blender -b --factory-startup --python-exit-code 1 -P reband_foliage_study.py -- <in.glb> <scratch_out.glb> \
      <image name> <ranks> <gains> <hue turns>

<ranks>, <gains> and <hue turns> are comma separated lists of the same length. A foliage texel's rank is its place
by luma among the image's foliage texels (0 darkest, 1 lightest). Its value is multiplied by the gain for its rank
(in linear light, so a gain of 0.5 halves the light it returns) and its hue is turned by so many degrees towards
blue-green (negative: towards yellow). Gains and turns are interpolated between the ranks given.
With an L in front of the list (L40,90,150,...) the knots are not ranks but the texel's own luma, sRGB encoded, 0
to 255. That form is used when the target is read from a render: a sunlit pixel's luma is near its texel's luma,
so a ratio measured at a rendered level can be applied at that level of the paint.

Foliage texels: hue from 40 to 170 degrees with a saturation above 0.2. Bark, twigs and grey are left as they
are, and so is the atlas fill (the one most frequent colour). The order of the texels by luma does not change, so a
paint that grades from a light top to a dark underside keeps that structure; what moves is where the light part ends.
It prints the luma and hue of the foliage texels before and after, at five points of the texels sorted by luma.
"""
import bpy, sys
import numpy as np

src, dst, name, ranks, gains, turns = sys.argv[sys.argv.index("--") + 1:][:6]
BY_LUMA = ranks.startswith("L")
RANK = [float(v) for v in ranks.lstrip("L").split(",")]
GAIN = [float(v) for v in gains.split(",")]
TURN = [float(v) for v in turns.split(",")]
assert len(RANK) == len(GAIN) == len(TURN) and RANK == sorted(RANK)


def to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-12) ** (1 / 2.4) - 0.055)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
img = bpy.data.images[name]
w, h = img.size
px = np.empty(w * h * 4, np.float32)
img.pixels.foreach_get(px)
px = px.reshape(-1, 4)
rgb = to_lin(px[:, :3].astype(np.float64))        # a byte image's pixels are sRGB encoded
mx, mn = rgb.max(1), rgb.min(1)
d = np.maximum(mx - mn, 1e-9)
hue = np.where(mx == rgb[:, 0], ((rgb[:, 1] - rgb[:, 2]) / d) % 6,
               np.where(mx == rgb[:, 1], (rgb[:, 2] - rgb[:, 0]) / d + 2, (rgb[:, 0] - rgb[:, 1]) / d + 4)) / 6.0
sat = d / np.maximum(mx, 1e-9)
key = np.round(px[:, :3] * 255).astype(np.int64)
key = key[:, 0] * 65536 + key[:, 1] * 256 + key[:, 2]
vals, counts = np.unique(key, return_counts=True)
leaf = (hue > 40 / 360) & (hue < 170 / 360) & (sat > 0.2) & (mx > 0.002) & (key != vals[np.argmax(counts)])
g, gh, gs = rgb[leaf], hue[leaf], sat[leaf]
W = np.array([0.2126, 0.7152, 0.0722])


def paint_bands(label, enc, h):
    """Luma (sRGB encoded, 0 to 255) and hue of the foliage texels at five points, the texels sorted by luma."""
    l = enc.astype(np.float64) @ W * 255.0
    o = np.argsort(l)
    l, h, n = l[o], h[o], len(l)
    win = [slice(max(0, int((q - 0.04) * n)), int((q + 0.04) * n) + 1) for q in (0.10, 0.25, 0.50, 0.75, 0.90)]
    print("PAINT %-6s luma at 10/25/50/75/90 %%: %s   hue in degrees: %s" % (
        label, " ".join("%3d" % round(float(l[w].mean())) for w in win),
        " ".join("%3d" % round(float(np.median(h[w]) * 360)) for w in win)))


paint_bands("before", px[leaf, :3], gh)
lum = g @ np.array([0.2126, 0.7152, 0.0722])
if BY_LUMA:
    rank = to_srgb(lum) * 255.0
    lv = np.array(RANK) / 255.0
    after = to_lin(lv) * np.array(GAIN)
    assert np.all(np.diff(after) > 0), "the gains would change the order of the texels"
else:
    rank = np.searchsorted(np.sort(lum), lum) / max(len(lum) - 1, 1)
val = g.max(1) * np.interp(rank, RANK, GAIN)
gh = (gh + np.interp(rank, RANK, TURN) / 360.0) % 1.0
i = np.floor(gh * 6).astype(int) % 6
f = gh * 6 - np.floor(gh * 6)
p, q, t = val * (1 - gs), val * (1 - f * gs), val * (1 - (1 - f) * gs)
out = np.choose(i[:, None], [np.stack(c, 1) for c in ((val, t, p), (q, val, p), (p, val, t), (p, q, val), (t, p, val), (val, p, q))])
rgb[leaf] = np.clip(out, 0, 1)
px[:, :3] = to_srgb(rgb)
paint_bands("after", px[leaf, :3], gh)
img.pixels.foreach_set(px.ravel().astype(np.float32))
img.update()
img.pack()
print("REBAND %s: %d foliage texels of %d (%.1f %%)" % (name, int(leaf.sum()), w * h, 100.0 * leaf.mean()))
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
print("WROTE", dst)
