"""Low bunches of meadow flowers after the painting: a tuft of upright leaves with a crown of small round blossoms, and single blossoms to strew in the grass.
One file with several parts, one shared colour picture. No light is painted in.  build_posies.py ../assets"""
import sys, os
from clay import *
from foliage import *

ROWS = [('dark', '22381a', '3f5a22', '66782e'), ('green', '3a5220', '86923a', 'b4b24a'), ('blue', '1f3f38', '4a7460', '7f9f78'),
        ('white', 'cfc4a6', 'f0e9dc', 'fbf7f0'), ('pink', 'c87a6c', 'e09a8e', 'eeb9ae'), ('yellow', 'c98a1c', 'e8bb30', 'f3d556'),
        ('orange', 'b45a1c', 'dc862c', 'eda648'), ('bell', '6f78b4', 'a3acd8', 'cbd2ee'), ('eye', 'b06a14', 'd99a24', 'ecc04a'), ('eye2', '7a4a1a', 'a86a24', 'c88a34')]
V_OF = {r[0]: (i + 0.5) / len(ROWS) for i, r in enumerate(ROWS)}


def picture():
    img = np.zeros((160, 64, 3))
    u = np.linspace(0, 1, 64)
    for y in range(160):
        c = srgb_to_linear(np.array([hexc(h) for h in ROWS[int((y + 0.5) / 160 * len(ROWS))][1:]]))
        img[y] = np.stack([np.interp(u, [0, 0.5, 1], c[:, k]) for k in range(3)], 1)
    return np.clip(linear_to_srgb(img), 0, 1)


