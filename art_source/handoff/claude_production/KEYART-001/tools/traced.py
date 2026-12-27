"""Boughs of a pine as the painting shows them. pine_boughs.json holds for every visible bough its middle line and the round ends of its lobes, in pixels of the painting, read by eye.

Every bough becomes one closed fan: a middle finger and a rounded finger for each round end, which meet in grooves. Seen from the camera of the painting each of them lies at
its traced place; how near to the viewer it lies follows from the tier: a bough at the side points sideways and its lobes hang towards the viewer, a bough in front points at the viewer.
The colour of a lobe is measured on the painting at five places along its middle line and looked up in the palette of the tree.
"""
import json
import os
import numpy as np
from PIL import Image, ImageFilter
from clay import F32, Part, lerp, step
from sculpt import Lobe, unit

HERE = os.path.dirname(os.path.abspath(__file__))
TAPER = ([0, 0.35, 0.70, 0.88, 1.0], [0.70, 0.94, 1.10, 1.12, 0.96])
ALONG = np.array([0.08, 0.35, 0.60, 0.82, 1.0])                      # places along a lobe where its colour is measured


def cut(line, n=24):
    """A line of points, divided evenly."""
    p = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, p[:, k]) for k in range(p.shape[1])], 1)


def fuller(boughs):
    """Where the ends of two neighbours lie far apart, a smaller finger is put between them: the painting only hints at it."""
    for b in boughs:
        sp = np.array(b['spine'], float)
        o = sp[0] + (sp[0] - sp[-1]) * 0.35
        a0 = np.arctan2(*(sp[-1] - o)[::-1])
        w0 = b.get('w', 12)
        q = [[*sp[max(len(sp) - 3, 0)], *sp[-1], w0]] + [list(v) for v in b['lobes']]
        q.sort(key=lambda v: (np.arctan2(v[3] - o[1], v[2] - o[0]) - a0 + np.pi) % (2 * np.pi))
        for u, v in zip(q, q[1:]):
            g, w = float(np.hypot(u[2] - v[2], u[3] - v[3])), 0.5 * (u[4] + v[4])
            more = min(int(g / (1.45 * w)), 3) if g > 1.7 * w else 0
            if more:
                for k in range(more):
                    f = (k + 1) / (more + 1)
                    m = lerp(np.array(u[:4], float), np.array(v[:4], float), f)
                    m[2:] = lerp(m[2:], m[:2], 0.10)
                    b['lobes'].append([round(float(e), 1) for e in m] + [round(0.98 * w, 1)])
    return boughs


