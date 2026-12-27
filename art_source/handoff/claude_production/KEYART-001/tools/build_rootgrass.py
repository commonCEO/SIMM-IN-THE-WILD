"""A small tuft of grass for the feet of the trees: short soft blades with round tips. Every blade is whole from both sides, and both sides take the light from above, so that no blade turns black against the wood."""
import sys, os
from clay import *
out = sys.argv[1]
rng = np.random.default_rng(5)
V, N, T, UV = [], [], [], []
COUNT, SPREAD, HIGH, WIDE = 8, 0.042, 0.080, 0.0230
for i in range(COUNT):
    a = i * 2.39996 + 0.4 * rng.normal()
    r = SPREAD * np.sqrt((i + 0.5) / COUNT)
    b = np.array([np.cos(a) * r, -0.012, np.sin(a) * r])
    o = np.array([np.cos(a), 0, np.sin(a)])
    s = np.cross([0, 1, 0], o)
    L = HIGH * (1 + 0.24 * rng.normal())
    lean = 0.60 * (0.5 + r / SPREAD) * (1 + 0.25 * rng.normal())
    for side in (1, -1):
        k = len(V)
        for f, wf in ((0, 0.70), (0.45, 1.0), (0.80, 0.80), (0.96, 0.36)):
            c = b + np.array([0, L * f, 0]) + o * lean * L * f ** 2
            for q in (-1, 1):
                V.append(c + q * s * WIDE * wf / 2)
                UV.append([0.5, 1 - f])
                N.append(np.array([0, 1, 0]) * 0.90 + o * 0.25 + q * s * 0.30)
        for j in (0, 2, 4):
            for t in ((0, 1, 2), (1, 3, 2)):
                T.append([k + j + n for n in (t if side > 0 else t[::-1])])
V, N, T, UV = np.array(V, F32), np.array(N), np.array(T), np.array(UV, F32)
N = (N / np.linalg.norm(N, axis=1, keepdims=True)).astype(F32)
up = np.linspace(1, 0, 32)[:, None, None]                                      # from the tip down to the root of a blade
pal = np.array([188, 195, 124.]) / 255 * (0.62 + 0.46 * up ** 0.8) * np.ones((32, 4, 1))
g = Glb()
m = g.material('root_grass_leaves', tex=g.image(png_bytes(pal), 'root_grass_palette'), rough=1.0)
g.node('root_grass', mesh=g.mesh('root_grass', [g.prim(V, N, T, m, uv=UV)]))
g.save(os.path.join(out, 'root_grass.glb'))
print('root_grass', len(T))