class Mesh:
    def __init__(self):
        self.V, self.N, self.T, self.U, self.n = [], [], [], [], 0

    def add(self, V, N, T, U):
        V, N, T = np.asarray(V, float), np.asarray(N, float), np.asarray(T)
        out = (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * N[T].sum(1)).sum(1) < 0
        T = np.where(out[:, None], T[:, ::-1], T)                                 # the lit side of every triangle is its front
        self.V.append(V); self.N.append(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)); self.T.append(T + self.n); self.U.append(np.asarray(U, float))
        self.n += len(V)

    def blade(self, foot, way, long, wide, bow, row, rng):
        """An upright leaf that bows outwards: a shallow gutter, three points across."""
        way = np.array([way[0], 0, way[1]]) / max(np.hypot(*way), 1e-6)
        side = np.cross([0, 1, 0], way)
        V, N, U = [], [], []
        for t in (0.0, 0.38, 0.72):
            c = np.array(foot) + np.array([0, long * (t - 0.30 * bow * t * t), 0]) + way * long * bow * t * t
            w = wide * (0.72 + 0.85 * t - 1.15 * t * t)
            for s in (-1, 0, 1):
                V.append(c + side * w * s - way * (0.22 * w if s == 0 else 0))
                N.append(np.array([0, 0.75, 0]) + side * 0.55 * s + way * 0.35)
                U.append([0.04 + 0.90 * t, V_OF[row]])
        V.append(np.array(foot) + np.array([0, long * (1 - 0.30 * bow), 0]) + way * long * bow)
        N.append(np.array([0, 0.75, 0]) + way * 0.4)
        U.append([0.97, V_OF[row]])
        T = []
        for i in (0, 3):
            for k in (0, 1):
                T += [[i + k, i + k + 1, i + k + 3], [i + k + 1, i + k + 4, i + k + 3]]
        T += [[6, 7, 9], [7, 8, 9]]
        self.add(V, N, T, U)

    def stem(self, a, b, wide, row):
        a, b = np.array(a, float), np.array(b, float)
        m = (a + b) / 2 + np.array([0, 0.1 * np.linalg.norm(b - a), 0])
        for s in (np.array([1.0, 0, 0]), np.array([0, 0, 1.0])):
            V = [a - s * wide, a + s * wide, m - s * wide * 0.8, m + s * wide * 0.8, b - s * wide * 0.7, b + s * wide * 0.7]
            self.add(V, [[0, 1, 0.3]] * 6, [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4]], [[0.2, V_OF[row]]] * 2 + [[0.5, V_OF[row]]] * 2 + [[0.7, V_OF[row]]] * 2)

    def blossom(self, c, axis, r, row, eye, rng, n=5, cup=0.26):
        """Broad round petals that close to a button, and a small raised heart."""
        A = frame(axis, (0, 0, 1) if abs(axis[1]) > 0.8 * np.linalg.norm(axis) else (0, 1, 0))
        X, Y, Z = A[:, 0], A[:, 1], A[:, 2]
        c = np.array(c, float)
        ph = rng.random() * 6.28
        for k in range(n):
            a = ph + 2 * np.pi * (k + 0.06 * rng.normal()) / n
            o, s = np.cos(a) * X + np.sin(a) * Z, -np.sin(a) * X + np.cos(a) * Z
            q = r * (1 + 0.07 * rng.normal())
            V, N, U = [], [], []
            for t, w, back in ((0.10, 0.16, 0.0), (0.58, 0.56, 0.04), (0.93, 0.42, 0.07)):
                for u in (-1, 0, 1):
                    V.append(c + o * q * (t + (0.10 if u == 0 and t > 0.9 else 0)) + s * q * w * u + Y * q * (cup * t * t + (0.05 if u else 0.0)))
                    N.append(Y + o * 0.35 * t + s * 0.18 * u)
                    U.append([0.04 + 0.92 * t, V_OF[row]])
            T = []
            for i in (0, 3):
                for j in (0, 1):
                    T += [[i + j, i + j + 3, i + j + 1], [i + j + 1, i + j + 3, i + j + 4]]
            self.add(V, N, T, U)
        V, N, U = [c + Y * r * 0.24], [Y], [[0.9, V_OF[eye]]]
        for k in range(6):
            o = np.cos(k * 1.0472) * X + np.sin(k * 1.0472) * Z
            V.append(c + o * r * 0.27 + Y * r * 0.07); N.append(Y * 0.5 + o); U.append([0.25, V_OF[eye]])
        self.add(V, N, [[0, 1 + (k + 1) % 6, 1 + k] for k in range(6)], U)

    def bell(self, c, r, row, rng):
        """A hanging head of a bluebell: a round cap that opens downwards."""
        c = np.array(c, float)
        V, N, U = [c + [0, r, 0]], [[0, 1, 0]], [[0.95, V_OF[row]]]
        for i, (h, w) in enumerate(((0.55, 0.72), (-0.15, 0.92), (-0.80, 1.12))):
            for k in range(7):
                a = k * 2 * np.pi / 7 + 0.2 * i
                o = np.array([np.cos(a), 0, np.sin(a)])
                V.append(c + o * r * w + [0, r * (h - (0.18 if i == 2 and k % 2 else 0)), 0]); N.append(o + [0, 0.7 - 0.4 * i, 0]); U.append([0.78 - 0.34 * i, V_OF[row]])
        T = [[0, 1 + (k + 1) % 7, 1 + k] for k in range(7)]
        for i in (0, 1):
            for k in range(7):
                a, b = 1 + 7 * i + k, 1 + 7 * i + (k + 1) % 7
                T += [[a, b, a + 7], [b, b + 7, a + 7]]
        self.add(V, N, T, U)

    def arrays(self):
        return np.concatenate(self.V).astype(F32), np.concatenate(self.N).astype(F32), np.concatenate(self.T), np.concatenate(self.U).astype(F32)


