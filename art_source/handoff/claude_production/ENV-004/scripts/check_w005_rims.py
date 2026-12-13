"""ENV-004 W005 island-rim study (Fable). Plain Python and numpy, no Blender. Run from the repo root:

  python3 check_w005_rims.py <workbench_w004.glb> <workbench_w005.glb> <out.json>

Why: check_w005_mips.py shows W005's mip levels 2 and 3 further from the covered-only mean than W004's (p99), while
level 1 is closer and the coarse levels no longer darken. This asks where that comes from, on the delivered files.

1. Paint contrast at island rims, W004 against W005. For every mip texel at levels 1 to 4 that is partly covered
   (a quarter or more, not all), the colour difference between the mean of its covered rim texels (covered texels
   with an uncovered 4-neighbour) and the mean of all its covered texels. Any margin that continues the rim colour
   outwards, as both versions do, makes a mip texel's error grow with this contrast.
2. Three margin rules applied to W005's own covered paint (covered texels are taken from the delivered atlas; the
   rules only change uncovered texels), scored with check_w005_mips.py's measure at levels 1 to 5, plus the largest
   difference at level 0 between a first-ring margin texel and the mean of its covered 4-neighbours (what bilinear
   filtering at full resolution reads on a face's edge):
     delivered   8 rings grown from the covered paint, then a push-pull fill (w005_paint.py)
     pushpull    a push-pull fill of every uncovered texel
     grow1       one grown ring, then push-pull
Coverage is the texel-centre raster of the glTF UVs, as in check_w005_mips.py. Differences are max channel over 255.
"""
import io, json, os, struct, sys
import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w005_paint as wp


def load(path):
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    return json.loads(raw[20:20 + jl]), raw[20 + jl + 8:]


