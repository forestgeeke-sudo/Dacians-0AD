# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The Dacian building set, one function per building, assembled from kit.py. What is evidence and what is interpretation: docs/ART_DIRECTION.md.
blender -b --factory-startup -P buildings.py -- [names...]      writes models/<name>.blend and .glb (the models are CC BY-SA 3.0)
"""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import Kit, V, UP, DEEP, N, HERE
sys.path.insert(0, str(HERE.parents[1] / "tools/blender"))
from neutral_path import neutral
from keep import commit, describe, staging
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
    EX, EY0, EY1, EZ, RZ = 5.9, -3.3, 4.3, 3.78, 8.3 + tall; ry = .5
    hx, ov = X1, EX - X1; K.gable(X0, X1, Y0, Y1, EZ, RZ, "shingle", "x", EX - X1, "plank", 2.4, sag=.14, wall=ZW)      # plain gable, as the catalogue gives for rectangular houses
    n = 19; w = (2 * hx + 2 * ov) / n
    for i in range(n):                                                    # ridge comb: weather-side shingles project past the ridge
        x = -hx - ov + i * w; h = K.R.uniform(.5, .72); a, b = V((x, ry + .1, RZ - .28)), V((x + w * .94, ry + .1, RZ - .28)); u = V((0, -.3, .95)) * h
        for o in (-1, 1): v0, v1 = K.row("shingle", i % 2); c = K.R.random(); K.face([a, b, b + u, a + u], [(c, v0), (c + .05, v0), (c + .05, v0 + .03), (c, v0 + .03)], (0, o, 0))
    K.eave(X0, X1, Y0, Y1, -EX, EX, EY0, EY1, EZ - .02, ZW + .3, ends=False)
    PZ0, PZ1 = 3.0, 4.1; K.slope((X0 - .75, -4.97, PZ0), (2.05, -4.97, PZ0), (X0 - .75, -3.0, PZ1), (2.05, -3.0, PZ1), "shingle", 2, 2.5)
    for x in (X0 - .75, 2.05): K.beam((x, -5.02, PZ0 + .04), (x, -3.05, PZ1 + .06), .07, .26, r=1)
    px = (X0 - .05, DX - 1.05, DX + 1.05, 1.45); yb = -4.05
    for x in px: K.post((x, yb), .42, 3.0, .26, 0); K.box((x, yb, .52), (.44, .44, .2), "ashlar", 2, 0, "d")
    K.beam((px[0] - .5, yb, 3.07), (px[3] + .5, yb, 3.07), .28, .24)
    for i in (0, 2): [K.beam((px[i], yb, z), (px[i + 1], yb, z), .12, caps=False) for z in (.95, 1.5)]
    a, b = (px[2] + .3, yb - .12, 1.6), (px[3] - .3, yb - .12, 1.6); K.cloth(a, b, 1.0); K.shield((2.05, Y0 - .24, 2.5), .85, 1.35); K.shield((px[0], yb - .2, 2.0), .74, 1.16)
    K.jar(X0 + .55, -3.4, .42); K.jar(X0 + 1.2, -3.2, .42, .75); K.jar(2.4, -3.35, 0, .85); K.logpile(X1 + .85, 2.0, 1.1, (4, 3, 2), .16, "x"); K.box((-.3, -3.15, .85), (1.7, .42, .1), "plank", 2); K.log((4.3, -4.1, -.2), (4.3, -4.1, .5), .3, .28, 7, (0, 1)); K.prop("smoke", (3.0, ry, RZ - .2))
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


def woodland_hamlet(K):
    """Outlying homestead that gathers wood and food: low log hut, open shed full of split logs, small raised store, rack of drying hides. The house and the stores have evidence; the hamlet as a collecting place is a game idea."""
    x0, x1, y0, y1 = -6.0, -1.9, -1.3, 4.1; plinth(K, x0 - .25, x1 + .25, y0 - .25, y1 + .25, .4); q = rect(x0, x1, y0, y1); mx = (x0 + x1) / 2; zw = 2.75
    K.logwall(q[0], q[1], .4, zw, 5, (0, -1), [(1.4, 2.7, 2.35)]); [K.logwall(q[i], q[(i + 1) % 4], .4, zw, 5, o, shift=.5 * (i % 2)) for i, o in ((1, (1, 0)), (2, (0, 1)), (3, (-1, 0)))]
    K.gable(x0, x1, y0, y1, zw - .12, 5.9, "shingle", "y", .8, "plank", 2.4, sag=.14, wall=zw); K.door((mx, y0 - .04, .4), 1.15, 1.85); K.box((mx, y0 - .6, .18), (1.7, .7, .3), "ashlar", 2, 0, "d"); K.window((x0 - .14, 1.6, 1.75), .7, .65, (-1, 0))
    for s in (-1, 1): K.beam((mx - s * .55, y0 - .84, 5.5), (mx + s * .62, y0 - .84, 6.9), .14)      # crossed gable boards
    K.shield((x1 - .45, y0 - .27, 1.9), .7, 1.1)
    a, b, c, d = -1.0, 6.2, 1.5, 4.5; zf, zb = 3.35, 2.25                    # open shed, high side to the front
    for x in (a, (a + b) / 2, b): K.post((x, c), -.3, zf, .28, 0); K.post((x, d), -.3, zb, .26, 0)
    K.beam((a - .4, c, zf + .05), (b + .4, c, zf + .05), .26); K.beam((a - .4, d, zb + .05), (b + .4, d, zb + .05), .24); K.slope((b + .5, d + .6, zb - .02), (a - .5, d + .6, zb - .02), (b + .5, c - .75, zf + .48), (a - .5, c - .75, zf + .48), "shingle", 4, 2.4)
    K.masonry((b, d), (a, d), 0, zb, "plank", (0, 1, 0)); K.masonry((a, d - .06), (b, d - .06), 0, zb, "plank", (0, -1, 0))
    K.logpile(.75, 3.35, 3.0, (6, 5, 4, 3), .24, "x"); K.logpile(4.4, 3.35, 3.0, (6, 5, 4, 3, 2), .24, "x"); [K.beam((x, 2.0, -.2), (x, 2.0, 1.75), .13) for x in (-.6, 2.15, 3.0, 5.85)]
    X, Y, h = 4.7, -2.3, 1.15; [K.log((X + i, Y + j, -.4), (X + i, Y + j, 1.2), .17, .14, 6, (0, 0)) for i in (-h, h) for j in (-h, h)]; [K.lathe((X + i, Y + j, 1.17), [(.36, 0), (.36, .12)], 7, "clayfloor", top="clayfloor") for i in (-h, h) for j in (-h, h)]      # raised store on capped posts
    K.box((X, Y, 1.4), (2 * h + .5, 2 * h + .5, .2), "plank", 0); g = rect(X - h, X + h, Y - h, Y + h)
    for i in range(4): j = (i + 1) % 4; K.masonry(g[i], g[j], 1.5, 3.0, "daub", (V((*g[i], 0)) + V((*g[j], 0))) / 2 - V((X, Y, 0)), single=True); K.post(g[i], 1.5, 3.05, .2, 0)
    K.hip(X - h - .5, X + h + .5, Y - h - .5, Y + h + .5, 2.95, 4.5, 0, "shingle", 2.5); K.door((X, Y - h - .06, 1.5), .75, 1.15); ladder(K, (X, Y - h - 1.25, 0), (X, Y - h - .15, 1.5), .55)
    for x in (-1.3, 2.3): K.post((x, -3.4), -.3, 2.05, .16, 0)               # drying rack
    K.beam((-1.6, -3.4, 2.0), (2.6, -3.4, 2.0), .13); [K.cquad([(x, -3.4 + o * .05, .75 + dz), (x + .85, -3.4 + o * .05, .7), (x + .8, -3.4 + o * .02, 1.95), (x + .05, -3.4 + o * .02, 1.95)], "wattle", (0, 0, .5, .8), out=(0, o, 0)) for x, dz in ((-1.05, .1), (1.2, .05)) for o in (-1, 1)]; K.cloth((-.05, -3.4, 1.95), (1.05, -3.4, 1.95), 1.1, seg=2)
    K.logpile(-4.7, -3.7, 3.0, (4, 3, 2), .27, "x"); K.lathe((-2.35, -3.3, 0), [(.42, 0), (.38, .55)], 8, band=("log", 1), top="clayfloor"); [K.log((x, y, .1), (x + .5, y + e, .12), .1, .1, 5) for x, y, e in ((-2.9, -2.55, .2), (-2.1, -2.6, -.15), (-2.6, -4.2, .1))]
    [K.lathe((x, y, 0), [(.36, 0), (.45, .3), (.4, .55)], 8, "wattle", top="clayfloor") for x, y in ((2.7, -1.9), (2.5, -.9), (3.1, -.2))]; [K.jar(*p) for p in ((-.7, .4, 0, 1.15), (.15, .1, 0, .9), (6.1, .3, 0, 1.0))]
    K.prop("smoke", (mx, 1.2, 5.8)); K.weather()


def farmstead(K):
    """Round house with a circular porch and shingle roof (terrace V, Sarmizegetusa Regia); the raised granary, hayrick and wattle yard are ours."""
    c = (-3.2, 2.2); n = 14; P = lambda r, i: (c[0] + r * math.cos(2 * math.pi * (i + .5) / n), c[1] + r * math.sin(2 * math.pi * (i + .5) / n)); R = 3.25; Q = 4.95; ring = [P(R, i) for i in range(n)]
    out = [P(R + .3, i) for i in range(n)]; K.ring(out, DEEP, 0, "rubble"); K.ring(out, 0, .5, "rubble"); K.face([(*p, .5) for p in out], [(p[0] / 12, K.row("ashlar", 2)[0] + .02 * (i % 2)) for i, p in enumerate(out)], UP); K.ring(ring, .5, 3.1, "daub", single=True); [K.post(P(R + .03, i), .5, 3.1, .22, 0, back=V((*P(1, i), 0)) - V((*c, 0))) for i in range(n)]
    walk = [P(Q + .3, i) for i in range(n)]; K.ring(walk, DEEP, 0, "rubble"); K.ring(walk, 0, .22, "rubble"); K.face([(*p, .22) for p in walk], [(p[0] / 12, K.row("ashlar", 2)[0] + .02 * (i % 2)) for i, p in enumerate(walk)], UP)
    for i in range(n):                                                    # circular porch, open in front of the door
        if i != 10: K.post(P(Q, i), .22, 2.35, .22, 0)
        K.beam((*P(Q, i), 2.42), (*P(Q, i + 1), 2.42), .2, caps=False)
    K.cone(c, Q + .55, 2.25, .3, 7.7, n, "shingle", 4, phase=math.pi / n); K.cone(c, .7, 7.3, .06, 8.2, 7, "shingle", 1); m = c[1] - R; K.door((c[0], m - .02, .5), 1.3, 1.95); K.box((c[0], m - .55, .33), (1.7, .7, .3), "ashlar", 2, 0, "d"); K.box((c[0], c[1] - Q - .65, .08), (1.8, .7, .2), "ashlar", 1, 0, "d")
    X, Y, a, b = 5.1, 3.9, 1.8, 2.7; [K.log((X + i, Y + j, -.4), (X + i, Y + j, 1.35), .2, .17, 6, (0, 0)) for i in (-a, a) for j in (-b, 0, b)]; [K.lathe((X + i, Y + j, 1.32), [(.42, 0), (.42, .13)], 7, "clayfloor", top="clayfloor") for i in (-a, a) for j in (-b, 0, b)]      # raised granary on capped posts
    K.box((X, Y, 1.56), (2 * a + .6, 2 * b + .6, .24), "plank", 0); q = rect(X - a, X + a, Y - b, Y + b)
    for i in range(4): j = (i + 1) % 4; K.logwall(q[i], q[j], 1.68, 3.9, 5, (V((*q[i], 0)) + V((*q[j], 0))) / 2 - V((X, Y, 0)), shift=.5 * (i % 2), ext=.3)
    K.gable(X - a, X + a, Y - b, Y + b, 3.7, 6.2, "shingle", "y", .55, "plank", 0, layers=3, wall=3.9); K.door((X, Y - b - .12, 1.7), 1.0, 1.65); K.beam((X - .3, Y - b - 1.5, 0), (X - .3, Y - b - .35, 1.7), .1); K.beam((X + .3, Y - b - 1.5, 0), (X + .3, Y - b - .35, 1.7), .1); [K.beam((X - .3, Y - b - 1.5 + 1.15 * t, 1.7 * t), (X + .3, Y - b - 1.5 + 1.15 * t, 1.7 * t), .07, caps=False) for t in (.2, .4, .6, .8)]
    K.lathe((4.9, -4.3, 0), [(1.35, 0), (1.6, .9), (1.45, 1.8), (.75, 3.0), (.12, 3.8)], 9, band=("thatch", 0), top=None); K.log((4.9, -4.3, 3.2), (4.9, -4.3, 4.7), .07, n=5, caps=(0, 0))
    K.fence([(-8.0, 1.0), (-8.0, -6.6), (-1.3, -7.0)]); K.fence([(1.2, -7.0), (7.6, -6.6), (7.7, 0.2)]); [K.jar(*p) for p in ((-6.6, -1.2, 0, 1.1), (-5.8, -1.7, 0, .95), (-6.8, -2.2, 0, .85))]; K.cloth((-6.6, -4.2, 1.7), (-3.6, -4.2, 1.7), 1.15, seg=4); [K.beam((x, -4.2, -.3), (x, -4.2, 1.85), .12) for x in (-6.7, -3.5)]; K.beam((-6.7, -4.2, 1.74), (-3.5, -4.2, 1.74), .07, caps=False)
    K.box((.4, -3.6, .28), (2.0, .7, .5), "plank", 1, .3, "t"); K.box((.4, -3.6, .44), (1.8, .5, .08), None, k="clayfloor", rot=.3, skip="d"); K.logpile(7.0, 5.0, 2.2, (3, 2, 1), .15); K.prop("smoke", (*c, 8.1)); K.weather()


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
    K.hip(-g - .75, g + .75, -g - .75, g + .75, 12.85, 16.7, .7, "tile", 2.6); K.eave(-g + .2, g - .2, -g + .2, g - .2, -g - .75, g + .75, -g - .75, g + .75, 12.8, 13.2); finial(K, 0, 16.7)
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


def finial(K, x, z, side=1):
    """Wolf-headed draco on the top of a tower roof."""
    K.log((x, 0, z - .4), (x, 0, z + 1.3), .11, .08, 6, (0, 0), 2, "plank"); K.draco((x, 0, z + 1.2), side, 1.9)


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
    e = .75; K.hip(cx - gw - e, cx + gw + e, -gd - e, gd + e, P - .1, P + roof, ridge, band, 0); K.eave(cx - gw + .2, cx + gw - .2, -gd + .2, gd - .2, cx - gw - e, cx + gw + e, -gd - e, gd + e, P - .14, P + .2); finial(K, cx, P + roof, 1 if cx >= 0 else -1); return zb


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


def placed(K, fn, x=0.0, y=0.0, turn=0):
    """Run fn, then turn what it built by quarter turns about the origin and move it to x, y."""
    n = len(K.verts); keep = dict(K.props); fn(); K.props = keep; c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn % 4]
    for v in K.verts[n:]: v.x, v.y = v.x * c - v.y * s + x, v.x * s + v.y * c + y


def temple(K):
    """Sanctuary with rows of timber columns on limestone plinths and a flanked stair in the south (terrace XI, Sarmizegetusa Regia). Fewer columns than the 4 x 15 found."""
    X, Y, z = 9.0, 14.0, 1.3; K.ring(rect(-X, X, -Y, Y), DEEP, z, "ashlar", 3); K.curb(-X, X, -Y, Y, .6, z); K.flat(-X + .6, X - .6, -Y + .6, Y - .6, z, "ashlar", strip=2.0); K.stairs(-2.6, 2.6, -Y - 2.0, -Y + .05, z, 5)
    for x in (-3.05, 3.05): K.box((x, -Y - .75, .6), (.8, 2.5, 2.1), "ashlar", 2, 0, "d")
    zc = z + .4; top = 6.3; xs = (-5.7, -1.9, 1.9, 5.7); ys = [-5.4 + 2.52 * i for i in range(8)]; a, b = ys[0] - 1.1, ys[-1] + 1.1; K.ring(rect(-6.9, 6.9, a, b), z, zc, "ashlar", 2); K.curb(-6.9, 6.9, a, b, .5, zc); K.flat(-6.4, 6.4, a + .5, b - .5, zc, "plank", 1, strip=1.4)
    K.box((0, a - .45, z + .2), (4.4, .9, .4), "ashlar", 1, 0, "db")
    for x in xs:
        for j, y in enumerate(ys):
            if abs(x) > 3 or j < 2: K.drum(x, y, zc, zc + .32, .74, 9); K.log((x, y, zc + .3), (x, y, top), .37, .32, 8, (0, 0), 1); K.box((x, y, top + .08), (.95, .95, .2), "plank", 1, 0, "t")
        K.beam((x, a + .1, top + .36), (x, b - .1, top + .36), .36, .38)
    for y in ys: K.beam((-6.6, y, top + .72), (6.6, y, top + .72), .3, .32)
    R = rect(-3.7, 3.7, ys[2], ys[-1] + .3); K.ring(R, zc, top + .2, "daub", single=True); [K.post((x, y), zc, top + .2, .3, 0) for x, y in R]; K.beam((-3.75, ys[2] - .05, 4.9), (3.75, ys[2] - .05, 4.9), .22); K.door((0, ys[2] - .05, zc), 2.0, 2.9, leaf=2, frame=.3, discs=True)
    K.gable(-6.2, 6.2, a + .5, b - .5, top + .55, 11.9, "shingle", "y", 1.15, "plank", 2.6, sag=.16, wall=top + .85)
    y = a + .5 - .12; u0, v0, u1, v1 = K.cell("disc"); e = [(math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(16)]; K.face([(.95 * i, y, 8.9 + .95 * j) for i, j in e], [((u0 + u1) / 2 + (u1 - u0) * .42 * i, (v0 + v1) / 2 + (v1 - v0) * .42 * j) for i, j in e], (0, -1, 0)); y0 = a - .68
    for s in (-1, 1): K.beam((-s * .5, y0, 11.3), (s * .75, y0, 12.9), .2, .14, r=1)      # crossed gable boards
    for x0, x1 in ((xs[0], xs[1]), (xs[2], xs[3])): K.cloth((x0 + .45, ys[0] - .1, top - .05), (x1 - .45, ys[0] - .1, top - .05), 2.5, "cloth")
    for s in (-1, 1): [K.cloth((s * 5.8, ys[j] + (.45 if s > 0 else 2.07), top - .05), (s * 5.8, ys[j] + (2.07 if s > 0 else .45), top - .05), 1.7, "cloth", out=(s, 0, 0), seg=2) for j in (1, 3, 5)]
    K.box((0, -10.1, z + .45), (2.1, 1.3, .9), "ashlar", 1, 0, "d"); K.box((0, -10.1, z + .98), (2.5, 1.7, .18), "ashlar", 2); K.lathe((0, -10.1, z + 1.07), [(.2, 0), (.5, .22), (.55, .34)], 8, "pottery", top="dark")
    for s in (-1, 1): K.standard(s * 6.9, -11.2, z, 6.6, 1.6, side=s); K.column(s * 4.2, -11.2, z, z + 2.4, .3); K.jar(s * 7.9, -7.6, z, 1.25); K.jar(s * 7.8, -8.7, z, 1.0)
    K.prop("smoke", (0, -10.1, z + 1.5)); K.prop("garrisoned", (0, 0, 12.4)); K.weather()


def wonder(K):
    """Great round sanctuary at its real size, 29.4 m across: 104 andesite blocks, groups of six tall pillars and a low one, a clay-walled room under a shingle cone, tiled entrance, sun altar.
    Leaving the pillars outside the roof is our choice, so that they can be seen."""
    X, Y0, Y1, z = 16.4, -24.6, 17.0, .9; cy = 1.4; c = (0, cy); K.ring(rect(-X, X, Y0, Y1), DEEP, z, "ashlar", 3); K.curb(-X, X, Y0, Y1, .7, z); K.flat(-X + .7, X - .7, Y0 + .7, Y1 - .7, z, "ashlar", strip=2.0); K.stairs(-2.7, 2.7, Y0 - 1.5, Y0 + .05, z, 4)
    at = lambda r, a, h: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), h); front = lambda a, r: math.sin(a) < 0 and abs(r * math.cos(a)) < 2.5
    for i in range(104):
        a = 2 * math.pi * (i + .5) / 104
        if not front(a, 14.4): K.box(at(14.4, a, z + .3), (.55, .8, .6), "ashlar", i % 4, a, "d")
    for i in range(210):
        a = 2 * math.pi * (i + .5) / 210; low = i % 7 == 6
        if not front(a, 13.3): h = .75 if low else 2.05 + .07 * (i % 3); K.box(at(13.3, a, z + h / 2), (.3, .32 if low else .24, h), "ashlar", 2 + i % 2, a, "d")
    n = 30; P = lambda r, i: at(r, 2 * math.pi * (i + .5) / n, 0)[:2]; R = 9.7; K.ring([P(R + .3, i) for i in range(n)], z, z + .5, "ashlar", 3); K.ring([P(R, i) for i in range(n)], z + .5, z + 4.6, "daub", single=True)
    for i in range(n):
        o = V((*P(1, i), 0)) - V((*c, 0)); K.post(P(R + .04, i), z + .4, z + 4.5, .3, 0, back=o); K.beam((*P(R + .06, i), z + 2.5), (*P(R + .06, i + 1), z + 2.5), .16, caps=False)
    K.cone(c, R + 1.75, z + 3.3, .7, z + 13.0, n, "shingle", 7, phase=math.pi / n); K.cone(c, 1.2, z + 12.9, .1, z + 14.3, 9, "shingle", 1); K.log((*c, z + 14.0), (*c, z + 15.2), .08, n=5, caps=(0, 0))
    ya, yb = -14.6, cy - R + .4; K.box((0, (ya + yb) / 2, z + .2), (4.3, yb - ya, .4), "ashlar", 1, 0, "d"); K.box((0, ya - .5, z + .1), (4.3, 1.0, .2), "ashlar", 2, 0, "db")      # limestone platform and tiled porch
    for y in (ya + .5, -10.7, yb - .3):
        for s in (-1, 1): K.post((s * 1.8, y), z + .4, z + 3.6, .32, 0)
        K.beam((-2.2, y, z + 3.7), (2.2, y, z + 3.7), .28)
    for s in (-1, 1): K.beam((s * 1.8, ya + .1, z + 3.95), (s * 1.8, yb + .2, z + 3.95), .28); K.standard(s * 4.6, -17.6, z, 7.0, 1.7, side=s)
    K.gable(-1.9, 1.9, ya + .3, yb + 1.2, z + 4.0, z + 5.7, "tile", "y", .6, "plank", 2.4, wall=z + 4.1); K.door((0, cy - R * math.cos(math.pi / n) - .06, z + .4), 2.0, 2.8, leaf=2, frame=.28, discs=True); K.cloth((-1.55, ya + .3, z + 3.6), (1.55, ya + .3, z + 3.6), 1.0, seg=3)
    K.flat(-2.6, 2.6, Y0 + .6, ya - .9, z + .05, "ashlar", 2, strip=1.3); [K.box((s * 2.75, (Y0 + ya) / 2 - .2, z + .12), (.35, ya - Y0 - 1.5, .28), "ashlar", 1, 0, "d") for s in (-1, 1)]      # processional road
    ax, ay, r = 9.6, -19.4, 3.49; K.drum(ax, ay, z, z + .42, r - .25, 20); h = z + .6; v0, v1 = K.row("ashlar", 3)      # sun altar: ten slabs around a disc
    for i in range(10):
        a, b = 2 * math.pi * (i + .02) / 10, 2 * math.pi * (i + .98) / 10; m = (a + b) / 2; q = lambda w, t, g: (ax + w * math.cos(t), ay + w * math.sin(t), g); rim = [q(r, a + (b - a) * j / 3, h) for j in range(4)]; inn = [q(.95, b, h), q(.95, a, h)]; o = K.R.random() * .6
        K.face(rim + inn, [(o + (p[0] - ax) * .04 + .2, v0 + (v1 - v0) * min(1, max(0, .5 + (p[1] - ay) / 8))) for p in rim + inn], UP)
        for j in range(3): K.bquad([(*rim[j][:2], h - .24), (*rim[j + 1][:2], h - .24), rim[j + 1], rim[j]], "ashlar", 2, out=(math.cos(m), math.sin(m), 0))
        K.box(q(2.5, m, h + .02), (.7, .16, .05), None, k="clayfloor", rot=m, skip="d")
    K.drum(ax, ay, z + .4, h + .05, .85, 14); K.column(-9.6, -19.4, z, z + 3.0, .34); [K.drum(x, y, z, z + .5, .7) for x, y in ((-7.4, -21.6), (-12.0, -21.4), (-12.2, -17.6))]; [K.jar(x, -16.6, z, 1.2) for x in (-13.8, 13.8)]
    K.prop("garrisoned", (0, cy, z + 15)); K.prop("smoke", (0, cy, z + 13.6)); K.weather(.015)


def forge(K):
    """Royal ironworks: open smithy with a smoke louver, clay smelting furnaces, blooms and charcoal. The workshop on terrace VIII is attested; this arrangement is an interpretation."""
    x0, x1, y0, y1 = -3.2, 8.0, .6, 7.8; zw = 3.9; plinth(K, x0 - .3, x1 + .3, y0 - .3, y1 + .3, .45); K.flat(x0, x1, y0, y1, .45, "rubble", 1, strip=1.6)
    K.logwall((x0, y1), (x1, y1), .45, zw, 7, (0, 1)); K.logwall((x0, y0), (x0, y1), .45, zw, 7, (-1, 0), shift=.5, ends=(0, 1)); K.logwall((x1, y0), (x1, y1), .45, zw, 7, (1, 0), shift=.5, ends=(0, 1))
    for a, b, o in (((x0 + .16, y1 - .16), (x1 - .16, y1 - .16), (0, -1)), ((x0 + .16, y0), (x0 + .16, y1 - .16), (1, 0)), ((x1 - .16, y0), (x1 - .16, y1 - .16), (-1, 0))): K.masonry(a, b, .45, zw, "daub", (*o, 0))
    for x in (x0, .55, 4.25, x1): K.post((x, y0), .45, zw, .38, 0); K.box((x, y0, .6), (.6, .6, .35), "ashlar", 2, 0, "d")
    K.beam((x0 - .6, y0, zw + .05), (x1 + .6, y0, zw + .05), .38, .36); [K.beam((x, y0, zw - .95), (x + s * .85, y0, zw - .1), .16, caps=False) for x, s in ((.55, -1), (.55, 1), (4.25, -1), (4.25, 1))]
    K.gable(x0, x1, y0, y1, zw - .1, 7.7, "shingle", "x", .8, "plank", 2.5, sag=.12, wall=zw); m = (y0 + y1) / 2      # louver: a raised strip of roof over the hearth lets the smoke out
    K.box((2.4, m, 7.55), (3.6, 1.5, 1.3), None, k="dark", skip="d"); [K.post((x, m + s * .8), 6.9, 8.25, .2, 0) for x in (.6, 2.4, 4.2) for s in (-1, 1)]; K.gable(.6, 4.2, m - .8, m + .8, 8.15, 9.15, "shingle", "x", .45, "plank", 0, layers=2)
    K.box((2.4, 5.4, .95), (2.6, 1.7, 1.0), "ashlar", 1, 0, "d"); K.box((2.4, 5.4, 1.5), (2.0, 1.2, .12), None, k="dark", skip="d"); K.log((2.5, 2.4, .4), (2.5, 2.4, 1.15), .4, .36, 8, (0, 1)); K.box((2.5, 2.4, 1.33), (.85, .36, .36), None, k="iron", rot=.2); K.box((5.7, 2.6, .8), (1.7, .7, .7), "plank", 1, .1, "d"); K.box((5.7, 2.6, 1.16), (1.5, .5, .04), None, k="dark", rot=.1, skip="d")
    K.beam((4.6, y1 - .5, 2.6), (7.6, y1 - .5, 2.6), .14); [K.box((4.9 + i * .42, y1 - .56, 2.15), (.09, .05, .85), None, k="iron") for i in range(7)]      # tongs and bars on the wall
    for i, (x, y, s) in enumerate(((-6.5, 5.4, 1.12), (-6.8, 1.9, 1.0), (-6.4, -1.4, 1.06))):      # shaft furnaces
        K.lathe((x, y, 0), [(1.3 * s, 0), (1.18 * s, .5 * s), (.82 * s, 1.5 * s), (.62 * s, 2.4 * s), (.68 * s, 2.55 * s)], 10, "clayfloor", top="dark"); K.box((x + 1.15 * s, y, .42 * s), (.35, .75, .7 * s), None, k="dark", skip="dl"); K.box((x + 1.2 * s, y, .86 * s), (.4, 1.05, .22), "ashlar", 1, 0, "l"); K.box((x + 1.95, y, .06), (1.3, .5, .1), None, k="dark", skip="d")
    K.slope((-8.9, 7.2, 3.3), (-8.9, 3.6, 3.3), (-3.6, 7.2, 4.1), (-3.6, 3.6, 4.1), "shingle", 3, 2.4); [K.post((-8.6, y), 0, 3.35, .24, 0) for y in (3.8, 7.0)]      # roof over the first furnace
    K.lathe((-6.2, -6.0, 0), [(1.9, 0), (1.65, .7), (1.0, 1.35), (.3, 1.7)], 10, "dark", top="dark"); K.fence([(-8.7, -3.6), (-8.7, -8.3), (-3.6, -8.4)], .9)      # charcoal
    [K.lathe((-1.2 + R_ * math.cos(i * 2.4), -5.6 + R_ * math.sin(i * 2.4), z_), [(.62, 0), (.5, .3), (.16, .52)], 6, "clayfloor", top=None) for i, (R_, z_) in enumerate(((.95, 0), (1.0, 0), (.9, 0), (1.05, 0), (.95, 0), (.35, .38), (.3, .42), (0, .7)))]      # ore
    for i, (x, y) in enumerate(((2.4, -4.6), (3.4, -4.9), (2.9, -3.8), (3.9, -4.0), (3.1, -4.4), (3.5, -4.35))): K.lathe((x, y, .42 if i > 3 else 0), [(.5, 0), (.44, .3), (.15, .52)], 7, "iron", top=None)      # blooms
    K.logpile(6.6, -5.4, 3.4, (4, 3, 2), .25); K.box((1.2, -1.4, .75), (2.2, .8, .12), "plank", 1); [K.post((x, -1.4), 0, .7, .16) for x in (.4, 2.0)]; [K.box((.55 + i * .3, -1.4, .85), (.1, .6, .07), None, k="iron", skip="d") for i in range(5)]
    K.shield((x0, y0 - .25, 2.5), .85, 1.3); K.shield((x1, y0 - .25, 2.5), .85, 1.3); K.cloth((.95, y0 - .22, zw - .1), (3.85, y0 - .22, zw - .1), .85, sub=(0, 0, 1, .6)); K.standard(-3.6, -2.2, 0, 5.6, 1.35); K.prop("smoke", (2.4, m, 9.0)); K.weather()


def fortress(K):
    """Stronghold after Blidaru and Costesti: four curtain towers, entrance through a tower, limestone-faced walls and a dwelling tower inside. The towers' upper parts are an interpretation."""
    q, w = 11.8, 3.05; r = q + .9
    for x in (-q, q):
        for y in (-q, q): placed(K, lambda: bastion(K, 0, w, w, 3.4, 9.6, 3.0), x, y)
    placed(K, lambda: bastion(K, 0, 2.9, 2.6, 3.4, 9.0, 2.7, windows=False), 0, -r - .2); y = -r - .2 - 2.6
    for s, o in ((-1, (0, -1)), (1, (0, 1))): K.door((0, -r - .2 + s * 2.62, 0), 2.6, 3.1, o, 2, .34, discs=s < 0)
    a, b = 2.75, q - w + .1; placed(K, lambda: (curtain(K, -b, -a, (1, 1), 1.7), curtain(K, a, b, (1, 1), 1.7)), 0, -r); [placed(K, lambda: curtain(K, -b, b, (1, 1), 1.7), x, y_, t) for x, y_, t in ((r, 0, 1), (0, r, 2), (-r, 0, 3))]
    K.flat(-r, r, -r, r, .06, "rubble", 0, strip=2.6); placed(K, lambda: tower(K), 0, 1.6)
    for s in (-1, 1): K.shield((s * 5.7, -r - 1.98, WZ + .62), .9, 1.35); K.cloth((s * 1.9 - .7, y - .28, 9.6), (s * 1.9 + .7, y - .28, 9.6), 2.4, "banner", (0, 0, 1, 1), 3); K.standard(s * 4.2, -7.6, 0, 6.4, 1.5, side=s)
    K.logpile(-7.6, 4.0, 4.0, (3, 2), .24); K.logpile(7.7, 5.6, 3.0, (4, 3, 2), .2); [K.jar(*p) for p in ((7.0, -5.2, 0, 1.2), (7.9, -4.6, 0, 1.0), (-7.4, -4.4, 0, 1.1))]
    K.prop("garrisoned", (0, 1.6, 17.0)); K.prop("projectile", (0, 0, 12.4)); K.weather(.01)


