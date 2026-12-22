# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Danube boats, assembled from kit.py like the buildings. No Dacian vessel has been found; dugouts are attested by Arrian, the plank boats are interpretation.
blender -b --factory-startup -P ships.py -- [names...]      writes models/<name>.blend and .glb. Height 0 is the water, the bow points to -Y (forward in the game)."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import buildings as B
from kit import MPU, V, UP


class Hull:
    """Lapped-plank hull with pointed ends: L long, W wide, sides fb above and dr below the water amidships, ends raised by rise."""
    def __init__(s, K, L, W, fb, dr, rise, n=14, strakes=6, deck=None, full=2.6, wall=.09):
        s.K, s.L, s.W, s.fb, s.dr, s.rise, s.full = K, L, W, fb, dr, rise, full; T = [-1 + 2 * i / n for i in range(n + 1)]; T = [math.copysign(abs(t) ** .75, t) for t in T]; s.T = T; rows = [K.R.randrange(3) for _ in range(strakes)]; off = [K.R.random() for _ in range(strakes)]
        for i in range(n):
            t, u = T[i], T[i + 1]
            for j in range(strakes):
                a, b = j / strakes, (j + 1) / strakes
                for o in (-1, 1):
                    lap = lambda v: .045 * (1 - abs(v) ** 4) * (j > 0); p = [s.p(t, a, o, lap(t)), s.p(u, a, o, lap(u)), s.p(u, b, o), s.p(t, b, o)]; c = (p[0] + p[1] + p[2] + p[3]) / 4; out = V((c.x + o * .3, c.y * .3, c.z - s.sheer(t))); s.plank(p, rows[j], off[j] + s.y(t) / 12, out)      # outwards also at the ends, where planks turn towards stem and stern
                    if deck is None or max(p[2].z, p[3].z) > deck - .05: th = lambda v: -wall * (1 - .4 * abs(v) ** 6); s.plank([s.p(t, a, o, th(t)), s.p(u, a, o, th(u)), s.p(u, b, o, th(u)), s.p(t, b, o, th(t))], rows[j], off[j] + .4 + s.y(t) / 12, -out)
            for o in (-1, 1): K.beam(s.p(t, 1, o), s.p(u, 1, o), .17, .13, caps=False, r=0)
            z = deck if deck is not None else None
            if z is not None:
                m = 2 * abs(s.at(t, z)), 2 * abs(s.at(u, z))
                if max(m) > .1: K.bquad([(-m[0] / 2, s.y(t), z), (-m[1] / 2, s.y(u), z), (m[1] / 2, s.y(u), z), (m[0] / 2, s.y(t), z)], "plank", i % 3, 1, out=UP)
        for e in (-1, 1):                                                       # keel, stem and stern post: one curved timber that covers the ends of the planks
            P = [V((0, s.y(e * t), s.keel(t) + z)) for t, z in ((.45, -.02), (.7, -.02), (.85, 0), (.95, .02), (1, .05))]; P[-1].y += e * .06; P += [V((0, s.y(e) + e * .08, s.sheer(e))), V((0, s.y(e) + e * .16, s.sheer(e) + .45))]
            for k, (a, b) in enumerate(zip(P, P[1:])): d = (b - a).normalized() * .07; K.beam(a - d, b + d, .27, .3, r=1, caps=k == len(P) - 2)
    def plank(s, P, r, off, out):
        """One piece of plank as two triangles, always cut along the same diagonal: otherwise the inner and the outer side of a twisted plank cross each other."""
        v0, v1 = s.K.row("plank", r); u = lambda p: off + (p.y - P[0].y) / MPU; w = [(u(P[0]), v0), (u(P[1]), v0), (u(P[2]), v1), (u(P[3]), v1)]; [s.K.face([P[i] for i in I], [w[i] for i in I], out) for I in ((0, 1, 2), (0, 2, 3))]
    def y(s, t): return t * s.L / 2
    def b(s, t): return s.W / 2 * max(0, 1 - abs(t) ** s.full) ** .7 + .11
    def sheer(s, t): return s.fb + s.rise * abs(t) ** 3 * (1.15 if t < 0 else 1)
    def keel(s, t): return -s.dr + (s.dr + s.fb * .4) * abs(t) ** 5
    def p(s, t, h, o=1, off=0.0): k = s.keel(t); w = s.b(t); return V((o * max(.02, w * math.sin(h * math.pi / 2) ** .62 + off), s.y(t), k + (s.sheer(t) - k) * h ** 1.2))
    def at(s, t, z): k, e = s.keel(t), s.sheer(t); h = min(1, max(0, (z - k) / (e - k))) ** (1 / 1.2); return s.b(t) * math.sin(h * math.pi / 2) ** .62 - .05
    def oars(s, ts, ln=3.0, h=1.0):
        for t in ts:
            for o in (-1, 1): a = s.p(t, h, o); a.z += .1; b = a + V((o * ln, .55, -a.z - .12)); s.K.beam(a - (b - a) * .28, b, .07, caps=False); d = (b - a).normalized(); s.K.beam(b - d * .1, b + d * .75, .2, .05, r=1)
    def shields(s, ts):
        for t in ts:
            for o in (-1, 1): q = s.p(t, 1, o, .14); q.z -= .28; s.K.shield(q, .8, 1.05, (o, 0, 0))


