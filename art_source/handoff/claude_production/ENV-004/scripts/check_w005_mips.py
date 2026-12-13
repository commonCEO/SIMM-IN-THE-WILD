"""ENV-004 W004/W005 mip-level check (Fable, for W005). Plain Python and numpy, no Blender.

  python3 check_w005_mips.py <workbench_w004.glb> <workbench_w005.glb> <out.json> [strip.png]

What a GPU samples at distance is a mip level of the albedo atlas. This builds each version's mip chain the usual
way (2 x 2 box average per level, in the stored sRGB bytes) and asks, for every mip texel that faces partly cover:
how far is its colour from the mean of only the covered level-0 texels under it? Anything else that a texel
averages in is the atlas's margin (W004: an 8-texel dilation, then black; W005: the same dilation, then a push-pull
fill). Reported per level 1 to 7: the texels checked (at least a quarter covered), the 99th percentile and maximum
of that difference (max channel, /255), the share over 13/255, and the mean luma change at island rims (texels
under three quarters covered: negative is darker).
Texel density: per triangle, atlas texels per metre (square root of texel area over surface area); the area-weighted
median and quartiles, and the mip level that density implies at the playable camera's 112.5 px per metre for a face
seen square on (log2 of texels per screen pixel; an oblique face needs a coarser level).
The optional strip shows a region of the atlas at levels 0 to 5, each level scaled back up, W004 above W005.
"""
import io, json, math, struct, sys
import numpy as np
from PIL import Image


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
    dens, wts = [], []
    for me in j["meshes"]:
        for q in me["primitives"]:
            uv = acc(j, b, q["attributes"]["TEXCOORD_0"]).astype(np.float64) * n
            pos = acc(j, b, q["attributes"]["POSITION"]).astype(np.float64)
            idx = acc(j, b, q["indices"]).astype(np.int64)
            tu, tp = uv[idx].reshape(-1, 3, 2), pos[idx].reshape(-1, 3, 3)
            ua = 0.5 * np.abs((tu[:, 1, 0] - tu[:, 0, 0]) * (tu[:, 2, 1] - tu[:, 0, 1]) - (tu[:, 2, 0] - tu[:, 0, 0]) * (tu[:, 1, 1] - tu[:, 0, 1]))
            wa = 0.5 * np.linalg.norm(np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0]), axis=1)
            ok = (wa > 1e-9) & (ua > 1e-9)
            dens.append(np.sqrt(ua[ok] / wa[ok]))
            wts.append(wa[ok])
            for a, bq, c in tu:
                x0, x1 = max(0, int(min(a[0], bq[0], c[0]))), min(n - 1, int(max(a[0], bq[0], c[0])) + 1)
                y0, y1 = max(0, int(min(a[1], bq[1], c[1]))), min(n - 1, int(max(a[1], bq[1], c[1])) + 1)
                d = (bq[1] - c[1]) * (a[0] - c[0]) + (c[0] - bq[0]) * (a[1] - c[1])
                if abs(d) < 1e-14:
                    continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                l1 = ((bq[1] - c[1]) * (X - c[0]) + (c[0] - bq[0]) * (Y - c[1])) / d
                l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
                cov[y0:y1 + 1, x0:x1 + 1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
    dens, wts = np.concatenate(dens), np.concatenate(wts)
    o = np.argsort(dens)
    cw = np.cumsum(wts[o]) / wts.sum()
    q = {k: float(dens[o][np.searchsorted(cw, f)]) for k, f in (("p25", 0.25), ("median", 0.5), ("p75", 0.75))}
    return cov, q


def down(a):
    h = a.shape[0] // 2
    return a.reshape(h, 2, h, 2, *a.shape[2:]).mean(axis=(1, 3))


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def chain(A, cov):
    out = []
    col, cv, cc = A, cov.astype(np.float64), A * cov[..., None]
    for lvl in range(1, 8):
        col, cv, cc = down(col), down(cv), down(cc)
        pure = cc / np.maximum(cv, 1e-12)[..., None]
        chk = cv >= 0.25
        diff = np.abs(col - pure).max(axis=2)[chk]
        rimm = chk & (cv < 0.75)
        out.append({"level": lvl, "texels_checked": int(chk.sum()),
                    "p99_diff": round(float(np.percentile(diff, 99)) / 255, 4) if diff.size else None,
                    "max_diff": round(float(diff.max()) / 255, 4) if diff.size else None,
                    "share_over_13": round(float((diff > 13).mean()), 4) if diff.size else None,
                    "rim_texels": int(rimm.sum()),
                    "rim_mean_luma_change": round(float((luma(col) - luma(pure))[rimm].mean()) / 255, 4) if rimm.any() else None})
    return out


def main():
    p4, p5, outp = sys.argv[1:4]
    rep = {"w004": p4, "w005": p5, "note": "differences are max channel over 255, in stored sRGB"}
    imgs = {}
    for key, p in (("w004", p4), ("w005", p5)):
        j, b = load(p)
        A = albedo(j, b)
        cov, dens = coverage(j, b, A.shape[0])
        imgs[key] = A
        rep[key + "_levels"] = chain(A, cov)
        rep[key + "_coverage"] = round(float(cov.mean()), 4)
        rep["texels_per_metre"] = {k: round(v, 1) for k, v in dens.items()}
    t = rep["texels_per_metre"]
    rep["native_square_on_mip_level"] = {k: round(math.log2(v / 112.5), 2) for k, v in t.items()}
    rep["dilation_texels"] = 8
    rep["note_levels"] = ("an 8-texel margin is one texel at level 3; from level 4 a mip texel at an island rim reaches "
                          "past the margin")
    json.dump(rep, open(outp, "w"), indent=1)
    print(json.dumps({k: rep[k] for k in ("texels_per_metre", "native_square_on_mip_level")}, indent=1))
    for key in ("w004", "w005"):
        for r in rep[key + "_levels"]:
            print(key, r)
    if len(sys.argv) > 4:
        x0, y0, s = int(sys.argv[5]) if len(sys.argv) > 5 else 0, int(sys.argv[6]) if len(sys.argv) > 6 else 0, 512
        rows = []
        for key in ("w004", "w005"):
            A = imgs[key]
            tiles = []
            for lvl in range(6):
                m = A
                for _ in range(lvl):
                    m = down(m)
                f = 2 ** lvl
                crop = m[y0 // f:(y0 + s) // f, x0 // f:(x0 + s) // f]
                tiles.append(np.repeat(np.repeat(crop, f, 0), f, 1)[:s, :s])
            rows.append(np.concatenate([np.pad(tl, ((4, 4), (4, 4), (0, 0)), constant_values=24) for tl in tiles], axis=1))
        Image.fromarray(np.clip(np.concatenate(rows, axis=0), 0, 255).astype(np.uint8)).save(sys.argv[4])


main()
