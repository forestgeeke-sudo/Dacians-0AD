# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Dacian people: original bodies (tunic and gathered trousers, long robe, woman's dress; optional cloak), sica, falx, oval shield, felt cap, helmet,
headscarf, draco standard; bear hide, torch and sun staff of the Messenger to Zalmoxis.
blender -b --factory-startup -P build.py    ->  models/*.blend + *.glb   (the models are CC BY-SA 3.0)
Coordinates are those of the game's biped at rest: front -Y, Z up, 3.85 units to the crown of the neck. Vertex groups carry the game's bone names,
so `zeroad skin` can bind the mesh to the shipped skeleton and every shipped infantry animation works."""
import math, pathlib, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools/blender"))
from neutral_path import neutral
from keep import commit, describe, staging
H = neutral(pathlib.Path(__file__).parent); OUT = H / "models"; OUT.mkdir(exist_ok=True)
C = lambda i, j: (768 + 128 * i + 6, 512 + 128 * j + 6, 116, 116)
UV = dict(tunic=(0, 0, 512, 512), sleeve=(512, 0, 256, 512), trousers=(768, 0, 256, 512), cloak=(0, 512, 512, 512), shield=(512, 512, 256, 512), skin=C(0, 0), shoe=C(1, 0), felt=C(0, 1), back=C(1, 1), blade=C(0, 2), wood=C(1, 2), iron=C(0, 3), bronze=C(1, 3), sun=(512, 512, 256, 256), ribbon=(512, 768, 256, 256))      # the last two: sheet of the Messenger only, which has no shield


class M:
    def __init__(s): s.v, s.w, s.f, s.uv, s.sheets, s.props = [], [], [], [], set(), {}
    def vert(s, p, w): s.v.append(p); s.w.append(w); return len(s.v) - 1
    def face(s, i, uv, area): x, y, w, h = UV[area]; s.f.append(i); s.uv.append([((x + u * w) / 1024, 1 - (y + v * h) / 1024) for u, v in uv])
    def tube(s, rings, n, area, vs, weights, cap0=False, cap1=False, turn=0.0, urep=1.0, lining=False):
        """rings: (centre, (ux,uy,uz), (vx,vy,vz)) half-axes; angle 0 = +v axis. vs = texture v per ring; weights(i, p) -> {bone: w}; lining: faces inwards"""
        idx = [[s.vert(tuple(c[k] + math.sin(a) * u[k] + math.cos(a) * v[k] for k in range(3)), None) for a in (2 * math.pi * j / n + turn for j in range(n))] for c, u, v in rings]
        for i, r in enumerate(idx):
            for q in r: s.w[q] = weights(i, s.v[q])
        # winding: outward normals
        c0, c1 = rings[0][0], rings[1][0]; u, v = rings[0][1], rings[0][2]; ax = [c1[k] - c0[k] for k in range(3)]; cr = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]; fl = (sum(a * b for a, b in zip(ax, cr)) < 0) != lining
        if lining: s.sheets.update(q for r in idx for q in r)
        for i in range(len(idx) - 1):
            for j in range(n):
                k = (j + 1) % n; q = [idx[i][j], idx[i][k], idx[i + 1][k], idx[i + 1][j]]; t = [(j / n * urep, vs[i]), ((j + 1) / n * urep, vs[i]), ((j + 1) / n * urep, vs[i + 1]), (j / n * urep, vs[i + 1])]
                if fl: q, t = q[::-1], t[::-1]
                s.face(q, t, area)
        for on, r, rev in ((cap0, idx[0], True), (cap1, idx[-1], False)):
            if on: q = list(r); t = [(.5 + .4 * math.sin(2 * math.pi * j / n), .5 + .4 * math.cos(2 * math.pi * j / n)) for j in range(n)]; rv = rev != fl; s.face(q[::-1] if rv else q, t[::-1] if rv else t, area)
        return idx
    def sheet(s, rows, area, us, vs, weights, two=True, off=.014):
        """grid of points rows[r][c]; visible from both sides when two"""
        a, b, c = rows[0][0], rows[1][0], rows[0][-1]; ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])     # which way the first layer faces (y part of its normal)
        for side in ((0, 1) if two else (0,)):
            idx = [[s.vert((p[0], p[1] - math.copysign(side * off, ny), p[2]), weights(p, r / (len(rows) - 1))) for p in row] for r, row in enumerate(rows)]
            for r in range(len(rows) - 1):
                for c in range(len(rows[0]) - 1): q = [idx[r][c], idx[r + 1][c], idx[r + 1][c + 1], idx[r][c + 1]]; s.sheets.update(q); t = [(us[c], vs[r]), (us[c], vs[r + 1]), (us[c + 1], vs[r + 1]), (us[c + 1], vs[r])]; s.face(q[::-1] if side else q, t[::-1] if side else t, area)


def mix(a, b, t): t = max(0, min(1, t)); return {k: v for k, v in ((k, a.get(k, 0) * (1 - t) + b.get(k, 0) * t) for k in {*a, *b}) if v > 1e-3}
def limb(path, radii, flat=1.0):
    """rings perpendicular to a path; radii along (outer, front)"""
    out = []
    for i, (p, r) in enumerate(zip(path, radii)):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; d = [b[k] - a[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in d)); d = [x / L for x in d]; y = [0, 1, 0]; dt = sum(a * b for a, b in zip(y, d)); v = [y[k] - dt * d[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in v)); v = [x / L for x in v]; u = [d[1] * v[2] - d[2] * v[1], d[2] * v[0] - d[0] * v[2], d[0] * v[1] - d[1] * v[0]]; rr = r if isinstance(r, tuple) else (r, r); out.append((p, [x * rr[0] for x in u], [x * rr[1] for x in v]))
    return out


TUNIC = [(3.60, .135, .135, .07), (3.53, .27, .20, .06), (3.42, .425, .25, .05), (3.20, .45, .30, .02), (2.95, .42, .31, -.03), (2.68, .37, .27, -.07), (2.47, .345, .245, -.08), (2.37, .352, .25, -.08), (2.22, .425, .315, -.05), (1.93, .495, .375, -.025), (1.60, .545, .40, .0)]
ROBE = TUNIC[:9] + [(1.80, .49, .385, -.01), (1.25, .53, .44, .03), (.75, .565, .48, .06), (.36, .60, .52, .08)]
DRESS = [(3.60, .12, .12, .07), (3.53, .24, .18, .06), (3.42, .37, .22, .05), (3.20, .40, .27, .01), (2.98, .385, .325, -.045), (2.72, .33, .25, -.05), (2.50, .305, .225, -.06), (2.37, .335, .25, -.05), (2.15, .435, .34, -.02), (1.75, .485, .395, .0), (1.25, .525, .44, .03), (.75, .565, .485, .06), (.34, .61, .53, .08)]


def body(cloak, cut="tunic", hide=False):
    """hide: the cloak is a bear skin with ragged edge, its forelegs hanging down the chest, and gold spirals round the wrists"""
    m = M(); R = dict(tunic=TUNIC, robe=ROBE, dress=DRESS)[cut]; long = cut != "tunic"; slim = .84 if cut == "dress" else 1.0; vz = lambda z: (3.60 - z) / (3.60 - R[-1][0])
    def wt(i, p):
        x, z = p[0], p[2]; S = "L" if x > 0 else "R"
        if z > 3.35: return mix({"chest": 1}, {f"shoulder_{S}": .7, f"arm_{S}": .3}, (abs(x) - .15) / .35)
        if z > 2.9: return mix({"chest": 1}, {f"arm_{S}": .35, "chest": .65}, (abs(x) - .3) / .2 if z > 3.1 else 0)
        if z > 2.6: return {"spine1": .75, "spine": .25}
        if z > 2.4: return {"spine": .7, "hip": .3}
        if z > 2.3: return {"hip": .8, "spine": .2}
        k = min(.94, max(.44, .44 + (2.22 - z) * 1.25)); l = .5 + .5 * max(-1, min(1, x / .3)); g = max(0, min(1, (1.55 - z) / .85)) * .92 if long else 0
        return {a: b for a, b in (("hip", 1 - k), ("thigh_L", k * l * (1 - g)), ("thigh_R", k * (1 - l) * (1 - g)), ("leg_L", k * l * g), ("leg_R", k * (1 - l) * g)) if b > .001}
    m.tube([((0, cy, z), (rx, 0, 0), (0, ry, 0)) for z, rx, ry, cy in R], 12, "tunic", [vz(z) for z, *_ in R], wt)
    if not long: m.tube([((0, cy, z), (rx - .014, 0, 0), (0, ry - .014, 0)) for z, rx, ry, cy in R[-3:]], 12, "tunic", [vz(z) for z, *_ in R[-3:]], wt, lining=True)      # a wide stance shows the inside of the skirt
    m.tube([((0, .055, 3.50), (.115, 0, 0), (0, .12, 0)), ((0, .045, 3.86), (.105, 0, 0), (0, .115, 0))], 8, "skin", [.9, .1], lambda i, p: {"neck": 1} if i else {"neck": .5, "chest": .5})
    for s, S in ((1, "L"), (-1, "R")):
        X = lambda pts: [(s * a, b, c) for a, b, c in pts]
        P = X([(.22, .05, 3.41), (.345, .052, 3.375), (.45, .055, 3.29), (.53, .06, 3.11), (.60, .061, 2.94), (.637, .05, 2.82), (.70, 0, 2.70), (.80, -.085, 2.50), (.872, -.145, 2.355)]); r = [.06, .098, .132, .148, .142, .135, .13, .112, .074]; W = [{f"shoulder_{S}": .5, "chest": .5}, {f"shoulder_{S}": .75, f"arm_{S}": .15, "chest": .1}, {f"arm_{S}": .7, f"shoulder_{S}": .3}, {f"arm_{S}": 1}, {f"arm_{S}": .85, f"forearm_{S}": .15}, {f"arm_{S}": .5, f"forearm_{S}": .5}, {f"arm_{S}": .12, f"forearm_{S}": .88}, {f"forearm_{S}": 1}, {f"forearm_{S}": .75, f"hand_{S}": .25}]
        m.tube(limb(P, [q * slim for q in r]), 7, "sleeve", [0, .06, .16, .32, .47, .57, .68, .85, .985], lambda i, p, W=W: W[i])
        if hide:
            for q in range(3): t = .52 + .17 * q; c = [P[7][k] + (P[8][k] - P[7][k]) * t for k in range(3)]; d = [(P[8][k] - P[7][k]) * .055 for k in range(3)]; b = .112 - .038 * t; m.tube(limb([tuple(c[k] + d[k] * e for k in range(3)) for e in (-1, 0, 1)], [b + .006, b + .028, b + .006]), 8, "bronze", [.72, .8, .88], lambda i, p, W=W: W[8])
        P = X([(.862, -.137, 2.385), (.886, -.158, 2.31), (.915, -.18, 2.215), (.905, -.196, 2.11), (.845, -.2, 2.065), (.79, -.2, 2.10)]); r = [.056, .06, (.06, .095), (.062, .10), (.05, .092), (.03, .07)]; W = [{f"hand_{S}": 1}] * 3 + [{f"hand_{S}": .5, f"finger_{S}": .5}, {f"finger_{S}": .7, f"fingertip_{S}": .3}, {f"fingertip_{S}": 1}]
        m.tube(limb(P, r), 6, "skin", [0, .15, .4, .65, .85, 1], lambda i, p, W=W: W[i], cap1=True)
        P = X([(.20, -.02, 2.02), (.23, -.01, 1.86), (.262, .01, 1.62), (.284, .022, 1.36), (.296, .035, 1.20), (.315, .075, .95), (.34, .13, .64), (.358, .165, .42), (.367, .185, .30)]); r = [.13, .172, .185, .18, .178, .19, .18, .15, .092]; T, G, F = f"thigh_{S}", f"leg_{S}", f"foot_{S}"; W = [{T: .7, "hip": .3}, {T: 1}, {T: 1}, {T: .75, G: .25}, {T: .35, G: .65}, {G: 1}, {G: 1}, {G: .9, F: .1}, {G: .5, F: .5}]
        K = 5 if long else 0; tv = [0, .17, .35, .48, .56, .68, .84, .94, 1]; m.tube(limb(P, r)[K:], 8, "trousers", tv[K:], lambda i, p, W=W, K=K: W[i + K])
        SH = [(.365, .305, .06, .02, .15), (.368, .235, .088, 0, .36), (.378, .10, .098, 0, .30), (.395, -.07, .108, 0, .17), (.412, -.23, .10, 0, .125), (.424, -.36, .055, .012, .085)]
        rings = [((s * x, y, (lo + hi) / 2), (hw, 0, 0), (0, 0, (hi - lo) / 2)) for x, y, hw, lo, hi in SH]; m.tube(rings, 6, "shoe", [0, .15, .4, .65, .85, 1], lambda i, p, F=F, G=G: {F: 1}, cap0=True, cap1=True, turn=math.pi / 6)
    if cloak:
        def cw(p, t):
            z = p[2]
            if z > 3.2: S = "L" if p[0] > 0 else "R"; return mix({"chest": 1}, {f"shoulder_{S}": .6, f"arm_{S}": .4}, (abs(p[0]) - .2) / .35)
            a = [(3.2, {"chest": .7, "cape1": .3}), (2.75, {"cape1": .5, "cape2": .5}), (2.1, {"cape2": .4, "cape3": .6}), (1.0, {"cape3": 1})]
            for (z0, w0), (z1, w1) in zip(a, a[1:]):
                if z >= z1: return mix(w0, w1, (z0 - z) / (z0 - z1))
            return {"cape3": 1}
        n = 12; RR = [(.0, .155, .155, .07, 3.62, 3.62), (.12, .33, .245, .06, 3.555, 3.53), (.24, .51, .33, .05, 3.40, 3.36), (.38, .545, .37, .03, 3.10, 3.02)]
        m.tube([((0, cy, (zb + zf) / 2), (rx, 0, 0), (0, ry, (zb - zf) / 2)) for _, rx, ry, cy, zb, zf in RR], n, "cloak", [a for a, *_ in RR], lambda i, p: {"chest": 1} if i == 0 else cw((p[0], p[1], 3.3), 0))
        rows = []; cols = 8
        for r, z in enumerate((3.38, 3.02, 2.62, 2.2, 1.78, 1.36)):
            t = r / 5; hw = .47 + .13 * t; rows.append([(hw * (2 * c / (cols - 1) - 1), (.35 if r == 0 else .40 + .07 * math.sin(t * 2.6)) - .20 * abs(2 * c / (cols - 1) - 1) ** 2.2 * (1 - .35 * t) + (.028 + .03 * t) * (-1) ** c * (r > 0), z - .05 * abs(2 * c / (cols - 1) - 1) ** 2 - (hide and r == 5) * ((c % 2) * .17 + (c in (0, cols - 1)) * .22)) for c in range(cols)])
        m.sheet(rows, "cloak", [.02 + .96 * c / (cols - 1) for c in range(cols)], [.2 + .8 * r / 5 for r in range(6)], cw)
        m.tube([((-.30, -.235, 3.33), (.05, 0, 0), (0, 0, .05)), ((-.30, -.285, 3.34), (.03, 0, 0), (0, 0, .03))], 6, "bronze", [.2, .8], lambda i, p: {"chest": 1}, cap1=True)       # disc brooch on the right shoulder
        if hide:
            for s, S in ((1, "L"), (-1, "R")):                              # forelegs with claws, knotted under the brooch side
                P = [(s * .36, -.13, 3.47), (s * .33, -.285, 3.32), (s * .27, -.375, 3.08), (s * .225, -.405, 2.84), (s * .215, -.40, 2.66), (s * .21, -.43, 2.55)]; W = [{"chest": 1}] * 3 + [{"chest": .5, "spine1": .5}] + [{"spine1": 1}] * 2
                m.tube(limb(P, [(.10, .05), (.125, .065), (.105, .06), (.095, .055), (.12, .075), (.075, .05)]), 7, "cloak", [.05, .2, .35, .5, .6, .7], lambda i, p, W=W: W[i], cap0=True, cap1=True)
                for k in (-1, 0, 1): m.tube([((s * .21 + k * .055, -.45, 2.56), (.018, 0, 0), (0, .02, 0)), ((s * .21 + k * .062, -.475, 2.46), (.004, 0, 0), (0, .005, 0))], 4, "felt", [0, 1], lambda i, p: {"spine1": 1}, cap1=True)
    return m


def sica():
    """Curved short sword: single edge on the concave side, wooden grip, small iron guard. Edge towards -Y (forward)."""
    m = M(); none = lambda i, p: {}; e = lambda x, y, z, a, b: ((x, y, z), (a, 0, 0), (0, b, 0))
    m.tube([e(0, .02, -.20, .036, .05), e(0, 0, -.17, .028, .035), e(0, 0, .14, .03, .036), e(0, 0, .17, .045, .075), e(0, 0, .20, .045, .075)], 6, "wood", [0, .1, .8, .9, 1], none, cap0=True, cap1=True)
    n = 7; idx = []
    for i in range(n + 1):
        t = i / n; z = .20 + 1.18 * math.sin(t * 1.25) / math.sin(1.25); y = .05 * math.sin(math.pi * min(1, t * 1.6)) - .46 * t ** 2.3; hw = .062 * (1 + .25 * math.sin(math.pi * t)) * (1 - t ** 5) + .002; a = 1.25 * t ** 1.4 * .75; dy, dz = math.cos(a), math.sin(a)
        idx.append([m.vert(p, {}) for p in ((0, y - hw * dy, z - hw * dz), (.013 * (1 - t ** 3), y + hw * .45 * dy, z + hw * .45 * dz), (0, y + hw * dy, z + hw * dz), (-.013 * (1 - t ** 3), y + hw * .45 * dy, z + hw * .45 * dz))])
    U = [0, .72, 1, .72, 0]
    for i in range(n):
        for j in range(4): k = (j + 1) % 4; m.face([idx[i][j], idx[i][k], idx[i + 1][k], idx[i + 1][j]], [(U[j], 1 - i / n), (U[j + 1], 1 - i / n), (U[j + 1], 1 - (i + 1) / n), (U[j], 1 - (i + 1) / n)], "blade")
    return m


def shield():
    """Oval plank shield, slightly dished, iron rim and boss. Only shield fittings survive; the oval shape follows Trajan's Column."""
    m = M(); A, B, n = .64, 1.24, 16; pt = lambda j, q, y: (math.sin(2 * math.pi * j / n) * A * q, y, math.cos(2 * math.pi * j / n) * B * q); P = lambda p: (.5 + p[0] / A * .484, .5 - p[2] / B * .488)
    def disc(rs, area, front):
        rr = [[m.vert(pt(j, q, y), {}) for j in range(n)] for q, y in rs]; c = m.vert((0, rs[-1][1] - (.004 if front else 0), 0), {})
        if not front: m.sheets.update(i for r in rr for i in r)             # the hollow back is meant to face inwards
        for a, b in zip(rr, rr[1:]):
            for j in range(n): k = (j + 1) % n; q = [a[j], a[k], b[k], b[j]]; q = q[::-1] if front else q; m.face(q, [P(m.v[i]) for i in q], area)
        for j in range(n): q = [rr[-1][j], rr[-1][(j + 1) % n], c]; q = q[::-1] if front else q; m.face(q, [P(m.v[i]) for i in q], area)
    disc([(1, .035), (1, .0), (.55, -.075)], "shield", True); disc([(1, .035), (.55, -.03)], "back", False)
    m.tube([((0, -.07, 0), (.19, 0, 0), (0, 0, .19)), ((0, -.10, 0), (.15, 0, 0), (0, 0, .15)), ((0, -.19, 0), (.085, 0, 0), (0, 0, .085))], 8, "iron", [0, .4, .8], lambda i, p: {}, cap1=True)
    m.tube([((-.22, .03, 0), (0, .022, 0), (0, 0, .03)), ((.22, .03, 0), (0, .022, 0), (0, 0, .03))], 4, "wood", [0, 1], lambda i, p: {}); return m


def pileus():
    """Soft felt cap of the nobility (pileati), its crown folding forward."""
    m = M(); R = [(-.323, .325, .213, .325, .222), (-.332, .42, .212, .42, .226), (-.315, .53, .165, .57, .205), (-.305, .60, .04, .70, .165), (-.315, .65, -.12, .765, .118), (-.338, .668, -.255, .778, .080), (-.366, .650, -.340, .745, .058), (-.392, .618, -.380, .672, .032)]
    # front (y, z), back (y, z) and half width of each ring: the rings lean with the fold and never cross, or the tip would turn inside out
    ring = lambda y0, z0, y1, z1, w: ((0, (y0 + y1) / 2, (z0 + z1) / 2), (w, 0, 0), (0, (y1 - y0) / 2, (z1 - z0) / 2)); m.tube([ring(*r) for r in R], 10, "felt", [1, .85, .7, .52, .36, .22, .1, 0], lambda i, p: {}, cap1=True)
    m.tube([((0, -.055, .315), (.232, 0, 0), (0, .278, 0)), ((0, -.055, .37), (.236, 0, 0), (0, .282, 0)), ((0, -.058, .378), (.215, 0, 0), (0, .26, 0))], 10, "felt", [.1, .4, .5], lambda i, p: {}); return m


def blade(m, path, width, thick, area="blade"):
    """Single-edged blade along path [(y, z)]; the cutting edge is on the left of the direction of travel (concave side, towards -Y)."""
    n = len(path) - 1; idx = []; U = [0, .72, 1, .72, 0]
    for i, (y, z) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(n, i + 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); ty, tz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; ey, ez = -tz, ty; w = width(i / n); t = thick * (1 - (i / n) ** 3)
        idx.append([m.vert(q, {}) for q in ((0, y + ey * w, z + ez * w), (t, y - ey * w * .45, z - ez * w * .45), (0, y - ey * w, z - ez * w), (-t, y - ey * w * .45, z - ez * w * .45))])
    for i in range(n):
        for j in range(4): k = (j + 1) % 4; m.face([idx[i][j], idx[i][k], idx[i + 1][k], idx[i + 1][j]], [(U[j], 1 - i / n), (U[j + 1], 1 - i / n), (U[j + 1], 1 - (i + 1) / n), (U[j], 1 - (i + 1) / n)], area)


def falx():
    """Two-handed falx: long ash haft and an iron blade that sweeps forward, sharpened inside the curve, after the Adamclisi metopes and the
    blades found in the Orastie mountains. Gripped near the lower end; the second hand sits just below the first."""
    m = M(); e = lambda y, z, a, b: ((0, y, z), (a, 0, 0), (0, b, 0)); none = lambda i, p: {}
    m.tube([e(.0, -.62, .034, .042), e(0, -.55, .030, .036), e(0, .10, .029, .036), e(0, .92, .031, .040)], 6, "wood", [0, .1, .5, 1], none, cap0=True, cap1=True)
    m.tube([e(0, .74, .040, .050), e(0, .98, .040, .050)], 6, "iron", [0, 1], none, cap0=True, cap1=True)
    path = []; y, z, n = .0, .90, 10
    for i in range(n + 1):
        path.append((y, z)); a = 1.75 * max(0, (i / n - .22) / .78) ** 1.35; y -= .165 * math.sin(a); z += .165 * math.cos(a)
    blade(m, path, lambda t: .060 * (1 + .45 * math.sin(math.pi * min(1, t * 1.05))) * (1 - t ** 6) + .003, .015); return m


def helmet():
    """Bronze helmet with a forward-curling crown, brow band, neck guard and cheek pieces (the shape piled among the Dacian spoils on Trajan's Column)."""
    m = M(); none = lambda i, p: {}
    R = [(.315, -.05, .240, .288, 0), (.45, -.055, .238, .285, 0), (.60, -.06, .205, .245, 0), (.74, -.085, .145, .165, .02), (.84, -.14, .085, .095, .05), (.865, -.215, .045, .05, .06), (.82, -.26, .018, .02, .03)]
    m.tube([((0, y, z), (rx, 0, 0), (0, ry, -t)) for z, y, rx, ry, t in R], 10, "bronze", [1, .8, .6, .4, .2, .1, 0], none, cap1=True); m.tube([((0, -.05, .30), (.250, 0, 0), (0, .300, 0)), ((0, -.05, .365), (.254, 0, 0), (0, .304, 0))], 10, "iron", [.1, .6], none)
    for s in (-1, 1): q = [[(s * .232, -.02, .33), (s * .215, -.17, .33)], [(s * .235, -.05, .17), (s * .205, -.205, .19)], [(s * .20, -.10, .03), (s * .165, -.205, .06)]]; m.sheet(q if s > 0 else [r[::-1] for r in q], "bronze", [.1, .9], [.1, .5, .9], lambda p, t: {})
    q = [[(-.20, .13, .33), (0, .235, .33), (.20, .13, .33)], [(-.225, .19, .16), (0, .30, .15), (.225, .19, .16)]]; m.sheet(q, "bronze", [.1, .5, .9], [.1, .9], lambda p, t: {}); return m


def helmet_cone():
    """Tall riveted iron helmet of the Sarmatian lancers: curved plates between bronze ribs, brow band, cheek plates and a neck guard, after the riders in scale armour on Trajan's Column."""
    m = M(); none = lambda i, p: {}; R = [(.315, .240, .288), (.46, .236, .284), (.62, .200, .240), (.78, .135, .162), (.92, .062, .075), (1.0, .022, .026)]; cy = -.05
    m.tube([((0, cy, z), (rx, 0, 0), (0, ry, 0)) for z, rx, ry in R], 12, "iron", [1, .8, .6, .4, .2, 0], none, cap1=True); m.tube([((0, cy, .30), (.252, 0, 0), (0, .302, 0)), ((0, cy, .39), (.254, 0, 0), (0, .304, 0))], 12, "bronze", [.78, .64], none); m.tube([((0, cy, .97), (.045, 0, 0), (0, .05, 0)), ((0, cy, 1.03), (.05, 0, 0), (0, .055, 0)), ((0, cy, 1.16), (.012, 0, 0), (0, .014, 0))], 6, "bronze", [.9, .95, 1], none, cap1=True)
    for k in range(4):                                                     # ribs over the joints of the plates
        a = math.pi / 4 + k * math.pi / 2; c, s = math.cos(a), math.sin(a); rows = [[((rx + .012) * math.cos(a + d), cy + (ry + .012) * math.sin(a + d), z) for d in (-w, w)] for z, rx, ry, w in ((.39, .243, .292, .10), (.62, .200, .240, .11), (.78, .135, .162, .13), (.95, .045, .054, .25))]; m.sheet(rows, "bronze", [.45, .55], [.8, .86, .92, .99], lambda p, t: {})
    for s in (-1, 1): q = [[(s * .232, -.02, .33), (s * .215, -.17, .33)], [(s * .235, -.04, .16), (s * .208, -.20, .18)], [(s * .20, -.09, .02), (s * .170, -.195, .05)]]; m.sheet(q if s > 0 else [r[::-1] for r in q], "iron", [.1, .9], [.1, .5, .9], lambda p, t: {})
    q = [[(-.20, .13, .34), (0, .235, .34), (.20, .13, .34)], [(-.235, .17, .16), (0, .29, .15), (.235, .17, .16)], [(-.25, .20, .02), (0, .33, .0), (.25, .20, .02)]]; m.sheet(q, "bronze", [.05, .5, .95], [.02, .28, .55], lambda p, t: {}); return m


def headscarf():
    """Kerchief drawn back over the hair and knotted at the nape, as worn by the Dacian women of Trajan's Column."""
    m = M(); none = lambda i, p: {}; R = [(.30, .055, .215, .185, .10), (.44, .01, .225, .25, .05), (.56, -.02, .195, .225, .02), (.65, -.02, .12, .14, 0), (.675, -.02, .04, .05, 0)]
    m.tube([((0, y, z), (rx, 0, 0), (0, ry, -t)) for z, y, rx, ry, t in R], 10, "cloak", [.55, .4, .3, .2, .15], none, cap1=True)
    m.tube([((0, .20, .33), (.10, 0, 0), (0, .03, .09)), ((0, .29, .30), (.12, 0, 0), (0, .04, .10)), ((0, .33, .20), (.05, 0, 0), (0, .02, .05))], 6, "cloak", [.3, .45, .6], none, cap1=True); m.sheet([[(-.06, .30, .24), (.06, .30, .24)], [(-.12, .33, -.10), (.10, .33, -.06)]], "cloak", [.2, .4], [.6, .97], lambda p, t: {}); return m


def draco():
    """The draco: a bronze wolf's head with open jaws on a pole, a cloth serpent's body streaming behind. Wolf-headed, serpent-bodied standards are
    carried by Dacians on Trajan's Column; the colours are free invention (player colour with a pale belly stripe)."""
    m = M(); none = lambda i, p: {}; e = lambda y, z, a, b: ((0, y, z), (a, 0, 0), (0, b, 0))
    m.tube([e(0, -1.55, .030, .030), e(0, 1.0, .030, .030), e(0, 3.02, .026, .026)], 6, "wood", [0, .5, 1], none, cap0=True, cap1=True)
    q = 1.34; z0 = 3.16; Y = lambda y, z, a, b, k=0: ((0, y * q, z0 + z * q), (a * q, 0, 0), (0, k, b * q))
    m.tube([Y(.12, 0, .185, .185), Y(.02, .01, .175, .175), Y(-.06, .03, .195, .20), Y(-.17, .045, .165, .165), Y(-.27, .035, .115, .10), Y(-.42, .05, .088, .072), Y(-.56, .055, .080, .062), Y(-.60, .05, .045, .035)], 10, "bronze", [.02, .18, .32, .50, .60, .74, .9, 1], none, cap1=True)      # collar, skull, brow, muzzle
    m.tube([Y(-.10, -.12, .11, .05), Y(-.30, -.165, .078, .035), Y(-.50, -.165, .052, .025)], 6, "bronze", [.8, .9, 1], none, cap1=True); m.tube([Y(-.12, -.075, .06, .014), Y(-.40, -.105, .045, .012), Y(-.60, -.085, .02, .008)], 6, "shoe", [.2, .3, .4], none, cap1=True)      # lower jaw, tongue
    B3 = lambda x, y, z, rx, ry: ((x * q, y * q, z0 + z * q), (rx * q, 0, 0), (0, ry * q, 0))
    for s in (-1, 1):
        m.tube([B3(s * .105, .0, .15, .05, .065), B3(s * .135, .07, .28, .035, .04), B3(s * .15, .14, .40, .006, .01)], 5, "bronze", [.1, .3, .55], none, cap1=True); m.tube([((s * .112 * q, -.225 * q, z0 + .115 * q), (0, .034 * q, 0), (0, 0, .034 * q)), ((s * .150 * q, -.235 * q, z0 + .115 * q), (0, .014 * q, 0), (0, 0, .014 * q))][::1], 6, "iron", [0, 1], none, cap1=True)      # ears, eyes
        for y, d, zz in ((-.55, -.085, -.005), (-.44, -.06, -.015), (-.35, -.05, -.02), (-.48, .07, -.145)): m.tube([B3(s * .05, y, zz, .015, .018), B3(s * .05, y, zz + d, .002, .002)], 4, "felt", [0, 1], none, cap1=True)       # fangs
    n = 12; T = []; tail = lambda t: (.10 + 2.75 * t, .16 * math.sin(t * 9) * t - .40 * t * t)
    for i in range(n + 1): t = i / n; y, z = tail(t); r = .24 * (1 - .72 * t ** 1.2); T.append(((0, y, z0 + z), (r, 0, 0), (0, .06 * math.cos(t * 9) * t, r)))
    m.tube(T, 8, "cloak", [.08 + .84 * i / n for i in range(n + 1)], none, cap1=True); ye, ze = tail(1)
    for s in (-2, -1, 0, 1, 2): m.sheet([[(s * .02 - .035, ye - .06, z0 + ze + .03 * s), (s * .02 + .035, ye - .06, z0 + ze + .03 * s)], [(s * .09 - .035, ye + .35, z0 + ze - .10 - .04 * s), (s * .09 + .035, ye + .35, z0 + ze - .10 - .04 * s)], [(s * .15 - .012, ye + .78, z0 + ze - .30 - .05 * s), (s * .15 + .012, ye + .78, z0 + ze - .30 - .05 * s)]], "cloak", [.3, .4], [.80, .9, .99], lambda p, t: {})
    return m


def bear_hood():
    """Head skin of a bear worn over hair and brow: upper jaw with fangs above the face, round ears, the pelt falling to the shoulders. After Porphyry, Life of
    Pythagoras 14: Zalmoxis had his name from the bear skin thrown over him at birth. Made a little larger than life, to be read from the game's camera."""
    m = M(); none = lambda i, p: {}
    R = [(.18, .06, .265, .245, .13), (.36, .0, .285, .315, .07), (.52, -.035, .285, .325, .03), (.68, -.06, .245, .29, .0), (.79, -.08, .165, .20, -.01), (.835, -.09, .06, .075, -.01)]
    m.tube([((0, y, z), (rx, 0, 0), (0, ry, -t)) for z, y, rx, ry, t in R], 12, "cloak", [.62, .5, .4, .28, .16, .08], none, cap1=True)
    J = [(-.20, .60, .20, .165), (-.34, .575, .175, .135), (-.48, .545, .135, .10), (-.62, .53, .115, .085), (-.70, .53, .085, .062)]; m.tube([((0, y, z), (a, 0, 0), (0, 0, b)) for y, z, a, b in J], 9, "cloak", [.3, .24, .18, .12, .08], none, cap1=True)      # muzzle
    m.tube([((0, -.67, .575), (.062, 0, 0), (0, .0, .045)), ((0, -.745, .565), (.045, 0, 0), (0, .0, .035))], 7, "shoe", [.2, .6], none, cap0=True, cap1=True)
    for s in (-1, 1):
        m.tube([((s * .20, -.06, .73), (.095, 0, 0), (0, .045, 0)), ((s * .235, -.075, .84), (.11, 0, 0), (0, .05, 0)), ((s * .25, -.08, .925), (.06, 0, 0), (0, .035, 0))], 7, "cloak", [.4, .3, .2], none, cap1=True)      # ears
        m.tube([((s * .112, -.365, .665), (.036, 0, 0), (0, 0, .034)), ((s * .125, -.40, .672), (.018, 0, 0), (0, 0, .016))], 6, "shoe", [.1, .4], none, cap0=True, cap1=True)      # eyes
        for y, x, l in ((-.63, .062, .13), (-.54, .088, .07), (-.46, .108, .07)): m.tube([((s * x, y, .475), (.02, 0, 0), (0, .022, 0)), ((s * x, y - .01, .475 - l), (.004, 0, 0), (0, .004, 0))], 4, "felt", [0, 1], none, cap1=True)      # fangs
    m.sheet([[(-.25, .12, .40), (-.13, .27, .42), (0, .32, .43), (.13, .27, .42), (.25, .12, .40)], [(-.33, .16, .12), (-.17, .33, .10), (0, .38, .10), (.17, .33, .10), (.33, .16, .12)], [(-.38, .20, -.10), (-.19, .40, -.20), (0, .44, -.12), (.19, .40, -.20), (.38, .20, -.10)]], "cloak", [.1, .3, .5, .7, .9], [.4, .65, .97], none); return m


def torch():
    """Pine torch: split haft, resin-soaked wrapping, iron band; the flame is the game's own. Leans out of the left fist, which hangs down in most animations of the game."""
    TILT = -.65; c, s = math.cos(TILT), math.sin(TILT); m = M(); e = lambda z, a: ((0, -z * s, z * c), (a, 0, 0), (0, a * c, a * s)); none = lambda i, p: {}
    m.tube([e(-.45, .028), e(.2, .034), e(.80, .045)], 6, "wood", [0, .5, 1], none, cap0=True, cap1=True); m.tube([e(.62, .05), e(.70, .088), e(.86, .10), e(1.0, .085), e(1.06, .04)], 7, "felt", [0, .2, .5, .8, 1], none, cap0=True, cap1=True)
    m.tube([e(.70, .096), e(.75, .104)], 7, "iron", [.2, .6], none); m.props["flame"] = (0, -1.02 * s, 1.02 * c); return m


def sun_staff():
    """Tall staff with a gilded sun disc, ten rays like the andesite sun of the sacred precinct at Sarmizegetusa, and two ribbons in the player's colour. That a messenger carried one is our invention."""
    m = M(); none = lambda i, p: {}; e = lambda z, a: ((0, 0, z), (a, 0, 0), (0, a, 0)); zc = 2.72; r = .40
    m.tube([e(-1.55, .030), e(.5, .034), e(2.36, .030)], 6, "wood", [0, .5, 1], none, cap0=True, cap1=True); m.tube([e(2.24, .046), e(2.31, .062), e(2.38, .046)], 7, "bronze", [.72, .8, .9], none, cap0=True, cap1=True)
    n = 20
    for y, k in ((-.035, -1), (.035, 1)):
        o = [m.vert((math.sin(2 * math.pi * j / n) * r, y, zc + math.cos(2 * math.pi * j / n) * r), {}) for j in range(n)]; c = m.vert((0, y + k * .045, zc), {}); m.sheets.update([*o, c])
        for j in range(n): q = [o[j], o[(j + 1) % n], c]; q = q[::-1] if k < 0 else q; m.face(q, [(.5 + (m.v[i][0]) / r * .47, .5 - (m.v[i][2] - zc) / r * .47) for i in q], "sun")
    m.tube([((0, y, zc), (r + g, 0, 0), (0, 0, r + g)) for y, g in ((-.035, 0), (0, .028), (.035, 0))], n, "bronze", [.75, .8, .9], none)
    for j in range(10): a = 2 * math.pi * j / 10; u, w = math.sin(a), math.cos(a); m.tube([((u * (r + .01), 0, zc + w * (r + .01)), (.058 * w, 0, -.058 * u), (0, .026, 0)), ((u * (r + .19), 0, zc + w * (r + .19)), (.006 * w, 0, -.006 * u), (0, .006, 0))], 4, "bronze", [.75, .95], none, cap1=True)
    for s in (-1, 1): m.sheet([[(s * (.05 + .10 * t) - .07 + .03 * t, .05 + .20 * t + .05 * math.sin(5 * t + s), 2.30 - 1.05 * t), (s * (.05 + .10 * t) + .07 - .03 * t, .05 + .20 * t + .05 * math.sin(5 * t + s), 2.30 - 1.05 * t)] for t in (0, .2, .4, .6, .8, 1)], "ribbon", [.05, .95] if s > 0 else [.95, .05], [0, .2, .4, .6, .8, .98], none)
    return m


def inside_out(m):
    """Closed parts whose faces mostly point towards their own middle. The game hides such faces; Blender's viewport does not, so check here.
    Sheets are left out: they have one layer for each side, so one of the two always faces inwards."""
    par = list(range(len(m.v)))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for f in m.f:
        for i in f[1:]: par[root(i)] = root(f[0])
    parts = {}
    for f in m.f: parts.setdefault(root(f[0]), []).append(f)
    bad = []
    for fs in parts.values():
        if fs[0][0] in m.sheets: continue
        ids = {i for f in fs for i in f}; c = [sum(m.v[i][k] for i in ids) / len(ids) for k in range(3)]; t = a = 0
        for f in fs:
            n = [0, 0, 0]; o = m.v[f[0]]
            for i, j in zip(f[1:], f[2:]): u, w = ([m.v[q][k] - o[k] for k in range(3)] for q in (i, j)); n = [n[k] + u[(k + 1) % 3] * w[(k + 2) % 3] - u[(k + 2) % 3] * w[(k + 1) % 3] for k in range(3)]
            d = [sum(m.v[i][k] for i in f) / len(f) - c[k] for k in range(3)]; x = sum(a_ * b_ for a_, b_ in zip(n, d)); t += x; a += abs(x)
        if t < -.2 * a and a > 1e-7: bad.append(f"{len(fs)} faces around ({c[0]:.2f}, {c[1]:.2f}, {c[2]:.2f}), {t / a:.2f}")
    return bad


def emit(name, m):
    for b in inside_out(m): print("Error: inside-out part in", name, b)
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(name); me.from_pydata(m.v, [], m.f); uv = me.uv_layers.new(name="UVMap"); k = 0
    for q in m.uv:
        for t in q: uv.data[k].uv = t; k += 1
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(62))
    for i, w in enumerate(m.w):
        for b, x in (w or {}).items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], x, "REPLACE")
    for n, at in m.props.items(): x = bpy.data.objects.new("prop-" + n, None); x.location = at; bpy.context.scene.collection.objects.link(x)
    mt = bpy.data.materials.new("dac_infantry"); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .85; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(H / f"textures/{SHEET.get(name, 'dac_infantry')}.png")); im.image.alpha_mode = "CHANNEL_PACKED"; nt.links.new(im.outputs["Color"], bs.inputs["Base Color"]); me.materials.append(mt); me.validate()
    new = staging(OUT); bpy.ops.wm.save_as_mainfile(filepath=str(new / f"{name}.blend"), relative_remap=True); now = describe(); bpy.ops.export_scene.gltf(filepath=str(new / f"{name}.glb"), export_format="GLB", export_image_format="JPEG"); me.calc_loop_triangles(); print("BUILT", name, len(me.loop_triangles), "tris"); commit(new, OUT, name, now)


SHEET = dict.fromkeys(("dac_robe_hide", "dac_bear_hood", "dac_torch", "dac_sun_staff"), "dac_messenger")
ALL = dict(dac_body=lambda: body(False), dac_body_cloak=lambda: body(True), dac_robe=lambda: body(True, "robe"), dac_dress=lambda: body(False, "dress"), dac_sica=sica, dac_falx=falx, dac_shield_oval=shield, dac_pileus=pileus, dac_helmet=helmet, dac_helmet_cone=helmet_cone, dac_headscarf=headscarf, dac_draco=draco, dac_robe_hide=lambda: body(True, "robe", True), dac_bear_hood=bear_hood, dac_torch=torch, dac_sun_staff=sun_staff)
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ALL
for n in only: emit(n, ALL[n]())
