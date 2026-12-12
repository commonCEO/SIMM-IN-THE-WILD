"""ENV-003 embedded colour report (Fable). Reads the images embedded in GLB files and prints what they hold:

  python3 embedded_colours.py <file.glb> [<file.glb> ...] [--stops RRGGBB,RRGGBB,...]

For every embedded image: name, size, its darkest and lightest texel (by luminance) and its mean, as sRGB bytes.
With --stops, every authored colour is printed twice: as it is, and as the bytes that result when the colour is
converted from sRGB to linear and those linear values are written into an sRGB byte image. A palette whose
lightest texel sits near the second form holds linear values and renders darker and more saturated than authored.
Standard library and Pillow only.
"""
import io
import json
import struct
import sys

from PIL import Image

args = sys.argv[1:]
stops = []
if "--stops" in args:
    i = args.index("--stops")
    stops = args[i + 1].split(",")
    args = args[:i] + args[i + 2:]


def lin_bytes(h):
    out = []
    for k in (0, 2, 4):
        v = int(h[k:k + 2], 16) / 255.0
        v = v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        out.append(int(round(v * 255)))
    return "%02X%02X%02X" % tuple(out)


report = []
for path in args:
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    gj = json.loads(raw[20:20 + jl])
    bin0 = 20 + jl + 8
    for im in gj.get("images", []):
        bv = gj["bufferViews"][im["bufferView"]]
        off = bin0 + bv.get("byteOffset", 0)
        b = Image.open(io.BytesIO(raw[off:off + bv["byteLength"]])).convert("RGB").tobytes()
        px = [tuple(b[i:i + 3]) for i in range(0, len(b), 3)]
        lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        mean = tuple(int(round(sum(c[k] for c in px) / len(px))) for k in range(3))
        row = {"glb": path.split("/")[-1], "image": im["name"], "texels": len(px),
               "darkest": "%02X%02X%02X" % min(px, key=lum), "lightest": "%02X%02X%02X" % max(px, key=lum),
               "mean": "%02X%02X%02X" % mean}
        report.append(row)
        print("%-26s %-26s %7d texels  darkest %s  lightest %s  mean %s"
              % (row["glb"], row["image"], row["texels"], row["darkest"], row["lightest"], row["mean"]))
for h in stops:
    print("authored %s  written as linear values into an sRGB image: %s" % (h.upper(), lin_bytes(h)))