def ladder(K, a, b, w=.6, n=None):
    a, b = V(a), V(b); d = b - a; o = V((d.y, -d.x, 0)); o = (o if o.length > .01 else V((1, 0, 0))).normalized() * w / 2; n = n or max(3, int(d.length / .42))
    for s in (-1, 1): K.beam(a + o * s, b + o * s, .11)
    for i in range(1, n): q = a + d * i / n; K.beam(q - o, q + o, .07, caps=False)


def openhall(K, x0, x1, y0, y1, zf, zw, bays, floor="plank"):
    """Three-sided log hall with an open front on posts; returns the post positions."""
    plinth(K, x0 - .3, x1 + .3, y0 - .3, y1 + .3, zf); K.flat(x0, x1, y0, y1, zf, floor, 1, strip=1.0); n = max(5, round((zw - zf) / .5))
    K.logwall((x0, y1), (x1, y1), zf, zw, n, (0, 1)); K.logwall((x0, y0), (x0, y1), zf, zw, n, (-1, 0), shift=.5, ends=(0, 1)); K.logwall((x1, y0), (x1, y1), zf, zw, n, (1, 0), shift=.5, ends=(0, 1))
    for a, b, o in (((x0 + .16, y1 - .16), (x1 - .16, y1 - .16), (0, -1)), ((x0 + .16, y0), (x0 + .16, y1 - .16), (1, 0)), ((x1 - .16, y0), (x1 - .16, y1 - .16), (-1, 0))): K.masonry(a, b, zf, zw, "daub", (*o, 0))
    xs = [x0 + (x1 - x0) * i / bays for i in range(bays + 1)]
    for i, x in enumerate(xs):
        K.post((x, y0), zf, zw, .36, 0); K.box((x, y0, zf + .15), (.56, .56, .32), "ashlar", 2, 0, "d")
        for s in (-1, 1):
            if 0 <= i + s <= bays: K.beam((x, y0, zw - .85), (x + s * .75, y0, zw - .1), .15, caps=False)
    K.beam((x0 - .6, y0, zw + .05), (x1 + .6, y0, zw + .05), .36, .34); return xs


