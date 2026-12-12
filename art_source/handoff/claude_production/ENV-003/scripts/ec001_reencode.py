"""ENV-003 EC001 encoding study (Fable): write a STUDY copy of a GLB whose named images are sRGB-encoded.

  python3 ec001_reencode.py <in.glb> <out.glb> <image name>[,<image name>...]

Why. The builders of B001 to B005, the foliage gates and the oaks O001 to O006 converted their authored colours
from sRGB to linear and wrote the result into 8-bit images that are read as sRGB. The embedded numbers are therefore
linear. This tool applies the sRGB transfer curve to every texel of the named images, which gives back the colours
the builder was given, within the rounding of an 8-bit linear value (dark colours come back in coarser steps: a
linear byte of 1 becomes 13, 2 becomes 22, 3 becomes 28).

What it changes. Only the named images. The meshes, UVs, materials, nodes and every other image keep their bytes:
the new PNG data is appended to the binary chunk and the image's buffer view is pointed at it. The old PNG bytes
stay in the file unused, so the output is a study file for renders and is NOT a deliverable asset. Deterministic:
the same input gives the same bytes.
"""
import io
import json
import struct
import sys

import numpy as np
from PIL import Image

src, dst, names = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
data = open(src, "rb").read()
magic, version, total = struct.unpack_from("<4sII", data, 0)
assert magic == b"glTF" and version == 2 and total == len(data), "not a GLB 2 file"
jl, jt = struct.unpack_from("<I4s", data, 12)
assert jt == b"JSON"
doc = json.loads(data[20:20 + jl])
bl, bt = struct.unpack_from("<I4s", data, 20 + jl)
assert bt == b"BIN\0"
blob = bytearray(data[28 + jl:28 + jl + bl])

lut_f = np.arange(256) / 255.0
lut = np.round(np.where(lut_f <= 0.0031308, lut_f * 12.92, 1.055 * np.power(lut_f, 1 / 2.4) - 0.055) * 255).astype(np.uint8)

done = []
for im in doc["images"]:
    if im.get("name") not in names:
        continue
    bv = doc["bufferViews"][im["bufferView"]]
    off = bv.get("byteOffset", 0)
    pic = Image.open(io.BytesIO(bytes(blob[off:off + bv["byteLength"]])))
    arr = np.asarray(pic.convert("RGBA" if pic.mode in ("RGBA", "LA", "P") else "RGB")).copy()
    before = arr[..., :3].reshape(-1, 3).mean(0)
    arr[..., :3] = lut[arr[..., :3]]
    after = arr[..., :3].reshape(-1, 3).mean(0)
    out = io.BytesIO()
    Image.fromarray(arr).save(out, "PNG", optimize=True)
    png = out.getvalue()
    while len(blob) % 4:
        blob.append(0)
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(png)})
    im["bufferView"] = len(doc["bufferViews"]) - 1
    blob.extend(png)
    done.append(im["name"])
    print("%-28s %d by %d  mean %s -> %s" % (im["name"], arr.shape[1], arr.shape[0],
                                            "%02X%02X%02X" % tuple(int(round(v)) for v in before),
                                            "%02X%02X%02X" % tuple(int(round(v)) for v in after)))
missing = [n for n in names if n not in done]
if missing or len(done) != len(names):
    raise SystemExit("FAIL images not found or found twice: asked %s, changed %s" % (names, done))
while len(blob) % 4:
    blob.append(0)
doc["buffers"][0]["byteLength"] = len(blob)
js = json.dumps(doc, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
body = struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)
open(dst, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)
print("wrote", dst, 12 + len(body), "bytes; study file, not a deliverable")
