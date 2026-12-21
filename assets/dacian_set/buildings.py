# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The Dacian building set, one function per building, assembled from kit.py. What is evidence and what is interpretation: docs/ART_DIRECTION.md.
blender -b --factory-startup -P buildings.py -- [names...]      writes models/<name>.blend and .glb (the models are CC BY-SA 3.0)
"""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import Kit, V, UP, DEEP, N, HERE
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def plinth(K, x0, x1, y0, y1, z, band="rubble", w=.5):
    K.ring(rect(x0, x1, y0, y1), DEEP, 0, band); K.ring(rect(x0, x1, y0, y1), 0, z, band); K.curb(x0, x1, y0, y1, w, z)


def house(K, mirror=1, tall=0.0, cloth=(0, 1), plaster="right"):
    """Two-room beam house (terrace IV, Sarmizegetusa Regia): stone base, notched beams, one room plastered, shingle roof, porch."""
    X0, X1, Y0, Y1, ZF, ZW, XP = -5.1, 5.1, -2.5, 3.5, .75, 3.95, 1.25; g = .3; plinth(K, X0 - g, X1 + g, Y0 - g, Y1 + g, ZF); K.ring(rect(X0 - g, 1.75, -4.35, Y0), 0, .42, "ashlar", 3, skip=(2,)); K.ring(rect(X0 - g, 1.75, -4.35, Y0), DEEP, 0, "rubble", skip=(2,)); K.flat(X0 - g, 1.75, -4.35, Y0, .42, "plank", 1, strip=.62)
    DX = -2.55; K.box((DX, -4.62, .12), (1.9, .62, .24), "ashlar", 2, .02, "d"); K.box((DX, Y0 - g - .2, .57), (1.75, .5, .32), "ashlar", 1, 0, "db")
    K.logwall((X0, Y0), (XP, Y0), ZF, ZW, 7, (0, -1), [(DX - X0 - .75, DX - X0 + .75, 3.1)], (1, 0)); K.logwall((X0, Y1), (XP, Y1), ZF, ZW, 7, (0, 1), ends=(1, 0)); K.logwall((X0, Y0), (X0, Y1), ZF, ZW, 7, (-1, 0), shift=.5); K.box((X0 - .02, .5, ZF + .1), (.16, 6, .3), "plank", 0, 0, "br")
    K.daubwall((XP, Y0 - .1), (X1 + .1, Y0 - .1), ZF, ZW, (0, -1), posts=1); K.daubwall((X1 + .1, Y0 - .1), (X1 + .1, Y1 + .1), ZF, ZW, (1, 0)); K.daubwall((X1 + .1, Y1 + .1), (XP, Y1 + .1), ZF, ZW, (0, 1), posts=1)
    q = V((X1 + .13, .1, 1.15)); K.cquad([q + V((0, a, b)) for a, b in ((-.75, -.35), (.7, -.35), (.55, .55), (-.4, .6))], "wattle", (0, 0, .5, .6), out=(1, 0, 0))      # fallen plaster shows the nailed wattle
    K.window((3.2, Y0 - .12, 2.45), .95, .9, shutter=1); K.door((DX, Y0 - .05, ZF), 1.3, 2.3)
    EX, EY0, EY1, EZ, RZ = 5.9, -3.3, 4.3, 3.78, 8.3 + tall; HG = .78; zg = EZ + (RZ - EZ) * HG; hx = 2.95; y0g, y1g, ry = EY0 + (.5 - EY0) * HG, EY1 + (.5 - EY1) * HG, .5; ov = .32
    for s, ey, gy in ((-1, EY0, y0g), (1, EY1, y1g)):
        K.slope((-EX, ey, EZ), (EX, ey, EZ), (-hx, gy, zg), (hx, gy, zg), "shingle", None, 2.4, sag=.14); K.slope((-hx - ov, gy, zg), (hx + ov, gy, zg), (-hx - ov, ry, RZ), (hx + ov, ry, RZ), "shingle", 1, 2.2, sag=.14)
    for s in (-1, 1):
        K.slope((s * EX, EY0, EZ), (s * EX, EY1, EZ), (s * hx, y0g, zg), (s * hx, y1g, zg), "shingle", None, 2.6); a, b, c = (s * (hx + .02), y0g, zg), (s * (hx + .02), y1g, zg), (s * (hx + .02), ry, RZ - .06); K.cquad([a, b, c, c], "dark", out=(s, 0, 0)); K.beam((s * (hx + .1), y0g * .55 + ry * .45, zg + .45), (s * (hx + .1), y1g * .55 + ry * .45, zg + .45), .05, .16, caps=False)
        for gy, ey in ((y0g, EY0), (y1g, EY1)): K.ridgecap((s * EX, ey, EZ + .1), (s * hx, gy, zg + .1)); K.beam((s * (hx + ov), gy + (gy - ry) * .15, zg - .15), (s * (hx + ov), ry, RZ + .14), .07, .24, r=1, caps=False)
    n = 11; w = (2 * hx + 2 * ov) / n
    for i in range(n):                                                    # ridge comb: weather-side shingles project past the ridge
        x = -hx - ov + i * w; h = K.R.uniform(.5, .72); a, b = V((x, ry + .1, RZ - .28)), V((x + w * .94, ry + .1, RZ - .28)); u = V((0, -.3, .95)) * h
        for o in (-1, 1): v0, v1 = K.row("shingle", i % 2); c = K.R.random(); K.face([a, b, b + u, a + u], [(c, v0), (c + .05, v0), (c + .05, v0 + .03), (c, v0 + .03)], (0, o, 0))
    K.eave(X0, X1, Y0, Y1, -EX, EX, EY0, EY1, EZ - .02, ZW + .3)
    PZ0, PZ1 = 3.0, 4.1; K.slope((X0 - .75, -4.97, PZ0), (2.05, -4.97, PZ0), (X0 - .75, -3.0, PZ1), (2.05, -3.0, PZ1), "shingle", 2, 2.5)
    for x in (X0 - .75, 2.05): K.beam((x, -5.02, PZ0 + .04), (x, -3.05, PZ1 + .06), .07, .26, r=1)
    px = (X0 - .05, DX - 1.05, DX + 1.05, 1.45); yb = -4.05
    for x in px: K.post((x, yb), .42, 3.0, .26, 0); K.box((x, yb, .52), (.44, .44, .2), "ashlar", 2, 0, "d")
    K.beam((px[0] - .5, yb, 3.07), (px[3] + .5, yb, 3.07), .28, .24)
    for i in (0, 2): [K.beam((px[i], yb, z), (px[i + 1], yb, z), .12, caps=False) for z in (.95, 1.5)]
    a, b = (px[2] + .3, yb - .12, 1.6), (px[3] - .3, yb - .12, 1.6); K.cloth(a, b, 1.0); K.shield((2.05, Y0 - .24, 2.5), .85, 1.35); K.shield((px[0], yb - .2, 2.0), .74, 1.16)
    K.jar(X0 + .55, -3.4, .42); K.jar(X0 + 1.2, -3.2, .42, .75); K.jar(2.4, -3.35, 0, .85); K.logpile(X1 + .85, 2.0, 1.1, (4, 3, 2), .16, "x"); K.box((-.3, -3.15, .85), (1.7, .42, .1), "plank", 2); K.log((4.3, -4.1, -.2), (4.3, -4.1, .5), .3, .28, 7, (0, 1)); K.prop("smoke", (hx, ry, RZ - .4))
    if mirror < 0:
        for v in K.verts: v.x = -v.x
        K.faces = [f[::-1] for f in K.faces]; K.uvs = [u[::-1] for u in K.uvs]; K.props = {k: ((-p[0], p[1], p[2]), r) for k, (p, r) in K.props.items()}
    K.weather()


def civil_centre(K):
    """Royal terrace: limestone podium and stairway, 20-sided porched hall in two storeys, tower and granary annexes, standards."""
    S = 11.5; z = 1.2; K.ring(rect(-S, S, -S, S), DEEP, z, "ashlar", 3); K.curb(-S, S, -S, S, .7, z); K.flat(-S + .7, S - .7, -S + .7, S - .7, z, "ashlar", strip=2.0); K.stairs(-3.0, 3.0, -S - 2.0, -S + .05, z, 5)
    for x in (-3.45, 3.45): K.box((x, -S - .75, .5), (.9, 2.3, 1.9), "ashlar", 2, 0, "d")
    for x0, x1, y0, y1 in ((-S, -3.9, -S, -S + .55), (3.9, S, -S, -S + .55), (-S, -S + .55, -S, 2.6), (S - .55, S, -S, 3.0)): K.box(((x0 + x1) / 2, (y0 + y1) / 2, z + .32), (x1 - x0, y1 - y0, .64), "ashlar", 0, 0, "d")
    c = (0, .6); n = 20; P = lambda r, i: (c[0] + r * math.cos(2 * math.pi * (i + .5) / n), c[1] + r * math.sin(2 * math.pi * (i + .5) / n)); R1, RP, R2 = 5.9, 7.4, 5.0; door = [i for i in range(n) if abs(i - 14.5) < 1]                                   # sides facing the stairway
    ring = [P(R1, i) for i in range(n)]; K.ring([P(RP + .25, i) for i in range(n)], z, z + .3, "ashlar", 3); f = [P(RP + .25, i) for i in range(n)]; v0, v1 = K.row("rubble"); K.face([(*p, z + .3) for p in f], [(p[0] / 12, v0 + (v1 - v0) * (.5 + p[1] / 20)) for p in f], UP); zf = z + .3
    K.ring(ring, zf, zf + .55, "ashlar", 3); K.ring(ring, zf + .55, 5.3, "daub", single=True)
    for i in range(n):
        o = V((*P(1, i), 0)) - V((*c, 0)); K.post(P(R1 + .03, i), zf, 5.2, .26, 0, back=o)
        if i % 2 == 0 and i not in (14,): p = P(RP, i); K.post(p, zf, 3.95, .24, 0); K.box((*p, zf + .12), (.42, .42, .24), "ashlar", 2, 0, "d")
        K.beam((*P(RP, i), 4.0), (*P(RP, i + 1), 4.0), .22, caps=False)
    m = c[1] - R1 * math.cos(math.pi / n); K.door((0, m - .06, zf), 2.1, 2.9, leaf=2, frame=.3, discs=True)
    for x in (-1.75, 1.75): K.post((x, c[1] - RP - .3), zf, 4.25, .34, 2)
    K.cone(c, RP + .85, 3.75, R2 + .1, 5.55, n, "shingle", 2, phase=math.pi / n); K.gable(-1.9, 1.9, c[1] - RP - .9, c[1] - RP + 1.6, 4.25, 5.75, "shingle", "y", .3, seg=0, layers=2)      # porch over the entrance
    up = [P(R2, i) for i in range(n)]; K.ring(up, 5.1, 7.6, "daub", single=True)
    for i in range(n):
        o = V((*P(1, i), 0)) - V((*c, 0)); K.post(P(R2 + .02, i), 5.4, 7.6, .22, 0, back=o)
        if i % 4 == 1: a, b = V((*P(R2, i), 0)), V((*P(R2, i + 1), 0)); q = (a + b) / 2; w = (q - V((*c, 0))).normalized(); K.window(q + UP * 6.6, .7, .8, (w.x, w.y))
    K.cone(c, R2 + 1.25, 7.3, .55, 12.6, n, "shingle", 4, phase=math.pi / n); K.cone(c, 1.05, 12.75, .12, 14.0, 8, "shingle", 1); K.lathe((*c, 12.5), [(.5, 0), (.5, .35)], 8, "dark", top=None); K.log((*c, 13.8), (*c, 14.9), .07, .04, 5, (0, 0), 2, "plank"); K.draco((*c, 14.9), 1, 1.5)
    # north-west annex: small tower with stone base, plastered brick and tile roof
    X, Y, w = -8.3, 8.3, 2.7; b = rect(X - w, X + w, Y - w, Y + w); K.ring(b, z, z + 2.0, "ashlar", 3, .12); K.curb(X - w + .1, X + w - .1, Y - w + .1, Y + w - .1, .3, z + 2.0); b2 = rect(X - w + .32, X + w - .32, Y - w + .32, Y + w - .32); K.ring(b2, z + 2, z + 2.8, "brick"); K.ring(b2, z + 2.8, 9.0, "daub"); K.box((X, Y, 5.95), (2 * w - .5, 2 * w - .5, .22), "plank", 0, 0, "td"); K.window((X, Y - w + .3, 7.4), .8, 1.0); K.window((X - w + .3, Y, 7.4), .8, 1.0, (-1, 0)); K.window((X, Y + w - .3, 7.4), .8, 1.0, (0, 1)); K.hip(X - w - .45, X + w + .45, Y - w - .45, Y + w + .45, 8.85, 11.2, 0, "tile", 0); K.door((X + .2, Y - w + .02, z), 1.0, 1.75)
    # north-east annex: raised log granary
    X, Y = 8.2, 8.4; [K.box((X + a, Y + b_, z + .35), (.6, .6, .7), "ashlar", 2, 0, "td") for a in (-1.9, 1.9) for b_ in (-1.7, 1.7)]; K.flat(X - 2.5, X + 2.5, Y - 2.3, Y + 2.3, z + .72, "plank", 1, down=True, strip=1.2); K.box((X, Y, z + .84), (5.2, 4.8, .24), "plank", 0, 0, "d"); q = rect(X - 2.3, X + 2.3, Y - 2.1, Y + 2.1); zz = z + .95
    for i in range(4): j = (i + 1) % 4; K.logwall(q[i], q[j], zz, zz + 2.4, 5, (V((*q[i], 0)) + V((*q[j], 0))) / 2 - V((X, Y, 0)), shift=.5 * (i % 2), ext=.32)
    K.hip(X - 3.0, X + 3.0, Y - 2.8, Y + 2.8, 4.3, 7.4, .9, "shingle", 0); K.door((X - .4, Y - 2.2, zz), 1.0, 1.7)
    # forecourt: standards, andesite column drums, hearth, storage jars
    K.standard(-6.2, -8.6, z, 7.2, 1.7, side=-1); K.standard(6.2, -8.6, z, 7.2, 1.7); [K.drum(x, y, z, z + .42, .52) for x in (7.6, 9.4) for y in (-6.4, -4.4, -2.4)]; [K.column(x, -2.4, z + .4, z + 3.0, .26) for x in (7.6, 9.4)]; K.beam((7.1, -2.4, z + 3.1), (9.9, -2.4, z + 3.1), .34); K.drum(-8.4, -4.4, z, z + .5, 1.15, 12); [K.jar(x, y, z, s) for x, y, s in ((-9.8, 1.4, 1.15), (-10.0, 2.7, 1.0), (-8.9, 2.0, .9))]
    K.shield((-1.75, c[1] - RP - .55, 3.0), .8, 1.25); K.shield((1.75, c[1] - RP - .55, 3.0), .8, 1.25); K.prop("garrisoned", (0, c[1], 14.6)); K.prop("projectile", (0, c[1], 8.6)); K.prop("smoke", (0, c[1], 13.0)); K.weather(.015)


def storehouse(K):
    """Timber store with a hoist gable above an open front, lean-to for trunks, stone and ore in the yard."""
    x0, x1, y0, y1 = -3.6, 4.4, -2.6, 6.6; plinth(K, x0 - .25, x1 + .25, y0 - .25, y1 + .25, .5); K.flat(x0, x1, y0, y1, .5, "plank", 1, strip=.9); zw = 4.1
    K.logwall((x0, y1), (x1, y1), .5, zw, 7, (0, 1)); K.logwall((x0, y0), (x0, y1), .5, zw, 7, (-1, 0), shift=.5, ends=(0, 1)); K.logwall((x1, y0), (x1, y1), .5, zw, 7, (1, 0), shift=.5, ends=(0, 1)); K.cquad([(x0, y1 - .1, .5), (x1, y1 - .1, .5), (x1, y1 - .1, zw), (x0, y1 - .1, zw)], "dark", out=(0, -1, 0)); [K.bquad([(x, y0, .5), (x, y1, .5), (x, y1, zw), (x, y0, zw)], "log", 0, 3, out=(s, 0, 0)) for x, s in ((x0 + .05, 1), (x1 - .05, -1))]
    for x in (x0, -.95, 1.75, x1): K.post((x, y0), .5, zw, .36, 0); K.box((x, y0, .65), (.55, .55, .3), "ashlar", 2, 0, "d")
    K.beam((x0 - .6, y0, zw), (x1 + .6, y0, zw), .38, .36); K.flat(x0, x1, y0 - .1, y1, zw + .1, "plank", 0, down=True, strip=1.2)
    for a, b in ((-.95, 1), (1.75, -1), (1.75, 1), (-.95, -1)): K.beam((a, y0, zw - .95), (a + b * .8, y0, zw - .12), .16, caps=False)
    K.gable(x0, x1, y0, y1, zw - .1, 9.3, "shingle", "y", .75, "plank", 2.4, sag=.12, wall=zw); mx = (x0 + x1) / 2; K.door((mx, y0 - .06, 4.5), 1.7, 1.9, leaf=2, frame=.2); K.beam((mx, y0 + .5, 8.0), (mx, y0 - 2.0, 8.0), .26); K.beam((mx, y0 - 1.75, 7.95), (mx, y0 - 1.75, 3.5), .06, caps=False); K.box((mx, y0 - 1.75, 3.1), (.95, .75, .75), "plank", 2)
    K.slope((x0 - 3.1, y0 + .6, 2.75), (x0 - 3.1, y1 + .5, 2.75), (x0 - .1, y0 + .6, 4.3), (x0 - .1, y1 + .5, 4.3), "shingle", 3, 2.4)      # lean-to
    for y in (y0 + 1.0, 2.1, y1): K.post((x0 - 2.75, y), 0, 2.85, .26, 0)
    K.beam((x0 - 2.75, y0 + .6, 2.85), (x0 - 2.75, y1 + .4, 2.85), .26); K.logpile(x0 - 1.45, 2.4, 7.4, (4, 3, 2), .31)
    for i, (x, y, r) in enumerate(((3.0, -5.1, .1), (4.3, -5.2, -.05), (3.6, -4.2, .2))): K.box((x, y, .32), (1.15, .75, .64), "ashlar", i % 4, r, "d")       # dressed blocks
    K.box((3.6, -4.85, .95), (1.15, .75, .62), "ashlar", 0, .35, "d"); K.box((mx - .3, y0 + 1.4, 1.0), (1.3, 1.1, 1.0), "plank", 2); K.box((mx + 1.4, y0 + 1.7, .9), (1.1, 1.1, .8), "plank", 1, .2); [K.jar(x, y, .5, 1.1) for x, y in ((-2.7, -1.6), (-2.6, -.4))]; [K.jar(*p) for p in ((-3.3, -3.6, 0, 1.05), (-2.4, -3.9, 0, .8))]
    for i in range(7): a = i * .9; K.lathe((-.9 + .55 * math.cos(a) * (i > 0), -5.0 + .5 * math.sin(a) * (i > 0), 0 if i else .25), [(.42, 0), (.36, .28), (.12, .5)], 5, "iron", top=None)      # iron blooms
    K.logpile(-4.9, -3.9, 2.6, (3, 2), .27, "x"); K.shield((x1, y0 - .24, 2.6), .8, 1.25); K.cloth((mx - .85, y0 - .12, 4.42), (mx + .85, y0 - .12, 4.42), .95); K.weather()


def farmstead(K):
    """Round house (terrace V) with thatch and porch, raised granary, hayrick and wattle yard."""
    c = (-3.0, 2.6); n = 14; P = lambda r, i: (c[0] + r * math.cos(2 * math.pi * (i + .5) / n), c[1] + r * math.sin(2 * math.pi * (i + .5) / n)); R = 3.9; ring = [P(R, i) for i in range(n)]
    out = [P(R + .3, i) for i in range(n)]; K.ring(out, DEEP, 0, "rubble"); K.ring(out, 0, .5, "rubble"); K.face([(*p, .5) for p in out], [(p[0] / 12, K.row("ashlar", 2)[0] + .02 * (i % 2)) for i, p in enumerate(out)], UP); K.ring(ring, .5, 3.1, "daub", single=True); [K.post(P(R + .03, i), .5, 3.1, .22, 0, back=V((*P(1, i), 0)) - V((*c, 0))) for i in range(n)]
    K.cone(c, R + 1.35, 2.55, .35, 8.0, n, "thatch", 3, phase=math.pi / n); K.cone(c, .85, 7.55, .08, 8.7, 7, "thatch", 1); m = c[1] - R; K.door((c[0], m - .02, .5), 1.35, 2.05); K.box((c[0], m - .75, .22), (2.0, 1.2, .44), "ashlar", 2, 0, "d")
    for x in (-1.35, 1.35): K.post((c[0] + x, m - 1.5), 0, 2.7, .24, 0)
    K.gable(c[0] - 1.35, c[0] + 1.35, m - 1.5, m + 1.2, 2.75, 4.35, "thatch", "y", .35, seg=0, layers=1)
    X, Y, a, b = 4.6, 3.9, 2.1, 2.7; [K.log((X + i, Y + j, -.4), (X + i, Y + j, 1.35), .2, .17, 6, (0, 0)) for i in (-a, a) for j in (-b, 0, b)]; [K.lathe((X + i, Y + j, 1.32), [(.42, 0), (.42, .13)], 7, "clayfloor", top="clayfloor") for i in (-a, a) for j in (-b, 0, b)]      # raised granary on capped posts
    K.box((X, Y, 1.56), (2 * a + .6, 2 * b + .6, .24), "plank", 0); q = rect(X - a, X + a, Y - b, Y + b)
    for i in range(4): j = (i + 1) % 4; K.logwall(q[i], q[j], 1.68, 3.9, 5, (V((*q[i], 0)) + V((*q[j], 0))) / 2 - V((X, Y, 0)), shift=.5 * (i % 2), ext=.3)
    K.gable(X - a, X + a, Y - b, Y + b, 3.7, 6.5, "thatch", "y", .55, "plank", 0, layers=2, wall=3.9); K.door((X, Y - b - .12, 1.7), 1.0, 1.65); K.beam((X - .3, Y - b - 1.5, 0), (X - .3, Y - b - .35, 1.7), .1); K.beam((X + .3, Y - b - 1.5, 0), (X + .3, Y - b - .35, 1.7), .1); [K.beam((X - .3, Y - b - 1.5 + 1.15 * t, 1.7 * t), (X + .3, Y - b - 1.5 + 1.15 * t, 1.7 * t), .07, caps=False) for t in (.2, .4, .6, .8)]
    K.lathe((4.9, -4.3, 0), [(1.35, 0), (1.6, .9), (1.45, 1.8), (.75, 3.0), (.12, 3.8)], 9, band=("thatch", 0), top=None); K.log((4.9, -4.3, 3.2), (4.9, -4.3, 4.7), .07, n=5, caps=(0, 0))
    K.fence([(-8.0, 1.0), (-8.0, -6.6), (-1.3, -7.0)]); K.fence([(1.2, -7.0), (7.6, -6.6), (7.7, 0.2)]); [K.jar(*p) for p in ((-6.6, -1.2, 0, 1.1), (-5.8, -1.7, 0, .95), (-6.8, -2.2, 0, .85))]; K.cloth((-6.6, -4.2, 1.7), (-3.6, -4.2, 1.7), 1.15, seg=4); [K.beam((x, -4.2, -.3), (x, -4.2, 1.85), .12) for x in (-6.7, -3.5)]; K.beam((-6.7, -4.2, 1.74), (-3.5, -4.2, 1.74), .07, caps=False)
    K.box((.4, -3.6, .28), (2.0, .7, .5), "plank", 1, .3, "t"); K.box((.4, -3.6, .44), (1.8, .5, .08), None, k="clayfloor", rot=.3, skip="d"); K.logpile(7.0, 5.0, 2.2, (3, 2, 1), .15); K.prop("smoke", (*c, 8.6)); K.weather()


def barracks(K):
    """Two-storey hall over a stone ground floor, log wing and palisaded drill yard."""
    x0, x1, y0, y1 = -9.2, 9.2, 3.0, 9.4; K.ring(rect(x0, x1, y0, y1), DEEP, 0); K.ring(rect(x0, x1, y0, y1), 0, 3.0, "ashlar", 3, .06); K.curb(x0, x1, y0, y1, .5, 3.0); w = .25; u = rect(x0 + w, x1 - w, y0 + w, y1 - w)
    for i in range(4): j = (i + 1) % 4; K.logwall(u[i], u[j], 3.0, 6.2, 6, (V((*u[i], 0)) + V((*u[j], 0))) / 2 - V((0, 6.2, 0)), shift=.5 * (i % 2))
    gx0, gx1, gy = -3.6, x1, .9; K.box(((gx0 + gx1) / 2, (gy + y0) / 2, 3.1), (gx1 - gx0, y0 - gy + .2, .24), "plank", 1, 0, "b"); xs = [gx0 + .2 + (gx1 - gx0 - .4) * i / 5 for i in range(6)]      # gallery along the yard
    for x in xs: K.post((x, gy + .15), 0, 5.75, .28, 0); K.box((x, gy + .15, .16), (.5, .5, .32), "ashlar", 2, 0, "d")
    K.beam((gx0, gy + .15, 5.8), (gx1, gy + .15, 5.8), .26); K.beam((gx0, gy + .1, 4.15), (gx1, gy + .1, 4.15), .13); K.beam((gx0, gy + .1, 3.65), (gx1, gy + .1, 3.65), .1, caps=False); [K.shield(((xs[i] + xs[i + 1]) / 2, gy - .02, 3.95), .8, 1.25) for i in range(5)]
    K.hip(x0 - .8, x1 + .8, gy - .55, y1 + .8, 5.7, 10.3, 5.2, "shingle", 2.6, sag=.14); K.eave(x0 + w, x1 - w, y0 + w, y1 - w, x0 - .8, x1 + .8, gy - .55, y1 + .8, 5.66, 6.2)
    for x in (-1.2, 5.6): K.door((x, y0 - .02, 0), 1.7, 2.35, leaf=2, frame=.28)
    [K.window((x, y0 - .02, 1.8), .55, .7) for x in (1.2, 3.2, 8.0)]; [K.window((x, y0 + .1, 4.8), .7, .85) for x in (-.9, 2.2, 5.4)]; [K.window((x, y1 - .1, 4.8), .7, .85, (0, 1)) for x in (-6, -2, 2, 6)]
    X0, X1, Y0, Y1 = -9.2, -4.4, -7.6, 3.0; K.ring(rect(X0, X1, Y0, Y1), DEEP, 0, "rubble", skip=(2,)); K.ring(rect(X0, X1, Y0, Y1), 0, .6, "rubble", skip=(2,)); K.curb(X0, X1, Y0, Y1, .4, .6); q = rect(X0 + .2, X1 - .2, Y0 + .2, Y1)      # wing
    K.logwall(q[0], q[1], .6, 3.8, 6, (0, -1)); K.logwall(q[1], q[2], .6, 3.8, 6, (1, 0), [(2.0, 3.5, 2.9), ], (1, 0), .5); K.logwall(q[3], q[0], .6, 3.8, 6, (-1, 0), ends=(0, 1), shift=.5); K.gable(X0 + .2, X1 - .2, Y0 + .2, Y1 + 1.6, 3.6, 7.0, "shingle", "y", .6, "plank", 2.4, sag=.1, wall=3.8); K.door((X1 - .2, Y0 + 2.95, .6), 1.45, 2.2, (1, 0)); K.window((X1 - .15, Y0 + 5.6, 2.4), .8, .85, (1, 0), shutter=1); K.shield((-6.8, Y0 - .02, 2.9), .95, 1.5)
    K.palisade((-4.5, -8.9), (9.4, -8.9), 2.5, gap=(4.7, 8.1)); K.palisade((9.4, -8.9), (9.4, 3.0), 2.5)
    for x in (.2, 3.6): K.post((x, -8.9), -.4, 4.2, .42, 0)
    K.beam((-.7, -8.9, 4.15), (4.5, -8.9, 4.15), .4); K.draco((1.9, -8.9, 4.4), 1, 1.5); K.cloth((.6, -9.12, 3.95), (3.2, -9.12, 3.95), .75, sub=(0, 0, 1, .5), seg=4)
    K.standard(7.7, -7.4, 0, 6.6, 1.5, side=-1)
    for x, y in ((3.2, -3.4), (6.0, -2.6)): K.post((x, y), -.3, 2.0, .22, 1); K.beam((x - .55, y, 1.45), (x + .55, y, 1.45), .12); K.shield((x, y - .16, 1.35), .7, 1.05)      # practice posts
    K.beam((-3.3, -6.6, 1.3), (-.6, -6.6, 1.3), .12); [K.post((x, -6.6), -.3, 1.4, .14) for x in (-3.2, -.7)]
    for i in range(7): x = -3.0 + i * .34; K.beam((x, -6.95, 0), (x + .05, -6.45, 2.7), .05, r=2, caps=False); K.face([(x + .05 - .07, -6.44, 2.65), (x + .05 + .07, -6.44, 2.65), (x + .07, -6.37, 3.05)], [(.63, .02), (.64, .02), (.64, .06)], (0, -1, 0)); K.face([(x + .05 - .07, -6.44, 2.65), (x + .05 + .07, -6.44, 2.65), (x + .07, -6.37, 3.05)], [(.63, .02), (.64, .02), (.64, .06)], (0, 1, 0))
    [K.jar(*p) for p in ((8.4, 1.9, 0, 1.0), (8.5, .3, 0, .85))]; K.prop("smoke", (-6.8, 0, 7.0)); K.prop("garrisoned", (0, 5.0, 10.3)); K.weather()


def tower(K):
    """Dwelling tower (Costesti-Cetatuie, Blidaru): ashlar base, plastered brick storeys, outside stair to the upper door, tile roof."""
    w = 3.9; K.ring(rect(-w - .15, w + .15, -w - .15, w + .15), DEEP, 0); K.ring(rect(-w, w, -w, w), 0, 3.5, "ashlar", 3, .14); K.curb(-w + .12, w - .12, -w + .12, w - .12, .4, 3.5); a = w - .42; q = rect(-a, a, -a, a); K.ring(q, 3.5, 4.4, "brick"); K.ring(q, 4.4, 7.4, "daub", single=True); K.ring(q, 7.4, 10.4, "daub", single=True)
    for z in (4.4, 7.4): [K.lacing(q[i], q[(i + 1) % 4], z, [(0, -1), (1, 0), (0, 1), (-1, 0)][i], 1.8, .24) for i in range(4)]
    K.door((0, -w + .02, 0), 1.35, 2.3); K.window((-1.7, -a, 6.0), .55, .95); K.window((1.7, -a, 6.0), .55, .95); [K.window((x, -a, 9.0), .55, .95) for x in (-1.7, 0, 1.7)]; [K.window((s * a, y, z), .55, .95, (s, 0)) for s in (-1, 1) for y, z in ((-1.4, 9.0), (1.4, 9.0), (-1.4, 6.0))]; [K.window((x, a, z), .55, .95, (0, 1)) for x, z in ((-1.4, 9.0), (1.4, 9.0), (0, 6.0))]
    g = w + .35; K.box((0, 0, 10.5), (2 * g, 2 * g, .3), "plank", 0); [K.beam((x, s * (a - .1), 9.75), (x, s * (g - .1), 10.4), .2, caps=False) for x in (-2.4, 0, 2.4) for s in (-1, 1)]; [K.beam((s * (a - .1), x, 9.75), (s * (g - .1), x, 10.4), .2, caps=False) for x in (-2.4, 0, 2.4) for s in (-1, 1)]      # fighting gallery
    G = rect(-g + .1, g - .1, -g + .1, g - .1); K.ring(rect(-g + .1, g - .1, -g + .1, g - .1), 10.6, 11.75, "log", single=False); K.curb(-g + .06, g - .06, -g + .06, g - .06, .22, 11.76, "plank", 1); inner = rect(-2.4, 2.4, -2.4, 2.4); K.ring(inner, 10.6, 13.2, "daub", single=True); K.flat(-g, g, -g, g, 10.7, "plank", 1, strip=1.4)
    for x, y in [(x, y) for x in (-g + .2, 0, g - .2) for y in (-g + .2, 0, g - .2) if x or y]: K.post((x, y), 10.6, 13.1, .26, 0)
    for s in (-1, 1): K.beam((-g, s * (g - .2), 13.1), (g, s * (g - .2), 13.1), .28); K.beam((s * (g - .2), -g, 13.12), (s * (g - .2), g, 13.12), .28); K.shield((s * 2.05, -g - .02, 11.15), .85, 1.3); K.shield((s * (g + .02), 0, 11.15), .85, 1.3, (s, 0, 0))
    K.hip(-g - .75, g + .75, -g - .75, g + .75, 12.85, 16.7, .7, "tile", 2.6); K.eave(-g + .2, g - .2, -g + .2, g - .2, -g - .75, g + .75, -g - .75, g + .75, 12.8, 13.2)
    x0, x1 = w + .05, w + 1.35      # stone stair on the east side, timber landing at the first-floor door
    n = 8; y0, y1, top = -3.6, .7, 3.55; K.stairs(x0, x1, y0, y1, top, n); K.box(((x0 + x1) / 2, 1.55, top - .1), (x1 - x0, 1.75, .22), "plank", 1); [K.post((x, 2.25), 0, top - .1, .24, 0) for x in (x1 - .15,)]; K.beam((x1 - .06, y1, 4.5), (x1 - .06, 2.4, 4.5), .1); K.beam((x1 - .06, 2.35, top), (x1 - .06, 2.35, 4.6), .1); K.door((a + .02, 1.5, top), 1.05, 2.0, (1, 0))
    K.cloth((-.8, -g - .06, 11.7), (.8, -g - .06, 11.7), 2.3, "banner", seg=3); K.prop("garrisoned", (0, 0, 16.6)); K.prop("projectile", (0, 0, 12.2)); K.weather(.012)


WZ, WS = 7.6, 3.0                                                         # walkway height, top of the stone facing
def curtain(K, x0, x1, ends=(0, 0), hy=2.3):
    """Murus dacicus: two ashlar faces with tie-beam sockets, timber-laced clay above, plank walk with breastwork. Front = -Y."""
    ln = x1 - x0; F = lambda y, s, z0, z1, b, st=None, i=0: K.masonry((x0, s * (y - 0)) if s < 0 else (x1, s * y), (x1, s * y) if s < 0 else (x0, s * y), z0, z1, b, (0, s, 0), st, (x0, s * (y - i)) if s < 0 else (x1, s * (y - i)), (x1, s * (y - i)) if s < 0 else (x0, s * (y - i)), b == "daub")
    n = max(1, round(ln / 3)); up = hy - .3
    for s in (-1, 1):
        F(hy + .1, s, DEEP, 0, "ashlar"); F(hy, s, 0, WS, "ashlar", 3, .08); K.bquad([(x0, s * (hy - .08), WS), (x1, s * (hy - .08), WS), (x1, s * (up - .1), WS), (x0, s * (up - .1), WS)], "ashlar", 0, out=UP); F(up, s, WS, 5.3, "daub"); F(up, s, 5.3, WZ - .1, "daub")
        for z, h in ((WS + .12, 0), (5.3, 1), (WZ - .2, 1)): K.lacing((x0, s * up), (x1, s * up), z, (0, s), 1.5, .24, h)
    for x, s, on in ((x0, -1, not ends[0]), (x1, 1, not ends[1])):          # open ends show the fill of earth and rubble between the faces
        if on: K.masonry((x, -hy + .05), (x, hy - .05), DEEP, WS, "rubble", (s, 0, 0)); K.masonry((x, -up), (x, up), WS, WZ, "daub", (s, 0, 0))
    K.flat(x0, x1, -up - .3, up + .3, WZ, "plank", 1, strip=.93)
    y = -up - .22; m = max(2, round(ln / 1.5)); K.box(((x0 + x1) / 2, y, WZ + .5), (ln, .14, 1.0), "plank", 1, 0, "dlr"); K.beam((x0, y, WZ + 1.03), (x1, y, WZ + 1.03), .24, .12, r=0, caps=False)      # breastwork with merlons
    for i in range(m): x = x0 + ln * (i + .5) / m; K.box((x, y, WZ + 1.45), (ln / m * .56, .16, .78), "plank", i % 2, 0, "d"); K.beam((x, y + .16, WZ), (x, y + .16, WZ + 1.75), .13, caps=False)
    y = up + .15; K.beam((x0, y, WZ + .95), (x1, y, WZ + .95), .12, caps=False); [K.post((x0 + ln * (i + .5) / n, y), WZ, WZ + .95, .13) for i in range(n)]


def wall_long(K): curtain(K, -18, 18); [K.shield((x, -2.36, WZ + .62), .85, 1.3) for x in (-9, 0, 9)]
def wall_medium(K): curtain(K, -12, 12); [K.shield((x, -2.36, WZ + .62), .85, 1.3) for x in (-6, 6)]
def wall_short(K): curtain(K, -6, 6); K.shield((0, -2.36, WZ + .62), .85, 1.3)


def bastion(K, cx, w, d, zs, zb, roof, band="tile", para=1.25, ridge=0.0, windows=True):
    """Quadrilateral tower: ashlar, plastered brick, roofed fighting platform. w, d = half sizes; returns the platform height."""
    r = lambda a, b: rect(cx - a, cx + a, -b, b); K.ring(r(w + .12, d + .12), DEEP, 0); K.ring(r(w, d), 0, zs, "ashlar", 3, .1); K.curb(cx - w + .08, cx + w - .08, -d + .08, d - .08, .4, zs); a, b = w - .35, d - .35; K.ring(r(a, b), zs, zs + .9, "brick"); zm = (zs + .9 + zb) / 2; K.ring(r(a, b), zs + .9, zm, "daub", single=True); K.ring(r(a, b), zm, zb, "daub", single=True)
    for z in (zs + .9, zm): [K.lacing(r(a, b)[i], r(a, b)[(i + 1) % 4], z, [(0, -1), (1, 0), (0, 1), (-1, 0)][i], 1.8, .24) for i in range(4)]
    if windows: [K.window((cx + x, s * b, (zm + zb) / 2 + .05), .5, .95, (0, s)) for x in (-w * .38, w * .38) for s in (-1, 1)]
    K.box((cx, 0, zb), (2 * w + .5, 2 * d + .5, .28), "plank", 0); gw, gd = w + .15, d + .15; K.ring(rect(cx - gw, cx + gw, -gd, gd), zb + .1, zb + para, "plank"); K.ring(rect(cx - gw + .16, cx + gw - .16, -gd + .16, gd - .16)[::-1], zb + .1, zb + para, "plank"); K.curb(cx - gw, cx + gw, -gd, gd, .18, zb + para, "plank", 1); K.flat(cx - gw, cx + gw, -gd, gd, zb + .16, "plank", 1, strip=1.2); P = zb + 2.7
    for sx in (-1, 1):
        for sy in (-1, 1): K.post((cx + sx * (gw - .14), sy * (gd - .14)), zb, P, .28, 0)
        for t in (-.42, .42): K.box((cx + sx * gw, t * 2 * gd * .5, zb + para + .42), (.16, gd * .42, .84), "plank", 1, 0, "d")
        for t in (-.42, .42): K.box((cx + t * gw, sx * gd, zb + para + .42), (gw * .42, .16, .84), "plank", 0, 0, "d")
    [K.beam((cx - gw - .2, s * (gd - .14), P), (cx + gw + .2, s * (gd - .14), P), .28) for s in (-1, 1)]; [K.beam((cx + s * (gw - .14), -gd - .2, P + .02), (cx + s * (gw - .14), gd + .2, P + .02), .28) for s in (-1, 1)]
    e = .75; K.hip(cx - gw - e, cx + gw + e, -gd - e, gd + e, P - .1, P + roof, ridge, band, 0); K.eave(cx - gw + .2, cx + gw - .2, -gd + .2, gd - .2, cx - gw - e, cx + gw + e, -gd - e, gd + e, P - .14, P + .2); return zb


def wall_tower(K):
    """Curtain tower, 8 m square like towers 1-3 at Blidaru; also the corner piece of the wall set."""
    bastion(K, 0, 4.0, 4.0, 3.5, 10.0, 3.2); [K.shield((0, s * 4.32, 10.75), .9, 1.4, (0, s, 0)) for s in (-1, 1)]; K.prop("garrisoned", (0, 0, 15.8)); K.prop("projectile", (0, 0, 11.6)); K.weather(.01)


def wall_gate(K):
    """Gate between two stone-based towers with a roofed timber gallery. The 12 m passage is a gameplay size; ancient gates were narrower."""
    for s in (-1, 1): bastion(K, s * 9.6, 3.6, 3.3, 3.5, 9.4, 2.9)
    st = K.R.getstate(); curtain(K, -18, -13.2, (0, 1)); curtain(K, 13.2, 18, (1, 0))
    for s in (-1, 1): K.masonry((s * 6.02, -2.9), (s * 6.02, 2.9), 0, 6.0, "ashlar", (-s, 0, 0), 3); K.box((s * 5.95, 0, 3.1), (.3, 6.0, 6.2), "ashlar", 0, 0, "tdlr"); [K.post((s * 5.75, y), 0, 6.2, .5, 0) for y in (-2.6, 2.6)]; [K.beam((s * 5.7, y, 4.7), (s * 4.1, y, 6.15), .3, caps=False) for y in (-2.6, 2.6)]
    for y in (-2.6, 0, 2.6): K.beam((-6.2, y, 6.45), (6.2, y, 6.45), .5, .55, r=0)
    K.box((0, 0, 6.82), (12.2, 6.2, .2), "plank", 0); H = 9.2      # gallery
    for s in (-1, 1): K.masonry((-6, s * 2.95), (6, s * 2.95), 6.9, 7.95, "plank", (0, s, 0)); K.masonry((-6, s * 2.8), (6, s * 2.8), 6.9, 7.95, "plank", (0, -s, 0)); K.beam((-6, s * 2.88, 8.0), (6, s * 2.88, 8.0), .26, .14, caps=False); [K.post((x, s * 2.85), 6.9, H, .26, 0) for x in (-5.8, -2.9, 0, 2.9, 5.8)]; K.beam((-6, s * 2.85, H), (6, s * 2.85, H), .28, caps=False); K.slope((-6, s * 3.6, H - .15), (6, s * 3.6, H - .15), (-6, 0, 11.7), (6, 0, 11.7), "shingle", 3, 2.4, sag=.1)
    K.ridgecap((-6, 0, 11.8), (6, 0, 11.8), "shingle", 1.2); [K.shield((x, -3.08, 7.5), .85, 1.3) for x in (-4.35, -1.45, 1.45, 4.35)]; [K.cloth((s * 9.6 - .85, -3.62, 9.2), (s * 9.6 + .85, -3.62, 9.2), 2.6, "banner", (0, 0, 1, 1), 3) for s in (-1, 1)]; K.draco((0, -3.3, 9.6), 1, 1.8)
    q = math.radians(82)
    for nme, a in (("closed", 0), ("half", math.radians(42)), ("open", q)): K.prop("leaf_l_" + nme, (-5.5, -1.3, 0), -a * -1); K.prop("leaf_r_" + nme, (5.5, -1.3, 0), math.pi - a)
    K.prop("garrisoned", (0, 0, 11.6)); K.weather(.01)


def gate_leaf(K):
    """One door leaf hinged at the origin and extending along +X; the gate actor uses it twice. Both faces are dressed."""
    w, h = 5.45, 5.9; n = 6
    for i in range(n):
        a, b = w * i / n, w * (i + 1) / n - .03
        for s in (-1, 1): K.bquad([(a, s * .1, .12), (a, s * .1, h * (1 if i else 1)), (b, s * .1, h), (b, s * .1, .12)], "plank", (0, 2, 1)[i % 3], out=(0, s, 0))
    K.box((w / 2, 0, h), (w, .2, .06), "plank", 0, 0, "d"); [K.box((x, 0, h / 2), (.04, .2, h - .2), "plank", 0, 0, "td") for x in (0, w)]
    for z in (1.0, 3.0, 5.0): [K.box((w / 2, s * .16, z), (w, .14, .34), "plank", 1, 0, "b" if s < 0 else "f") for s in (-1, 1)]; K.box((w * .42, -.25, z), (w * .84, .04, .16), None, k="iron", skip="b")
    for x in (w * .3, w * .72): q = .52; K.cquad([(x - q, -.24, 4 - q), (x + q, -.24, 4 - q), (x + q, -.24, 4 + q), (x - q, -.24, 4 + q)], "disc", (.08, .08, .92, .92), out=(0, -1, 0))


BUILD = dict(house_a=(87, house), house_b=(41, lambda K: house(K, -1, .35)), civil_centre=(12, civil_centre), storehouse=(23, storehouse), farmstead=(31, farmstead), barracks=(47, barracks), defense_tower=(58, tower), wall_long=(61, wall_long), wall_medium=(62, wall_medium), wall_short=(63, wall_short), wall_tower=(64, wall_tower), wall_gate=(65, wall_gate), wall_gate_leaf=(66, gate_leaf))


def export(name, K, out):
    import bpy
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in K.verts], [], K.faces); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for f in K.uvs for uv in f for c in uv]); me.polygons.foreach_set("use_smooth", K.smooth); bad = me.validate(verbose=False); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); m = bpy.data.materials.new("dac_trim"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .88; bs.inputs["Metallic"].default_value = 0; m.use_backface_culling = True; me.materials.append(m)
    def tex(f, nc): i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(HERE / "textures" / f), check_existing=True); i.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"; i.image.alpha_mode = "CHANNEL_PACKED"; return i
    b = tex("dac_trim.png", 0); nt.links.new(b.outputs["Color"], bs.inputs["Base Color"]); q = tex("dac_trim_norm.png", 1); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(q.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    for k, (loc, rot) in K.props.items(): e = bpy.data.objects.new(k, None); e.empty_display_size = .4; e.location = loc; e.rotation_euler = (0, 0, rot); e.parent = ob; bpy.context.scene.collection.objects.link(e)
    bpy.context.scene["zeroad"] = "assets/dacian_set/buildings.py " + name; out.mkdir(parents=True, exist_ok=True); bpy.context.view_layer.objects.active = ob; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(out / f"{name}.blend"), relative_remap=True, compress=True)
    nt.links.remove(bs.inputs["Normal"].links[0]); b.image.scale(1024, 1024)      # the GLB is self-contained with a half-size colour sheet; full textures stay shared
    bpy.ops.export_scene.gltf(filepath=str(out / f"{name}.glb"), export_format="GLB", export_yup=True, export_extras=True, export_image_format="AUTO"); return bad


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in names or BUILD:
        seed, fn = BUILD[n]; K = Kit(seed); fn(K); bad = export(n, K, HERE / "models"); lo = [min(v[i] for v in K.verts) for i in range(3)]; hi = [max(v[i] for v in K.verts) for i in range(3)]; print("MODEL", n, "tris", K.tris(), "size", [round(b - a, 1) for a, b in zip(lo, hi)], "top", round(hi[2], 1), "fixed" if bad else "", flush=True)