def market(K):
    """Trading yard: store hall with an open front, two rows of stalls under awnings, imported jars, a weighing beam and a cart. Interpretation; the traded goods are attested by finds."""
    x0, x1, y0, y1 = -8.6, 8.6, 4.6, 10.2; xs = openhall(K, x0, x1, y0, y1, .5, 3.7, 4); K.hip(x0 - .8, x1 + .8, y0 - 1.0, y1 + .8, 3.5, 8.0, 9.5, "shingle", 2.6, sag=.14); K.eave(x0, x1, y0, y1, x0 - .8, x1 + .8, y0 - 1.0, y1 + .8, 3.46, 3.72)
    for i in (0, 2, 3): K.box(((xs[i] + xs[i + 1]) / 2, y0 + .5, 1.35), (3.0, .75, .14), "plank", i % 3); [K.post(((xs[i] + xs[i + 1]) / 2 + s * 1.2, y0 + .5), .5, 1.3, .16) for s in (-1, 1)]
    for i, (x, y) in enumerate(((-6.9, 6.8), (-6.1, 7.6), (-5.2, 6.9), (6.0, 6.7), (6.9, 7.5), (2.3, 7.2), (3.1, 7.9))): K.jar(x, y, .5, 1.15 + .15 * (i % 3))
    [K.jar(xs[i] + 1.1 + j * .55, y0 + .5, 1.42, .42) for i in (0, 3) for j in range(4)]; [K.box((xs[2] + 1.0 + j * .75, y0 + .5, 1.52), (.55, .5, .2), None, k=k) for j, k in enumerate(("iron", "cloth", "iron", "wattle"))]; K.box((-1.9, 8.0, .95), (1.5, 1.1, .9), "plank", 2, .1, "d"); K.box((-1.8, 8.0, 1.65), (1.0, .8, .5), "plank", 0, -.1, "d")
    for x, s in ((-9.6, 1), (9.6, -1)):                                     # stalls along both sides, awnings falling towards the yard
        for j in range(3):
            y = 1.9 - j * 3.7; q = x + s * 2.5; ya, yb = y - 1.45, y + 1.45
            for yy in (ya, yb): K.post((x, yy), -.2, 2.95, .18, 0); K.post((q, yy), -.2, 2.35, .16, 1); K.beam((x, yy, 2.95), (q + s * .3, yy, 2.28), .12, caps=False)
            K.beam((x, ya - .2, 2.95), (x, yb + .2, 2.95), .13); K.beam((q, ya - .2, 2.35), (q, yb + .2, 2.35), .12)
            a, b, c, d = (x - s * .2, ya - .15, 3.08), (x - s * .2, yb + .15, 3.08), (q + s * .5, yb + .15, 2.32), (q + s * .5, ya - .15, 2.32)
            if j == 1: K.slope(d, c, a, b, "shingle", 3, 1.6)
            else: K.cquad([a, b, c, d], "cloth", (0, 0, 1, .9), out=(0, 0, 1)); K.cquad([a, b, c, d], "cloth", (0, 0, 1, .9), out=(0, 0, -1))
            K.box((q - s * .35, y, .95), (.8, 2.7, .12), "plank", j); [K.post((q - s * .35, yy), 0, .9, .15) for yy in (y - 1.15, y + 1.15)]; K.box((x + s * .5, y + .3, .3), (.8, 1.1, .6), "plank", (j + 1) % 3, .12 * s, "d")
            if j == 0: [K.jar(q - s * .35, y - 1 + i * .5, 1.01, .5) for i in range(5)]
            if j == 1: [K.box((q - s * .35, y - .95 + i * .62, 1.12), (.5, .42, .22), None, k=("iron", "wattle", "clayfloor", "iron")[i]) for i in range(4)]
            if j == 2: [K.lathe((q - s * .35, y - .9 + i * .6, 1.01), [(.26, 0), (.3, .16), (.24, .26)], 7, "wattle", top="clayfloor") for i in range(4)]
    K.post((.2, -1.2), -.3, 3.3, .24, 0); K.box((.2, -1.2, .12), (.9, .9, .24), "ashlar", 1, 0, "d"); K.beam((-1.2, -1.2, 3.05), (1.6, -1.2, 3.2), .13)      # weighing beam
    for x, z in ((-1.1, 3.05), (1.5, 3.18)): K.beam((x, -1.2, z), (x, -1.2, 1.35), .04, caps=False); K.box((x, -1.2, 1.3), (.85, .85, .08), "plank", 2)
    K.box((-1.1, -1.2, 1.52), (.5, .4, .36), None, k="iron"); K.jar(1.5, -1.2, 1.34, .6)
    cx, cy = -2.6, -7.0; K.box((cx, cy, 1.0), (3.3, 1.7, .14), "plank", 1); [K.box((cx, cy + s * .84, 1.32), (3.3, .1, .5), "plank", 0) for s in (-1, 1)]; [K.log((cx + .1, cy + s * .98, .72), (cx + .1, cy + s * 1.14, .72), .72, .72, 12, (1, 1)) for s in (-1, 1)]; [K.beam((cx + 1.6, cy + s * .5, .98), (cx + 4.4, cy + s * .42, .55), .12) for s in (-1, 1)]      # cart
    [K.jar(cx - 1.1 + i * .7, cy + .1 * (-1) ** i, 1.08, .85) for i in range(4)]; [K.jar(*p) for p in ((3.4, -7.6, 0, 1.2), (4.3, -7.2, 0, 1.0), (3.9, -8.3, 0, .9), (5.0, -8.0, 0, 1.1))]; K.box((4.6, 2.2, .4), (1.4, 1.0, .8), "plank", 2, .3, "d")
    K.shield((xs[1], y0 - .24, 2.6), .8, 1.25); K.shield((xs[3], y0 - .24, 2.6), .8, 1.25); K.cloth((xs[1] + .5, y0 - .22, 3.62), (xs[2] - .5, y0 - .22, 3.62), .8, sub=(0, 0, 1, .6)); K.standard(-6.0, -9.4, 0, 6.0, 1.4); K.standard(6.3, -9.4, 0, 6.0, 1.4, side=-1); K.weather()


