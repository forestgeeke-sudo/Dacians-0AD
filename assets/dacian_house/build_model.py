# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Original Dacian house, built entirely by code.
blender -b -P build_model.py -- [--detail game|high] [--out DIR]

Historical basis (see docs/HISTORICAL_SOURCES.md): rectangular two-room house on terrace IV of the "Plateau with six
terraces", Sarmizegetusa Regia: stone base, horizontal beam walls notched at the corners, shingle roof, and only the smaller
room plastered with clay over wattle nailed to the beams. The porch follows the 1.5-2 m porches of the round and polygonal
houses nearby. Roof pitch, smoke gablets and the ridge comb are conjecture from regional vernacular building.
Axes: Blender Z up, front faces -Y, 1 unit = 1 game metre, origin at ground centre.
"""
import bpy, sys, json, math, random, argparse, pathlib
from mathutils import Vector as V
HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument("--detail", default="game"); ap.add_argument("--out", default=str(HERE / "model"))
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
HI = A.detail == "high"; R = random.Random(87); L = json.loads((HERE / "trim_layout.json").read_text()); N = L["size"]; MPU = L["metres_per_u"]
verts, faces, uvs, smooth = [], [], [], []


def face(pts, uv, sm=False, idx=None):
    """pts counter-clockwise seen from outside."""
    if idx is None:
        idx = list(range(len(verts), len(verts) + len(pts))); verts.extend(V(p) for p in pts)
    faces.append(idx); uvs.append(uv); smooth.append(sm)


def row(band, r, n=1, inset=2):
    b = L["bands"][band]; h = (b["y1"] - b["y0"]) / b["rows"]; y0 = b["y0"] + r * h
    return 1 - (y0 + n * h - inset) / N, 1 - (y0 + inset) / N          # v bottom, v top


def cell(k):
    x0, y0, x1, y1 = L["cells"][k]; i = 2
    return (x0 + i) / N, 1 - (y1 - i) / N, (x1 - i) / N, 1 - (y0 + i) / N


def cquad(pts, k, sub=(0, 0, 1, 1)):
    u0, v0, u1, v1 = cell(k); du, dv = u1 - u0, v1 - v0; a, b, c, d = u0 + du * sub[0], v0 + dv * sub[1], u0 + du * sub[2], v0 + dv * sub[3]
    face(pts, [(a, b), (c, b), (c, d), (a, d)])


def bquad(pts, band, r=0, n=1, off=None):
    """pts: bottom-left, bottom-right, top-right, top-left; U follows the bottom edge."""
    off = R.random() if off is None else off; w = (V(pts[1]) - V(pts[0])).length / MPU; v0, v1 = row(band, r, n); w2 = (V(pts[2]) - V(pts[3])).length / MPU; s = (w - w2) / 2
    face(pts, [(off, v0), (off + w, v0), (off + w - s, v1), (off + s, v1)])


def log(a, b, r, r2=None, n=None, half=None, caps=(1, 1), rw=None, band="log", jitter=True):
    """Round timber from a to b. half = outward direction: only the visible half is built."""
    n = n or (12 if HI else 6); a, b = V(a), V(b); r2 = r2 or r; ax = (b - a).normalized()
    up = V((0, 0, 1)) if abs(ax.z) < .9 else V((0, -1, 0)); side = ax.cross(up).normalized(); up = side.cross(ax)
    if half is not None and side.dot(V(half)) < 0: a, b, r, r2, caps = b, a, r2, r, caps[::-1]; ax = -ax; side = -side
    rw = R.randrange(L["bands"][band]["rows"]) if rw is None else rw; v0, v1 = row(band, rw); off = R.random(); ln = (b - a).length / MPU
    m = n // 2 if half is not None else n; base = len(verts)
    for k in range(m + 1 if half is not None else n):
        t = 2 * math.pi * k / n; d = up * math.cos(t) + side * math.sin(t); verts.append(a + d * r); verts.append(b + d * r2)
    cnt = m + 1 if half is not None else n
    for k in range(m):
        k2 = (k + 1) % cnt; tri = lambda q: v1 + (v0 - v1) * (1 - abs(1 - (q * 2 / n)))
        i = [base + 2 * k, base + 2 * k2, base + 2 * k2 + 1, base + 2 * k + 1]
        face(None, [(off, tri(k)), (off, tri(k + 1)), (off + ln, tri(k + 1)), (off + ln, tri(k))], True, i)
    for e, c, rr, on in ((0, a, r, caps[0]), (1, b, r2, caps[1])):
        if not on: continue
        u0, w0, u1, w1 = cell(R.choice(("logend_a", "logend_b"))); ps, uv = [], []
        for k in range(n):
            t = 2 * math.pi * k / n * (1 if e == 0 else -1); d = up * math.cos(t) + side * math.sin(t); ps.append(c + d * rr)
            uv.append(((u0 + u1) / 2 + (u1 - u0) * .47 * math.sin(t), (w0 + w1) / 2 + (w1 - w0) * .47 * math.cos(t)))
        face(ps[::-1], uv[::-1])


def box(c, s, band="plank", r=None, rot=0.0, skip="", tilt=None, k=None):
    """Hewn timber or block: centre, full size; grain follows the longest side."""
    c = V(c); hx, hy, hz = (x / 2 for x in s); r = R.randrange(L["bands"][band]["rows"]) if r is None and band else r; q = math.cos(rot), math.sin(rot)
    def P(x, y, z):
        p = V((x * hx, y * hy, z * hz)); 
        if tilt: p = tilt @ p
        return c + V((p.x * q[0] - p.y * q[1], p.x * q[1] + p.y * q[0], p.z))
    F = {"f": [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], "b": [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], "l": [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)],
         "r": [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], "t": [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], "d": [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
    for key, f in F.items():
        if key in skip: continue
        p = [P(*x) for x in f]
        if k: cquad(p, k); continue
        if (p[1] - p[0]).length < (p[2] - p[1]).length and band != "stone": p = p[1:] + p[:1]
        bquad(p, band, r)


# --------------------------------------------------------------- dimensions
X0, X1, Y0, Y1 = -5.1, 5.1, -2.5, 3.5; XP = 1.25                        # walls; XP = partition between the two rooms
ZF, ZW = .75, 3.95; LR = .178; YP = -4.35; XPR = 1.75                     # plinth top, wall top, log radius, porch front, porch right end
# --------------------------------------------------------------- limestone base (runs 2.5 m below ground for slopes)
def plinth(x0, x1, y0, y1, z, rows, start):
    b = .0
    ring = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for i, (p, q) in enumerate(ring):
        o = R.random(); bquad([(*p, 0), (*q, 0), (*q, z), (*p, z)], "stone", start, rows, o); bquad([(*p, -2.5), (*q, -2.5), (*q, 0), (*p, 0)], "stone", 0, 3, o)
g = .3
plinth(X0 - g, X1 + g, Y0 - g, Y1 + g, ZF, 2, 0); plinth(X0 - g, XPR, YP, Y0 - g + .02, .42, 1, 2)
for a in ([(X0 - g, Y0 - g), (X1 + g, Y0 - g), (X1 + g, Y0 + .2), (X0 - g, Y0 + .2)], [(X0 - g, Y1 - .2), (X1 + g, Y1 - .2), (X1 + g, Y1 + g), (X0 - g, Y1 + g)]): bquad([(*p, ZF) for p in a], "stone", 1)
for a in ([(X0 + .2, Y0), (X0 + .2, Y1), (X0 - g, Y1), (X0 - g, Y0)], [(X1 + g, Y0), (X1 + g, Y1), (X1 - .2, Y1), (X1 - .2, Y0)]): bquad([(*p, ZF) for p in a], "stone", 1)
cquad([(X0 - g + .28, YP + .28, .421), (XPR - .28, YP + .28, .421), (XPR - .28, Y0 - g, .421), (X0 - g + .28, Y0 - g, .421)], "clayfloor")
for a in ([(X0 - g, YP), (XPR, YP), (XPR - .28, YP + .28), (X0 - g + .28, YP + .28)], [(XPR, YP), (XPR, Y0 - g), (XPR - .28, Y0 - g), (XPR - .28, YP + .28)], [(X0 - g, Y0 - g), (X0 - g, YP), (X0 - g + .28, YP + .28), (X0 - g + .28, Y0 - g)]): bquad([(*p, .421) for p in a], "stone", 1)
DX = -2.55                                                                 # door centre
box((DX, YP - .36, .1), (1.9, .75, .24), "stone", 2, .02, "d"); box((DX, Y0 - g - .2, .56), (1.75, .5, .32), "stone", 1, 0, "db")
for x, y, s in ((X0 - g, Y0 - g, 1), (X1 + g, Y0 - g, 1), (X1 + g, Y1 + g, 1), (X0 - g, Y1 + g, 1)):       # heavier corner stones
    box((x - .22 * math.copysign(1, x), y - .22 * math.copysign(1, y), .34), (.62, .62, .86), "stone", 0, R.uniform(-.05, .05), "d")
# --------------------------------------------------------------- beam walls, notched corners
NL = 9; step = (ZW - ZF) / NL; ext = .42
def wall(p, q, out, z0, gaps=()):
    p, q = V(p), V(q); d = (q - p).normalized(); ln = (q - p).length
    for i in range(NL + (1 if z0 else 0)):
        z = ZF + LR * .85 + i * step - z0; r = LR * R.uniform(.96, 1.08); at = lambda s: p + d * s + V((0, 0, z)) + V((0, 0, R.uniform(-.015, .015)))
        if z < ZF: continue
        cut = [(0, ln)]
        for g0, g1, zt in gaps:
            if z - LR < zt: cut = [c for a, b in cut for c in ((a, min(b, g0)), (max(a, g1), b)) if c[1] - c[0] > .05]
        rw = R.randrange(4)
        for a, b in cut: log(at(a), at(b), r, half=out, caps=(0, 0), rw=rw)
        for s0, s1 in ((-ext - R.uniform(0, .1), 0), (ln, ln + ext + R.uniform(0, .1))):                 # crossing ends stick out
            log(at(s0), at(s1), r, caps=(s0 < 0, s0 >= 0), rw=rw)
wall((X0, Y0, 0), (X1, Y0, 0), (0, -1, 0), 0, [(DX - X0 - .72, DX - X0 + .72, 3.1)]); wall((X0, Y1, 0), (X1, Y1, 0), (0, 1, 0), 0)
wall((X0, Y0, 0), (X0, Y1, 0), (-1, 0, 0), step / 2); wall((X1, Y0, 0), (X1, Y1, 0), (1, 0, 0), step / 2)
# --------------------------------------------------------------- clay plaster on the smaller room (front, side, part of the back)
def daub(p, q, z0, z1, n, holes=(), top=.1):
    p, q = V((*p, 0)), V((*q, 0)); d = q - p; out = V((d.y, -d.x, 0)).normalized(); m = 4; g = {}; o = R.random(); v0, v1 = row("daub", 0); ln = d.length
    for i in range(n + 1):
        for j in range(m + 1):
            e = i in (0, n) or j in (0, m); s = i / n; z = z0 + (z1 - z0) * j / m
            if j == m: z += R.uniform(-top, top * .4)
            if not e: s += R.uniform(-.25, .25) / n; z += R.uniform(-.09, .09)
            w = p + d * s + out * (R.uniform(-.02, .03) if not e else -.02 if j == m or i in (0, n) else .03) + V((0, 0, z)); g[i, j] = len(verts); verts.append(w); g["uv", i, j] = (o + s * ln / MPU * 1.0, v0 + (v1 - v0) * (z - z0) / (z1 - z0 + .05))
    for i in range(n):
        for j in range(m):
            if (i, j) in holes: continue
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; face(None, [g["uv", *k] for k in c], True, [g[k] for k in c])
    # plaster edge thickness
    for ring in ([(i, m) for i in range(n + 1)],):
        for a, b in zip(ring, ring[1:]):
            A1, B1 = verts[g[a]], verts[g[b]]; i_ = -out * .12; face([A1, B1, B1 + i_, A1 + i_], [(o, v1), (o + .1, v1), (o + .1, v1 - .02), (o, v1 - .02)])
    for (i, flip) in ((0, 0), (n, 1)):
        for j in range(m):
            A1, B1 = verts[g[i, j]], verts[g[i, j + 1]]; i_ = -out * .22; f = [A1 + i_, A1, B1, B1 + i_]; f = f[::-1] if flip else f; face(f, [(o, v0), (o + .03, v0), (o + .03, v1), (o, v1)])
    for (i, j) in holes:                                                # fallen plaster shows the nailed wattle
        s0, s1 = p + d * ((i - .3) / n), p + d * ((i + 1.3) / n); za, zb = z0 + (z1 - z0) * (j - .3) / m, z0 + (z1 - z0) * (j + 1.3) / m; b = -out * .055
        cquad([s0 + b + V((0, 0, za)), s1 + b + V((0, 0, za)), s1 + b + V((0, 0, zb)), s0 + b + V((0, 0, zb))], "wattle", (0, 0, .6, 1))
t = LR + .1; ZT = ZW - .33
daub((XP, Y0 - t), (X1 + .02, Y0 - t), ZF + .02, ZT, 6, [(5, 0)]); daub((X1 + t, Y0 + .02), (X1 + t, Y1 - .02), ZF + .02, ZT, 8, [(6, 2), (6, 1), (5, 1)]); daub((X1 - .02, Y1 + t), (XP, Y1 + t), ZF + .02, ZT, 5, [(3, 3)])
for x, y in ((X1 + .1, Y0 - .1), (X1 + .1, Y1 + .1)): box((x, y, (ZF + ZW) / 2), (.34, .34, ZW - ZF), "plank", 0, 0, "td")
box((XP - .12, Y0 - .2, (ZF + ZW) / 2), (.3, .3, ZW - ZF), "plank", 0, 0, "tdb")
# window with a shutter in the plastered room, door in the large one
wx = 3.15; box((wx, Y0 - t - .02, 2.45), (1.02, .16, .98), None, k="dark", skip="b")
for a, s in (((wx, Y0 - t - .08, 1.95), (1.3, .2, .16)), ((wx, Y0 - t - .08, 2.96), (1.4, .22, .17)), ((wx - .53, Y0 - t - .08, 2.45), (.15, .18, .9)), ((wx + .53, Y0 - t - .08, 2.45), (.15, .18, .9))): box(a, s, "plank", 1, 0, "b")
box((wx + .98, Y0 - t - .1, 2.45), (.8, .07, .86), "plank", 2, 0, "b")
for z in (2.2, 2.7): box((wx + .98, Y0 - t - .15, z), (.78, .03, .07), None, k="iron", skip="b")
yd = Y0 - .06
for i in range(3): bquad([(DX - .62 + i * .413 + .413, yd, ZF), (DX - .62 + i * .413 + .413, yd, 3.0), (DX - .62 + i * .413, yd, 3.0), (DX - .62 + i * .413, yd, ZF)], "plank", (0, 0, 0)[i])
for z in (1.2, 2.45): box((DX - .1, yd - .03, z), (1.0, .04, .1), None, k="iron", skip="b")
for x in (DX - .75, DX + .75): box((x, Y0 - .1, 1.93), (.26, .42, 2.4), "plank", 1, 0, "db")
box((DX, Y0 - .1, 3.2), (2.05, .46, .3), "plank", 0, 0, "b")
# --------------------------------------------------------------- shingle roofs
def slope(P0, P1, Q0, Q1, courses, seg=.95, lift=.075):
    """Courses between eave P0->P1 and top Q0->Q1 (left to right seen from outside)."""
    P0, P1, Q0, Q1 = map(V, (P0, P1, Q0, Q1)); nrm = (P1 - P0).cross(Q0 - P0).normalized(); up = ((Q0 + Q1) / 2 - (P0 + P1) / 2).normalized()
    dn = -nrm * .05; w_ = (P1 - P0).length / MPU; q_ = row("shingle", 3)      # solid layer under the courses: no light through the joints
    face([P0 + dn, P1 + dn, Q1 + dn, Q0 + dn], [(0, q_[0]), (w_, q_[0]), (w_, q_[1]), (0, q_[1])])
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses; a0, a1 = P0.lerp(Q0, t0), P1.lerp(Q1, t0); b0, b1 = P0.lerp(Q0, t1), P1.lerp(Q1, t1)
        ln = (a1 - a0).length; cl = (P0.lerp(Q0, t1) - a0).dot(up); rw = R.randrange(8); v0, v1 = row("shingle", rw, 1, 1); off = R.random(); d = (P1 - P0).normalized(); x0 = (a0 - P0).dot(d)
        if HI:                                                           # individual split shingles
            s = -R.uniform(0, .1)
            while s < ln:
                w = R.uniform(.13, .24); e = min(s + w - .012, ln); st = max(s, 0); j = R.uniform(-.05, .05); lf = lift * R.uniform(.8, 1.5); uo = R.random()
                if e - st > .03:
                    k = lambda u, tt: a0.lerp(a1, u / ln) if tt == 0 else b0.lerp(b1, min(1, max(0, ((a0.lerp(a1, u / ln) + up * cl) - b0).dot(d) / max((b1 - b0).length, 1e-4))))
                    p, q = k(st, 0) + up * j + nrm * lf, k(e, 0) + up * j + nrm * lf; p2, q2 = k(st, 1) + nrm * .012, k(e, 1) + nrm * .012; dn = -nrm * .03; U = lambda z: uo + z / MPU
                    face([p, q, q2, p2], [(U(st), v0), (U(e), v0), (U(e), v1), (U(st), v1)]); face([p + dn, q + dn, q, p], [(U(st), v0), (U(e), v0), (U(e), v0 + .003), (U(st), v0 + .003)])
                    face([p2, p2 + dn, p + dn, p][::-1], [(U(st), v1), (U(st) + .002, v1), (U(st) + .002, v0), (U(st), v0)][::-1]); face([q, q + dn, q2 + dn, q2][::-1], [(U(e), v0), (U(e) + .002, v0), (U(e) + .002, v1), (U(e), v1)][::-1])
                s += w
            continue
        ns = max(1, round(ln / seg)); jl = [R.uniform(-.055, .045) for _ in range(ns + 1)]; lf = [lift * R.uniform(.75, 1.35) for _ in range(ns + 1)]; low, high, uu = [], [], []
        for s in range(ns + 1):
            f = s / ns; low.append(a0.lerp(a1, f) + up * jl[s] + nrm * lf[s]); high.append(b0.lerp(b1, f) + nrm * .01); uu.append((off + (x0 + ln * f) / MPU, off + ((b0.lerp(b1, f) - P0).dot(d)) / MPU))
        for s in range(ns):
            face([low[s], low[s + 1], high[s + 1], high[s]], [(uu[s][0], v0), (uu[s + 1][0], v0), (uu[s + 1][1], v1), (uu[s][1], v1)])
            dn = -nrm * (lift * .95) + up * .01; face([low[s] + dn, low[s + 1] + dn, low[s + 1], low[s]], [(uu[s][0], v0), (uu[s + 1][0], v0), (uu[s + 1][0], v0 + .004), (uu[s][0], v0 + .004)])
OV = .8; EX0, EX1, EY0, EY1 = X0 - OV, X1 + OV, Y0 - OV, Y1 + OV; EZ, RZ, RY = 3.78, 8.35, .5; HG = .78                 # eaves, ridge; HG = height share where the hips end in smoke gablets
hx = 2.95; gx0, gx1 = -hx, hx; zg = EZ + (RZ - EZ) * HG; yg0, yg1 = EY0 + (RY - EY0) * HG, EY1 + (RY - EY1) * HG; ov = .32; C = 11
slope((EX0, EY0, EZ), (EX1, EY0, EZ), (gx0, yg0, zg), (gx1, yg0, zg), C); slope((gx0 - ov, yg0, zg), (gx1 + ov, yg0, zg), (gx0 - ov, RY, RZ), (gx1 + ov, RY, RZ), 3)
slope((EX1, EY1, EZ), (EX0, EY1, EZ), (gx1, yg1, zg), (gx0, yg1, zg), C); slope((gx1 + ov, yg1, zg), (gx0 - ov, yg1, zg), (gx1 + ov, RY, RZ), (gx0 - ov, RY, RZ), 3)
slope((EX1, EY0, EZ), (EX1, EY1, EZ), (gx1, yg0, zg), (gx1, yg1, zg), C); slope((EX0, EY1, EZ), (EX0, EY0, EZ), (gx0, yg1, zg), (gx0, yg0, zg), C)
# smoke gablets: dark opening, two slats, barge boards
for sx, gx in ((-1, gx0), (1, gx1)):
    tri = [(gx + sx * .02, yg0 + .1, zg), (gx + sx * .02, yg1 - .1, zg), (gx + sx * .02, RY, RZ - .08)]; tri = tri if sx > 0 else tri[::-1]; u0, v0, u1, v1 = cell("dark"); face(tri, [(u0, v0), (u1, v0), (u1, v1)])
    for f in (.22, .55): w = (yg1 - yg0) * (1 - f) - .2; box((gx + sx * .1, RY, zg + (RZ - zg) * f), (.05, w, .13), "plank", 1)
    for ya in (yg0, yg1):
        a, b = V((gx + sx * (ov + .02), ya, zg - .02)), V((gx + sx * (ov + .02), RY, RZ + .1)); d = (b - a).normalized(); w = V((0, -d.z, d.y)) * .1 * (1 if ya > RY else -1); p = [a - d * .25, b + d * .3, b + d * .3 + w * 2, a - d * .25 + w * 2]; p = p if (V(p[1]) - V(p[0])).cross(V(p[3]) - V(p[0])).x * sx > 0 else p[::-1]
        bquad(p, "plank", 1); th = V((-sx * .06, 0, 0)); bquad([p[3], p[2], p[2] + th, p[3] + th] if sx > 0 else [p[1], p[0], p[0] + th, p[1] + th], "plank", 1)
# hip and ridge covering
for (ex, ey, gx, gy) in ((EX0, EY0, gx0, yg0), (EX1, EY0, gx1, yg0), (EX1, EY1, gx1, yg1), (EX0, EY1, gx0, yg1)):
    a, b = V((ex, ey, EZ + .06)), V((gx, gy, zg + .08)); m = 7 if not HI else 14
    for i in range(m): p, q = a.lerp(b, i / m), a.lerp(b, (i + 1.12) / m); log(p + V((0, 0, .055)), q + V((0, 0, -.0)), .15, .115, n=6, caps=(1, 0), rw=1, band="plank")
n = 13 if not HI else 40; w = (gx1 - gx0 + 2 * ov) / n                       # ridge comb: weather-side shingles project past the ridge
for i in range(n):
    x = gx0 - ov + i * w; h = R.uniform(.2, .34); y = RY - .02; d = V((0, -.42, .9)); a, b = V((x + .01, y + .3, RZ - .25)), V((x + w - .01, y + .3, RZ - .25)); up = d.normalized() * (.45 + h); v0, v1 = row("shingle", R.randrange(8)); o = R.random(); q = [(o, v1), (o + w / MPU, v1), (o + w / MPU, v0), (o, v0)]
    f = [a, b, b + up, a + up]; face(f, q); t_ = V((0, .05, .03)); face([p + t_ for p in (b, a, a + up, b + up)], q)
    face([a + up, b + up, b + up + t_, a + up + t_], [(o, v0), (o + .02, v0), (o + .02, v0 + .003), (o, v0 + .003)])
# porch roof and undersides (single-sided faces would be see-through from below)
PX0, PX1 = X0 - .75, XPR + .3; PY0, PZ0, PY1, PZ1 = YP - .62, 3.0, Y0 - .5, 4.08
slope((PX0, PY0, PZ0), (PX1, PY0, PZ0), (PX0, PY1, PZ1), (PX1, PY1, PZ1), 6)
def under(p, r=1): bquad(p, "plank", r)
under([(PX1, PY0, PZ0 - .02), (PX0, PY0, PZ0 - .02), (PX0, PY1, PZ1 - .02), (PX1, PY1, PZ1 - .02)])
e = EZ - .03
under([(EX1, EY0, e), (EX0, EY0, e), (X0, Y0, ZW + .4), (X1, Y0, ZW + .4)]); under([(EX0, EY1, e), (EX1, EY1, e), (X1, Y1, ZW + .4), (X0, Y1, ZW + .4)]); under([(EX1, EY1, e), (EX1, EY0, e), (X1, Y0, ZW + .4), (X1, Y1, ZW + .4)]); under([(EX0, EY0, e), (EX0, EY1, e), (X0, Y1, ZW + .4), (X0, Y0, ZW + .4)])
for a, b, c in (((PX0, PY0), (PX0, PY1), 0), ((PX1, PY1), (PX1, PY0), 1)):                                        # porch barge boards
    za, zb = (PZ0, PZ1) if c == 0 else (PZ1, PZ0); p = [(*a, za - .16), (*b, zb - .16), (*b, zb + .1), (*a, za + .1)]; p = p[::-1] if c == 0 else p[::-1]; p = p if (V(p[1]) - V(p[0])).cross(V(p[3]) - V(p[0])).x * (1 if c else -1) > 0 else p[::-1]; bquad(p, "plank", 1); bquad([q for q in p[::-1]], "plank", 1)
# rafter tails
for x in (2.35, 3.1, 3.85, 4.6): box((x, EY0 + .42, EZ + .2), (.13, .8, .14), "plank", 0, 0, "bt")
for s, ex in ((-1, EX0), (1, EX1)):
    for y in (-1.9, -.9, .1, 1.1, 2.1, 3.0): box((ex - s * .42, y, EZ + .2), (.8, .13, .14), "plank", 0, 0, "t" + ("r" if s < 0 else "l"))
# --------------------------------------------------------------- porch timber
posts = [X0 - .05, DX - 1.05, DX + 1.05, 1.45]; yb = YP + .3
for x in posts:
    box((x, yb, 1.72), (.27, .27, 2.62), "plank", 0, 0, "td"); box((x, yb, .52), (.44, .44, .22), "stone", 2, 0, "d")
    for s in (-1, 1):
        if (x == posts[0] and s < 0) or (x == posts[-1] and s > 0): continue
        a, b = V((x + s * .08, yb, 2.35)), V((x + s * .62, yb, 2.98)); log(a, b, .075, n=4 if not HI else 8, caps=(0, 0))
box(((posts[0] + posts[-1]) / 2, yb, 3.08), (posts[-1] - posts[0] + .9, .3, .26), "plank", 0)
for i in (0, 2):
    a, b = posts[i], posts[i + 1]
    for z in (.92, 1.5): log((a, yb, z), (b, yb, z), .075, n=5 if not HI else 8, caps=(0, 0))
log((posts[0], yb, 3.0), (posts[0], Y0, 3.55), .1, n=5, caps=(0, 0)); log((posts[-1], yb, 3.0), (posts[-1], Y0, 3.55), .1, n=5, caps=(0, 0))
# --------------------------------------------------------------- textiles, shields, household goods
def hang(x0, x1, y, z1, z0, seg=4, bulge=.05, sub=(0, 0, 1, 1)):
    for i in range(seg):
        f0, f1 = i / seg, (i + 1) / seg; b = lambda f: y - bulge * (1 + math.sin(f * 9)) * .5; X = lambda f: x0 + (x1 - x0) * f; p = [(X(f0), b(f0) - .05, z0 + .03 * math.sin(f0 * 12)), (X(f1), b(f1) - .05, z0 + .03 * math.sin(f1 * 12)), (X(f1), y, z1), (X(f0), y, z1)]
        s = (sub[0] + (sub[2] - sub[0]) * f0, sub[1], sub[0] + (sub[2] - sub[0]) * f1, sub[3]); cquad(p, "cloth", s); cquad([p[1], p[0], p[3], p[2]], "cloth", (s[2], s[1], s[0], s[3]))
hang(posts[2] + .32, posts[3] - .3, yb - .1, 1.62, .62)                                            # blanket airing on the rail
cquad([(posts[2] + .32, yb - .1, 1.62), (posts[3] - .3, yb - .1, 1.62), (posts[3] - .3, yb + .12, 1.6), (posts[2] + .32, yb + .12, 1.6)], "cloth", (0, .4, 1, .6))
def shield(c, w, h, n=(0, -1, 0), roll=0.0):
    c, n = V(c), V(n); s = V((0, 0, 1)).cross(n).normalized() ; k = 14 if HI else 10; u0, v0, u1, v1 = cell("shield"); up = V((0, 0, 1)); ring = []
    for i in range(k): t = 2 * math.pi * i / k; ring.append((math.cos(t), math.sin(t)))
    pt = lambda a, b, o: c + s * (a * w / 2) + up * (b * h / 2) + n * o; U = lambda a, b: ((u0 + u1) / 2 + (u1 - u0) * .485 * a, (v0 + v1) / 2 + (v1 - v0) * .485 * b); base = len(verts); verts.append(pt(0, 0, .16)); verts.extend(pt(a, b, .03) for a, b in ring)
    for i in range(k): j = (i + 1) % k; face(None, [U(0, 0), U(*ring[i]), U(*ring[j])], True, [base, base + 1 + i, base + 1 + j])
    for i in range(k): j = (i + 1) % k; face([pt(*ring[j], .03), pt(*ring[i], .03), pt(*ring[i], -.03), pt(*ring[j], -.03)], [U(0, .95)] * 4)
shield((2.02, Y0 - t - .1, 2.5), .82, 1.3); shield((posts[0], yb - .2, 1.98), .74, 1.16); shield((X1 + t + .1, .15, 2.55), .85, 1.35, (1, 0, 0))
def lathe(c, prof, n, k="pottery"):
    c = V(c); u0, v0, u1, v1 = cell(k); n = n if not HI else n * 2; base = len(verts); H = prof[-1][1]
    for r, z in prof:
        for i in range(n): t = 2 * math.pi * i / n; verts.append(c + V((r * math.cos(t), r * math.sin(t), z)))
    for j in range(len(prof) - 1):
        for i in range(n):
            i2 = (i + 1) % n; va, vb = v0 + (v1 - v0) * prof[j][1] / H, v0 + (v1 - v0) * prof[j + 1][1] / H; ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            face(None, [(ua, va), (ub, va), (ub, vb), (ua, vb)], True, [base + j * n + i, base + j * n + i2, base + (j + 1) * n + i2, base + (j + 1) * n + i])
    r, z = prof[-1]; u0, v0, u1, v1 = cell("dark"); face([c + V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z - .04)) for i in range(n)], [(u0 + .01, v0 + .01)] * n)
jar = [(.17, 0), (.36, .3), (.43, .62), (.33, .95), (.2, 1.08), (.26, 1.18)]
lathe((X0 + .55, Y0 - .95, .42), jar, 9); lathe((X0 + 1.25, Y0 - .8, .42), [(a * .72, b * .72) for a, b in jar], 8); lathe((2.35, Y0 - .85, 0), [(a * .85, b * .8) for a, b in jar], 8)
for j, cnt in enumerate((5, 4, 3)):                                          # firewood under the side eave
    for i in range(cnt): r = R.uniform(.12, .16); y = 1.35 + i * .31 + j * .155; log((X1 + .42, y, .15 + j * .265), (X1 + 1.38 + R.uniform(-.08, .08), y, .15 + j * .265), r, n=6 if not HI else 10)
for y in (1.12, 2.86): box((X1 + .95, y, .5), (.12, .12, 1.0), "plank", 1, 0, "d")
box((-.35, Y0 - .62, .84), (1.7, .42, .1), "plank", 2); [box((-.35 + s * .66, Y0 - .62, .6), (.12, .34, .38), "plank", 0, 0, "td") for s in (-1, 1)]
log((4.35, -4.15, 0), (4.35, -4.15, .5), .3, .28, n=8, caps=(0, 1))

# --------------------------------------------------------------- hand-built irregularity
for v in verts:
    if v.z > EZ - .1: k = (v.z - EZ) / (RZ - EZ); v.z -= .2 * max(0, 1 - (v.x / 4.6) ** 2) * k; v.y += .05 * math.sin(v.x * 1.1) * k
    if v.z > .1 and abs(v.x) < 7: v.x += .02 * math.sin(v.z * 2.1 + v.y); v.y += .02 * math.sin(v.z * 1.7 + v.x)

# --------------------------------------------------------------- scene, material, export
bpy.ops.wm.read_factory_settings(use_empty=True); name = "dac_house" + ("_high" if HI else "")
me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.uv_layers.new(name="UVMap"); flat = [c for f in uvs for uv in f for c in uv]; me.uv_layers[0].data.foreach_set("uv", flat); me.polygons.foreach_set("use_smooth", smooth); me.validate(verbose=False); me.update()
ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
m = bpy.data.materials.new("dac_house_trim"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .88; bs.inputs["Metallic"].default_value = 0
def img(f, nc): i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(HERE / "textures" / f)); i.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"; return i
b_ = img("dac_house_base.png", 0); b_.image.alpha_mode = "CHANNEL_PACKED"; nt.links.new(b_.outputs["Color"], bs.inputs["Base Color"])
n_ = img("dac_house_norm.png", 1); n_.image.alpha_mode = "CHANNEL_PACKED"; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n_.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"]); m.use_backface_culling = True
me.materials.append(m)
for nme, loc in (("prop-smoke", (gx0 - .1, RY, RZ - .35)), ("prop-door", (DX, YP - .9, 0))):
    e_ = bpy.data.objects.new(nme, None); e_.empty_display_size = .4; e_.location = loc; e_.parent = ob; bpy.context.scene.collection.objects.link(e_)
tris = sum(len(f) - 2 for f in faces); print(f"MODEL {name}: verts {len(verts)} faces {len(faces)} tris {tris}")
out = pathlib.Path(A.out); out.mkdir(parents=True, exist_ok=True); bpy.context.scene["zeroad"] = json.dumps(dict(source="assets/dacian_house/build_model.py", detail=A.detail))
bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{name}.blend"), relative_remap=True, compress=True)
bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB", export_yup=True, export_extras=True, export_apply=True, export_image_format="AUTO")
