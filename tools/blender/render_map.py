# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Overview renders of an imported map.   blender -b MAP.blend -P render_map.py -- OUT_PREFIX [--at X,Z] [--dist 60] [--size 1600] [--samples 32]
Writes OUT_top.png (north up) and OUT_rts.png (game-like camera aimed at --at)."""
import bpy, sys, math, argparse
from mathutils import Vector
a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--at", default=""); a.add_argument("--dist", type=float, default=90); a.add_argument("--size", type=int, default=1400); a.add_argument("--samples", type=int, default=24); o = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
S = bpy.context.scene; T = next(x for x in S.objects if x.get("zeroad") == "terrain"); L = max(v.co.x for v in T.data.vertices)
S.render.engine = "CYCLES"; S.cycles.samples = o.samples; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"
try:
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; S.cycles.device = "GPU"
except Exception as e: print("CPU render", e)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .72, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 3.2; s.data.angle = .02; s.rotation_euler = (math.radians(48), 0, math.radians(-35)); S.collection.objects.link(s); c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c; c.data.clip_end = 5000
c.data.type = "ORTHO"; c.data.ortho_scale = L; c.location = (L / 2, L / 2, 900); S.render.resolution_x = S.render.resolution_y = o.size; S.render.filepath = o.out + "_top.png"; bpy.ops.render.render(write_still=True)
if o.at:
    x, y = map(float, o.at.split(",")); h = S.ray_cast(bpy.context.evaluated_depsgraph_get(), (x, y, 800), (0, 0, -1))[1].z; t = Vector((x, y, h)); e = math.radians(35); c.data.type = "PERSP"; c.data.angle = math.radians(60); c.location = t + Vector((0, -math.cos(e), math.sin(e))) * o.dist; c.rotation_euler = (t - c.location).to_track_quat("-Z", "Y").to_euler(); S.render.resolution_y = o.size * 9 // 16; S.render.filepath = o.out + "_rts.png"; bpy.ops.render.render(write_still=True)
