# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Dacian infantry: original body (tunic, gathered trousers, soft shoes, optional cloak), sica, oval shield, felt cap.
blender -b --factory-startup -P build.py    ->  models/*.blend + *.glb   (the models are CC BY-SA 3.0)
Coordinates are those of the game's biped at rest: front -Y, Z up, 3.85 units to the crown of the neck. Vertex groups carry the game's bone names,
so `zeroad skin` can bind the mesh to the shipped skeleton and every shipped infantry animation works."""
import math, pathlib, sys
import bpy
H = pathlib.Path(__file__).parent; OUT = H / "models"; OUT.mkdir(exist_ok=True)
C = lambda i, j: (768 + 128 * i + 6, 512 + 128 * j + 6, 116, 116)
UV = dict(tunic=(0, 0, 512, 512), sleeve=(512, 0, 256, 512), trousers=(768, 0, 256, 512), cloak=(0, 512, 512, 512), shield=(512, 512, 256, 512), skin=C(0, 0), shoe=C(1, 0), felt=C(0, 1), back=C(1, 1), blade=C(0, 2), wood=C(1, 2), iron=C(0, 3), bronze=C(1, 3))


class M:
    def __init__(s): s.v, s.w, s.f, s.uv = [], [], [], []
    def vert(s, p, w): s.v.append(p); s.w.append(w); return len(s.v) - 1
    def face(s, i, uv, area): x, y, w, h = UV[area]; s.f.append(i); s.uv.append([((x + u * w) / 1024, 1 - (y + v * h) / 1024) for u, v in uv])
    def tube(s, rings, n, area, vs, weights, cap0=False, cap1=False, turn=0.0, urep=1.0):
        """rings: (centre, (ux,uy,uz), (vx,vy,vz)) half-axes; angle 0 = +v axis. vs = texture v per ring; weights(i, p) -> {bone: w}"""
        idx = [[s.vert(tuple(c[k] + math.sin(a) * u[k] + math.cos(a) * v[k] for k in range(3)), None) for a in (2 * math.pi * j / n + turn for j in range(n))] for c, u, v in rings]
        for i, r in enumerate(idx):
            for q in r: s.w[q] = weights(i, s.v[q])
        # winding: outward normals
        c0, c1 = rings[0][0], rings[1][0]; u, v = rings[0][1], rings[0][2]; ax = [c1[k] - c0[k] for k in range(3)]; cr = [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]]; fl = sum(a * b for a, b in zip(ax, cr)) < 0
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
        for side in ((0, 1) if two else (0,)):
            idx = [[s.vert((p[0], p[1] - side * off, p[2]), weights(p, r / (len(rows) - 1))) for p in row] for r, row in enumerate(rows)]
            for r in range(len(rows) - 1):
                for c in range(len(rows[0]) - 1): q = [idx[r][c], idx[r + 1][c], idx[r + 1][c + 1], idx[r][c + 1]]; t = [(us[c], vs[r]), (us[c], vs[r + 1]), (us[c + 1], vs[r + 1]), (us[c + 1], vs[r])]; s.face(q[::-1] if side else q, t[::-1] if side else t, area)


def mix(a, b, t): t = max(0, min(1, t)); return {k: v for k, v in ((k, a.get(k, 0) * (1 - t) + b.get(k, 0) * t) for k in {*a, *b}) if v > 1e-3}
def limb(path, radii, flat=1.0):
    """rings perpendicular to a path; radii along (outer, front)"""
    out = []
    for i, (p, r) in enumerate(zip(path, radii)):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; d = [b[k] - a[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in d)); d = [x / L for x in d]; y = [0, 1, 0]; dt = sum(a * b for a, b in zip(y, d)); v = [y[k] - dt * d[k] for k in range(3)]; L = math.sqrt(sum(x * x for x in v)); v = [x / L for x in v]; u = [d[1] * v[2] - d[2] * v[1], d[2] * v[0] - d[0] * v[2], d[0] * v[1] - d[1] * v[0]]; rr = r if isinstance(r, tuple) else (r, r); out.append((p, [x * rr[0] for x in u], [x * rr[1] for x in v]))
    return out


def body(cloak):
    m = M(); R = [(3.60, .135, .135, .07), (3.53, .27, .20, .06), (3.42, .425, .25, .05), (3.20, .45, .30, .02), (2.95, .42, .31, -.03), (2.68, .37, .27, -.07), (2.47, .345, .245, -.08), (2.37, .352, .25, -.08), (2.22, .425, .315, -.05), (1.93, .495, .375, -.025), (1.60, .545, .40, .0)]; vz = lambda z: (3.60 - z) / 2.0
    def wt(i, p):
        x, z = p[0], p[2]; S = "L" if x > 0 else "R"
        if z > 3.35: return mix({"chest": 1}, {f"shoulder_{S}": .7, f"arm_{S}": .3}, (abs(x) - .15) / .35)
        if z > 2.9: return mix({"chest": 1}, {f"arm_{S}": .35, "chest": .65}, (abs(x) - .3) / .2 if z > 3.1 else 0)
        if z > 2.6: return {"spine1": .75, "spine": .25}
        if z > 2.4: return {"spine": .7, "hip": .3}
        if z > 2.3: return {"hip": .8, "spine": .2}
        k = {2.22: .3, 1.93: .72, 1.60: .88}[round(z, 2)]; l = .5 + .5 * max(-1, min(1, x / .3)); return {a: b for a, b in (("hip", 1 - k), ("thigh_L", k * l), ("thigh_R", k * (1 - l))) if b > .001}
    m.tube([((0, cy, z), (rx, 0, 0), (0, ry, 0)) for z, rx, ry, cy in R], 12, "tunic", [vz(z) for z, *_ in R], wt)
    m.tube([((0, .055, 3.50), (.115, 0, 0), (0, .12, 0)), ((0, .045, 3.86), (.105, 0, 0), (0, .115, 0))], 8, "skin", [.9, .1], lambda i, p: {"neck": 1} if i else {"neck": .5, "chest": .5})
    for s, S in ((1, "L"), (-1, "R")):
        X = lambda pts: [(s * a, b, c) for a, b, c in pts]
        P = X([(.27, .05, 3.40), (.44, .055, 3.345), (.535, .06, 3.12), (.60, .061, 2.94), (.637, .05, 2.82), (.70, 0, 2.70), (.80, -.085, 2.50), (.872, -.145, 2.355)]); r = [.09, .168, .158, .142, .135, .13, .115, .092]; W = [{f"shoulder_{S}": .6, "chest": .4}, {f"arm_{S}": .7, f"shoulder_{S}": .3}, {f"arm_{S}": 1}, {f"arm_{S}": .85, f"forearm_{S}": .15}, {f"arm_{S}": .5, f"forearm_{S}": .5}, {f"arm_{S}": .12, f"forearm_{S}": .88}, {f"forearm_{S}": 1}, {f"forearm_{S}": .75, f"hand_{S}": .25}]
        m.tube(limb(P, r), 7, "sleeve", [0, .13, .32, .47, .57, .68, .85, .985], lambda i, p, W=W: W[i])
        P = X([(.862, -.137, 2.385), (.886, -.158, 2.31), (.915, -.18, 2.215), (.905, -.196, 2.11), (.845, -.2, 2.065), (.79, -.2, 2.10)]); r = [.056, .06, (.06, .095), (.062, .10), (.05, .092), (.03, .07)]; W = [{f"hand_{S}": 1}] * 3 + [{f"hand_{S}": .5, f"finger_{S}": .5}, {f"finger_{S}": .7, f"fingertip_{S}": .3}, {f"fingertip_{S}": 1}]
        m.tube(limb(P, r), 6, "skin", [0, .15, .4, .65, .85, 1], lambda i, p, W=W: W[i], cap1=True)
        P = X([(.20, -.02, 2.02), (.23, -.01, 1.86), (.262, .01, 1.62), (.284, .022, 1.36), (.296, .035, 1.20), (.315, .075, .95), (.34, .13, .64), (.358, .165, .42), (.367, .185, .30)]); r = [.13, .172, .185, .18, .178, .19, .18, .15, .092]; T, G, F = f"thigh_{S}", f"leg_{S}", f"foot_{S}"; W = [{T: .7, "hip": .3}, {T: 1}, {T: 1}, {T: .75, G: .25}, {T: .35, G: .65}, {G: 1}, {G: 1}, {G: .9, F: .1}, {G: .5, F: .5}]
        m.tube(limb(P, r), 8, "trousers", [0, .17, .35, .48, .56, .68, .84, .94, 1], lambda i, p, W=W: W[i])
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
            t = r / 5; hw = .47 + .13 * t; rows.append([(hw * (2 * c / (cols - 1) - 1), (.35 if r == 0 else .40 + .07 * math.sin(t * 2.6)) - .20 * abs(2 * c / (cols - 1) - 1) ** 2.2 * (1 - .35 * t) + (.028 + .03 * t) * (-1) ** c * (r > 0), z - .05 * abs(2 * c / (cols - 1) - 1) ** 2) for c in range(cols)])
        m.sheet(rows, "cloak", [.02 + .96 * c / (cols - 1) for c in range(cols)], [.2 + .8 * r / 5 for r in range(6)], cw)
        m.tube([((-.30, -.235, 3.33), (.05, 0, 0), (0, 0, .05)), ((-.30, -.285, 3.34), (.03, 0, 0), (0, 0, .03))], 6, "bronze", [.2, .8], lambda i, p: {"chest": 1}, cap1=True)       # disc brooch on the right shoulder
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
        for a, b in zip(rr, rr[1:]):
            for j in range(n): k = (j + 1) % n; q = [a[j], a[k], b[k], b[j]]; q = q if front else q[::-1]; m.face(q, [P(m.v[i]) for i in q], area)
        for j in range(n): q = [rr[-1][j], rr[-1][(j + 1) % n], c]; q = q if front else q[::-1]; m.face(q, [P(m.v[i]) for i in q], area)
    disc([(1, .035), (1, .0), (.55, -.075)], "shield", True); disc([(1, .035), (.55, -.03)], "back", False)
    m.tube([((0, -.07, 0), (.19, 0, 0), (0, 0, .19)), ((0, -.10, 0), (.15, 0, 0), (0, 0, .15)), ((0, -.19, 0), (.085, 0, 0), (0, 0, .085))], 8, "iron", [0, .4, .8], lambda i, p: {}, cap1=True)
    m.tube([((-.22, .03, 0), (0, .022, 0), (0, 0, .03)), ((.22, .03, 0), (0, .022, 0), (0, 0, .03))], 4, "wood", [0, 1], lambda i, p: {}); return m


def pileus():
    """Soft felt cap of the nobility (pileati), its crown folding forward."""
    m = M(); R = [(.325, -.055, .222, .268, 0), (.42, -.06, .226, .272, 0), (.56, -.075, .20, .235, 0), (.67, -.115, .145, .165, .02), (.725, -.18, .085, .095, .05), (.70, -.255, .035, .04, .05)]
    m.tube([((0, y, z), (rx, 0, 0), (0, ry, -t)) for z, y, rx, ry, t in R], 10, "felt", [1, .8, .55, .35, .15, 0], lambda i, p: {}, cap1=True); m.tube([((0, -.055, .315), (.232, 0, 0), (0, .278, 0)), ((0, -.055, .37), (.236, 0, 0), (0, .282, 0))], 10, "felt", [.1, .5], lambda i, p: {}); return m


def emit(name, m):
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(name); me.from_pydata(m.v, [], m.f); uv = me.uv_layers.new(name="UVMap"); k = 0
    for q in m.uv:
        for t in q: uv.data[k].uv = t; k += 1
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(62))
    for i, w in enumerate(m.w):
        for b, x in (w or {}).items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], x, "REPLACE")
    mt = bpy.data.materials.new("dac_infantry"); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .85; im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(H / "textures/dac_infantry.png")); im.image.alpha_mode = "CHANNEL_PACKED"; nt.links.new(im.outputs["Color"], bs.inputs["Base Color"]); me.materials.append(mt); me.validate()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{name}.blend"), relative_remap=True); bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), export_format="GLB", export_image_format="JPEG"); me.calc_loop_triangles(); print("BUILT", name, len(me.loop_triangles), "tris")
    b = OUT / f"{name}.blend1"; b.exists() and b.unlink()


for n, f in dict(dac_body=lambda: body(False), dac_body_cloak=lambda: body(True), dac_sica=sica, dac_shield_oval=shield, dac_pileus=pileus).items(): emit(n, f())
