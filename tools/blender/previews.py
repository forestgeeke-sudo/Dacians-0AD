# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Small transparent PNG previews for many GLBs in one Blender process.   blender -b -P previews.py -- JOBS.json [--size 160]
JOBS.json: [[input.glb, output.png], ...]. Existing outputs are skipped."""
import bpy, sys, json, math, os
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; J = json.load(open(A[0])); size = int(A[A.index("--size") + 1]) if "--size" in A else 160
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = size
    try: p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; S.cycles.device = "GPU"
    except Exception: pass
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = .9; s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 3; s.rotation_euler = (.8, 0, .6); S.collection.objects.link(s); c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); c.data.type = "ORTHO"; c.data.clip_end = 1e4; S.collection.objects.link(c); S.camera = c; return S, c
for g, o in J:
    if os.path.exists(o): continue
    S, c = scene(); bpy.ops.import_scene.gltf(filepath=g); bpy.context.view_layer.update(); D = bpy.context.evaluated_depsgraph_get(); P = []
    for x in S.objects:
        if x.type == "MESH" and x.data.vertices: e = x.evaluated_get(D); P += [e.matrix_world @ Vector(b) for b in e.bound_box]
    if not P: print("EMPTY", g); continue
    hi = Vector([max(p[i] for p in P) for i in range(3)]); lo = Vector([min(p[i] for p in P) for i in range(3)]); lo.z = max(lo.z, min(0, hi.z)); m = (lo + hi) / 2; d = Vector((-.62, -1, .62)).normalized(); r = d.to_track_quat("Z", "Y"); c.rotation_euler = r.to_euler(); q = r.inverted(); C = [q @ (Vector((x, y, z)) - m) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]; c.data.ortho_scale = 1.04 * max(max(p.x for p in C) - min(p.x for p in C), max(p.y for p in C) - min(p.y for p in C)); c.location = m + d * 500; S.render.filepath = o; bpy.ops.render.render(write_still=True)
print("PREVIEWS", len(J))