def stable(K):
    """Stable for small mountain horses: open stalls under a hay loft, closed tack room, railed yard with trough and rack. Interpretation; horse gear is known from finds."""
    x0, x1, y0, y1 = -9.4, 5.2, 3.6, 9.2; xs = openhall(K, x0, x1, y0, y1, .3, 3.3, 5, "rubble")
    for x in xs[1:-1]: [K.box((x, (y0 + y1) / 2 + .1, z), (.12, y1 - y0 - .5, .3), "plank", i % 3) for i, z in enumerate((.65, 1.05, 1.45))]      # stall partitions
    for i in range(5): m = (xs[i] + xs[i + 1]) / 2; K.box((m, y1 - .7, 1.0), (2.2, .6, .5), "plank", i % 3, 0, ""); K.box((m, y1 - .7, 1.3), (2.0, .45, .16), None, k="wattle"); K.beam((xs[i] + .2, y0 + .02, 1.25), (xs[i + 1] - .2, y0 + .02, 1.25), .11) if i % 2 else None
    K.gable(x0, x1, y0, y1, 3.2, 8.0, "shingle", "x", .8, "plank", 2.6, sag=.15, wall=3.35); K.door((x1 + .05, (y0 + y1) / 2, 4.1), 1.4, 1.7, (1, 0), 2, .18); K.beam((x1 - .4, (y0 + y1) / 2, 6.8), (x1 + 1.7, (y0 + y1) / 2, 6.8), .2)
    X0, X1, Y0, Y1 = 5.9, 10.3, .4, 9.2; plinth(K, X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, .5); q = rect(X0, X1, Y0, Y1)      # tack room, half timbered
    K.logwall(q[0], q[1], .5, 3.5, 6, (0, -1)); [K.logwall(q[i], q[(i + 1) % 4], .5, 3.5, 6, o, shift=.5 * (i % 2)) for i, o in ((1, (1, 0)), (2, (0, 1)), (3, (-1, 0)))]
    K.gable(X0, X1, Y0, Y1, 3.35, 6.9, "shingle", "y", .6, "plank", 2.4, sag=.1, wall=3.5); K.door(((X0 + X1) / 2, Y0 - .12, .5), 1.4, 2.2); K.box(((X0 + X1) / 2, Y0 - .6, .22), (1.9, .7, .3), "ashlar", 2, 0, "d"); K.window((X1 + .12, 5.0, 2.1), .7, .75, (1, 0)); K.shield((X0 + .75, Y0 - .28, 2.4), .75, 1.15)
    K.fence([(-9.8, 3.0), (-9.8, -9.2), (-2.0, -9.6)], 1.35, 1.9); K.fence([(2.0, -9.6), (9.8, -9.2), (9.8, -.4)], 1.35, 1.9); [K.post((x, -9.6), -.3, 2.6, .3, 0) for x in (-1.8, 1.8)]; K.beam((-2.3, -9.6, 2.6), (2.3, -9.6, 2.6), .26); K.shield((0, -9.82, 2.45), .75, 1.0)
    for i in range(3): K.beam((-1.6, -9.55, .45 + i * .4), (.9, -8.1, .45 + i * .4), .1)      # gate leaf standing ajar
    K.log((-6.8, -3.6, .5), (-2.6, -3.2, .5), .5, .46, 8, (1, 1)); K.cquad([(-6.6, -3.88, .97), (-2.8, -3.48, .94), (-2.8, -2.92, .94), (-6.6, -3.32, .97)], "dark", out=(0, 0, 1)); [K.beam((x, y, 0), (x, y, .5), .2, caps=False) for x, y in ((-6.0, -4.0), (-6.0, -3.0), (-3.4, -3.75), (-3.4, -2.75))]      # dug-out trough
    K.lathe((5.8, -5.2, 0), [(1.5, 0), (1.75, .9), (1.6, 1.8), (.8, 3.1), (.12, 3.9)], 10, band=("thatch", 0), top=None); K.log((5.8, -5.2, 3.3), (5.8, -5.2, 4.8), .07, n=5, caps=(0, 0))      # hayrick
    K.beam((-.4, -.8, 1.3), (3.4, -.8, 1.3), .14); [K.post((x, -.8), -.3, 1.45, .17) for x in (-.2, 1.5, 3.2)]; [K.cloth((x, -.94, 1.4), (x + 1.1, -.94, 1.4), .8, seg=2) for x in (0.0, 1.8)]      # saddle cloths on the hitching rail
    K.box((8.4, -2.2, .35), (1.5, .9, .7), "plank", 1, .2, "d"); K.jar(7.0, -1.2, 0, 1.0); K.logpile(-8.7, .2, 2.4, (3, 2), .18); K.shield((xs[1], y0 - .24, 2.35), .75, 1.15); K.shield((xs[4], y0 - .24, 2.35), .75, 1.15); K.standard(-8.6, -7.8, 0, 6.0, 1.4); K.weather()


