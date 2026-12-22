# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Dacian machines with moving parts, assembled from kit.py like the buildings.
blender -b --factory-startup -P machines.py -- [names...]      writes models/<name>.blend and .glb; `zeroad machine` makes the game files.
Each part belongs to one bone. Bones, their centres and the movements are stored in the .blend (scene property "rig"). The front points to -Y."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import buildings as B
from kit import MPU, V, UP


def wheel(K, x, y, r, w):
    """Solid wheel of three planks, two battens and an iron hub; x is the middle of its width."""
    n = 14; o = 1 if x > 0 else -1; ring = [(math.cos(2 * math.pi * (i + .5) / n), math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]; v0, v1 = K.row("plank", 0, 3); q = K.R.random() * .5
    for s in (-1, 1): K.face([(x + s * w / 2, y + r * a, r + r * b) for a, b in ring], [(q + r * a / MPU, (v0 + v1) / 2 + (v1 - v0) * .49 * b) for a, b in ring], (s, 0, 0))
    for i in range(n): a, b = ring[i], ring[(i + 1) % n]; m = (a[0] + b[0], a[1] + b[1]); K.bquad([(x - w / 2, y + r * a[0], r + r * a[1]), (x + w / 2, y + r * a[0], r + r * a[1]), (x + w / 2, y + r * b[0], r + r * b[1]), (x - w / 2, y + r * b[0], r + r * b[1])], "plank", 1, out=(0, *m))
    for s in (-1, 1): K.box((x + o * (w / 2 + .03), y + s * r * .42, r), (.08, .17, r * 1.5), "plank", 2)
    K.log((x - o * .1, y, r), (x + o * (w / 2 + .2), y, r), .17, .14, 8, (0, 1), 1); K.box((x + o * (w / 2 + .13), y, r), (.1, .4, .1), None, k="iron")


def wolf(K, y, z, r):
    """Iron head of the ram: a wolf with open jaws, ears laid back, looking to -Y; y is where it meets the beam."""
    u0, v0, u1, v1 = K.cell("iron"); n = 10
    def tube(P):
        base = len(K.verts)
        for q, dz, a, b in P: K.verts += [V((a * r * math.cos(2 * math.pi * i / n), y - q * r, z + (dz + b * math.sin(2 * math.pi * i / n)) * r)) for i in range(n)]
        for j in range(len(P) - 1):
            for i in range(n): k = (i + 1) % n; m = 2 * math.pi * (i + .5) / n; e, f = u0 + (u1 - u0) * abs(1 - 2 * i / n), u0 + (u1 - u0) * abs(1 - 2 * (i + 1) / n); t, w = v0 + (v1 - v0) * j / (len(P) - 1), v0 + (v1 - v0) * (j + 1) / (len(P) - 1); K.face(None, [(e, t), (f, t), (f, w), (e, w)], V((math.cos(m), 0, math.sin(m))), True, [base + j * n + i, base + j * n + k, base + (j + 1) * n + k, base + (j + 1) * n + i])
        K.face([K.verts[base + (len(P) - 1) * n + i] for i in range(n)], [((u0 + u1) / 2, (v0 + v1) / 2)] * n, (0, -1, 0))
    tube([(-.7, 0, 1.12, 1.12), (.1, .02, 1.16, 1.18), (.55, .12, 1.24, 1.20), (1.0, .26, 1.08, .92), (1.35, .30, .74, .56), (2.1, .26, .56, .42), (2.75, .22, .46, .36), (2.95, .20, .26, .2)])      # neck, brow, muzzle
    tube([(.5, -.55, .72, .42), (1.2, -.72, .56, .28), (2.0, -.72, .44, .2), (2.5, -.62, .28, .14)])                                                                                               # lower jaw
    F = lambda p, out: K.face(p, [(u0, v0), (u1, v0), (u1, v1)], out)
    for s in (-1, 1):
        a, b, c, t = ((s * .95 * r, y - .75 * r, z + 1.0 * r), (s * .35 * r, y - .8 * r, z + 1.25 * r), (s * .7 * r, y - .2 * r, z + 1.1 * r), (s * .85 * r, y + .15 * r, z + 2.15 * r)); F([a, b, t], (0, -1, 0)); F([b, c, t], (-s, .5, 0)); F([c, a, t], (s, .5, 0))      # ears
        for q, up, zz in ((2.6, -1, -.02), (2.15, -1, .0), (2.35, 1, -.55)):
            c = V((s * .33 * r, y - q * r, z + zz * r)); d = .1 * r; K.beam(c, c + UP * up * .42 * r, d, d, "plank", 2)


def siege_ram(K, bone):
    """Battering ram in the way of the Dacian houses: wattle sides, shingle roof with crossed gable boards, an iron wolf's head on a slung trunk."""
    r, X, Y = .86, 1.85, 3.75
    for x in (-X, X): K.log((x, -Y - .75, 1.12), (x, Y + .6, 1.12), .21, .19, 8, (1, 1), 0)
    for y in (-2.75, 2.75): K.log((-2.55, y, r), (2.55, y, r), .13, n=6, caps=(0, 0))
    for y in (-Y, -.05, Y): K.beam((-X - .25, y, 1.36), (X + .25, y, 1.36), .24, .2); K.beam((-X - .3, y, 3.42), (X + .3, y, 3.42), .24, .26)
    for x in (-X, X):
        s = 1 if x > 0 else -1; ys = (-Y, -Y / 3, Y / 3, Y); K.beam((x, -Y - .5, 3.3), (x, Y + .5, 3.3), .24, .24); [K.post((x, y), 1.2, 3.3, .24, 0) for y in ys]
        for a, b in zip(ys, ys[1:]): [K.cquad([(x + o * .06, a, 1.3), (x + o * .06, b, 1.3), (x + o * .06, b, 2.75), (x + o * .06, a, 2.75)], "wattle", (0, 0, .9, .75), out=(o, 0, 0)) for o in (-1, 1)]; K.beam((x, a, 2.78), (x, b, 2.78), .12, caps=False)
        [K.shield((x + s * .16, y, 1.98), .95, 1.42, (s, 0, 0)) for y in (-Y * .62, 0, Y * .62)]; K.cloth((x + s * .6, -s * (Y + .1), 3.32), (x + s * .6, s * (Y + .1), 3.32), .55, "cloth", (0, .1, 1, .62), 4, .05, out=(s, 0, 0))
    z0, z1 = 3.45, 6.0; K.gable(-X - .1, X + .1, -Y - .2, Y + .2, z0, z1, "shingle", "y", .62, "plank", 2.4, sag=.12, wall=z0 + .15)
    y = -Y - .24; u0, v0, u1, v1 = K.cell("disc"); e = [(math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(16)]; K.face([(.6 * i, y, 4.55 + .6 * j) for i, j in e], [((u0 + u1) / 2 + (u1 - u0) * .42 * i, (v0 + v1) / 2 + (v1 - v0) * .42 * j) for i, j in e], (0, -1, 0))
    for y in (-Y - .92, Y + .92):
        for s in (-1, 1): K.beam((-s * .45, y, 5.55), (s * .7, y, 6.95), .17, .12, r=1)      # crossed gable boards
    bone("RamBone")
    zb = 2.05; K.log((0, 4.35, zb), (0, -4.7, zb), .33, .37, 10, (1, 0), 0)
    for y in (-4.45, -3.95, 0, 3.7): K.log((0, y - .09, zb), (0, y + .09, zb), .41, n=10, caps=(1, 1), rw=1) if y == 0 else iron_band(K, y, zb, .41, .2)
    wolf(K, -4.62, zb, .48); bone("Weapon", (0, 0, zb))
    for y in (-2.9, -2.5, 2.5, 2.9):
        for s in (-1, 1):
            c = K.cell("rope"); a, b, w = (s * .72, y, 3.42), (s * .37, y, zb - .05), .05; n = len(K.verts)
            for d, o in (((0, w, 0), (s, 0, 0)), ((0, w, 0), (-s, 0, 0)), ((w, 0, 0), (0, -1, 0)), ((w, 0, 0), (0, 1, 0))): d = V(d); K.face([V(b) - d, V(b) + d, V(a) + d, V(a) - d], [(c[0], c[1]), (c[2], c[1]), (c[2], c[3]), (c[0], c[3])], o)
            bone(lambda p: "RamBone" if p.z > 3 else "Weapon")      # the slings hang from the frame and follow the beam
    for nme, x, y in (("LeftFront", -1, -2.75), ("RightFront", 1, -2.75), ("LeftBack", -1, 2.75), ("RightBack", 1, 2.75)): wheel(K, x * 2.42, y, r, .26); bone("Wheel" + nme, (x * 2.42, y, r))
    K.prop("garrisoned", (0, 1.6, 6.2))


def iron_band(K, y, z, r, w):
    u0, v0, u1, v1 = K.cell("iron"); n = 10; P = lambda i, yy: (r * math.cos(2 * math.pi * i / n), yy, z + r * math.sin(2 * math.pi * i / n))
    for i in range(n): m = 2 * math.pi * (i + .5) / n; K.face([P(i, y - w / 2), P(i + 1, y - w / 2), P(i + 1, y + w / 2), P(i, y + w / 2)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (math.cos(m), 0, math.sin(m)))


def turning(N): return [[0, 0, 0, 360.0 * i / N, 0, 0] for i in range(N + 1)]
def ram_moves():
    """Movement of each bone as [x, y, z shift in metres, turn about x, y, z in degrees], 30 pictures a second; the last picture equals the first."""
    wheels = ["WheelLeftFront", "WheelRightFront", "WheelLeftBack", "WheelRightBack"]; N = 36; still = [0] * 6
    ease = lambda t: t * t * (3 - 2 * t); sw = lambda a: [0, a, .09 * a * a, 0, 0, 0]                # the beam swings on its slings: it rises a little at both ends
    def blow(t):                                                                                      # drawn back, struck home at half time, ringing out
        if t < .38: return 1.35 * ease(t / .38)
        if t < .5: return 1.35 - 2.75 * ((t - .38) / .12) ** 1.6
        return -1.4 * math.exp(-(t - .5) * 5) * math.cos((t - .5) * 2 * math.pi * 1.5) * (1 - ease((t - .5) / .5))
    return dict(idle=dict(Weapon=[sw(.05 * math.sin(2 * math.pi * i / 90)) for i in range(91)]),
                move=dict({w: turning(N) for w in wheels}, Weapon=[sw(.10 * math.sin(2 * math.pi * i / N)) for i in range(N + 1)], RamBone=[[0, 0, .02 * math.sin(4 * math.pi * i / N), 0, .5 * math.sin(2 * math.pi * i / N), 0] for i in range(N + 1)]),
                attack=dict(Weapon=[sw(blow(i / 45)) for i in range(46)], RamBone=[[0, -.10 * math.exp(-abs(i / 45 - .52) * 30), 0, 0, 0, 0] if 0 < i < 45 else still for i in range(46)]))


BUILD = dict(siege_ram=(17, siege_ram, "FourWheelRam", "RamBone", ram_moves))
if __name__ == "__main__":
    B.HERE = B.neutral(B.HERE); names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in names or BUILD:
        seed, fn, skeleton, root, moves = BUILD[n]; K = B.Kit(seed); of = []; bones = {}
        def bone(name, at=(0, 0, 0)):
            of.extend(name(v) if callable(name) else name for v in K.verts[len(of):]); callable(name) or bones.setdefault(name, at)
        fn(K, bone); assert len(of) == len(K.verts); K.groups = of; K.rig = json.dumps(dict(skeleton=skeleton, root=root, bones=bones, moves=moves())); bad = B.export(n, K, B.HERE / "models"); print("MODEL", n, "tris", K.tris(), "fixed" if bad else "", flush=True)
