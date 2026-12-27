"""Two small grass pieces for scattering: a low tuft and a taller one. Blades are broad flat strips with a round tip, the same shape as the dabs of the turf picture."""
import sys, os
from clay import *
from foliage import *
out = sys.argv[1]


def tuft(name, n, spread, h, w, seed, lean):
    rng = np.random.default_rng(seed)
    V, N, T, UV = [], [], [], []
    for i in range(n):
        a = i * 2.39996 + 0.5 * rng.normal()
        r = spread * np.sqrt((i + 0.5) / n)
        b = np.array([np.cos(a) * r, 0, np.sin(a) * r])
        o = np.array([np.cos(a + 0.4 * rng.normal()), 0, np.sin(a + 0.4 * rng.normal())])
        s = np.cross([0, 1, 0], o)
        L = h * (1 + 0.28 * rng.normal())
        le = lean * (0.5 + r / spread) * (1 + 0.3 * rng.normal())
        k = len(V)
        for f, wf in ((0, 0.55), (0.50, 1.0), (0.84, 0.74), (1.0, 0.0)):
            c = b + np.array([0, L * f, 0]) + o * le * L * f ** 2
            if wf > 0:
                V += [c - s * w * wf / 2, c + s * w * wf / 2]
                UV += [[0.5, f], [0.5, f]]
                nn = np.array([0, 1, 0]) * 0.86 + o * 0.35
                N += [nn, nn]
            else:
                V += [c]
                UV += [[0.5, 1.0]]
                N += [np.array([0, 1, 0]) * 0.86 + o * 0.35]
        T += [[k, k + 1, k + 2], [k + 1, k + 3, k + 2], [k + 2, k + 3, k + 4], [k + 3, k + 5, k + 4], [k + 4, k + 5, k + 6]]
    V, N, T, UV = np.array(V, F32), np.array(N), np.array(T), np.array(UV, F32)
    N = (N / np.linalg.norm(N, axis=1, keepdims=True)).astype(F32)
    g = Glb()
    m = g.material('grass', color=(0.5, 0.55, 0.2), rough=1.0, two_sided=True)
    g.node(name, mesh=g.mesh(name, [g.prim(V, N, T, m, uv=UV)]))
    g.save(os.path.join(out, name + '.glb'))
    print(name, len(T))


tuft('grass_tuft', 6, 0.042, 0.048, 0.0215, 1, 0.75)
tuft('grass_tall', 8, 0.040, 0.082, 0.0220, 2, 0.60)