def arsenal(K):
    """Engine workshop: high timber hall, saw pit and beam stacks, a half-built bolt shooter and a lifting tripod. Rome lent Decebalus engineers and engines in 89; the building is an interpretation."""
    x0, x1, y0, y1 = -9.4, 6.6, 3.6, 12.4; xs = openhall(K, x0, x1, y0, y1, .5, 5.2, 4, "rubble"); m = (y0 + y1) / 2
    K.gable(x0, x1, y0, y1, 5.1, 11.2, "shingle", "x", .9, "plank", 2.8, sag=.16, wall=5.25); K.window((x1 + .05, m, 7.4), 1.3, 1.2, (1, 0)); K.window((x0 - .05, m, 7.4), 1.3, 1.2, (-1, 0)); [K.window((x, y1 + .14, 3.4), .9, .9, (0, 1)) for x in (-6, -1.4, 3.2)]
    for i in (0, 3): K.box(((xs[i] + xs[i + 1]) / 2, y0 + 2.2, 1.35), (3.0, 1.1, .16), "plank", i % 3); [K.post(((xs[i] + xs[i + 1]) / 2 + s * 1.2, y0 + 2.2), .5, 1.3, .2) for s in (-1, 1)]; [K.box(((xs[i] + xs[i + 1]) / 2 - .9 + j * .6, y0 + 2.2, 1.5), (.12, .8, .1), None, k="iron", rot=.2 * j) for j in range(4)]
    X0, X1, Y0, Y1 = 7.3, 13.2, 1.0, 10.4; plinth(K, X0 - .2, X1 + .2, Y0 - .2, Y1 + .2, .9); q = rect(X0, X1, Y0, Y1)      # store with a masonry foot
    for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))): K.daubwall(q[i], q[(i + 1) % 4], .9, 4.2, o, posts=1 + i % 2)
    K.hip(X0 - .7, X1 + .7, Y0 - .7, Y1 + .7, 4.0, 7.4, 4.6, "shingle", 2.5, "y", sag=.1); K.eave(X0, X1, Y0, Y1, X0 - .7, X1 + .7, Y0 - .7, Y1 + .7, 3.96, 4.2); K.door(((X0 + X1) / 2, Y0 - .06, .9), 1.7, 2.4, leaf=2, discs=True); K.stairs((X0 + X1) / 2 - 1.1, (X0 + X1) / 2 + 1.1, Y0 - 1.5, Y0 - .2, .9, 4)
    # bolt shooter under construction: stand, slider and spring frame
    a = V((-5.6, -3.4, 0)); [K.beam(a + V((x, y, 0)), a + V((x * .15, y * .15, 1.7)), .2) for x, y in ((-1.2, -1.0), (1.2, -1.0), (0, 1.5))]; K.beam(a + V((0, 2.6, 1.55)), a + V((0, -2.4, 2.05)), .26, .3); K.box(a + V((0, -2.1, 2.3)), (2.5, .3, .2), "plank", 0); K.box(a + V((0, -2.1, 3.35)), (2.5, .3, .2), "plank", 0)
    [K.box(a + V((x, -2.1, 2.82)), (.16, .28, .86), "plank", 1) for x in (-1.15, -.42, .42, 1.15)]; [K.log(a + V((s * .78, -2.1, 2.35)), a + V((s * .78, -2.1, 3.3)), .15, .15, 7, (0, 0)) for s in (-1, 1)]; [K.lathe(tuple(a + V((s * .78, -2.1, 3.44))), [(.24, 0), (.24, .14)], 8, "iron", top="iron") for s in (-1, 1)]
    b = V((3.8, -4.6, 0)); t = b + V((0, 0, 6.6)); [K.beam(b + V((x, y, -.2)), t + V((x * .04, y * .04, 0)), .24) for x, y in ((-2.3, -1.5), (2.3, -1.5), (0, 2.3))]; K.beam(t - V((0, 0, .1)), b + V((0, 0, 2.3)), .06, caps=False); K.log(b + V((-2.0, 0, 2.1)), b + V((2.0, 0, 2.2)), .3, .27, 8); K.box(t, (.6, .5, .4), None, k="iron")      # tripod lifting a beam
    [K.beam(b + V((-1.2 + s, -.9 * 1, .95)), b + V((1.2 + s, -.9, .95)), .12) for s in (0,)]; K.logpile(-11.0, 1.8, 6.4, (4, 3, 2, 1), .33); K.logpile(11.4, -5.0, 6.0, (4, 3, 2), .3)
    for i in range(4): K.box((-.9 + .05 * i, -9.6, .16 + i * .24), (5.4, 1.3 - .15 * i, .2), "plank", i % 3, .03 * i)      # sawn planks
    for x in (-8.6, -5.0): K.beam((x, -8.6, 0), (x + .5, -8.6, 1.5), .16); K.beam((x + 1.0, -8.6, 0), (x + .5, -8.6, 1.5), .16)
    K.log((-9.2, -8.6, 1.62), (-3.6, -8.6, 1.62), .3, .27, 8); [K.log((8.0 + i * .5, -1.4, .75), (8.0 + i * .5, -1.24, .75), .75, .75, 12) for i in range(2)]; K.box((6.4, -11.2, .4), (1.7, 1.1, .8), "plank", 1, .2, "d"); [K.beam((5.9 + i * .22, -11.8, .86 + .05 * (i % 2)), (6.2 + i * .22, -10.6, .86 + .05 * (i % 2)), .06) for i in range(5)]
    K.shield((xs[1], y0 - .25, 3.9), .95, 1.5); K.shield((xs[3], y0 - .25, 3.9), .95, 1.5); K.cloth((xs[1] + .8, y0 - .24, 5.1), (xs[3] - .8, y0 - .24, 5.1), 1.0, sub=(0, 0, 1, .6), seg=5); K.standard(-12.4, -4.6, 0, 6.6, 1.5); K.standard(12.6, -10.6, 0, 6.6, 1.5, side=-1); K.weather()


