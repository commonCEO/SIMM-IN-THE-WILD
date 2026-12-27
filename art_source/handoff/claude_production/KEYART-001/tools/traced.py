"""Boughs of a pine as the painting shows them. pine_boughs.json holds for every visible bough its middle line and the round ends of its lobes, in pixels of the painting, read by eye.

Every bough becomes one piece of soft clay: a middle lobe, a round lobe for each round end and a sunken skin between neighbours. Seen from the camera of the painting each of them lies at
its traced place; how near to the viewer it lies follows from the tier: a bough at the side points sideways and its lobes hang towards the viewer, a bough in front points at the viewer.
The colour of a lobe is measured on the painting at five places along its middle line and looked up in the palette of the tree.
"""
import json
import os
import numpy as np
from PIL import Image, ImageFilter
from clay import F32, Part, tube, lerp, step
from sculpt import Lobe, melt, pieces, unit

HERE = os.path.dirname(os.path.abspath(__file__))
TAPER = ([0, 0.35, 0.70, 0.88, 1.0], [0.78, 0.92, 1.04, 1.06, 0.98])
ALONG = np.array([0.08, 0.35, 0.60, 0.82, 1.0])                      # places along a lobe where its colour is measured


def cut(line, n=24):
    """A line of points, divided evenly."""
    p = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, p[:, k]) for k in range(p.shape[1])], 1)