class Tree:
    def __init__(self, who, eye, eye_at, back):
        """eye: camera of the painting, eye_at: its place in the model, back: matrix from the scene to the model."""
        self.who, self.eye, self.E, self.back = who, eye, np.asarray(eye_at, float), back
        self.D = fuller(json.load(open(os.path.join(HERE, 'pine_boughs.json'))).get(who, dict(boughs=[]))['boughs'])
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

    def bough(self, n, b):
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
        fat = rw * np.interp(us, [0, 0.35, 0.75, 1], [0.70, 0.85, 1.08, 0.96])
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
            # a finger grows out of its bough: it leaves the middle finger further up and runs beside it for a while
            back_ = max(i - 7 - int(off / 7), 0) if not cap else 0
            if back_ < i or off > 5:
                ks = [back_, (back_ + i) // 2] if i - back_ > 3 else [back_]
                at_ = [lerp(sp[k], np.array([x0, y0]), 0.40 if k == back_ else 0.75) for k in ks]
                P = np.concatenate([[self.at(*a_, deep(*sp[k], on=k / 24)) - up * 0.25 * r for a_, k in zip(at_, ks)], P[1:]])
                rad, q = np.r_[[r * 0.80, r * 0.92][:len(ks)], rad[1:]], np.concatenate([at_, q[1:]])
            L = Lobe(P, rad, 0.9)
            L.pix, L.skip = q, float(np.clip(1 - np.hypot(x1 - x0, y1 - y0) / max(np.linalg.norm(np.diff(q, axis=0), axis=1).sum(), 1), 0, 0.7))
            lobes.append(L)
        return self.fan(n, b, lobes, sp, up, unit(mid[-1] * [1, 0, 1]))

    def fan(self, n, b, lobes, sp, up, away, rows=15, ring=14):
        """One closed fan: every finger is a rounded ridge that is as wide as the room between its neighbours, so that they meet in a groove. At the middle finger the grooves run out."""
        t = np.linspace(0, 1, rows) ** 0.92
        axes, rads = [], []
        for k, L in enumerate(lobes):
            q = np.linspace(0, 1, 40)
            c = np.stack([np.interp(q, L.s, L.pts[:, m]) for m in range(3)], 1)
            for _ in range(14):                                       # no corners
                c[1:-1] = 0.25 * c[:-2] + 0.5 * c[1:-1] + 0.25 * c[2:]
            axes.append(np.stack([np.interp(t, q, c[:, m]) for m in range(3)], 1))
            rads.append(np.interp(t, L.s, L.radii))
        under = 1 - step(0.34, 0.84, t)                               # the roots of the fingers lie under the palm
        hand = [0] + [int(np.sign(np.cross(np.r_[sp[min(int(np.argmin(((sp - q[:2]) ** 2).sum(1))) + 2, 24)] - sp[max(int(np.argmin(((sp - q[:2]) ** 2).sum(1))) - 2, 0)], 0], np.r_[q[2] - q[0], q[3] - q[1], 0])[2]) or 1) for q in b['lobes']]
        V, N, T, W, A, O, off = [], [], [], [], [], [], 0
        for k in range(len(lobes)):
            X, r0 = axes[k], rads[k]
            tan = unit(np.gradient(X, axis=0))
            side = unit(np.cross(tan, up))
            out = unit(np.cross(side, tan))
            room = np.full((2, rows), 9.0)                            # half the way to the next finger on either side
            for j in range(len(lobes)):
                if j == k or (k > 0 and j > 0 and hand[j] != hand[k]):
                    continue
                d = axes[j][None] - X[:, None]
                a = (d * side[:, None]).sum(2)
                c = np.linalg.norm(d, axis=2).argmin(1)
                a = a[np.arange(rows), c]
                room[0] = np.where(a > 0, np.minimum(room[0], a / 2), room[0])
                room[1] = np.where(a < 0, np.minimum(room[1], -a / 2), room[1])
            grow = step(0.40, 0.92, t)                                # how far the groove has opened
            far = step(0.60, 0.94, t)                                 # up to the middle the fan is one sheet, towards the ends the fingers stand alone
            wide = [np.clip(1.12 * room[m], lerp(1.25, 0.60, grow) * r0, np.where(room[m] > 8, 1.10, lerp(2.7, 1.10, far)) * r0) for m in (0, 1)]
            for m in (0, 1):
                for _ in range(3):
                    wide[m] = np.convolve(np.r_[wide[m][0], wide[m], wide[m][-1]], [0.25, 0.5, 0.25], 'valid')
                wide[m] = wide[m] * np.sqrt(np.clip(0.10 + t / 0.16, 0, 1))
            # rows along the finger, and its round end
            e = np.sin(np.linspace(0, np.pi / 2, 6)[1:])
            top = np.r_[np.ones(rows), np.clip(1 - e ** 2, 0, 1) ** 0.52]
            top[-1] = 0.04
            idx = np.r_[np.arange(rows), np.full(5, rows - 1)]
            ahead = np.r_[np.zeros(rows), e * 1.05] * r0[-1]
            C = X[idx] + tan[idx] * ahead[:, None] - up * ((0.95 if k else 0.40) * r0 * under)[idx][:, None]
            ph = np.r_[np.linspace(0, np.pi, ring * 2 // 3 + 1), np.linspace(np.pi, 2 * np.pi, ring // 3 + 2)[1:-1]]
            cs, sn = np.cos(ph), np.sin(ph)
            wd = np.where(cs[None] > 0, wide[0][idx][:, None], wide[1][idx][:, None]) * top[:, None]
            hi = np.minimum(r0 * 0.45 + 0.6 * np.maximum(wide[0], wide[1]), 1.25 * r0)[idx][:, None] * top[:, None]
            g = grow[idx][:, None]
            lift = np.where(sn > 0, np.clip(sn, 0, 1) ** 1.1, 0.75 * sn)[None]
            flat = np.where(sn[None] > 0, lerp(np.clip(sn[None], 0, 1) ** 0.6 * 0.95, lift, 0.25 + 0.75 * g), lift)
            P = C[:, None] + side[idx][:, None] * (cs[None] * wd)[..., None] + out[idx][:, None] * (flat * hi)[..., None]
            m, w = P.shape[:2]
            I = np.arange(m * w).reshape(m, w)
            J = np.roll(I, -1, 1)
            tr = np.concatenate([np.stack([I[:-1], J[:-1], I[1:]], 2).reshape(-1, 3), np.stack([J[:-1], J[1:], I[1:]], 2).reshape(-1, 3)])
            P = P.reshape(-1, 3)
            fn = np.cross(P[tr[:, 1]] - P[tr[:, 0]], P[tr[:, 2]] - P[tr[:, 0]])
            nn = np.zeros_like(P)
            for q in range(3):
                np.add.at(nn, tr[:, q], fn)
            nn = unit(nn + 1e-12)
            if ((P - np.repeat(C, w, 0)) * nn).sum() < 0:
                nn, tr = -nn, tr[:, ::-1]
            V.append(P); N.append(nn); T.append(tr + off); W.append(np.full(len(P), k))
            A.append(np.repeat(np.r_[t, np.ones(5)], w))
            crease = (1 - np.clip(sn, 0, 1))[None] * (0.20 + 0.80 * g) * np.where(top[:, None] < 0.9, 0.55, 1.0)
            O.append((1 - crease).reshape(-1))
            off += len(P)
        # the palm: a sheet under the fingers, so that nothing shows between them near the stem
        o = sp[0] + (sp[0] - sp[-1]) * 0.35
        a0 = np.arctan2(*(sp[-1] - o)[::-1])
        ang = [np.arctan2(*(L.pix[-1] - o)[::-1]) for L in lobes]
        order = np.argsort([(a - a0 + np.pi) % (2 * np.pi) for a in ang])
        tt, across = np.linspace(0, 0.94, 8), np.linspace(0, 1, 5)
        for i, j in zip(order, order[1:]):
            q = [np.stack([np.interp(tt, t, axes[m][:, d]) for d in range(3)], 1) for m in (i, j)]
            rr = 0.5 * (np.interp(tt, t, rads[i]) + np.interp(tt, t, rads[j]))
            P = lerp(q[0][:, None], q[1][:, None], across[None, :, None]) + up * (rr * lerp(0.66, -0.70, step(0.42, 0.95, tt)))[:, None, None]
            I = np.arange(40).reshape(8, 5)
            tr = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, :-1]], 2).reshape(-1, 3), np.stack([I[:-1, 1:], I[1:, 1:], I[1:, :-1]], 2).reshape(-1, 3)])
            P = P.reshape(-1, 3)
            fn = np.cross(P[tr[:, 1]] - P[tr[:, 0]], P[tr[:, 2]] - P[tr[:, 0]])
            if (fn @ up).sum() < 0:
                tr = tr[:, ::-1]
            V.append(P); N.append(np.repeat(up[None], 40, 0)); T.append(tr + off); W.append(np.where(np.tile(across, 8) < 0.5, i, j)); A.append(np.repeat(tt, 5))
            O.append(np.repeat(lerp(0.90, 0.30, step(0.42, 0.92, tt)), 5) - 0.24 * np.tile(np.sin(np.pi * across), 8) * np.repeat(step(0.0, 0.3, tt), 5))      # soft furrows
            off += 40
        p = Part(f'{self.who}{n}', None, (0, 0, 0), (1, 1, 1), 0.01, 0, None)
        p.V, p.N, p.T, p.lobe, p.along, p.open = np.concatenate(V).astype(F32), np.concatenate(N), np.concatenate(T), np.concatenate(W), np.concatenate(A), np.concatenate(O)
        p.lobes, p.tier, p.back, p.away = lobes, b['tier'], bool(b.get('back')), away
        return p

    def boughs(self, tag):
        return [self.bough(n, b) for n, b in enumerate(self.D)]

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
            uv[:, 1] *= 1 - 0.58 * step(0.28, 1.0, 1 - p.open)
            N = unit(0.80 * p.N + 0.20 * unit(p.away + [0, 0.55, 0]))
            bunch.add(p.V, N, p.T, np.clip(uv, 0.02, 0.98))


if __name__ == '__main__':                                            # python3 traced.py painting.png : measures the colours of all traced boughs
    import sys
    D = json.load(open(os.path.join(HERE, 'pine_boughs.json')))
    out = {}
    for who in D:
        t = Tree.__new__(Tree)
        t.D = fuller(D[who]['boughs'])
        out[who] = t.measure(sys.argv[1])
    json.dump(out, open(os.path.join(HERE, 'pine_tones.json'), 'w'), separators=(',', ':'))
    print({k: sum(len(r) for r in v) for k, v in out.items()}, 'lobes measured')