def corral(K):
    """Hurdle pen with a lean-to shelter, manger and trough; the kind of enclosure any mountain farm needs."""
    x0, x1, y0, y1 = -4.6, 4.6, -8.8, 8.8; K.fence([(x1, y0 + .1), (x1, 4.4)], 1.3, 1.7); K.fence([(x0, 4.4), (x0, y0 + .1)], 1.3, 1.7); K.fence([(x0, y0), (-1.4, y0)], 1.3, 1.6); K.fence([(1.4, y0), (x1, y0)], 1.3, 1.6)
    [K.post((x, y0), -.3, 2.2, .26, 0) for x in (-1.3, 1.3)]; K.beam((-1.7, y0, 2.2), (1.7, y0, 2.2), .22); [K.beam((-1.15, y0 + .05, z), (1.15, y0 + .05, z), .1) for z in (.4, .8, 1.2)]; K.beam((-1.1, y0 + .05, .35), (1.1, y0 + .05, 1.25), .08)
    a, b = 4.6, 8.8; K.ring(rect(x0, x1, a, b), DEEP, .35, "rubble"); K.flat(x0, x1, a, b, .35, "rubble", 0, strip=1.5); K.logwall((x0, b), (x1, b), .35, 3.9, 7, (0, 1)); K.logwall((x0, a), (x0, b), .35, 2.4, 4, (-1, 0), shift=.5, ends=(0, 1)); K.logwall((x1, a), (x1, b), .35, 2.4, 4, (1, 0), shift=.5, ends=(0, 1)); K.masonry((x0 + .16, b - .16), (x1 - .16, b - .16), .35, 3.9, "daub", (0, -1, 0)); [K.masonry((x - o * .16, a), (x - o * .16, b - .16), .35, 2.4, "daub", (-o, 0, 0)) for x, o in ((x0, -1), (x1, 1))]
    [K.post((x, a), .35, 2.4, .26, 0) for x in (x0, -1.5, 1.5, x1)]; K.beam((x0 - .5, a, 2.45), (x1 + .5, a, 2.45), .26); K.slope((x0 - .6, a - .8, 2.3), (x1 + .6, a - .8, 2.3), (x0 - .6, b + .5, 4.1), (x1 + .6, b + .5, 4.1), "shingle", 5, 2.4)
    for x, s in ((x0, -1), (x1, 1)): K.face([(x, a, 2.4), (x, b, 2.4), (x, b, 3.9)], [(0, K.row("plank")[0]), (.35, K.row("plank")[0]), (.35, K.row("plank")[1])], (s, 0, 0)); K.face([(x - s * .05, a, 2.4), (x - s * .05, b, 2.4), (x - s * .05, b, 3.9)], [(0, K.row("plank")[0]), (.35, K.row("plank")[0]), (.35, K.row("plank")[1])], (-s, 0, 0))
    K.box((0, b - .6, .95), (6.2, .55, .45), "plank", 1); K.box((0, b - .6, 1.2), (5.9, .4, .18), None, k="wattle"); K.log((-3.4, -2.8, .4), (-3.4, .4, .4), .42, .4, 8); K.cquad([(-3.65, -2.6, .81), (-3.15, -2.6, .81), (-3.15, .2, .8), (-3.65, .2, .8)], "dark", out=(0, 0, 1))
    K.lathe((3.0, 2.2, 0), [(1.0, 0), (1.2, .7), (1.05, 1.3), (.5, 2.1), (.1, 2.6)], 9, band=("thatch", 0), top=None); K.shield((0, y0 - .2, 2.1), .6, .85); K.weather()