def sail(K, y, z0, z1, w, mast, belly=.9, k="banner"):
    """Square sail bellying forward (-Y) under a yard, with mast and stays."""
    K.log((0, y + .2, mast[0]), (0, y + .2, mast[1]), .17, .11, 8); K.log((-w / 2 - .4, y, z1 + .06), (w / 2 + .4, y, z1 + .06), .1, .1, 6); nx, nz = 6, 4
    P = lambda i, j: V((-w / 2 + w * i / nx, y - belly * math.sin(math.pi * (.12 + .76 * i / nx)) * math.sin(math.pi * (.1 + .75 * (1 - j / nz))), z0 + (z1 - z0) * j / nz))
    for i in range(nx):
        for j in range(nz):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; s = (i / nx, j / nz, (i + 1) / nx, (j + 1) / nz); K.cquad(q, k, s, out=(0, -1, 0)); K.cquad(q, k, s, out=(0, 1, 0))
    for x, yy in ((-w * .3, y + 2.4), (w * .3, y + 2.4), (-w * .3, y - 1.6), (w * .3, y - 1.6)): K.beam((0, y + .2, mast[1] - .4), (x, yy, mast[0] + .9), .035, caps=False)


def ship_fishing(K):
    """Large dugout with one fisherman, nets and baskets (Arrian: boats from single trunks, used for fishing)."""
    H = Hull(K, 9.4, 1.9, .62, .3, .35, 12, 3, .12, 3.6, .13); [K.box((0, y, .5), (1.6, .3, .08), "plank", 1) for y in (-2.2, 2.3)]
    [K.lathe((x, y, .14), [(.36, 0), (.42, .3), (.34, .45)], 8, "wattle", top="clayfloor") for x, y in ((.25, -1.3), (-.3, -3.0))]; K.cquad([(-.6, 2.7, .52), (.6, 2.7, .52), (.45, 3.7, .75), (-.45, 3.7, .75)], "wattle", (0, 0, .7, .7), out=UP)
    K.beam((.5, -3.2, .75), (.75, 1.8, .85), .06, caps=False); K.cloth((-.5, 2.2, .56), (.5, 2.2, .56), .4, sub=(0, 0, 1, .6), seg=2)
    K.prop("fisherman", (0, .9, .14), 0); [K.prop("fish_" + c, (x, y, .3)) for c, x, y in (("a", .3, 1.6), ("b", -.3, 1.75), ("c", .05, 2.0))]; K.weather(.01)


def ship_scout(K):
    """Fast rowing boat of planks on a dugout keel: eight oars, a small sail and shields along the rail."""
    H = Hull(K, 17.5, 2.9, .95, .5, .95, 16, 5, .2, 2.8); [K.box((0, H.y(t), .55), (2.3, .32, .09), "plank", 1) for t in (-.5, -.28, .28, .5, .68)]; H.oars((-.42, -.2, .36, .58), 2.7); H.shields((-.31, -.09, .13, .47))
    sail(K, -.4, 2.6, 5.6, 3.6, (.2, 6.8), .7); K.standard(0, 7.4, 1.2, 3.6, 1.0); K.prop("projectile", (0, -5.6, 1.2)); K.weather(.01)


def ship_merchant(K):
    """Broad river trader: open hold with jars, crates and bales under a square sail, steering oar at the stern."""
    H = Hull(K, 19.5, 5.4, 1.35, .7, 1.0, 16, 6, .35, 3.4); [K.box((0, H.y(t), 1.2), (4.7, .34, .12), "plank", 1) for t in (-.62, -.3, .3, .66)]; sail(K, -.6, 3.4, 7.6, 6.2, (.3, 9.0), 1.1, "cloth")
    for i, (x, y) in enumerate(((-1.4, -3.4), (-.6, -3.6), (.2, -3.3), (1.0, -3.6), (1.5, -4.5), (-.2, -4.4), (-1.1, -4.6))): K.jar(x, y, .36, 1.05 + .1 * (i % 3))
    for x, y, r in ((-1.2, 1.6, .1), (.5, 1.5, -.1), (-.4, 3.0, .2), (1.3, 3.0, 0)): K.box((x, y, .9), (1.3, 1.1, 1.1), "plank", int(abs(x * 3)) % 3, r, "d")
    K.lathe((1.5, 1.4, .36), [(.5, 0), (.62, .4), (.4, .85), (.1, 1.0)], 7, "wattle", top=None); K.cloth((-1.9, 4.6, 1.6), (1.9, 4.6, 1.6), .7, seg=4); K.beam((-1.95, 4.6, 1.62), (1.95, 4.6, 1.62), .1)
    K.beam((1.9, 7.4, 2.3), (2.5, 9.0, -.6), .12); K.beam((2.45, 8.8, -.2), (2.6, 9.3, -1.2), .5, .06); H.oars((.5, -.5), 3.0); K.prop("garrisoned", (0, -.4, 9.0)); K.weather(.01)


