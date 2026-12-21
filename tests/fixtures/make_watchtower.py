# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Deliberately awkward 'modern' input: dense mesh, 5 procedural materials, no UVs, centimetre units, off-centre, many objects.
blender -b --factory-startup -P make_watchtower.py -- OUT.glb"""
import bpy, sys, math, random
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4)
def mat(n, c, r=.9):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return m
stone, wood, clay, roof, banner = mat("limestone", (.55, .53, .47)), mat("oak", (.2, .12, .07)), mat("clay", (.62, .5, .36)), mat("shingle", (.24, .17, .12)), mat("PlayerColor", (.8, .05, .05))
def box(n, p, s, m, sub=0, rz=0, rx=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=(rx, 0, rz)); o = bpy.context.object; o.name = n; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    w = o.modifiers.new("b", "BEVEL"); w.width = .04; w.segments = 2
    if sub: q = o.modifiers.new("s", "SUBSURF"); q.subdivision_type = "SIMPLE"; q.levels = sub
    bpy.context.view_layer.objects.active = o; [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(o.modifiers)]
    if sub:
        for v in o.data.vertices: v.co += v.normal * random.uniform(-.02, .02)
for r in range(6):
    for i in range(7):
        for s, (dx, dy, rz) in enumerate([(0, -3, 0), (0, 3, 0), (-3, 0, math.pi / 2), (3, 0, math.pi / 2)]):
            t = -3 + i + (r % 2) * .3; box("st", (t if dx == 0 else dx, dy if dx == 0 else t, .3 + r * .55), (.95, .6, .52), stone, 1, rz)
box("wall", (0, 0, 5), (5.4, 5.4, 3.2), clay, 4)
for x in (-2.8, 2.8):
    for y in (-2.8, 2.8): box("post", (x, y, 5), (.35, .35, 3.6), wood, 2)
box("floor", (0, 0, 6.8), (7, 7, .25), wood, 3)
for x in (-3.2, 3.2):
    for y in (-3.2, 3.2): box("p2", (x, y, 8), (.22, .22, 2.4), wood, 2)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=5.8, depth=2.6, location=(0, 0, 10.4), rotation=(0, 0, math.pi / 4)); o = bpy.context.object; o.data.materials.append(roof); m = o.modifiers.new("s", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = 5; bpy.ops.object.modifier_apply(modifier="s")
box("banner", (0, -3.55, 7.9), (1.6, .06, 1.7), banner, 1); bpy.ops.object.select_all(action="SELECT")
for o in bpy.context.selected_objects:
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.location = [100 * (c + d) for c, d in zip(o.location, (13, -7, 0))]; o.scale = (100, 100, 100)
bpy.ops.export_scene.gltf(filepath=sys.argv[-1]); print("TRIS", sum(len(o.data.polygons) * 2 for o in bpy.context.selected_objects))