def outpost(K):
    """Lookout on four braced trunks with a roofed platform and a signal pole. Watch posts guarded the approaches to the fortresses; the timber form is an interpretation."""
    r, t, zp = 2.35, 1.55, 7.4; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; L = lambda s, z: V((s[0] * (r + (t - r) * z / zp), s[1] * (r + (t - r) * z / zp), z))
    for s in C: K.log(L(s, -.5), L(s, zp + .1), .25, .2, 7, (0, 0)); K.lathe((s[0] * r, s[1] * r, 0), [(.62, 0), (.55, .35), (.3, .5)], 7, "clayfloor", top="clayfloor")
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]
        for z in (2.3, 4.8): K.beam(L(a, z), L(b, z), .18)
        K.beam(L(a, .5), L(b, 2.3), .13); K.beam(L(b, 2.3), L(a, 4.8), .13); K.beam(L(a, 4.8), L(b, 7.2), .13)
    K.box((0, 0, zp + .12), (4.7, 4.7, .22), "plank", 1); q = rect(-2.15, 2.15, -2.15, 2.15); zt = zp + 3.0
    for i in range(4):
        a, b = V((*q[i], 0)), V((*q[(i + 1) % 4], 0)); o = (a + b) / 2; K.post(q[i], zp + .2, zt, .22, 0); K.masonry(a, b, zp + .22, zp + 1.25, "plank", tuple(o)); K.masonry(b, a, zp + .22, zp + 1.25, "plank", tuple(-o)); K.beam(a + V((0, 0, zp + 1.28)), b + V((0, 0, zp + 1.28)), .16); K.beam(a + V((0, 0, zt)), b + V((0, 0, zt)), .18)
    K.cone((0, 0), 3.55, zt - .15, .12, zt + 2.3, 4, "shingle", 4, phase=math.pi / 4); K.lathe((0, 0, zt + 2.1), [(.18, 0), (.12, .5), (.2, .6), (.02, .95)], 6, "iron", top=None)
    ladder(K, (.0, -3.3, 0), (.0, -2.3, zp + .3), .7); [K.shield((0, s * 2.28, zp + .8), .7, 1.0, (0, s, 0)) for s in (1,)]; [K.shield((s * 2.28, 0, zp + .8), .7, 1.0, (s, 0, 0)) for s in (-1, 1)]; K.cloth((.75, -2.32, zp + 1.3), (1.95, -2.32, zp + 1.3), 1.1, "banner", (0, 0, 1, 1), 2)
    K.logpile(1.4, .4, 1.8, (3, 2), .14); K.jar(-1.2, .8, 0, .9); K.prop("garrisoned", (0, 0, zt + 2.4)); K.weather(.01)


def sentry_tower(K):
    """Small wooden tower: fieldstone foot, log storey, roofed fighting platform with a breastwork."""
    h, zs, zl = 2.7, 1.5, 5.0; q = rect(-h, h, -h, h); K.ring(q, DEEP, 0, "rubble"); K.ring(q, 0, zs, "rubble"); K.curb(-h, h, -h, h, .5, zs); w = h - .3; u = rect(-w, w, -w, w)
    for i in range(4): a, b = V((*u[i], 0)), V((*u[(i + 1) % 4], 0)); K.logwall(u[i], u[(i + 1) % 4], zs, zl, 6, tuple((a + b) / 2), shift=.5 * (i % 2))
    p = 3.2; K.box((0, 0, zl + .12), (2 * p, 2 * p, .24), "plank", 1); g = p - .15; v = rect(-g, g, -g, g); zt = zl + 2.75
    for i in range(4):
        a, b = V((*v[i], 0)), V((*v[(i + 1) % 4], 0)); o = (a + b) / 2; K.post(v[i], zl + .2, zt, .26, 0); K.masonry(a, b, zl + .24, zl + 1.35, "plank", tuple(o)); K.masonry(b, a, zl + .24, zl + 1.35, "plank", tuple(-o)); K.beam(a + V((0, 0, zl + 1.38)), b + V((0, 0, zl + 1.38)), .2); K.beam(a + V((0, 0, zt)), b + V((0, 0, zt)), .22); K.post(o, zl + 1.35, zt, .18, 0)
        d = o.normalized(); s = (b - a).normalized(); [K.beam(d * (w + .1) + s * k + V((0, 0, zl - .9)), d * (p - .1) + s * k + V((0, 0, zl)), .16, caps=False) for k in (-1.7, 0, 1.7)]      # brackets
        K.shield(d * (g + .12) + s * .95 + V((0, 0, zl + .9)), .72, 1.05, tuple(d))
    K.hip(-p - .5, p + .5, -p - .5, p + .5, zt - .15, zt + 2.7, 1.2, "shingle", 2.2); K.door((0, -w - .1, zs), 1.2, 2.0); ladder(K, (0, -3.7, 0), (0, -h + .1, zs + .15), .8)
    [K.window((s * (w + .12), 0, 4.0), .45, .7, (s, 0)) for s in (-1, 1)]; K.window((0, w + .12, 4.0), .45, .7, (0, 1)); K.cloth((-2.6, -g - .14, zl + 1.3), (-1.5, -g - .14, zl + 1.3), 1.5, "banner", (0, 0, 1, 1), 2)
    K.logpile(3.6, 1.0, 2.0, (3, 2), .14); K.prop("garrisoned", (0, 0, zt + 2.6)); K.prop("projectile", (0, 0, zl + 1.7)); K.weather(.01)


def dugout(K, x, y, z, ln=5.0, turn=0.0):
    """Boat hollowed from one trunk, the kind Arrian saw in numbers on the Danube."""
    c, s = math.cos(turn), math.sin(turn); P = lambda a, b, h: (x + a * c - b * s, y + a * s + b * c, z + h); st = [(-.5, .1, .42), (-.42, .34, .16), (-.2, .44, 0), (.2, .44, 0), (.42, .34, .16), (.5, .1, .42)]
    for (t0, w0, b0), (t1, w1, b1) in zip(st, st[1:]):
        for o in (-1, 1):
            K.bquad([P(t0 * ln, o * w0, .55), P(t1 * ln, o * w1, .55), P(t1 * ln, o * w1 * .55, b1 - .12), P(t0 * ln, o * w0 * .55, b0 - .12)], "log", 1, out=(-s * o, c * o, -.3)); K.bquad([P(t0 * ln, o * w0 * .86, .55), P(t1 * ln, o * w1 * .86, .55), P(t1 * ln, o * w1 * .4, b1 + .02), P(t0 * ln, o * w0 * .4, b0 + .02)], "log", 1, out=(s * o, -c * o, .3))
            K.bquad([P(t0 * ln, o * w0, .55), P(t1 * ln, o * w1, .55), P(t1 * ln, o * w1 * .86, .55), P(t0 * ln, o * w0 * .86, .55)], "plank", 1, out=(0, 0, 1))
        K.bquad([P(t0 * ln, -w0 * .4, b0 + .02), P(t1 * ln, -w1 * .4, b1 + .02), P(t1 * ln, w1 * .4, b1 + .02), P(t0 * ln, w0 * .4, b0 + .02)], "plank", 0, out=(0, 0, 1))
    for t in (-.2, .15): K.beam(P(t * ln, -.4, .46), P(t * ln, .4, .46), .16, .06)
    K.beam(P(-.1 * ln, .1, .6), P(.38 * ln, -.15, .62), .06, caps=False)


def rite(K, harvest=False):
    """Fire of the Messenger to Zalmoxis: hearth of stones, laid logs and the three spears of Herodotus 4.94; arms for the plea for victory, sheaves and jars for the plea for harvest. The look is ours."""
    n = 11
    for i in range(n): a = 2 * math.pi * i / n; r = 1.28 + .06 * K.R.uniform(-1, 1); K.box((r * math.cos(a), r * math.sin(a), .16), (.34, .62, .42 + .1 * K.R.random()), "rubble", i % 4, a, "d")
    K.lathe((0, 0, -.1), [(1.15, 0), (1.05, .17), (.3, .26)], 11, "iron", top="iron")      # ash bed
    for i in range(6): a = 2 * math.pi * i / 6 + .3; K.log((.95 * math.cos(a), .95 * math.sin(a), .16), (.1 * math.cos(a + 1), .1 * math.sin(a + 1), .95), .11, .08, 6)
    for i, a in enumerate((90, 200, 340)):                                  # three spears, points up, leaning together over the fire
        a = math.radians(a); f, h = V((1.95 * math.cos(a), 1.95 * math.sin(a), -.3)), V((1.05 * math.cos(a), 1.05 * math.sin(a), 3.7)); K.log(f, h, .055, .045, 6, (0, 0)); K.lathe(tuple(h - V((0, 0, .05))), [(.05, 0), (.11, .14), (.075, .3), (.008, .56)], 6, "iron", top=None)
    a = math.radians(340); K.cloth((1.35 * math.cos(a) - .02, 1.35 * math.sin(a), 3.0), (1.35 * math.cos(a) + 1.0, 1.35 * math.sin(a), 2.95), .62, sub=(0, 0, 1, .7), seg=3)
    if harvest:
        for x, y, s in ((-1.75, -1.35, 1), (-2.15, -.55, .85), (-1.2, -1.95, .9)): K.lathe((x, y, 0), [(.3 * s, 0), (.17 * s, .5 * s), (.4 * s, 1.15 * s), (.12 * s, 1.3 * s)], 8, band=("thatch", 0), top=None); K.lathe((x, y, .44 * s), [(.2 * s, 0), (.2 * s, .12)], 8, "wattle", top=None)      # sheaves
        K.jar(1.35, -1.75, 0, .95); K.jar(1.95, -1.3, 0, .75); K.lathe((.45, -2.1, 0), [(.32, 0), (.42, .3)], 8, "wattle", top="clayfloor")
    else:
        K.shield((-.5, -1.6, .6), .85, 1.25, (0, -1, .35)); K.shield((.72, -1.52, .54), .75, 1.1, (.25, -1, .4)); K.standard(-2.05, -.6, -.2, 4.1, .8)
    K.prop("flame", (0, 0, .55)); K.prop("smoke", (0, 0, 1.2)); K.weather(.01)