def ship_arrow(K):
    """Troop galley for the great river: twelve oars, raised fighting deck with a breastwork, shields along the side."""
    H = Hull(K, 25.5, 5.8, 1.6, .85, 1.5, 18, 7, .55, 3.0); H.oars((-.56, -.4, -.24, .2, .36, .52), 3.6, .86); H.shields((-.48, -.32, -.16, 0, .12, .28, .44)); [K.box((0, H.y(t), 1.35), (5.0, .34, .12), "plank", 1) for t in (-.4, -.24, .2, .36, .52)]
    sail(K, 1.2, 4.4, 8.8, 6.8, (.5, 10.4), 1.2)
    for s, y0, y1, z, w in ((-1, -9.4, -5.6, 2.55, 3.4), (1, 7.0, 10.0, 2.45, 3.2)):      # fighting decks fore and aft
        K.box((0, (y0 + y1) / 2, z), (w, y1 - y0, .16), "plank", 1); [K.post((x, y), .5, z, .18, 0) for x in (-w / 2 + .3, w / 2 - .3) for y in (y0 + .3, y1 - .3)]; q = B.rect(-w / 2, w / 2, y0, y1)
        for i in range(4):
            a, b = V((*q[i], 0)), V((*q[(i + 1) % 4], 0)); c = (a + b) / 2 - V((0, (y0 + y1) / 2, 0))
            if (s < 0 and i == 2) or (s > 0 and i == 0): continue
            K.masonry(a, b, z, z + .95, "plank", tuple(c)); K.masonry(b, a, z, z + .95, "plank", tuple(-c)); K.beam(a + V((0, 0, z + 1)), b + V((0, 0, z + 1)), .13)
        [K.shield((o * (w / 2 + .1), (y0 + y1) / 2, z + .55), .7, .95, (o, 0, 0)) for o in (-1, 1)]
    K.draco((0, -12.9, 3.9), 1, 1.5); K.beam((0, -12.75, 3.0), (0, -12.9, 4.0), .12); K.standard(0, 9.4, 2.5, 4.6, 1.4); K.beam((2.0, 9.4, 3.0), (2.8, 11.4, -.7), .13); K.beam((2.7, 11.1, -.2), (2.95, 11.8, -1.5), .55, .06); K.prop("projectile", (0, -7.4, 3.6)); K.prop("garrisoned", (0, 1.4, 10.4)); K.weather(.01)


def ship_fire(K):
    """Old river boat stuffed with brushwood, straw and pitch jars, meant to be burnt."""
    H = Hull(K, 14.5, 3.8, 1.0, .5, .7, 14, 5, .25, 3.0); K.log((0, 0, .2), (0, .1, 5.2), .15, .1, 7); K.cloth((-1.5, -.42, 4.8), (1.5, -.42, 4.8), 2.0, "banner", (0, .35, 1, 1), 4, .25); K.beam((-1.8, -.3, 4.85), (1.8, -.3, 4.85), .12)
    [K.lathe((x, y, .25), [(1.15, 0), (1.25, .45), (.9, 1.0), (.05, 1.55)], 8, band=("thatch", 0), top=None) for x, y in ((0, -3.3), (.1, 2.9), (0, 4.6))]; K.logpile(-.9, .8, 3.0, (3, 2, 1), .17, z=.25); K.logpile(.9, -1.3, 3.0, (3, 2, 1), .17, z=.25)
    for i in range(16): a = i * 2.4; x, y = .5 * math.cos(a), -4 + i * .55; K.beam((x, y, .5), (x + 1.1 * math.cos(a), y + .5, 1.7 + .5 * math.sin(i)), .06, caps=False)
    [K.jar(x, y, .25, .9) for x, y in ((-1.0, -2.0), (1.0, -3.4), (-.9, 3.6), (1.0, 1.9))]; [K.prop(f"fire{i + 1}", p) for i, p in enumerate(((0, -3.3, 1.7), (.5, -1.2, 1.2), (-.6, 1.0, 1.2), (0, 3.4, 1.7)))]; K.weather(.02)


BUILD = dict(ship_fishing=(3, ship_fishing), ship_scout=(5, ship_scout), ship_merchant=(7, ship_merchant), ship_arrow=(11, ship_arrow), ship_fire=(13, ship_fire))
if __name__ == "__main__": B.main(BUILD)
