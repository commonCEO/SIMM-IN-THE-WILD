"""The cave plan in metres (tile 0.80 m) and distances to it. Shared by the wall builder and the floor painter."""
import numpy as np

F32 = np.float32
T = 0.80
ROOMS = dict(start=(27, 18, 11, 13), west=(9, 23, 12, 12), southwest=(11, 42, 16, 12), south=(39, 40, 14, 14), east=(49, 23, 16, 11), last=(49, 8, 15, 10))
CORR = dict(c_west=(20, 27, 9, 3), c_down=(15, 33, 3, 11), c_far=(25, 46, 16, 3), c_south=(44, 31, 3, 12), c_east=(36, 27, 15, 3), c_last=(55, 16, 3, 9))
ALL = {**ROOMS, **CORR}
NAMES = list(ALL)
RECT = np.array([[r[0], r[1], r[0] + r[2], r[1] + r[3]] for r in ALL.values()], float) * T        # x0 z0 x1 z1
POOLS = [(11, 25), (13, 44), (41, 42), (51, 9)]
ARENA = (56.5 * T, 12.9 * T, 3.6)
EXIT = (32 * T, 29 * T)
DOOR = (25.6, 24.8)        # where the daylight comes in, in the low south edge of the start room


def rects(x, z):
    """Signed distance to each rectangle and how much the point lies on its south side (0..1). Arrays of (n, 12)."""
    c, h = (RECT[:, :2] + RECT[:, 2:]) / 2, (RECT[:, 2:] - RECT[:, :2]) / 2
    sx, sz = x[:, None] - c[:, 0], z[:, None] - c[:, 1]
    qx, qz = np.abs(sx) - h[:, 0], np.abs(sz) - h[:, 1]
    d = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)
    vx, vz = np.maximum(qx + 0.2, 0), np.maximum(qz + 0.2, 0) * np.sign(sz)
    nz = vz / np.maximum(np.hypot(vx, vz), 1e-6)
    return d.astype(F32), nz.astype(F32)


def inside_tile(tx, tz):
    r = RECT / T
    return bool(np.any((tx >= r[:, 0]) & (tx < r[:, 2]) & (tz >= r[:, 1]) & (tz < r[:, 3])))


def edges():
    """The outline of the floor as straight pieces, joined where they continue."""
    hor, ver = {}, {}
    for ty in range(5, 58):
        for tx in range(5, 68):
            a = inside_tile(tx + 0.5, ty + 0.5)
            if a != inside_tile(tx + 0.5, ty - 0.5):
                hor.setdefault(ty, []).append(tx)
            if a != inside_tile(tx - 0.5, ty + 0.5):
                ver.setdefault(tx, []).append(ty)
    out = []
    for table, flat in ((hor, True), (ver, False)):
        for k, l in table.items():
            s = p = l[0]
            for v in l[1:] + [10 ** 6]:
                if v != p + 1:
                    out.append((s, k, p + 1, k) if flat else (k, s, k, p + 1))
                    s = v
                p = v
    return np.array(out, float) * T


EDGE = edges()


def wall_distance(x, z):
    """Distance from a point on the floor to the nearest edge of the plan."""
    best = np.full(len(x), 99, F32)
    for x0, z0, x1, z1 in EDGE:
        dx, dz = np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0)
        best = np.minimum(best, np.hypot(dx, dz))
    return best


# Glowing cracks: calm and few. They lie in the seams between the slabs near these lines. Start, end, half width in metres, number.
CRACKS = [((40.1, 13.6), (42.0, 13.9), .026, 1), ((49.9, 13.7), (50.8, 11.9), .026, 2), ((50.2, 6.9), (50.9, 8.2), .024, 3),
          ((40.4, 19.6), (42.6, 21.0), .030, 4), ((48.4, 25.6), (51.0, 24.3), .030, 5), ((49.6, 19.3), (51.2, 20.4), .024, 6),
          ((28.4, 15.6), (29.9, 17.4), .028, 7), ((22.6, 19.3), (23.4, 21.2), .024, 8),
          ((8.4, 23.0), (10.2, 25.4), .030, 9), ((13.4, 19.4), (15.9, 20.6), .028, 10), ((14.4, 40.6), (17.2, 42.0), .030, 11), ((17.2, 34.6), (20.2, 35.6), .028, 12),
          ((32.4, 40.0), (34.6, 41.8), .030, 13), ((38.6, 33.2), (41.2, 35.0), .030, 14)]
