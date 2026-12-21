# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Render GLB (or .blend) files from standard views, headless.
blender -b -P render_glb.py -- OUT_DIR [--views rts,front,three] [--size 900] [--samples 48] [--frame N] FILE...
`rts` approximates the game's default camera: 35 degree pitch from the south-west, narrow FOV."""
import bpy, sys, math, argparse, pathlib
from mathutils import Vector
a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("files", nargs="+"); a.add_argument("--views", default="rts")
a.add_argument("--size", type=int, default=900); a.add_argument("--samples", type=int, default=48); a.add_argument("--frame", type=int); a.add_argument("--zoom", type=float, default=1.0)
a.add_argument("--transparent", action="store_true"); a.add_argument("--ground", type=int, default=1); a.add_argument("--player", default="", help="R,G,B 0-255: preview player colour where an opaque base texture has alpha < 1")
o = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
if o.transparent: o.ground = 0
V = {"rts": (-45, 35), "front": (0, 4), "three": (-35, 14), "back": (145, 20), "side": (-90, 6), "right": (90, 6), "top": (0, 89), "close": (-25, 10)}
def gpu():
    p = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = t; p.get_devices()
            if any(d.type == t for d in p.devices):
                for d in p.devices: d.use = d.type == t
                return "GPU"
        except Exception: pass
    return "CPU"
for f in o.files:
    if f.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=f)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    s = bpy.context.scene
    if o.frame is not None: s.frame_set(o.frame)
    if o.player:
        rgb = [(int(x) / 255) ** 2.2 for x in o.player.split(",")] + [1]
        for m in bpy.data.materials:
            b = m.use_nodes and m.node_tree.nodes.get("Principled BSDF"); l = b and b.inputs["Base Color"].links
            if l and l[0].from_node.type == "TEX_IMAGE":
                t, nt = l[0].from_node, m.node_tree; t.image.alpha_mode = "CHANNEL_PACKED"
                mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = rgb; mx.inputs[7].default_value = (1, 1, 1, 1); nt.links.new(t.outputs["Alpha"], mx.inputs[0])
                x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs["Color"], x.inputs[6]); nt.links.new(mx.outputs[2], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs["Base Color"])
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in s.objects:
        if ob.type == "MESH" and not ob.hide_render and not ob.name.startswith("Icosphere"):
            e = ob.evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.data.vertices]
        elif ob.name.startswith("Icosphere"): ob.hide_render = True
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    print("BOUNDS", f, [round(x, 2) for x in lo], [round(x, 2) for x in hi])
    if lo.z < 0 < hi.z: pts = [p for p in pts if p.z >= -.01]; lo.z = 0
    c = (lo + hi) / 2
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None) or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1); bg.inputs[1].default_value = 0.75
    out = next((n for n in w.node_tree.nodes if n.type == "OUTPUT_WORLD"), None) or w.node_tree.nodes.new("ShaderNodeOutputWorld")
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    sun = bpy.data.objects.new("rsun", bpy.data.lights.new("rsun", "SUN")); s.collection.objects.link(sun)
    sun.data.energy = 3.2; sun.data.angle = 0.02; sun.data.color = (1, .95, .86); sun.rotation_euler = (math.radians(48), 0, math.radians(-75))
    if o.ground:
        bpy.ops.mesh.primitive_plane_add(size=400, location=(c.x, c.y, 0)); g = bpy.context.object
        m = bpy.data.materials.new("ground"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .16, .06, 1); g.data.materials.append(m)
    cam = bpy.data.objects.new("rcam", bpy.data.cameras.new("rcam")); s.collection.objects.link(cam); s.camera = cam; cam.data.angle = math.radians(20)
    s.render.engine = "CYCLES"; s.cycles.device = gpu(); s.cycles.samples = o.samples; s.cycles.use_denoising = True
    s.view_settings.view_transform = "Standard"; s.render.resolution_x = o.size; s.render.resolution_y = int(o.size * .75)
    for v in o.views.split(","):
        az, el = map(math.radians, V[v]); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        q = d.to_track_quat("Z", "Y"); cam.rotation_euler = q.to_euler(); inv = q.inverted(); t = math.tan(cam.data.angle / 2)
        loc = [inv @ (p - c) for p in pts[:: max(1, len(pts) // 4000)]]
        D = max(max(abs(p.x) / t, abs(p.y) / (t * .75)) + p.z for p in loc) * 1.06 / o.zoom
        cam.location = c + d * D; cam.data.clip_end = D * 6; cam.data.clip_start = D * .01
        s.render.film_transparent = o.transparent; s.render.filepath = str(pathlib.Path(o.out).resolve() / f"{pathlib.Path(f).stem}_{v}.png"); bpy.ops.render.render(write_still=True)