def dock(K):
    """River landing: boathouse on the bank, pier on driven piles, hoist, net rack and dugout boats. Height 0 is the water; the front (-Y) faces it."""
    zd, D = 1.15, -6.0; K.box((0, -4.6, zd - .1), (6.4, 13.6, .2), "plank", 1, 0, "t"); K.box((0, 6.7, zd - .12), (10.6, 9.2, .24), "plank", 0, 0, "t"); K.flat(-3.2, 3.2, -11.4, 2.1, zd, "plank", None, strip=.42); K.flat(-5.3, 5.3, 2.1, 11.3, zd, "plank", None, strip=.42)
    for i in range(6): K.beam((-3.35, -11.2 + i * 2.6, zd - .3), (3.35, -11.2 + i * 2.6, zd - .3), .24, .22)
    for i in range(6):
        for s in (-1, 1): y = -11.2 + i * 2.6; K.log((s * 3.1, y, D), (s * 3.1, y, zd + (.95 if i % 2 == 0 else -.1)), .2, .18, 7, (0, 1))
    for x in (-5.0, 0, 5.0):
        for y in (2.5, 6.7, 11.0): K.log((x, y, D), (x, y, zd - .15), .24, .22, 7, (0, 0))
    for y in (2.4, 11.1): K.beam((-5.4, y, zd - .32), (5.4, y, zd - .32), .26, .24)
    for x in (-5.2, 5.2): K.beam((x, 2.2, zd - .32), (x, 11.3, zd - .32), .24, .22)
    x0, x1, y0, y1, zw = -4.6, 4.6, 5.0, 10.8, zd + 3.0
    K.logwall((x0, y1), (x1, y1), zd, zw, 6, (0, 1)); K.logwall((x0, y0), (x0, y1), zd, zw, 6, (-1, 0), shift=.5, ends=(0, 1)); K.logwall((x1, y0), (x1, y1), zd, zw, 6, (1, 0), shift=.5, ends=(0, 1))
    for a, b, o in (((x0 + .16, y1 - .16), (x1 - .16, y1 - .16), (0, -1)), ((x0 + .16, y0), (x0 + .16, y1 - .16), (1, 0)), ((x1 - .16, y0), (x1 - .16, y1 - .16), (-1, 0))): K.masonry(a, b, zd, zw, "daub", (*o, 0))
    for x in (x0, -1.6, 1.6, x1): K.post((x, y0), zd, zw, .34, 0)
    K.beam((x0 - .6, y0, zw + .05), (x1 + .6, y0, zw + .05), .34, .32); K.gable(x0, x1, y0, y1, zw - .1, 8.6, "shingle", "y", .8, "plank", 2.4, sag=.12, wall=zw); K.door((0, y1 + .1, zd), 1.5, 2.2, (0, 1)); K.window((x0 - .14, 8, zd + 1.7), .7, .7, (-1, 0)); K.window((x1 + .14, 8, zd + 1.7), .7, .7, (1, 0))
    [K.jar(x, y, zd, sc) for x, y, sc in ((-3.7, 9.6, 1.2), (-2.8, 9.9, 1.0), (-3.6, 8.5, 1.05), (3.6, 3.4, 1.15), (4.4, 3.7, .95), (3.9, 2.7, .85))]; K.box((2.9, 9.3, zd + .45), (1.5, 1.2, .9), "plank", 2, .1, "d"); K.box((-4.0, 3.4, zd + .35), (1.2, .9, .7), "plank", 1, .2, "d")
    for i in range(3): K.beam((-.8 + i * .5, 5.6, 3.7), (-.4 + i * .5, 9.8, 3.75), .07, caps=False)      # oars under the roof
    K.post((-2.7, -8.4), zd, 4.7, .26, 0); K.beam((-2.7, -8.4, 4.55), (-5.0, -9.3, 4.9), .2); K.beam((-2.7, -8.4, 3.4), (-3.9, -8.87, 4.65), .14, caps=False); K.beam((-4.9, -9.26, 4.85), (-4.9, -9.26, 2.5), .05, caps=False); K.box((-4.9, -9.26, 2.15), (.8, .7, .7), "plank", 1)      # hoist
    for y in (-5.4, -1.8): K.post((2.6, y), zd, 3.2, .16, 0)
    K.beam((2.6, -5.8, 3.15), (2.6, -1.4, 3.15), .12); a = [(2.6, -5.3, 3.1), (2.6, -1.9, 3.1), (2.75, -2.2, 1.7), (2.75, -5.0, 1.55)]; [K.cquad(a, "wattle", (0, 0, 1, .8), out=(o, 0, 0)) for o in (-1, 1)]      # net drying on a rack
    [K.lathe((x, y, zd), [(.45, 0), (.5, .3), (.4, .5)], 8, "wattle", top="clayfloor") for x, y in ((1.5, -4.2), (1.7, -2.9))]; K.logpile(-1.9, .4, 2.6, (3, 2), .17, z=zd)
    dugout(K, 4.6, -6.6, -.22, 5.6, 1.52); dugout(K, -4.55, -3.4, -.22, 5.0, 1.62); K.beam((3.1, -5.2, zd + .5), (4.5, -4.4, .4), .04, caps=False)
    K.shield((-1.6, y0 - .24, zd + 2.0), .8, 1.25); K.shield((1.6, y0 - .24, zd + 2.0), .8, 1.25); K.cloth((-1.3, y0 - .24, zw - .05), (1.3, y0 - .24, zw - .05), .75, sub=(0, 0, 1, .6)); K.standard(-2.7, -11.0, zd, 5.6, 1.35); K.weather(.015)


BUILD = dict(rite_victory=(17, rite), rite_harvest=(18, lambda K: rite(K, True)), dock=(53, dock), market=(83, market), stable=(97, stable), arsenal=(71, arsenal), corral=(29, corral), outpost=(19, outpost), sentry_tower=(37, sentry_tower), house_a=(87, house), house_b=(41, lambda K: house(K, -1, .35)), civil_centre=(12, civil_centre), storehouse=(23, storehouse), farmstead=(31, farmstead), woodland_hamlet=(43, woodland_hamlet), barracks=(47, barracks), defense_tower=(58, tower), wall_long=(61, wall_long), wall_medium=(62, wall_medium), wall_short=(63, wall_short), wall_tower=(64, wall_tower), wall_gate=(65, wall_gate), wall_gate_leaf=(66, gate_leaf), temple=(71, temple), wonder=(72, wonder), forge=(73, forge), fortress=(74, fortress))


def export(name, K, out):
    import bpy
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in K.verts], [], K.faces); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for f in K.uvs for uv in f for c in uv]); me.polygons.foreach_set("use_smooth", K.smooth); bad = me.validate(verbose=False); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); m = bpy.data.materials.new("dac_trim"); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .88; bs.inputs["Metallic"].default_value = 0; m.use_backface_culling = True; me.materials.append(m)
    def tex(f, nc): i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(HERE / "textures" / f), check_existing=True); i.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"; i.image.alpha_mode = "CHANNEL_PACKED"; return i
    b = tex("dac_trim.png", 0); nt.links.new(b.outputs["Color"], bs.inputs["Base Color"]); q = tex("dac_trim_norm.png", 1); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(q.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bs.inputs["Normal"])
    if getattr(K, "groups", None):                                                       # machines: every point belongs to one bone
        for g in dict.fromkeys(K.groups): ob.vertex_groups.new(name=g).add([i for i, x in enumerate(K.groups) if x == g], 1.0, "REPLACE")
        bpy.context.scene["rig"] = K.rig
    for k, (loc, rot) in K.props.items(): e = bpy.data.objects.new(k, None); e.empty_display_size = .4; e.location = loc; e.rotation_euler = (0, 0, rot); e.parent = ob; bpy.context.scene.collection.objects.link(e)
    bpy.context.scene["zeroad"] = "assets/dacian_set/buildings.py " + name; new = staging(out); bpy.context.view_layer.objects.active = ob; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(new / f"{name}.blend"), relative_remap=True, compress=True); now = describe()
    nt.links.remove(bs.inputs["Normal"].links[0]); b.image.scale(1024, 1024)      # the GLB is self-contained with a half-size colour sheet; full textures stay shared
    bpy.ops.export_scene.gltf(filepath=str(new / f"{name}.glb"), export_format="GLB", export_yup=True, export_extras=True, export_image_format="AUTO"); commit(new, out, name, now); return bad


def main(BUILD):
    global HERE
    HERE = neutral(HERE); names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in names or BUILD:
        seed, fn = BUILD[n]; K = Kit(seed); fn(K); bad = export(n, K, HERE / "models"); lo = [min(v[i] for v in K.verts) for i in range(3)]; hi = [max(v[i] for v in K.verts) for i in range(3)]; print("MODEL", n, "tris", K.tris(), "size", [round(b - a, 1) for a, b in zip(lo, hi)], "top", round(hi[2], 1), "fixed" if bad else "", flush=True)


if __name__ == "__main__": main(BUILD)