def acc(j, b, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    arr = np.frombuffer(b, dt, a["count"] * n, off)
    return arr.reshape(a["count"], n) if n > 1 else arr


def albedo(j, b):
    for im in j["images"]:
        if "albedo" in im["name"]:
            bv = j["bufferViews"][im["bufferView"]]
            o = bv.get("byteOffset", 0)
            return np.asarray(Image.open(io.BytesIO(b[o:o + bv["byteLength"]])).convert("RGB")).astype(np.float64)
    raise KeyError("albedo")


def coverage(j, b, n):
    cov = np.zeros((n, n), bool)
    for me in j["meshes"]:
        for q in me["primitives"]:
            uv = acc(j, b, q["attributes"]["TEXCOORD_0"]).astype(np.float64) * n
            idx = acc(j, b, q["indices"]).astype(np.int64)
            for a, bq, c in uv[idx].reshape(-1, 3, 2):
                x0, x1 = max(0, int(min(a[0], bq[0], c[0]))), min(n - 1, int(max(a[0], bq[0], c[0])) + 1)
                y0, y1 = max(0, int(min(a[1], bq[1], c[1]))), min(n - 1, int(max(a[1], bq[1], c[1])) + 1)
                d = (bq[1] - c[1]) * (a[0] - c[0]) + (c[0] - bq[0]) * (a[1] - c[1])
                if abs(d) < 1e-14:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((bq[1] - c[1]) * (X - c[0]) + (c[0] - bq[0]) * (Y - c[1])) / d
                l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
                cov[y0:y1 + 1, x0:x1 + 1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
    return cov


def down(a):
    h = a.shape[0] // 2
    return a.reshape(h, 2, h, 2, *a.shape[2:]).mean(axis=(1, 3))


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def neighbours(m):
    w = np.zeros(m.shape)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        w += np.roll(m, (dy, dx), (0, 1))
    return w


def rim_contrast(A, cov):
    edge = cov & (neighbours(~cov) > 0)
    cc, cv, ec, ev = A * cov[..., None], cov.astype(np.float64), A * edge[..., None], edge.astype(np.float64)
    out = []
    for lvl in range(1, 5):
        cc, cv, ec, ev = down(cc), down(cv), down(ec), down(ev)
        chk = (cv >= 0.25) & (cv < 1) & (ev > 0)
        d = np.abs(ec / np.maximum(ev, 1e-12)[..., None] - cc / np.maximum(cv, 1e-12)[..., None]).max(axis=2)[chk]
        out.append({"level": lvl, "texels": int(chk.sum()), "p99": round(float(np.percentile(d, 99)) / 255, 4),
                    "median": round(float(np.median(d)) / 255, 4)})
    return out


def mip_score(A, cov):
    col, cv, cc = A, cov.astype(np.float64), A * cov[..., None]
    out = []
    for lvl in range(1, 6):
        col, cv, cc = down(col), down(cv), down(cc)
        pure = cc / np.maximum(cv, 1e-12)[..., None]
        chk = cv >= 0.25
        d = np.abs(col - pure).max(axis=2)[chk]
        rim = chk & (cv < 0.75)
        out.append({"level": lvl, "p99_diff": round(float(np.percentile(d, 99)) / 255, 4),
                    "share_over_13": round(float((d > 13).mean()), 4),
                    "rim_mean_luma_change": round(float((luma(col) - luma(pure))[rim].mean()) / 255, 4)})
    return out


def ring_level0(A, cov):
    s = np.zeros_like(A)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s += np.roll(A * cov[..., None], (dy, dx), (0, 1))
    w = neighbours(cov)
    ring = (~cov) & (w > 0)
    d = np.abs(A[ring] - s[ring] / w[ring][:, None]).max(axis=1)
    return {"ring_texels": int(ring.sum()), "p99": round(float(np.percentile(d, 99)) / 255, 4),
            "max": round(float(d.max()) / 255, 4)}


def main():
    p4, p5, outp = sys.argv[1:4]
    j4, b4 = load(p4)
    j5, b5 = load(p5)
    A4, A5 = albedo(j4, b4), albedo(j5, b5)
    cov = coverage(j5, b5, A5.shape[0])
    cov4 = coverage(j4, b4, A4.shape[0])
    rep = {"w004": p4, "w005": p5, "coverage": round(float(cov.mean()), 4), "same_coverage": bool((cov == cov4).all()),
           "note": "max channel over 255, in stored sRGB; covered texels from the delivered atlases"}
    rep["rim_contrast"] = {"w004": rim_contrast(A4, cov), "w005": rim_contrast(A5, cov)}
    paint = A5 / 255 * cov[..., None]
    g8, c8 = wp.grow_mean(paint, cov, 8)
    g1, c1 = wp.grow_mean(paint, cov, 1)
    rules = {"delivered": A5 / 255,
             "pushpull": np.where(cov[..., None], paint, wp.pushpull(paint, cov)),
             "grow1": np.where(c1[..., None], g1, wp.pushpull(g1, c1))}
    rebuilt = np.where(c8[..., None], g8, wp.pushpull(g8, c8))
    d = np.abs(np.round(rebuilt * 255) - A5).max(axis=2)[~cov]
    rep["delivered_margin_rebuilt"] = {"note": "the delivered rule re-applied to the delivered covered texels; the "
                                       "build grew it from the bake's coverage and unrounded paint, so a few texels "
                                       "differ", "uncovered_p99": round(float(np.percentile(d, 99)) / 255, 4),
                                       "uncovered_share_over_2": round(float((d > 2).mean()), 4)}
    rep["margin_rules"] = {k: {"mips": mip_score(v * 255, cov), "level0_first_ring": ring_level0(v * 255, cov)}
                           for k, v in rules.items()}
    rep["w004_margin"] = {"mips": mip_score(A4, cov), "level0_first_ring": ring_level0(A4, cov)}
    json.dump(rep, open(outp, "w"), indent=1)
    print(json.dumps(rep["rim_contrast"]))
    for k, v in list(rep["margin_rules"].items()) + [("w004", rep["w004_margin"])]:
        print(k, v["level0_first_ring"], [(m["level"], m["p99_diff"], m["rim_mean_luma_change"]) for m in v["mips"]])
    print("rebuilt", rep["delivered_margin_rebuilt"], "same coverage", rep["same_coverage"])


main()