class Tree:
    def __init__(self, who, eye, eye_at, back, soft=0.016, cell=0.0085):
        """eye: camera of the painting, eye_at: its place in the model, back: matrix from the scene to the model."""
        self.who, self.eye, self.E, self.back, self.soft, self.cell = who, eye, np.asarray(eye_at, float), back, soft, cell
        self.D = json.load(open(os.path.join(HERE, 'pine_boughs.json'))).get(who, dict(boughs=[]))['boughs']
        self.hv = unit(self.E * [1, 0, 1])                            # level, towards the viewer
        r = np.cross([0, 1, 0], self.hv)
        self.rt = r * np.sign(r @ (back @ eye.R))                     # level, to the right in the painting
        self.reach = {}
        for b in self.D:
            if b['tier'] > 0:
                x = [abs(self.at(q[0], q[1], 0) @ self.rt) for q in [b['spine'][-1]]]
                self.reach[b['tier']] = max(self.reach.get(b['tier'], 0), *x)
        for t in list(self.reach):                                    # a tier of which only a part is seen is as wide as its neighbours let expect
            near = [self.reach[k] for k in (t - 1, t + 1) if k in self.reach]
            if near:
                self.reach[t] = max(self.reach[t], 0.86 * float(np.mean(near)))

    def at(self, px, py, deep):
        """The place in the model that the painting shows at this pixel, deep metres in front of the stem (seen from the viewer)."""
        d = self.back @ (self.eye.F + (px - 1024) / self.eye.s * self.eye.R - (py - 635) / self.eye.s * self.eye.U)
        return self.E + d * ((deep - self.E @ self.hv) / (d @ self.hv))

    def bough(self, n, b, tris):
        sp = cut(b['spine'], 25)
        root, tip = sp[0], sp[-1]
        px = float(np.linalg.norm(self.at(tip[0] + 1, tip[1], 0) - self.at(tip[0], tip[1], 0)))         # one pixel in metres of the model
        cap = b['tier'] == 0
        if cap:
            ends = np.array([q[2] for q in b['lobes']] + [tip[0]])
            R = max(0.5 * (ends.max() - ends.min()) * px, 0.05)
            ca, sa = 1.0, 0.0
        else:
            R = self.reach[b['tier']]
            s = float(np.clip((self.at(*tip, 0) @ self.rt) / (0.97 * R), -0.985, 0.985))
            ca, sa = float(np.sqrt(1 - s * s)), abs(s)
        half = max(np.abs(np.array([q[2] for q in b['lobes']] + [tip[0]]) - tip[0]).max(), 12)
        ymid = lambda x: np.interp(x, *(sp[np.argsort(sp[:, 0])].T)) if sa > 0.5 else None

        def deep(x, y, on=None):
            """How far in front of the stem: on: place along the spine, for the spine itself."""
            u = on if on is not None else np.clip((y - root[1]) / max(tip[1] - root[1], 8), -0.1, 1.12)
            rho = R * lerp(0.05 if cap else 0.30, 1.0, u)
            f = ca * rho * (1 - (0.75 if cap else 0.30) * min(((x - (np.interp(u, np.linspace(0, 1, 25), sp[:, 0]) if on is None else x)) / half) ** 2, 1.1))
            if on is None and sa > 0.05:
                line = np.interp(x, *(sp[np.argsort(sp[:, 0])].T))
                f = (f if ca > 0.3 else ca * R * 0.7) + sa * 0.75 * np.clip((y - line) * px, -0.05, 0.5)
            return float(f)
        us = np.linspace(0, 1, 9)
        mid = np.array([self.at(*cut(sp, 9)[i], deep(*cut(sp, 9)[i], on=u)) for i, u in enumerate(us)])
        rw = 0.5 * b.get('w', 12) * px
        fat = rw * np.interp(us, [0, 0.4, 0.8, 1], [1.25, 1.20, 1.08, 1.0])
        inner = mid[0] * [0.25, 1, 0.25] + [0, 0.10 * R + 0.02, 0]
        lobes = [Lobe(np.concatenate([[inner], mid]) if not cap else mid, np.r_[fat[0], fat] if not cap else fat, 1.0)]
        lobes[0].pix = np.concatenate([[sp[0]], cut(sp, 9)]) if not cap else cut(sp, 9)
        up = unit(self.hv * 0.8 + [0, 0.6, 0])
        for x0, y0, x1, y1, w in b['lobes']:
            i = int(np.argmin(((sp - [x0, y0]) ** 2).sum(1)))
            u0 = i / 24
            off = np.hypot(*(sp[i] - [x0, y0]))
            d0 = deep(*sp[i], on=u0) if off < 14 else deep(x0, y0)
            d1 = deep(x1, y1)
            r = 0.5 * w * px
            t = np.linspace(0, 1, 6)
            q = np.stack([lerp(x0, x1, t), lerp(y0, y1, t)], 1)
            P = np.array([self.at(*q[k], lerp(d0, d1, t[k] ** 0.85)) for k in range(6)])
            P = P + np.outer(4 * t * (1 - t) * 0.10 * np.linalg.norm(P[-1] - P[0]), up)                 # it arches a little
            rad = r * np.interp(t, *TAPER)
            if off > 5:                                               # a finger grows out of its bough: it begins inside the middle lobe, a little nearer to the trunk
                k = max(i - 1 - int(off / 9), 0)
                P, rad, q = np.concatenate([[self.at(*sp[k], deep(*sp[k], on=k / 24)) - up * 0.3 * r], P]), np.r_[r * 1.05, rad], np.concatenate([[sp[k]], q])
            L = Lobe(P, rad, 0.9)
            L.pix, L.skip = q, (L.s[1] if off > 5 else 0.0)
            lobes.append(L)
        # skins between neighbours: sorted by their direction as seen from a place above the root
        o = root + (root - tip) * 0.35
        ang = [np.arctan2(*(L.pix[-1] - o)[::-1]) for L in lobes]
        a0 = np.arctan2(*(tip - o)[::-1])
        order = np.argsort([(a - a0 + np.pi) % (2 * np.pi) for a in ang])
        web = []
        for i, j in zip(order, order[1:]):
            A, C = lobes[i], lobes[j]
            line, rad = [], []
            for u in (0.0, 0.25, 0.48, 0.64, 0.74):
                p = [np.array([np.interp(max(u, 0.35) if k == 0 else u, L.s, L.pts[:, m]) for m in range(3)]) for k, L in ((i, A), (j, C))]
                g = float(np.linalg.norm(p[0] - p[1]))
                rr = 0.5 * (np.interp(u, A.s, A.radii) + np.interp(u, C.s, C.radii))
                line.append((p[0] + p[1]) / 2 - up * rr * lerp(0.05, 0.72, u / 0.74))
                rad.append(max(0.46 * g, 0.62 * rr) if g < 5 * rr else 0.9 * rr)
            web.append((np.array(line), np.array(rad)))
        shapes = [lambda P, q=q: q.far(P) for q in lobes] + [lambda P, w=w: tube(P, *w) for w in web]
        f = melt(shapes, self.soft)
        hi = np.max([q.pts.max(0) + q.radii.max() for q in lobes], 0) + 0.03
        lo = np.min([q.pts.min(0) - q.radii.max() for q in lobes], 0) - 0.03
        p = Part(f'{self.who}{n}', f, lo, hi, self.cell, tris, None)
        p.lobes, p.tier, p.back, p.away = lobes, b['tier'], bool(b.get('back')), unit((mid[-1] * [1, 0, 1]))
        return p

    def boughs(self, tag, per_lobe=190):
        if not self.D:
            return []
        parts = [self.bough(n, b, 260 + per_lobe * len(b['lobes'])) for n, b in enumerate(self.D)]
        src = open(os.path.abspath(__file__)).read().split('# the colours')[0]
        pieces(tag + src + repr((self.D, self.soft, self.cell, per_lobe, np.round(self.E, 5).tolist(), np.round(self.back, 6).tolist())), parts, (0.010, 0.022, 0.040))
        for p in parts:                                               # without the underside and the back, which nobody sees
            see = (p.N @ self.hv > -0.35) | (p.N[:, 1] > -0.1)
            T = p.T[see[p.T].any(1)]
            used = np.unique(T)
            m = np.full(len(p.V), -1)
            m[used] = np.arange(len(used))
            for k in ('V', 'N', 'lobe', 'along', 'near', 'open'):
                setattr(p, k, getattr(p, k)[used])
            p.T = m[T]
        return parts

    # the colours
    def measure(self, painting):
        """Colour of the painting along every lobe, from pictures blurred over about a third of its width."""
        im = Image.open(painting).convert('RGB')
        pics = {s: np.asarray(im.filter(ImageFilter.GaussianBlur(s)), float) for s in (1.2, 2.0)}
        rows = []
        for b in self.D:
            q = [cut(b['spine'], 25)] + [np.array([[x0, y0], [x1, y1]]) for x0, y0, x1, y1, _ in b['lobes']]
            w = [b.get('w', 12)] + [v[4] for v in b['lobes']]
            row = []
            for line, wide in zip(q, w):
                c = cut(line, 25)
                a = pics[2.0 if wide > 11 else 1.2]
                pts = np.stack([np.interp(ALONG, np.linspace(0, 1, 25), c[:, k]) for k in (0, 1)], 1)
                ix = np.clip(pts.round().astype(int), 0, [2047, 1269])
                row.append(np.round(a[ix[:, 1], ix[:, 0]]).astype(int).tolist())
            rows.append(row)
        return rows

    def lay(self, parts, bunch, pal, who):
        """Colours every traced bough and puts it into the bunch."""
        rows = json.load(open(os.path.join(HERE, 'pine_tones.json')))[who]
        look = np.asarray(pal, float)
        look = look / 255 if look.max() > 1.5 else look
        nv, nu = look.shape[:2]
        us = np.linspace(0, nu - 1, 17).astype(int)
        cand = look[:, us].reshape(-1, 3) * 255 + 3
        grey = np.array([0.30, 0.59, 0.11])
        key = np.stack([np.log(cand @ grey), np.log(cand[:, 0] / cand[:, 1]), 0.6 * np.log(cand[:, 2] / cand[:, 1])], 1)
        for p, row in zip(parts, rows):
            tone = []
            for line in row:
                c = np.array(line, float) + 3
                k = np.stack([np.log(c @ grey), np.log(c[:, 0] / c[:, 1]), 0.6 * np.log(c[:, 2] / c[:, 1])], 1)
                j = ((key[None] - k[:, None]) ** 2 * [1.6, 1, 1]).sum(2).argmin(1)
                tone.append(np.stack([us[j % 17] / (nu - 1), (j // 17) / (nv - 1)], 1))
            uv = np.zeros((len(p.V), 2))
            for i, (L, t) in enumerate(zip(p.lobes, tone)):
                m = p.lobe == i
                a = p.along[m]
                skip = L.s[1] if i == 0 and p.tier > 0 else getattr(L, 'skip', 0.0)         # the first piece of a lobe lies inside the bough or the tree
                a = np.clip((a - skip) / (1 - skip), 0, 1)
                uv[m] = np.stack([np.interp(a, ALONG, t[:, k]) for k in (0, 1)], 1)
            uv[:, 1] *= 1 - 0.62 * np.clip((1 - p.open) * 1.15, 0, 1) ** 1.1
            uv[:, 1] *= 1 - 0.45 * step(0.1, -0.75, p.N[:, 1])
            N = unit(0.74 * p.N + 0.26 * unit(p.away + [0, 0.55, 0]))
            bunch.add(p.V, N, p.T, np.clip(uv, 0.02, 0.98))


if __name__ == '__main__':                                            # python3 traced.py painting.png : measures the colours of all traced boughs
    import sys
    D = json.load(open(os.path.join(HERE, 'pine_boughs.json')))
    out = {}
    for who in D:
        t = Tree.__new__(Tree)
        t.D = D[who]['boughs']
        out[who] = t.measure(sys.argv[1])
    json.dump(out, open(os.path.join(HERE, 'pine_tones.json'), 'w'), separators=(',', ':'))
    print({k: sum(len(r) for r in v) for k, v in out.items()}, 'lobes measured')
