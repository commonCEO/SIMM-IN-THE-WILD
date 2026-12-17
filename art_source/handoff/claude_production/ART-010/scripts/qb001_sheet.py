"""ART-010 QB001: contact sheet.

Usage: python3 qb001_sheet.py <packet dir> <reference png> <out png>

Rows: the painting's quickbar (crop of the approved reference, for comparison only); the six icons at 256 px on a
grey checker and on the regular slot; bar mocks at 40, 49 and 55 px with the hand selected and the tools owned,
locked at #9bafa897 and locked at #d4dddac0, each at 1:1 and enlarged 3x with nearest neighbour; at 49 px the
same bars drawn without mipmaps (one bilinear tap per pixel). The slot model is the one in qb001_check.py.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qb001_check as C  # noqa: E402

BG = (24, 30, 26)
INK = (226, 224, 210)


def bar(icons, n, mode, mod, scene, gap_ratio=8 / 68):
    slot = int(round(n / C.DRAW))
    gap = max(1, int(round(slot * gap_ratio)))
    pad = gap
    W = pad * 2 + 6 * slot + 5 * gap
    H = pad * 2 + slot
    img = np.tile(scene, (H, W, 1)).astype(float)
    rgb, a = C.flat(C.BAR)
    img = C.over(img, np.tile(rgb, (H, W, 1)), np.full((H, W), a))
    for k, name in enumerate(C.NAMES):
        state = "selected" if k == 0 else "regular"
        m = C.OWNED if k == 0 else mod
        tile, _, _ = slot_tile(icons[name], n, mode, m, state, scene)
        x = pad + k * (slot + gap)
        img[pad:pad + slot, x:x + slot] = tile
    return Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8), "RGB")


def slot_tile(icon, n, mode, mod, state, scene):
    # slot_image composites over scene and bar already; the bar beneath is flat, so the tile can be pasted
    return C.slot_image(icon, n, mode, mod, state, scene)


def checker(size, a=(200, 200, 200), b=(160, 160, 160), cell=16):
    im = Image.new("RGB", (size, size), a)
    d = ImageDraw.Draw(im)
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            if (x // cell + y // cell) % 2:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=b)
    return im


def main():
    pk, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
    scene = C.scene_colour(ref)
    icons = {n: np.asarray(Image.open(os.path.join(pk, "icons", n + ".png"))).astype(float) / 255.0 for n in C.NAMES}
    font = ImageFont.load_default()
    W = 1720
    rows = []

    # painting crop
    r = Image.open(ref).convert("RGB")
    w, h = r.size
    crop = r.crop((int(w * 620 / 2048), int(h * 1080 / 1270), int(w * 1460 / 2048), int(h * 1222 / 1270)))
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    rows.append(("Approved painting, quickbar strip (target; slot five is a leaf there, a torch in the game)", crop))

    # icons at 256
    strip = Image.new("RGB", (6 * 266 + 10, 256 * 2 + 30), BG)
    slot_rgb = None
    for k, n in enumerate(C.NAMES):
        im = Image.open(os.path.join(pk, "icons", n + ".png"))
        ch = checker(256).convert("RGBA")
        ch.alpha_composite(im)
        strip.paste(ch.convert("RGB"), (10 + k * 266, 10))
        tile, _, _ = C.slot_image(icons[n], 256, "area", C.OWNED, "regular", scene)
        t = Image.fromarray(np.clip(tile + 0.5, 0, 255).astype(np.uint8), "RGB")
        t = t.crop(((t.width - 256) // 2, (t.height - 256) // 2, (t.width - 256) // 2 + 256,
                    (t.height - 256) // 2 + 256))
        strip.paste(t, (10 + k * 266, 276))
    rows.append(("The six icons at 256 px: on a checker, and on the regular slot (owned). hand, axe, pickaxe, bow, "
                 "torch, rod", strip))

    for n in (40, 49, 55):
        for label, mod in (("owned", C.OWNED), ("locked #9bafa897", C.LOCKED), ("locked #d4dddac0", C.LOCKED_ALT)):
            b = bar(icons, n, "area", mod, scene)
            big = b.resize((b.width * 3, b.height * 3), Image.NEAREST)
            canvas = Image.new("RGB", (b.width + 20 + big.width, big.height), BG)
            canvas.paste(b, (0, (big.height - b.height) // 2))
            canvas.paste(big, (b.width + 20, 0))
            rows.append(("%d px icons, hand selected, tools %s (mipmapped draw); left 1:1, right 3x" % (n, label),
                         canvas))
    for label, mod in (("owned", C.OWNED), ("locked #9bafa897", C.LOCKED)):
        b = bar(icons, 49, "bilinear", mod, scene)
        big = b.resize((b.width * 3, b.height * 3), Image.NEAREST)
        canvas = Image.new("RGB", (b.width + 20 + big.width, big.height), BG)
        canvas.paste(b, (0, (big.height - b.height) // 2))
        canvas.paste(big, (b.width + 20, 0))
        rows.append(("49 px, tools %s, drawn WITHOUT mipmaps (one bilinear tap per pixel); left 1:1, right 3x" % label,
                     canvas))

    W = max(W, max(im.width for _, im in rows) + 20)
    H = sum(16 + 6 + im.height + 14 for _, im in rows) + 30
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), "ART-010 QB001 adventure quickbar icons, Claude production session. Slot model and assumptions: "
                    "qb001_check.py. Not a Godot capture.", fill=INK, font=font)
    y = 30
    for label, im in rows:
        d.text((10, y), label, fill=INK, font=font)
        y += 22
        sheet.paste(im, (10, y))
        y += im.height + 14
    sheet.save(out, optimize=False)
    print("sheet", sheet.size)


if __name__ == "__main__":
    main()