def bunch(seed, high, wide, blades, heads, leaf, r, low=0.62, bells=False):
    """heads: colours of the blossoms from the middle outwards."""
    rng = np.random.default_rng(seed)
    M = Mesh()
    for i in range(blades):
        a = i * 2.39996 + 0.4 * rng.normal()
        q = wide * 0.42 * np.sqrt((i + 0.5) / blades)
        L = high * (0.95 - 0.30 * q / (wide * 0.42)) * (1 + 0.12 * rng.normal())
        M.blade((np.cos(a) * q * 0.6, 0, np.sin(a) * q * 0.6), (np.cos(a), np.sin(a)), L, 0.0118 * (1 + 0.15 * rng.normal()) * (high / 0.15) ** 0.5, 0.16 + 0.46 * q / (wide * 0.42), leaf if rng.random() > 0.2 else 'dark', rng)
    n = len(heads)
    for i, col in enumerate(heads):
        a = i * 2.39996 + 0.7 + 0.25 * rng.normal()
        q = wide * 0.5 * np.sqrt((i + 0.35) / n)
        p = np.array([np.cos(a) * q, high * (1.08 - (1.08 - low) * (q / (wide * 0.5)) ** 2) * (1 + 0.05 * rng.normal()), np.sin(a) * q])
        M.stem((p[0] * 0.25, 0, p[2] * 0.25), p - [0, r * 0.1, 0], 0.0022, 'blue' if leaf == 'blue' else 'green')
        if bells:
            M.bell(p, r * (1 + 0.10 * rng.normal()), col, rng)
        else:
            M.blossom(p, np.array([p[0] / wide * 0.9, 1.0, p[2] / wide * 0.6 + 0.42]), r * (1 + 0.12 * rng.normal()), col, 'eye2' if col in ('yellow', 'orange') else 'eye', rng)
    return M


def strewn(seed, spots):
    """Single small blossoms just above the grass."""
    rng = np.random.default_rng(seed)
    M = Mesh()
    for x, z, h, r, col in spots:
        M.stem((x * 0.9, 0, z * 0.9), (x, h, z), 0.0018, 'green')
        M.blossom((x, h, z), np.array([0.15 * rng.normal(), 1.0, 0.35]), r, col, 'eye2' if col in ('yellow', 'orange') else 'eye', rng)
    return M


PARTS = dict(
    POSY_Sun=lambda: bunch(3, 0.170, 0.215, 24, ['orange', 'yellow', 'white', 'yellow', 'pink', 'white', 'white', 'yellow'], 'green', 0.0212),
    POSY_Pink=lambda: bunch(5, 0.120, 0.195, 18, ['pink', 'white', 'pink', 'white', 'pink', 'orange', 'pink'], 'green', 0.0215),
    POSY_Bell=lambda: bunch(8, 0.150, 0.205, 26, ['bell', 'bell', 'bell', 'bell', 'bell'], 'blue', 0.0225, bells=True),
    POSY_Gold=lambda: bunch(11, 0.080, 0.170, 13, ['orange', 'yellow', 'yellow', 'orange', 'yellow', 'yellow', 'yellow'], 'green', 0.0165),
    POSY_White=lambda: bunch(14, 0.095, 0.200, 16, ['yellow', 'white', 'white', 'pink', 'white', 'white', 'yellow'], 'green', 0.0220),
    POSY_Dots=lambda: strewn(17, [(0.00, 0.00, 0.040, 0.0185, 'white'), (0.115, 0.045, 0.034, 0.0170, 'yellow'), (-0.095, 0.075, 0.032, 0.0165, 'yellow'), (-0.050, -0.105, 0.036, 0.0175, 'white')]),
    POSY_Warm=lambda: strewn(19, [(0.00, 0.00, 0.036, 0.0185, 'orange'), (0.100, -0.060, 0.034, 0.0165, 'yellow'), (-0.105, 0.040, 0.030, 0.0170, 'orange'), (0.045, 0.115, 0.032, 0.0160, 'white')]))

if __name__ == '__main__':
    g = Glb()
    m = g.material('posies', tex=g.image(png_bytes(picture()), 'posies_colours'), rough=0.95, two_sided=True)
    total = 0
    for name, make in PARTS.items():
        V, N, T, U = make().arrays()
        g.node(name, mesh=g.mesh(name, [g.prim(V, N, T, m, uv=U)]))
        total += len(T)
        print(name, len(T), 'triangles, size', np.ptp(V, 0).round(3))
    g.save(os.path.join(sys.argv[1], 'posies.glb'))
    print('posies.glb', total, 'triangles')
