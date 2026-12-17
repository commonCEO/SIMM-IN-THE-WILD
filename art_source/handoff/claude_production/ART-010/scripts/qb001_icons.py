"""ART-010 QB001: six adventure quickbar icons as passive SVG sources.

Usage: python3 qb001_icons.py <packet dir>

Writes <packet dir>/source/{hand,axe,pickaxe,bow,torch,rod}.svg and <packet dir>/source/qb001_fit.json.

Every icon is drawn as filled polygons only (no strokes, filters, clip paths, text, images or links), so the SVG is
a plain list of shapes. Each part is drawn twice: first grown by the contour width in the contour colour, then in
its own colours, so the outline is a thin dark band round the union of the parts in a group. Broad planes of
lighter and darker paint sit inside the parts; the light comes from the top left.

The icon is designed in a free frame, then scaled and moved so that its longest alpha extent is 226 of 256 px
(15 px margin each side, inside Codex's 4 to 8 %) and its alpha-weighted centroid sits as close to the centre as
the margin limits allow. The fit is measured on a 4x supersampled PIL raster of the same polygons. Pure Python,
deterministic; no randomness.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

SIZE = 256
EXTENT = 226.0          # longest alpha extent after the fit, px of 256
MARGIN_MIN = 10.0       # declared margin limits, px of 256
MARGIN_MAX = 20.0
SS = 4                  # supersampling for the fit raster

# ---------------------------------------------------------------- palette (sRGB hex)
CONTOUR = "#4b3322"      # warm dark brown, luma about 57
CONTOUR_SOFT = "#6c4a2c"  # hand contour
WOOD = {"base": "#e8b068", "hi": "#f9d596", "lo": "#c4864a", "deep": "#93592d"}
WOOD_DARK = {"base": "#c98a4b", "hi": "#e9b673", "lo": "#9c6533"}
STEEL = {"base": "#c8d3d1", "hi": "#eef5f1", "lo": "#95a4a7", "deep": "#7b8b90", "edge": "#f8fbf6"}
CREAM = {"base": "#f6dfa8", "hi": "#fff3d2", "lo": "#e2bb7c", "deep": "#c99a5c", "line": "#a5764a"}
CLOTH = {"base": "#d9b67f", "hi": "#efd3a2", "lo": "#a97f4e"}
FLAME = {"outer": "#f0952c", "mid": "#ffbe45", "inner": "#ffe27a", "core": "#fff4c2", "line": "#7a3512"}
STRING = {"base": "#f3e8cb", "line": "#5a3f2a"}
LINE = {"base": "#d3dcd5"}


CONTOUR_W = 4.0          # contour width, px of 256 after the fit (0.77 px at 49 px)
LIGHT_MIX = ("#fffbe8", 0.22)   # top left end of each base colour's light gradient
DARK_MIX = ("#3a2614", 0.11)    # bottom right end


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(h, other, f):
    a, b = hexrgb(h), hexrgb(other)
    return "#%02x%02x%02x" % tuple(int(round(a[i] + (b[i] - a[i]) * f)) for i in range(3))


# ---------------------------------------------------------------- geometry helpers
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def norm(a):
    d = math.hypot(a[0], a[1]) or 1.0
    return (a[0] / d, a[1] / d)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def cubic(p0, p1, p2, p3, n=48):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
                    u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]))
    return out


def quad(p0, p1, p2, n=48):
    return cubic(p0, lerp(p0, p1, 2 / 3), lerp(p2, p1, 2 / 3), p2, n)


def line(p0, p1, n=24):
    return [lerp(p0, p1, i / n) for i in range(n + 1)]


def chain(*parts):
    out = []
    for p in parts:
        out.extend(p if not out else p[1:])
    return out


def resample(pts, step=2.0):
    """Even spacing along a polyline."""
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    total = cum[-1]
    n = max(2, int(math.ceil(total / step)))
    out, j = [], 0
    for k in range(n + 1):
        s = total * k / n
        while j < len(cum) - 2 and cum[j + 1] < s:
            j += 1
        seg = cum[j + 1] - cum[j] or 1.0
        out.append(lerp(pts[j], pts[j + 1], (s - cum[j]) / seg))
    return out


def tangents(pts):
    out = []
    for i in range(len(pts)):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        out.append(norm(sub(b, a)))
    return out


def ribbon(center, w0, w1=None, grow=0.0, caps=True, wfun=None, offset=0.0):
    """Closed outline of a band of width w0 to w1 (or wfun(t)) along a centreline, grown by `grow` on each side,
    its middle moved by `offset` along the left normal (left of the direction of travel, screen coordinates)."""
    pts = resample(center, 1.5)
    tans = tangents(pts)
    n = len(pts)
    left, right, halves = [], [], []
    for i, (p, t) in enumerate(zip(pts, tans)):
        f = i / (n - 1)
        w = wfun(f) if wfun else (w0 + ((w1 if w1 is not None else w0) - w0) * f)
        h = w / 2 + grow
        nl = (t[1], -t[0])
        c = add(p, mul(nl, offset))
        left.append(add(c, mul(nl, h)))
        right.append(add(c, mul(nl, -h)))
        halves.append(h)
    out = list(left)
    if caps:
        out += arc_cap(pts[-1], tans[-1], halves[-1], offset)
    out += list(reversed(right))
    if caps:
        out += arc_cap(pts[0], mul(tans[0], -1), halves[0], -offset)
    return out


def arc_cap(p, t, h, offset):
    nl = (t[1], -t[0])
    c = add(p, mul(nl, offset))
    a0 = math.atan2(nl[1], nl[0])
    out = []
    for k in range(1, 12):
        a = a0 + math.pi * k / 12
        out.append((c[0] + h * math.cos(a), c[1] + h * math.sin(a)))
    return out


def ellipse(c, rx, ry, rot=0.0, grow=0.0, n=72):
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x, y = (rx + grow) * math.cos(a), (ry + grow) * math.sin(a)
        out.append((c[0] + x * cr - y * sr, c[1] + x * sr + y * cr))
    return out


def grow_poly(pts, g):
    """Offset a closed polygon outwards by g along vertex normals (shapes here are near convex locally)."""
    if g == 0:
        return list(pts)
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    out = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        t1, t2 = norm(sub(b, a)), norm(sub(c, b))
        n1 = (t1[1] * sgn, -t1[0] * sgn)
        n2 = (t2[1] * sgn, -t2[0] * sgn)
        m = norm(add(n1, n2))
        cosh = max(0.35, m[0] * n1[0] + m[1] * n1[1])
        out.append(add(b, mul(m, g / cosh)))
    return out


def smooth_closed(ctrl, n=10):
    """Closed Catmull-Rom curve through control points."""
    out = []
    m = len(ctrl)
    for i in range(m):
        p0, p1, p2, p3 = ctrl[i - 1], ctrl[i], ctrl[(i + 1) % m], ctrl[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append((0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                               + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                        0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                               + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)))
    return out


# ---------------------------------------------------------------- scene model
class Icon:
    """Groups of parts. Each part: dict(shape=callable(grow) -> polygon, fill=..., opacity=..., contour=bool).
    A group draws the contour polygons of its contour parts first, then every part in order."""

    def __init__(self, name):
        self.name = name
        self.groups = []
        self.gradients = {}

    def group(self, label, contour=CONTOUR, width=CONTOUR_W):
        g = {"label": label, "contour": contour, "width": width, "parts": []}
        self.groups.append(g)
        return g

    def lingrad(self, gid, p0, p1, stops):
        self.gradients[gid] = ("linear", p0, p1, stops)
        return "url(#%s)" % gid


def part(g, label, shape, fill, opacity=1.0, contour=True):
    g["parts"].append({"label": label, "shape": shape, "fill": fill, "opacity": opacity, "contour": contour})


# ---------------------------------------------------------------- the six icons
def icon_hand(ic):
    palm = lambda gr=0.0: grow_poly(smooth_closed([
        (98, 238), (83, 226), (76, 196), (75, 162), (78, 128), (88, 112), (128, 106), (164, 114), (172, 134),
        (174, 166), (170, 204), (156, 232), (128, 243)], 8), gr)
    fingers = {
        "pinky": ((90, 138), (82, 80), 11.0),
        "ring": ((109, 126), (104, 45), 12.0),
        "middle": ((130, 122), (130, 28), 12.5),
        "index": ((151, 128), (155, 48), 12.0),
    }
    thumb = ((160, 194), (199, 146), 13.0)
    g = ic.group("hand", CONTOUR_SOFT)
    cap = lambda a, b, r: (lambda gr=0.0: ribbon(line(a, b), 2 * r, 2 * r * 0.96, grow=gr))
    for k, (a, b, r) in fingers.items():
        part(g, k, cap(a, b, r), CREAM["base"])
    part(g, "thumb", cap(*thumb), CREAM["base"])
    part(g, "thumb_root", lambda gr=0.0: ellipse((160, 188), 17, 28, -30, grow=gr), CREAM["base"])
    part(g, "palm", palm, CREAM["base"])
    # shadow planes: right side of each finger and of the palm, crease under the thumb
    for k, (a, b, r) in fingers.items():
        part(g, k + "_shadow", lambda gr=0.0, a=a, b=b, r=r: ribbon(line(add(a, (0, -2)), b), r * 0.75, r * 0.7,
                                                                       offset=-r * 0.62), CREAM["lo"], 0.85, False)
        part(g, k + "_light", lambda gr=0.0, a=a, b=b, r=r: ribbon(line(add(a, (0, -6)), add(b, (0, 3))), r * 0.55,
                                                                      r * 0.5, offset=r * 0.42), CREAM["hi"], 0.9, False)
    part(g, "palm_shadow", lambda gr=0.0: smooth_closed([(168, 196), (162, 220), (146, 236), (124, 241),
                                                           (136, 224), (148, 206)], 8),
         CREAM["lo"], 0.85, False)
    part(g, "palm_light", lambda gr=0.0: smooth_closed([(86, 140), (100, 128), (122, 126), (112, 146), (96, 176),
                                                          (86, 206), (81, 180)], 8), CREAM["hi"], 0.85, False)
    part(g, "thumb_shadow", lambda gr=0.0: ribbon(line((166, 200), (197, 154)), 8, 6, offset=-6), CREAM["lo"], 0.9,
         False)
    part(g, "thumb_light", lambda gr=0.0: ribbon(line((166, 184), (195, 145)), 5, 4, offset=4.5), CREAM["hi"], 0.9,
         False)
    part(g, "thumb_crease", lambda gr=0.0: ribbon(quad((146, 216), (154, 196), (150, 172)), 4.0, 2.5),
         CREAM["line"], 0.8, False)
    for a, b in (((94, 118), (97, 94)), ((116, 110), (119, 76)), ((140, 110), (142, 78))):
        part(g, "gap", lambda gr=0.0, a=a, b=b: ribbon(line(a, b), 2.5, 4.0), CREAM["line"], 0.9, False)


def handle_parts(ic, g, butt, c1, c2, top, w_butt, w_top, knob):
    ctr = cubic(butt, c1, c2, top)
    part(g, "handle", lambda gr=0.0: ribbon(ctr, w_butt, w_top, grow=gr), WOOD["base"])
    if knob:
        part(g, "knob", lambda gr=0.0: ellipse(butt, knob, knob * 0.92, 0, grow=gr), WOOD["base"])
    part(g, "handle_shadow", lambda gr=0.0: ribbon(ctr[6:], w_butt * 0.42, w_top * 0.42, offset=-w_top * 0.3),
         WOOD["lo"], 0.95, False)
    part(g, "handle_light", lambda gr=0.0: ribbon(ctr[4:-3], w_butt * 0.3, w_top * 0.3, offset=w_top * 0.26),
         WOOD["hi"], 0.95, False)
    if knob:
        part(g, "knob_shadow", lambda gr=0.0: ellipse(add(butt, (2.5, 2.5)), knob * 0.62, knob * 0.55, 0),
             WOOD["lo"], 0.9, False)
        part(g, "knob_light", lambda gr=0.0: ellipse(add(butt, (-3.5, -3.5)), knob * 0.38, knob * 0.32, -30),
             WOOD["hi"], 0.9, False)
    return ctr


def icon_axe(ic):
    g = ic.group("handle")
    butt, top = (62, 232), (168, 70)
    handle_parts(ic, g, butt, (86, 204), (140, 112), top, 22, 21, 14)
    u = norm(sub(top, (140, 112)))
    n = (u[1], -u[0])  # towards the upper left: the blade faces the light
    H = sub(top, mul(u, 12))
    P = lambda s, t: add(H, add(mul(u, s), mul(n, t)))
    edge = quad(P(38, 50), P(2, 72), P(-46, 50), 24)
    head = [P(-18, -30), P(18, -30), P(21, 0), P(29, 28)] + edge + [P(-33, 30), P(-21, 0)]
    h = ic.group("head")
    part(h, "head", lambda gr=0.0: grow_poly(smooth_closed(head, 3), gr), STEEL["base"])
    bevel = quad(P(30, 38), P(2, 56), P(-37, 38), 24)
    part(h, "bevel", lambda gr=0.0: smooth_closed(edge + list(reversed(bevel)), 1), STEEL["edge"], 0.95, False)
    part(h, "poll", lambda gr=0.0: smooth_closed([P(-17, -27), P(16, -27), P(18, -8), P(-18, -8)], 3),
         STEEL["lo"], 0.95, False)
    part(h, "face_shadow", lambda gr=0.0: smooth_closed([P(19, -6), P(26, 24), P(31, 37), P(4, 33), P(4, 0)], 3),
         STEEL["lo"], 0.75, False)
    part(h, "face_light", lambda gr=0.0: smooth_closed([P(-19, -4), P(-6, -4), P(-8, 30), P(-30, 34), P(-27, 20)],
                                                      3), STEEL["hi"], 0.9, False)


def icon_pickaxe(ic):
    g = ic.group("handle")
    butt, top = (52, 238), (176, 84)
    u = norm(sub(top, (150, 116)))
    # the handle stops 8 px short of the head's centre line, so its end stays inside the head
    handle_parts(ic, g, butt, (80, 204), (150, 116), sub(top, mul(u, 8)), 27, 23, 19)
    n = (-u[1], u[0])
    H = add(top, mul(u, 5))
    P = lambda s, t: add(H, add(mul(u, s), mul(n, t)))
    ctr = quad(P(-52, -86), P(32, 0), P(-52, 86), 60)
    prof = lambda f: 9.0 + 12.0 * math.sin(math.pi * f) ** 0.8
    h = ic.group("head")
    part(h, "collar", lambda gr=0.0: grow_poly(smooth_closed([P(-24, -16), P(-4, -16), P(-4, 16), P(-24, 16)], 2), gr),
         STEEL["lo"])
    part(h, "head", lambda gr=0.0: ribbon(ctr, 0, wfun=prof, grow=gr), STEEL["base"])
    # light on the upper (top left) face of the arc, shadow on its underside
    # the ribbon's left normal is +u here (towards the head's upper face, which faces the light)
    part(h, "head_hi", lambda gr=0.0: ribbon(ctr[3:-3], 0, wfun=lambda f: 2.5 + 6.5 * math.sin(math.pi * f) ** 0.8,
                                             offset=4.0), STEEL["hi"], 0.95, False)
    part(h, "head_lo", lambda gr=0.0: ribbon(ctr[6:-6], 0, wfun=lambda f: 2.0 + 6.0 * math.sin(math.pi * f) ** 0.8,
                                             offset=-6.5), STEEL["lo"], 0.9, False)


def icon_bow(ic):
    d = norm((1.0, -1.0))
    p = (-d[1], d[0])  # towards the lower right... (0.707, 0.707)
    G = (150, 106)
    P = lambda a, b: add(G, add(mul(d, a), mul(p, b)))
    tip1, tip2 = P(-40, -104), P(-40, 104)
    N = P(-112, 0)
    s = ic.group("string", STRING["line"], 2.2)
    part(s, "string1", lambda gr=0.0: ribbon(line(tip1, N), 6.5, 6.5, grow=gr), STRING["base"])
    part(s, "string2", lambda gr=0.0: ribbon(line(N, tip2), 6.5, 6.5, grow=gr), STRING["base"])
    b = ic.group("bow")
    limb = chain(cubic(tip1, P(-6, -88), P(14, -40), P(14, 0), 32), cubic(P(14, 0), P(14, 40), P(-6, 88), tip2, 32))
    prof = lambda f: 12.5 + 9.0 * (1 - abs(2 * f - 1)) ** 1.5
    limb_fill = ic.lingrad("limb", tip1, tip2, [(0, WOOD["hi"], 1), (0.45, WOOD["base"], 1),
                                                (1, mix(WOOD["base"], WOOD["lo"], 0.6), 1)])
    part(b, "limb", lambda gr=0.0: ribbon(limb, 0, wfun=prof, grow=gr), limb_fill)
    part(b, "tip1", lambda gr=0.0: ellipse(tip1, 7.5, 7.5, 0, grow=gr), WOOD["base"])
    part(b, "tip2", lambda gr=0.0: ellipse(tip2, 7.5, 7.5, 0, grow=gr), WOOD["base"])
    part(b, "limb_light", lambda gr=0.0: ribbon(limb[6:-6], 0, wfun=lambda f: 3.0 + 3.0 * (1 - abs(2 * f - 1)),
                                                offset=3.6), WOOD["hi"], 0.95, False)
    part(b, "limb_shadow", lambda gr=0.0: ribbon(limb[6:-6], 0, wfun=lambda f: 3.0 + 3.5 * (1 - abs(2 * f - 1)),
                                                 offset=-4.0), WOOD["lo"], 0.9, False)
    part(b, "grip", lambda gr=0.0: ribbon(line(P(10, -15), P(10, 15)), 24, 24, grow=gr, caps=False), WOOD["deep"])
    part(b, "grip_light", lambda gr=0.0: ribbon(line(P(14, -13), P(14, 13)), 6, 6, caps=False), WOOD["lo"], 0.9,
         False)
    a = ic.group("arrow", CONTOUR, 2.6)
    shaft = line(add(N, mul(d, -6)), P(70, 0))
    part(a, "shaft", lambda gr=0.0: ribbon(shaft, 9.5, 9.5, grow=gr), WOOD["hi"])
    part(a, "shaft_shadow", lambda gr=0.0: ribbon(shaft[2:], 3.5, 3.5, offset=-2.6), WOOD["base"], 0.95, False)
    head = [P(66, -15), P(104, 0), P(66, 15), P(72, 0)]
    part(a, "arrowhead", lambda gr=0.0: grow_poly(smooth_closed(head, 4), gr), STEEL["base"])
    part(a, "arrowhead_light", lambda gr=0.0: smooth_closed([P(70, -11), P(98, -1), P(74, -1)], 3), STEEL["hi"],
         0.95, False)
    f = ic.group("fletching", CONTOUR, 2.6)
    for side in (-1, 1):
        vane = [add(N, mul(d, 4)), add(N, mul(d, 10)), add(add(N, mul(d, 40)), mul(p, 2.5 * side)),
                add(add(N, mul(d, 26)), mul(p, 17 * side)), add(add(N, mul(d, -4)), mul(p, 17 * side))]
        part(f, "vane%d" % side, lambda gr=0.0, v=vane: grow_poly(smooth_closed(v, 4), gr), STRING["base"])
        inner = [add(add(N, mul(d, 8)), mul(p, 3 * side)), add(add(N, mul(d, 30)), mul(p, 4 * side)),
                 add(add(N, mul(d, 20)), mul(p, 12 * side)), add(add(N, mul(d, 2)), mul(p, 12 * side))]
        part(f, "vane%d_plane" % side, lambda gr=0.0, v=inner: smooth_closed(v, 4),
             CREAM["lo"] if side > 0 else CREAM["hi"], 0.85, False)


def icon_torch(ic):
    B, T = (104, 240), (136, 150)
    u = norm(sub(T, B))
    n = (-u[1], u[0])
    g = ic.group("stick")
    stick = line(B, T)
    part(g, "stick", lambda gr=0.0: ribbon(stick, 19, 23, grow=gr), WOOD_DARK["base"])
    part(g, "stick_light", lambda gr=0.0: ribbon(stick[2:-2], 5, 6, offset=5.0), WOOD_DARK["hi"], 0.95, False)
    part(g, "stick_shadow", lambda gr=0.0: ribbon(stick[3:-2], 5, 6.5, offset=-5.5), WOOD_DARK["lo"], 0.95, False)
    Q = lambda s, t: add(T, add(mul(u, s), mul(n, t)))
    w = ic.group("wrap")
    wrap = [Q(-36, -16), Q(-36, 16), Q(-16, 24), Q(8, 25), Q(14, 18), Q(14, -18), Q(8, -25), Q(-16, -24)]
    part(w, "wrap", lambda gr=0.0: grow_poly(smooth_closed(wrap, 6), gr), CLOTH["base"])
    part(w, "band_line", lambda gr=0.0: ribbon(quad(Q(-19, -22), Q(-8, 0), Q(-15, 23)), 4.2, 4.2), CLOTH["lo"],
         0.95, False)
    part(w, "wrap_light", lambda gr=0.0: smooth_closed([Q(-30, 12), Q(-6, 20), Q(6, 18), Q(4, 8), Q(-24, 6)], 4),
         CLOTH["hi"], 0.9, False)
    part(w, "wrap_shadow", lambda gr=0.0: smooth_closed([Q(-32, -10), Q(-4, -20), Q(8, -20), Q(6, -10),
                                                         Q(-26, -4)], 4), CLOTH["lo"], 0.85, False)
    f = ic.group("flame", FLAME["line"], 3.6)
    base = Q(10, 0)
    FS = (1.3, 1.12)  # flame scale across and up
    fa = lambda b, o: add(b, (o[0] * FS[0], o[1] * FS[1]))
    fl = [fa(base, (-30, 4)), fa(base, (-38, -26)), fa(base, (-30, -58)), fa(base, (-34, -78)),
          fa(base, (-20, -64)), fa(base, (-10, -100)), fa(base, (-2, -128)), fa(base, (8, -98)),
          fa(base, (22, -70)), fa(base, (30, -86)), fa(base, (36, -52)), fa(base, (34, -14)),
          fa(base, (22, 8)), fa(base, (-4, 14))]
    part(f, "flame", lambda gr=0.0: grow_poly(smooth_closed(fl, 6), gr), FLAME["outer"])
    mid = [fa(base, (-22, 0)), fa(base, (-26, -30)), fa(base, (-14, -58)), fa(base, (-4, -90)),
           fa(base, (6, -66)), fa(base, (20, -44)), fa(base, (24, -14)), fa(base, (12, 4))]
    part(f, "flame_mid", lambda gr=0.0: smooth_closed(mid, 6), FLAME["mid"], 1.0, False)
    inner = [fa(base, (-12, -4)), fa(base, (-14, -28)), fa(base, (-4, -54)), fa(base, (8, -32)),
             fa(base, (12, -10)), fa(base, (2, 0))]
    part(f, "flame_inner", lambda gr=0.0: smooth_closed(inner, 6), FLAME["inner"], 1.0, False)
    core = [fa(base, (-6, -8)), fa(base, (-7, -24)), fa(base, (0, -36)), fa(base, (5, -22)), fa(base, (3, -8))]
    part(f, "flame_core", lambda gr=0.0: smooth_closed(core, 6), FLAME["core"], 1.0, False)


def icon_rod(ic):
    B, T = (52, 236), (206, 36)
    ctr = cubic(B, (98, 150), (148, 46), T, 64)
    g = ic.group("line", CONTOUR, 1.6)
    H0 = (212, 168)
    # the line is a light stroke with no dark contour, wide enough to survive at 40 px
    part(g, "line", lambda gr=0.0: ribbon(line(add(T, (3, 1)), H0), 8.0, 8.0, grow=gr), LINE["base"], 1.0, False)
    r = ic.group("rod")
    rod_wood = mix(WOOD["base"], WOOD["hi"], 0.35)
    part(r, "rod", lambda gr=0.0: ribbon(ctr, 22, 14, grow=gr), rod_wood)
    part(r, "tip", lambda gr=0.0: ellipse(add(T, (2, 0.5)), 7.5, 7.5, 0, grow=gr), rod_wood)
    part(r, "rod_light", lambda gr=0.0: ribbon(ctr[3:-6], 13.0, 7.5, offset=3.0), WOOD["hi"], 0.95, False)
    part(r, "rod_shadow", lambda gr=0.0: ribbon(ctr[6:-6], 4.0, 2.5, offset=-7.0), WOOD["lo"], 0.9, False)
    grip = ctr[0:16]
    part(r, "grip", lambda gr=0.0: ribbon(grip, 28, 26, grow=gr), WOOD["base"])
    part(r, "grip_light", lambda gr=0.0: ribbon(grip[1:-1], 12, 11, offset=5.0), WOOD["hi"], 0.95, False)
    part(r, "grip_shadow", lambda gr=0.0: ribbon(grip[1:-1], 8, 7, offset=-8.0), WOOD["lo"], 0.95, False)
    part(r, "grip_end", lambda gr=0.0: ribbon(ctr[15:19], 30, 30, grow=gr, caps=False), WOOD["lo"])
    k = ic.group("hook", CONTOUR, 2.4)
    hook = chain(line(H0, (212, 206), 16), cubic((212, 206), (212, 226), (186, 228), (184, 206), 24))
    part(k, "eye", lambda gr=0.0: ellipse(H0, 6.0, 6.0, 0, grow=gr), STEEL["base"])
    part(k, "hook", lambda gr=0.0: ribbon(hook, 8.0, 8.0, grow=gr), STEEL["base"])
    part(k, "barb", lambda gr=0.0: grow_poly([(181, 208), (186, 192), (192, 208)], gr), STEEL["base"])
    part(k, "hook_light", lambda gr=0.0: ribbon(hook[2:-4], 2.6, 2.6, offset=-2.0), STEEL["hi"], 0.95, False)
    part(k, "hook_shadow", lambda gr=0.0: ribbon(hook[2:-4], 3.0, 3.0, offset=2.5), STEEL["lo"], 0.9, False)


ICONS = [("hand", icon_hand), ("axe", icon_axe), ("pickaxe", icon_pickaxe), ("bow", icon_bow),
         ("torch", icon_torch), ("rod", icon_rod)]


# ---------------------------------------------------------------- fit and output
def polys(ic, scale, lit=None):
    """[(polygon, fill, opacity, label)] in draw order, contour widths divided by scale. With lit=(p0, p1), every
    plain colour of a contoured part becomes a gradient from top left (lighter) to bottom right (darker)."""
    out = []
    for g in ic.groups:
        cw = g["width"] / scale
        for p in g["parts"]:
            if p["contour"]:
                out.append((p["shape"](cw), g["contour"], 1.0, g["label"] + "/" + p["label"] + "/contour"))
        for p in g["parts"]:
            if p["opacity"] > 0:
                fill = p["fill"]
                if lit and p["contour"] and fill.startswith("#"):
                    fill = ic.lingrad("lit_" + fill[1:], lit[0], lit[1],
                                      [(0, mix(fill, *LIGHT_MIX), 1), (0.5, fill, 1), (1, mix(fill, *DARK_MIX), 1)])
                out.append((p["shape"](0.0), fill, p["opacity"], g["label"] + "/" + p["label"]))
    return out


def alpha_mask(items, xf):
    im = Image.new("L", (SIZE * SS, SIZE * SS), 0)
    dr = ImageDraw.Draw(im)
    for pts, fill, op, _ in items:
        if op >= 0.999:
            dr.polygon([((xf[0] * x + xf[1]) * SS, (xf[0] * y + xf[2]) * SS) for x, y in pts], fill=255)
    return im


def fit(ic):
    scale, xf = 1.0, (1.0, 0.0, 0.0)
    for _ in range(4):
        items = polys(ic, scale)
        lit_box = None
        xs = [x for pts, _, op, _ in items if op >= 0.999 for x, _y in pts]
        ys = [y for pts, _, op, _ in items if op >= 0.999 for _x, y in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        scale = EXTENT / max(w, h)
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        xf = (scale, SIZE / 2 - scale * cx, SIZE / 2 - scale * cy)
        lit_box = ((min(xs), min(ys)), (max(xs), max(ys)))
    items = polys(ic, scale, lit_box)
    # move the alpha centroid towards the centre within the margin limits
    m = alpha_mask(items, xf)
    px = m.load()
    W = SIZE * SS
    sx = sy = tot = 0
    x0, y0, x1, y1 = m.getbbox()
    for yy in range(0, W, 2):
        for xx in range(x0, x1, 2):
            v = px[xx, yy]
            if v:
                sx += v * xx
                sy += v * yy
                tot += v
    cxp, cyp = sx / tot / SS, sy / tot / SS
    bx0, by0, bx1, by1 = x0 / SS, y0 / SS, x1 / SS, y1 / SS
    dx = max(MARGIN_MIN + 1 - bx0, min(SIZE - MARGIN_MIN - 1 - bx1, SIZE / 2 - cxp))
    dy = max(MARGIN_MIN + 1 - by0, min(SIZE - MARGIN_MIN - 1 - by1, SIZE / 2 - cyp))
    # keep the longest axis margins inside 10 to 20 px
    if (bx1 - bx0) >= (by1 - by0):
        dx = max(MARGIN_MIN + 1 - bx0, min(MARGIN_MAX - 1 - bx0, dx))
    else:
        dy = max(MARGIN_MIN + 1 - by0, min(MARGIN_MAX - 1 - by0, dy))
    xf = (xf[0], xf[1] + dx, xf[2] + dy)
    return items, xf, {"scale": round(scale, 6), "dx": round(dx, 3), "dy": round(dy, 3),
                       "centroid_before_shift": [round(cxp, 2), round(cyp, 2)]}


def fmt(v):
    s = "%.2f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def svg_for(ic, items, xf):
    T = lambda pt: (xf[0] * pt[0] + xf[1], xf[0] * pt[1] + xf[2])
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">']
    if ic.gradients:
        lines.append("<defs>")
        for gid, (kind, p0, p1, stops) in sorted(ic.gradients.items()):
            a, b = T(p0), T(p1)
            lines.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">'
                         % (gid, fmt(a[0]), fmt(a[1]), fmt(b[0]), fmt(b[1])))
            for off, col, op in stops:
                lines.append('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (fmt(off), col, fmt(op)))
            lines.append("</linearGradient>")
        lines.append("</defs>")
    cur = None
    for pts, fill, op, label in items:
        grp = label.split("/")[0]
        if grp != cur:
            if cur is not None:
                lines.append("</g>")
            lines.append('<g id="%s">' % grp)
            cur = grp
        q = [T(pt) for pt in pts]
        d = "M" + " L".join("%s %s" % (fmt(x), fmt(y)) for x, y in q) + " Z"
        attr = ' fill-opacity="%s"' % fmt(op) if op < 0.999 else ""
        lines.append('<path id="%s" d="%s" fill="%s"%s/>' % (label.replace("/", "-"), d, fill, attr))
    lines.append("</g>")
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main():
    out = sys.argv[1]
    src = os.path.join(out, "source")
    os.makedirs(src, exist_ok=True)
    fits = {}
    for name, fn in ICONS:
        ic = Icon(name)
        fn(ic)
        items, xf, info = fit(ic)
        with open(os.path.join(src, name + ".svg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg_for(ic, items, xf))
        fits[name] = info
    with open(os.path.join(src, "qb001_fit.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"extent_px": EXTENT, "margin_limits_px": [MARGIN_MIN, MARGIN_MAX], "icons": fits}, fh, indent=1)
        fh.write("\n")
    print("wrote", ", ".join(n for n, _ in ICONS))


if __name__ == "__main__":
    main()
