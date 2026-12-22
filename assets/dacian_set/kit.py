# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Reusable architectural components for the Dacian building set (runs inside Blender's Python; only mathutils is needed).
Everything is mapped to the shared trim sheet, so one texture set serves every building.
Axes: Z up, front faces -Y, 1 unit = 1 game metre, origin at ground centre. Buildings continue 2.5 m below ground for slopes.
"""
import json, math, pathlib, random
from mathutils import Vector as V
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE / "trim_layout.json").read_text()); N = L["size"]; MPU = L["metres_per_u"]; B = L["bands"]
UP = V((0, 0, 1)); DEEP = -2.5


def v2(p): return V((p[0], p[1], 0))
def v3(p): return V((*p, 0)) if len(p) == 2 else V(p)


class Kit:
    def __init__(self, seed): self.R = random.Random(seed); self.verts, self.faces, self.uvs, self.smooth, self.props = [], [], [], [], {}

    # ---- primitives
    def face(self, pts, uv, out=None, sm=False, idx=None):
        """The game clamps model textures at u = 0 and 1 (ObjectEntry.cpp), so a strip may not repeat: shift it into range, or cut faces longer than the sheet."""
        us = [t[0] for t in uv]; a, b = min(us), max(us); w = b - a
        if w > 1.0005:
            k = math.ceil(w - 5e-4); P = [V(p) for p in (pts if idx is None else [self.verts[i] for i in idx])]
            for j in range(k):
                lo, hi = a + w * j / k, a + w * (j + 1) / k; poly = list(zip(P, uv))
                for lim, sg in ((lo, 1), (hi, -1)):
                    o = []
                    for (p0, t0), (p1, t1) in zip(poly, poly[1:] + poly[:1]):
                        d0, d1 = sg * (t0[0] - lim), sg * (t1[0] - lim)
                        if d0 >= -1e-7: o.append((p0, t0))
                        if (d0 < -1e-7) != (d1 < -1e-7) and abs(d0 - d1) > 1e-9: f = d0 / (d0 - d1); q = (p0 + (p1 - p0) * f, tuple(x + (y - x) * f for x, y in zip(t0, t1))); (abs(d0) > 1e-7 and abs(d1) > 1e-7) and o.append(q)
                    poly = o
                len(poly) > 2 and self.face([p for p, _ in poly], [(t[0] - lo, t[1]) for _, t in poly], out, sm)
            return
        sh = -math.floor(a + 1e-6); sh -= max(0, b + sh - 1); uv = [(t[0] + sh, t[1]) for t in uv] if abs(sh) > 1e-9 else uv
        """pts counter-clockwise from outside, or any order plus `out`, a direction pointing outwards."""
        if idx is None: pts = [V(p) for p in pts]; idx = list(range(len(self.verts), len(self.verts) + len(pts))); self.verts.extend(pts)
        if out is not None:
            p = [self.verts[i] for i in idx]; n = V((0, 0, 0))
            for i in range(1, len(p) - 1): n += (p[i] - p[0]).cross(p[i + 1] - p[0])
            if n.dot(V(out)) < 0: idx, uv = idx[::-1], uv[::-1]
        self.faces.append(idx); self.uvs.append(uv); self.smooth.append(sm)

    def row(self, band, r=0, n=1, inset=1.5): b = B[band]; h = (b["y1"] - b["y0"]) / b["rows"]; y0 = b["y0"] + r * h; return 1 - (y0 + n * h - inset) / N, 1 - (y0 + inset) / N
    def cell(self, k): x0, y0, x1, y1 = L["cells"][k]; return (x0 + 2) / N, 1 - (y1 - 2) / N, (x1 - 2) / N, 1 - (y0 + 2) / N

    def cquad(self, pts, k, sub=(0, 0, 1, 1), out=None):
        u0, v0, u1, v1 = self.cell(k); du, dv = u1 - u0, v1 - v0; a, b, c, d = u0 + du * sub[0], v0 + dv * sub[1], u0 + du * sub[2], v0 + dv * sub[3]; self.face(pts, [(a, b), (c, b), (c, d), (a, d)], out)

    def bquad(self, pts, band, r=0, n=1, off=None, out=None):
        """pts: bottom-left, bottom-right, top-right, top-left; U follows the bottom edge."""
        off = self.R.random() if off is None else off; P = [V(p) for p in pts]; d = (P[1] - P[0]); ln = d.length; d = d / max(ln, 1e-6); v0, v1 = self.row(band, r, n); u = lambda p: off + (p - P[0]).dot(d) / MPU; self.face(P, [(u(P[0]), v0), (u(P[1]), v0), (u(P[2]), v1), (u(P[3]), v1)], out)

    def box(self, c, s, band="plank", r=None, rot=0.0, skip="", k=None, tilt=None):
        """Hewn timber or block: centre, full size; grain follows the longest side of each face. skip: f b l r t d."""
        c = V(c); hx, hy, hz = (x / 2 for x in s); r = self.R.randrange(B[band]["rows"]) if r is None and band else r; q = math.cos(rot), math.sin(rot)
        def P(x, y, z):
            p = V((x * hx, y * hy, z * hz)); p = tilt @ p if tilt else p; return c + V((p.x * q[0] - p.y * q[1], p.x * q[1] + p.y * q[0], p.z))
        F = {"f": [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], "b": [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], "l": [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], "r": [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], "t": [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], "d": [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
        for key, f in F.items():
            if key in skip: continue
            p = [P(*x) for x in f]
            if k: self.cquad(p, k); continue
            if (p[1] - p[0]).length < (p[2] - p[1]).length and band in ("plank", "log"): p = p[1:] + p[:1]
            self.bquad(p, band, r)

    def beam(self, a, b, w=.2, h=None, band="plank", r=None, caps=True, skip_sides=()):
        """Square timber between two points."""
        a, b = V(a), V(b); h = h or w; ax = (b - a).normalized(); up = UP if abs(ax.z) < .95 else V((0, 1, 0)); s = ax.cross(up).normalized() * w / 2; u = s.cross(ax).normalized() * h / 2; r = self.R.randrange(B[band]["rows"]) if r is None else r; c = [(-s - u), (s - u), (s + u), (-s + u)]
        for i in range(4):
            if i in skip_sides: continue
            p, q = c[i], c[(i + 1) % 4]; self.bquad([a + p, b + p, b + q, a + q], band, r, out=p + q)
        if caps:
            for e, o in ((a, -ax), (b, ax)): self.cquad([e + x for x in c], self.R.choice(("logend_a", "logend_b")), (.2, .2, .8, .8), out=o)

    def log(self, a, b, r, r2=None, n=6, caps=(1, 1), rw=None, band="log"):
        a, b = V(a), V(b); r2 = r2 or r; ax = (b - a).normalized(); up = UP if abs(ax.z) < .9 else V((0, -1, 0)); side = ax.cross(up).normalized(); up = side.cross(ax); rw = self.R.randrange(B[band]["rows"]) if rw is None else rw; v0, v1 = self.row(band, rw); off = self.R.random(); ln = (b - a).length / MPU; base = len(self.verts); D = [up * math.cos(2 * math.pi * k / n) + side * math.sin(2 * math.pi * k / n) for k in range(n)]
        for d in D: self.verts += [a + d * r, b + d * r2]
        tri = lambda q: v1 + (v0 - v1) * (1 - abs(1 - q * 2 / n))
        for k in range(n): k2 = (k + 1) % n; self.face(None, [(off, tri(k)), (off, tri(k + 1)), (off + ln, tri(k + 1)), (off + ln, tri(k))], D[k] + D[k2], True, [base + 2 * k, base + 2 * k2, base + 2 * k2 + 1, base + 2 * k + 1])
        for c, rr, on, o in ((a, r, caps[0], -ax), (b, r2, caps[1], ax)):
            if not on: continue
            u0, w0, u1, w1 = self.cell(self.R.choice(("logend_a", "logend_b"))); self.face([c + d * rr for d in D], [((u0 + u1) / 2 + (u1 - u0) * .47 * math.sin(2 * math.pi * k / n), (w0 + w1) / 2 + (w1 - w0) * .47 * math.cos(2 * math.pi * k / n)) for k in range(n)], o)

    # ---- walls
    def masonry(self, p, q, z0, z1, band="ashlar", out=None, start=None, tp=None, tq=None, single=False):
        """Wall face from p to q (2D points, or tp/tq at the top for a batter), built from full courses. single: one stretch of the band."""
        p, q = v2(p), v2(q); tp, tq = v2(tp) if tp else p, v2(tq) if tq else q; b = B[band]; n = b["rows"]; hr = b["h"] / n; H = z1 - z0; at = lambda a, c, z: a.lerp(c, (z - z0) / H) + UP * z; out = v3(out) if out else (q - p).cross(UP)
        if n == 1: k = 1 if single else max(1, round(H / b["h"])); segs = [(z0 + H * i / k, z0 + H * (i + 1) / k, 0, 1, 1.) for i in range(k)]
        else:
            segs, z, r = [], z0, (n - 1 if start is None else start)
            while z < z1 - 1e-3: m = min(r + 1, math.ceil((z1 - z) / hr - 1e-3)); e = min(z1, z + m * hr); segs.append((z, e, r - m + 1, m, (e - z) / (m * hr))); z = e; r = n - 1
        for za, zb, r, m, f in segs:
            v0, v1 = self.row(band, r, m); v1 = v0 + (v1 - v0) * f; o = self.R.random(); w = (q - p).length / MPU; self.face([at(p, tp, za), at(q, tq, za), at(q, tq, zb), at(p, tp, zb)], [(o, v0), (o + w, v0), (o + w, v1), (o, v1)], out)

    def ring(self, pts, z0, z1, band="ashlar", start=None, inset=0.0, single=False, skip=()):
        """Closed wall around a convex polygon given counter-clockwise; inset = batter at the top."""
        c = sum((v2(p) for p in pts), V((0, 0, 0))) / len(pts); m = len(pts)
        top = [tuple((v2(p) - V(((1 if p[0] > c.x else -1) * inset, (1 if p[1] > c.y else -1) * inset, 0)))[:2]) if m == 4 else tuple(v2(p).lerp(c, inset / max((v2(p) - c).length, 1e-6))[:2]) for p in pts]
        for i in range(m):
            if i not in skip: j = (i + 1) % m; self.masonry(pts[i], pts[j], z0, z1, band, (v2(pts[i]) + v2(pts[j])) / 2 - c, start, top[i], top[j], single)
        return top

    def flat(self, x0, x1, y0, y1, z, band="ashlar", r=None, down=False, strip=None):
        """Horizontal surface as strips of a band (paving, plank decks, ceilings)."""
        b = B[band]; h = strip or b["h"] / (1 if band == "ashlar" else b["rows"]); n = max(1, round((y1 - y0) / h))
        for i in range(n):
            a, c = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; rr = (2, 2) if band == "ashlar" and h > .9 else (self.R.randrange(b["rows"]) if r is None else r, 1); self.bquad([(x0, a, z), (x1, a, z), (x1, c, z), (x0, c, z)], band, rr[0], rr[1], out=-UP if down else UP)

    def curb(self, x0, x1, y0, y1, w, z, band="ashlar", r=2):
        """Flat border strip of width w around a rectangle, for wall tops and plinth ledges."""
        for a in ([(x0, y0), (x1, y0), (x1 - w, y0 + w), (x0 + w, y0 + w)], [(x1, y0), (x1, y1), (x1 - w, y1 - w), (x1 - w, y0 + w)], [(x1, y1), (x0, y1), (x0 + w, y1 - w), (x1 - w, y1 - w)], [(x0, y1), (x0, y0), (x0 + w, y0 + w), (x0 + w, y1 - w)]): self.bquad([(*p, z) for p in a], band, r, out=UP)

    def logwall(self, p, q, z0, z1, n, out, gaps=(), ends=(1, 1), shift=0.0, bulge=.13, ext=.4):
        """Stacked beams as two facets each; projecting notched ends are boxes. gaps: (from, to, top z) along the wall."""
        p, q, out = v2(p), v2(q), v3(out).normalized(); d = (q - p).normalized(); ln = (q - p).length; st = (z1 - z0) / n
        for i in range(-1 if shift else 0, n):
            a, b = max(z0, z0 + (i + shift) * st), min(z1, z0 + (i + 1 + shift) * st)
            if b - a < .08: continue
            cut = [(0, ln)]; rw = self.R.randrange(3); v0, v1 = self.row("log", rw); o = self.R.random(); m = (a + b) / 2; bl = bulge * self.R.uniform(.85, 1.15)
            for g0, g1, zt in gaps:
                if m < zt: cut = [c for x, y in cut for c in ((x, min(y, g0)), (max(x, g1), y)) if c[1] - c[0] > .05]
            for x, y in cut:
                P = lambda s, z, f: p + d * s + out * f + UP * z; vm = (v0 + v1) / 2; u = lambda s: o + s / MPU; self.face([P(x, a, 0), P(y, a, 0), P(y, m, bl), P(x, m, bl)], [(u(x), v0), (u(y), v0), (u(y), vm), (u(x), vm)], out); self.face([P(x, m, bl), P(y, m, bl), P(y, b, 0), P(x, b, 0)], [(u(x), vm), (u(y), vm), (u(y), v1), (u(x), v1)], out)
            for e, on, s in ((p, ends[0], -1), (q, ends[1], 1)):
                if on and b - a > st * .6: x = ext * self.R.uniform(.8, 1.15); self.beam(e + UP * m, e + d * s * x + UP * m, st * .82, st * .82, "log", rw, caps=False); f = e + d * s * x + UP * m; h_ = st * .41; w = out * h_; self.cquad([f - w - UP * h_, f + w - UP * h_, f + w + UP * h_, f - w + UP * h_], self.R.choice(("logend_a", "logend_b")), (.1, .1, .9, .9), out=d * s)

    def daubwall(self, p, q, z0, z1, out, frame=True, posts=0, pw=.24):
        """Clay-plastered panel, optionally with exposed posts and head beam."""
        p2, q2 = v2(p), v2(q); out = v3(out).normalized(); self.masonry(p, q, z0, z1, "daub", out, single=True)
        if posts:
            for i in range(posts + 1): c = p2.lerp(q2, i / posts) + out * .03; self.post(c, z0, z1, pw, back=out)
        if frame: self.beam(p2 + UP * (z1 - .12) + out * .06, q2 + UP * (z1 - .12) + out * .06, pw, pw, caps=False)

    def lacing(self, p, q, z, out, step=1.5, w=.2, heads=True):
        """Horizontal beam let into a clay or brick wall, with the sawn ends of tie beams showing."""
        p, q, o = v2(p), v2(q), v3(out).normalized(); ln = (q - p).length; d = (q - p).normalized(); self.beam(p + UP * z + o * .03, q + UP * z + o * .03, .16, w, r=0, caps=False); n = max(1, round(ln / step))
        if heads:
            for i in range(n): c = p + d * (ln * (i + .5) / n) + UP * z + o * .2; h = V((d.x, d.y, 0)) * .13; self.cquad([c - h - UP * .13, c + h - UP * .13, c + h + UP * .13, c - h + UP * .13], self.R.choice(("logend_a", "logend_b")), (.2, .2, .8, .8), out=o); [self.bquad([c + x - o * .2, c + x, c + x + y, c + x + y - o * .2], "log", 0, out=nn) for x, y, nn in ((-h + UP * .13, h * 2, UP), (-h - UP * .13, UP * .26, -h), (h - UP * .13, UP * .26, h))]

    def post(self, c, z0, z1, w=.26, r=None, back=None): c = v2(c); self.box((c.x, c.y, (z0 + z1) / 2), (w, w, z1 - z0), "plank", r, 0 if back is None else math.atan2(back.y, back.x), "td" + ("l" if back is not None else ""))

    # ---- roofs
    def slope(self, P0, P1, Q0, Q1, band="shingle", layers=None, seg=0, lift=None, under=True, off=None, sag=0.0):
        """Lapped roof surface from the eave P0-P1 to the top Q0-Q1 (left to right from outside): each layer overhangs the one below."""
        P0, P1, Q0, Q1 = map(V, (P0, P1, Q0, Q1)); nrm = (P1 - P0).cross(Q0 - P0).normalized(); nrm = -nrm if nrm.z < 0 else nrm; b = B[band]; H = ((Q0 + Q1) / 2 - (P0 + P1) / 2).length; layers = layers or max(1, round(H / (b["h"] / b["rows"]))); lift = lift if lift is not None else {"shingle": .1, "tile": .09, "thatch": .26}[band]; d = (P1 - P0).normalized(); off = self.R.random() if off is None else off; R = self.R
        for i in range(layers):
            t0, t1 = i / layers, (i + 1) / layers; a0, a1, b0, b1 = P0.lerp(Q0, t0), P1.lerp(Q1, t0), P0.lerp(Q0, t1), P1.lerp(Q1, t1); v0, v1 = self.row(band, R.randrange(b["rows"])); ln = (a1 - a0).length; ns = max(1, round(ln / seg)) if seg else 1; o = off + i * .37; U = lambda p: o + (p - P0).dot(d) / MPU; low, high = [], []
            for s in range(ns + 1): f = s / ns; j = lift * (R.uniform(.7, 1.3) if 0 < f < 1 else 1); g = UP * -sag * math.sin(math.pi * f); low.append(a0.lerp(a1, f) + nrm * j + g * (1 - t0)); high.append(b0.lerp(b1, f) + nrm * .01 + g * (1 - t1))
            for s in range(ns):
                q = [low[s], low[s + 1], high[s + 1], high[s]]; self.face(q, [(U(q[0]), v0), (U(q[1]), v0), (U(q[2]), v1), (U(q[3]), v1)], nrm); w = -nrm * lift; e = [low[s] + w, low[s + 1] + w, low[s + 1], low[s]]; self.face(e, [(U(q[0]), v0), (U(q[1]), v0), (U(q[1]), v0 + .006), (U(q[0]), v0 + .006)], (P0 - Q0) - UP * .2)
        if under: e = -nrm * (.05 + sag * .8); self.bquad([P0 + e, P1 + e, Q1 + e, Q0 + e], "plank", 0, out=-nrm)

    def hip(self, x0, x1, y0, y1, z0, z1, ridge, band="shingle", seg=2.5, axis="x", cap=True, layers=None, sag=0.0, under=True):
        """Hipped roof; ridge = half length of the ridge (0 = pyramid) along `axis`."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; A, C = ((cx - ridge, cy), (cx + ridge, cy)) if axis == "x" else ((cx, cy - ridge), (cx, cy + ridge)); E = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; T = [A, C, C, A] if axis == "x" else [A, A, C, C]
        for i in range(4): j = (i + 1) % 4; self.slope((*E[i], z0), (*E[j], z0), (*T[i], z1), (*T[j], z1), band, layers, seg, sag=sag if (T[i] != T[j]) else 0, under=under)
        if cap:
            for i in range(4): self.ridgecap((*E[i], z0 + .1), (*T[i], z1 + .1), band)
            if ridge: self.ridgecap((*A, z1 + .12), (*C, z1 + .12), band, 1.25)

    def ridgecap(self, a, b, band="shingle", k=1.0):
        """Covering of a hip or ridge: planks on shingle and thatch roofs, cover tiles on tile roofs."""
        a, b = V(a), V(b); d = (b - a).normalized(); s = d.cross(UP).normalized() * .24 * k; h = s.cross(d).normalized() * .13 * k; bd, r = ("tile", 0) if band == "tile" else ("plank", 1)
        for q in (s, -s): v0, v1 = self.row(bd, r); v1 = v1 if bd == "plank" else v0 + (v1 - v0) * .3; o = self.R.random(); w = (b - a).length / MPU; self.face([a + q - h * .6, b + q - h * .6, b + h, a + h], [(o, v0), (o + w, v0), (o + w, v1), (o, v1)], q + h)

    def gable(self, x0, x1, y0, y1, z0, z1, band="shingle", axis="y", over=.5, fill="plank", seg=2.5, sag=0.0, layers=None, wall=None):
        """Gable roof; ridge along `axis`. The walls below are at x0..x1, y0..y1; eaves and verges project by `over`. wall: z where the gable triangle starts."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; wz = wall or z0; half = (x1 - x0) / 2 if axis == "y" else (y1 - y0) / 2; dz = (z1 - z0) / (half + over) * over; X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over; M = (lambda u, w, z: (cx + w, u, z)) if axis == "y" else (lambda u, w, z: (u, cy + w, z)); u0, u1 = (Y0, Y1) if axis == "y" else (X0, X1); h = half + over
        for s in (-1, 1): self.slope(M(u0, s * h, z0 - 0), M(u1, s * h, z0 - 0), M(u0, 0, z1), M(u1, 0, z1), band, layers, seg, sag=sag); 
        self.ridgecap(M(u0 - .1, 0, z1 + .1), M(u1 + .1, 0, z1 + .1), band, 1.2); zt = lambda w: z0 + (z1 - z0) * (h - abs(w)) / h
        lo = wz - .12; hi = zt(half) - .06; v0, v1 = self.row(fill, 0 if fill != "plank" else 1)
        for s in (-1, 1): self.bquad([M(u0 + over, s * half, lo), M(u1 - over, s * half, lo), M(u1 - over, s * half, hi), M(u0 + over, s * half, hi)], "plank", 0, out=V(M(0, s, 0)) - V(M(0, 0, 0)))
        for u, o in ((u0 + over, -1), (u1 - over, 1)):                                    # gable walls and barge boards
            q = self.R.random(); w = half * 2 / MPU; f = lambda z: v0 + (v1 - v0) * (z - lo) / (z1 - lo); self.face([M(u, -half, lo), M(u, half, lo), M(u, half, hi), M(u, 0, z1 - .1), M(u, -half, hi)], [(q, v0), (q + w, v0), (q + w, f(hi)), (q + w / 2, v1), (q, f(hi))], V(M(o, 0, 0)) - V(M(0, 0, 0)))
            for s in (-1, 1): e = u + o * (over + .02); self.beam(M(e, s * (h + .12), zt(h) - .02), M(e, -s * .12, z1 + .16), .07, .3, r=1, caps=False)

    def cone(self, c, r0, z0, r1, z1, n, band="shingle", layers=None, under=True, phase=0.0, lift=None):
        """Conical or polygonal roof. Courses run round without joints; every layer overhangs the one below."""
        c = V((c[0], c[1], 0)); D = [V((math.cos(phase + 2 * math.pi * i / n), math.sin(phase + 2 * math.pi * i / n), 0)) for i in range(n)]; H = math.hypot(r0 - r1, z1 - z0); b = B[band]; layers = layers or max(1, round(H / (b["h"] / b["rows"]))); lift = lift if lift is not None else {"shingle": .1, "tile": .09, "thatch": .14}[band]; nr, nz = (z1 - z0) / H, (r0 - r1) / H; at = lambda t, i, o: c + D[i % n] * (r0 + (r1 - r0) * t + nr * o) + UP * (z0 + (z1 - z0) * t + nz * o); w = 2 * math.pi * r0 / n / MPU; sm = band == "thatch"
        for k in range(layers):
            v0, v1 = self.row(band, self.R.randrange(b["rows"])); base = len(self.verts); f = self.R.random(); t0, t1 = k / layers, (k + 1) / layers; g = 1 - (1 - r1 / r0) * t1 / 2 if r0 else 1
            for i in range(n): self.verts += [at(t0, i, lift), at(t1, i, .01), at(t0, i, 0)]
            for i in range(n):
                a, d = base + 3 * i, base + 3 * ((i + 1) % n); m = D[i] + D[(i + 1) % n] + UP; x0, x1 = f + i * w, f + (i + 1) * w; q = w * (1 - g) / 2 if sm else 0; self.face(None, [(x0, v0), (x1, v0), (x1 - q, v1), (x0 + q, v1)], m, sm, [a, d, d + 1, a + 1]); self.face(None, [(x0, v0), (x1, v0), (x1, v0 + .006), (x0, v0 + .006)], D[i] + D[(i + 1) % n] - UP * .5, False, [a + 2, d + 2, d, a])
        if under: self.bquad_ring(c, D, r0 - .05, z0 - .05, max(r1, .2), z1 - .3)
        if r1 > .15: v0, v1 = self.row("plank", 1); self.face([at(1, i, 0) for i in range(n)], [(.01 * i, v0) for i in range(n)], UP)

    def bquad_ring(self, c, D, r0, z0, r1, z1):
        n = len(D)
        for i in range(n): j = (i + 1) % n; self.bquad([c + D[i] * r0 + UP * z0, c + D[j] * r0 + UP * z0, c + D[j] * r1 + UP * z1, c + D[i] * r1 + UP * z1], "plank", 0, out=-UP - D[i] * .3)

    def eave(self, x0, x1, y0, y1, X0, X1, Y0, Y1, z, zw, ends=True):
        """Boarded underside between a wall top (lower-case box at zw) and the eaves (upper-case box at z). ends=False: not under the gable ends at x0 and x1."""
        for a, b in ((((X0, Y0), (X1, Y0)), ((x1, y0), (x0, y0))), (((X1, Y0), (X1, Y1)), ((x1, y1), (x1, y0))), (((X1, Y1), (X0, Y1)), ((x0, y1), (x1, y1))), (((X0, Y1), (X0, Y0)), ((x0, y0), (x0, y1))))[::1 if ends else 2]: self.bquad([(*a[0], z), (*a[1], z), (*b[0], zw), (*b[1], zw)], "plank", 0, out=-UP)

    # ---- joinery and dressing
    def door(self, c, w, h, out=(0, -1), leaf=1, frame=.24, discs=False):
        c, o = V(c), V((*out, 0)); s = UP.cross(o).normalized()
        for i in range(leaf): a, b = -w / 2 + w * i / leaf, -w / 2 + w * (i + 1) / leaf; f = (0, 0, 1, 1) if i == 0 else (1, 0, 0, 1); self.cquad([c + s * a + o * .04, c + s * b + o * .04, c + s * b + o * .04 + UP * h, c + s * a + o * .04 + UP * h], "door", f, out=o)
        if discs:
            for i in range(leaf): m = c + s * (-w / 2 + w * (i + .5) / leaf) + o * .09 + UP * h * .52; q = w / leaf * .3; self.cquad([m - s * q - UP * q, m + s * q - UP * q, m + s * q + UP * q, m - s * q + UP * q], "disc", (.08, .08, .92, .92), out=o)
        for x in (-w / 2 - frame / 2, w / 2 + frame / 2): p = c + s * x + o * .06; self.beam(p, p + UP * h, frame, frame, caps=False)
        p = c + UP * (h + frame / 2) + o * .08; self.beam(p - s * (w / 2 + frame * 1.7), p + s * (w / 2 + frame * 1.7), frame, frame * 1.1)

    def window(self, c, w, h, out=(0, -1), shutter=0, frame=.13):
        c, o = V(c), V((*out, 0)).normalized(); s = UP.cross(o).normalized(); self.cquad([c + s * x * w / 2 + UP * z * h / 2 + o * .03 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "dark", out=o)
        for z in (-1, 1): p = c + UP * z * (h / 2 + frame / 2) + o * .05; self.beam(p - s * (w / 2 + frame), p + s * (w / 2 + frame), frame, frame, caps=False)
        for x in (-1, 1): p = c + s * x * (w / 2 + frame / 2) + o * .04; self.beam(p - UP * h / 2, p + UP * h / 2, frame, frame, caps=False)
        if shutter: p = c + s * shutter * (w + frame * 1.2) + o * .08; self.cquad([p + s * x * w / 2 + UP * z * h / 2 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "door", (0, .1, .75, .9), out=o)

    def cloth(self, a, b, h, k="cloth", sub=(0, 0, 1, 1), seg=3, bulge=.07, both=True, out=(0, -1, 0)):
        """Hanging textile from a to b, height h. Shows the player colour."""
        a, b, o = V(a), V(b), V(out).normalized()
        for i in range(seg):
            f0, f1 = i / seg, (i + 1) / seg; g = lambda f: o * bulge * (.4 + math.sin(f * 9)); p = [a.lerp(b, f0) + g(f0) - UP * h, a.lerp(b, f1) + g(f1) - UP * h, a.lerp(b, f1), a.lerp(b, f0)]; s = (sub[0] + (sub[2] - sub[0]) * f0, sub[1], sub[0] + (sub[2] - sub[0]) * f1, sub[3]); self.cquad(p, k, s, out=o)
            if both: self.cquad(p, k, s, out=-o)

    def shield(self, c, w, h, out=(0, -1, 0), k=10):
        c, n = V(c), V(out).normalized(); s = UP.cross(n).normalized(); u0, v0, u1, v1 = self.cell("shield"); ring = [(math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)) for i in range(k)]; pt = lambda a, b, o: c + s * (a * w / 2) + UP * (b * h / 2) + n * o; U = lambda a, b: ((u0 + u1) / 2 + (u1 - u0) * .485 * a, (v0 + v1) / 2 + (v1 - v0) * .485 * b); base = len(self.verts); self.verts.append(pt(0, 0, .16)); self.verts.extend(pt(a, b, .02) for a, b in ring)
        for i in range(k): j = (i + 1) % k; self.face(None, [U(0, 0), U(*ring[i]), U(*ring[j])], n, True, [base, base + 1 + i, base + 1 + j])

    def lathe(self, c, prof, n=8, k="pottery", band=None, top="dark"):
        """Turned shape; prof = [(radius, height)...]. band: map on a trim band instead of a cell (column drums)."""
        c = V(c); base = len(self.verts); H = prof[-1][1] - prof[0][1]; u0, v0, u1, v1 = self.cell(k) if not band else (0, *self.row(*band)[:1], 0, 0); vv = self.row(*band) if band else None
        for r, z in prof: self.verts += [c + V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
        for j in range(len(prof) - 1):
            for i in range(n):
                i2 = (i + 1) % n; t0, t1 = (prof[j][1] - prof[0][1]) / H, (prof[j + 1][1] - prof[0][1]) / H; m = 2 * math.pi * (i + .5) / n; out = V((math.cos(m), math.sin(m), 0)) * 2 + UP * .5 * (1 if prof[j + 1][0] < prof[j][0] else -.2)
                if band: C = 2 * math.pi * max(r for r, _ in prof) / MPU; ua, ub, va, vb = C * i / n, C * (i + 1) / n, vv[0] + (vv[1] - vv[0]) * t0, vv[0] + (vv[1] - vv[0]) * t1
                else: ua, ub, va, vb = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n, v0 + (v1 - v0) * t0, v0 + (v1 - v0) * t1
                self.face(None, [(ua, va), (ub, va), (ub, vb), (ua, vb)], out, True, [base + j * n + i, base + j * n + i2, base + (j + 1) * n + i2, base + (j + 1) * n + i])
        r, z = prof[-1]
        if top: a, b, d, e = self.cell(top); self.face([c + V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z - (.04 if top == "dark" else 0))) for i in range(n)], [((a + d) / 2 + (d - a) * .45 * math.cos(2 * math.pi * i / n), (b + e) / 2 + (e - b) * .45 * math.sin(2 * math.pi * i / n)) for i in range(n)], UP)

    def jar(self, x, y, z=0, s=1.0, n=7): self.lathe((x, y, z), [(a * s, b * s) for a, b in ((.17, 0), (.36, .3), (.43, .62), (.33, .95), (.2, 1.08), (.26, 1.18))], n)
    def drum(self, x, y, z0, z1, r, n=10): self.lathe((x, y, z0), [(r, 0), (r, z1 - z0)], n, band=("ashlar", 2), top="clayfloor")
    def column(self, x, y, z0, z1, r=.24): self.drum(x, y, z0, z0 + .35, r * 2.1); self.log((x, y, z0 + .3), (x, y, z1), r, r * .85, 7, (0, 0), 1)

    def logpile(self, x, y, ln, rows, r=.24, along="y", z=0.0):
        """Stack of felled trunks, triangular section, centred on x, y."""
        for j, c in enumerate(rows):
            for i in range(c): o = (i - (c - 1) / 2) * r * 2.02; q = z + r + j * r * 1.75; w = self.R.uniform(-.15, .15); a, b = ((x + o, y - ln / 2 + w, q), (x + o, y + ln / 2 + w, q)) if along == "y" else ((x - ln / 2 + w, y + o, q), (x + ln / 2 + w, y + o, q)); self.log(a, b, r * self.R.uniform(.9, 1.06), n=6)

    def fence(self, pts, h=1.15, post=1.6):
        """Wattle fence through 2D points."""
        for a, b in zip(pts, pts[1:]):
            a, b = v2(a), v2(b); ln = (b - a).length; m = max(1, round(ln / post)); d = (b - a).normalized(); s = UP.cross(d) * .05
            for i in range(m):
                p, q = a.lerp(b, i / m), a.lerp(b, (i + 1) / m)
                hq = h * self.R.uniform(.92, 1.03); self.R.random()
                for o in (s, -s): self.cquad([p + o, q + o, q + o + UP * hq, p + o + UP * h], "wattle", (0, 0, .75, .75), out=o)
                self.bquad([p + s + UP * h, q + s + UP * hq, q - s + UP * hq, p - s + UP * h], "plank", 1, out=UP)
                self.beam(p - UP * .3, p + UP * (h + self.R.uniform(.08, .25)), .12, caps=False)
            self.beam(b - UP * .3, b + UP * (h + .15), .12, caps=False)

    def palisade(self, a, b, h=2.3, w=.44, gap=()):
        """Row of pointed stakes, two-sided."""
        a, b = v2(a), v2(b); ln = (b - a).length; n = max(1, round(ln / w)); d = (b - a) / n; s = UP.cross(d).normalized()
        for i in range(n):
            if gap and gap[0] < (i + .5) * ln / n < gap[1]: continue
            p = a + d * i; q = p + d * .96; z = h * self.R.uniform(.93, 1.06); m = (p + q) / 2; v0, v1 = self.row("log", self.R.randrange(3)); o = self.R.random(); t = (z + .4) / MPU
            for f in (1, -1): k = s * .13 * f; mid = m + s * .2 * f; self.face([p - UP * .4 + k * 0, mid - UP * .4, mid + UP * z * .86, p + UP * z * .84], [(o, v0), (o, (v0 + v1) / 2), (o + t, (v0 + v1) / 2), (o + t, v0)], s * f, True); self.face([mid - UP * .4, q - UP * .4, q + UP * z * .84, mid + UP * z * .86], [(o, (v0 + v1) / 2), (o, v1), (o + t, v1), (o + t, (v0 + v1) / 2)], s * f, True); self.face([p + UP * z * .84, mid + UP * z * .86, m + UP * z], [(o, v0), (o, (v0 + v1) / 2), (o + .03, (v0 + v1) / 2)], s * f + UP * .1); self.face([mid + UP * z * .86, q + UP * z * .84, m + UP * z], [(o, (v0 + v1) / 2), (o, v1), (o + .03, (v0 + v1) / 2)], s * f + UP * .1)

    def standard(self, x, y, z0, h, w=1.5, out=(0, -1, 0), side=1):
        """Pole with a player-colour banner and a small draco finial (wolf-headed standard, tail streaming)."""
        self.log((x, y, z0), (x, y, z0 + h), .085, .06, 5, (0, 0), 2, "plank"); a = V((x + side * .1, y, z0 + h - .75)); self.beam((x - side * .12, y, z0 + h - .72), (x + side * (w + .2), y, z0 + h - .72), .09, caps=False); self.cloth(a, a + V((side * w, 0, 0)), w * 1.05, "banner", (0, 0, 1, 1) if side > 0 else (1, 0, 0, 1), 3, .09, True, out); self.draco((x, y, z0 + h), side)

    def draco(self, p, side=1, s=1.0):
        """Wolf-headed standard: iron head with open jaws looking to `side`, a cloth body in the player colour streaming behind. p = top of its pole."""
        p = V(p) + UP * .14 * s; d = V((side, 0, 0)); n = 6
        def tube(P, cell, tip=0.0):
            base = len(self.verts); u0, v0, u1, v1 = self.cell(cell); C = (lambda j, i: (u0 + (u1 - u0) * (.04 + .92 * j / (len(P) - 1)), v0 + (v1 - v0) * (.12 + .5 * abs(1 - 2 * i / n)))) if cell == "cloth" else (lambda j, i: (u0 + (u1 - u0) * abs(1 - 2 * i / n), v0 + (v1 - v0) * j / (len(P) - 1)))
            for q, z, a, b in P: self.verts += [p + d * q * s + V((0, a * s * math.cos(2 * math.pi * i / n), (z + b * math.sin(2 * math.pi * i / n)) * s)) for i in range(n)]
            for j in range(len(P) - 1):
                for i in range(n): k = (i + 1) % n; m = 2 * math.pi * (i + .5) / n; self.face(None, [C(j, i), C(j, i + 1), C(j + 1, i + 1), C(j + 1, i)], V((0, math.cos(m), math.sin(m))), True, [base + j * n + i, base + j * n + k, base + (j + 1) * n + k, base + (j + 1) * n + i])
        tube([(-.10, 0, .15, .15), (.08, .02, .18, .18), (.24, .04, .13, .12), (.42, .05, .08, .065), (.62, .06, .07, .055), (.68, .05, .02, .02)], "iron"); tube([(.10, -.10, .10, .05), (.34, -.15, .065, .035), (.60, -.14, .03, .02)], "iron")
        tube([(-.06 - 1.9 * t, .13 * math.sin(t * 8) * t - .25 * t * t, .15 * (1 - .8 * t), .15 * (1 - .8 * t)) for t in (0, .15, .3, .45, .6, .8, 1)], "cloth"); u0, v0, u1, v1 = self.cell("iron")
        for y in (-1, 1):
            a, b, c, t = (p + V((side * x * s, y * w * s, z * s)) for x, w, z in ((.14, .15, .12), (.12, .04, .18), (-.02, .11, .15), (-.10, .15, .42)))
            for q, o in (((a, b, t), d), ((b, c, t), V((0, -y, .2))), ((c, a, t), V((0, y, .2)))): self.face(list(q), [(u0, v0), (u1, v0), (u1, v1)], o)

    def stairs(self, x0, x1, y0, y1, z, n, z0=0.0):
        """Steps rising towards +Y from z0 at y0 to z at y1."""
        for i in range(n):
            a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; h = z0 + (z - z0) * (i + 1) / n; lo = z0 + (z - z0) * i / n; self.bquad([(x0, a, lo if i else DEEP / 5), (x1, a, lo if i else DEEP / 5), (x1, a, h), (x0, a, h)], "ashlar", 2 + i % 2, out=(0, -1, 0)); self.bquad([(x0, a, h), (x1, a, h), (x1, b, h), (x0, b, h)], "ashlar", 3, out=UP)
            for x, s in ((x0, -1), (x1, 1)): self.bquad([(x, a, DEEP / 5), (x, b, DEEP / 5), (x, b, h), (x, a, h)], "ashlar", 2, out=(s, 0, 0))

    def prop(self, name, loc, rot=0.0): self.props["prop-" + name] = (tuple(loc), rot)

    def weather(self, amp=.02, zmin=.1):
        """Slight hand-built irregularity, identical for coincident vertices so nothing opens up."""
        for v in self.verts:
            if v.z > zmin: v.x += amp * math.sin(v.z * 2.1 + v.y * .9); v.y += amp * math.sin(v.z * 1.7 + v.x * .9)

    def tris(self): return sum(len(f) - 2 for f in self.faces)
