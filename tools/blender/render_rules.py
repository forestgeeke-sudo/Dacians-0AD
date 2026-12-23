# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Render models the way the game draws them: back faces hidden, textures clamped at their edge, the player's colour where a model's own texture has alpha < 1.
blender -b --factory-startup --python-exit-code 1 -P render_rules.py -- JOB.json      (written by tools/zeroad/render.py)
JOB: {samples, report, scenes: [{file, player, rules, ground, light, shots: [{out, az, el, size: [w, h], zoom, at, span}]}]}
`at` and `span` (height in metres that fills the picture) aim the camera; without them the whole model fills it. `rules: false` shows Blender's own view.
The report says how much of each picture would show a face from behind: the game leaves such faces out, so there is a hole."""
import bpy, json, math, pathlib, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from cycles_device import gpu   # noqa: E402
J = json.load(open(sys.argv[sys.argv.index("--") + 1])); R = []; FOV = math.radians(20)


def game_rules(m, player):
    """change one material: clamp and tint"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    for n in N:
        if n.type == "TEX_IMAGE": n.extension = "EXTEND"                                   # CLAMP_TO_EDGE
    l = b and b.inputs["Base Color"].links
    if player and l and l[0].from_node.type == "TEX_IMAGE":
        t = l[0].from_node; t.image.alpha_mode = "CHANNEL_PACKED"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = [(c / 255) ** 2.2 for c in player] + [1]; mx.inputs[7].default_value = (1, 1, 1, 1); L.new(t.outputs["Alpha"], mx.inputs[0])
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L.new(t.outputs["Color"], x.inputs[6]); L.new(mx.outputs[2], x.inputs[7]); L.new(x.outputs[2], b.inputs["Base Color"])
        for q in list(b.inputs["Alpha"].links): L.remove(q)                                # alpha is the colour mask here, not transparency
        b.inputs["Alpha"].default_value = 1


def aim(q, pts, c, asp):
    """camera for a shot: (rotation, position, distance)"""
    az, el = math.radians(q["az"]), math.radians(q["el"]); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); r = d.to_track_quat("Z", "Y"); t = math.tan(FOV / 2)      # FOV covers the longer side
    tx, ty = (t, t / asp) if asp >= 1 else (t * asp, t)
    if q.get("span"): c = Vector(q["at"]); D = q["span"] / 2 / ty
    else: v = r.inverted(); D = max(max(abs(p.x) / tx, abs(p.y) / ty) + p.z for p in (v @ (p - c) for p in pts[:: max(1, len(pts) // 4000)])) * 1.06 / q.get("zoom", 1)
    return r, c + d * D, D, (tx, ty)


def soup(ob, dg):
    """an object's triangles in world space: (corner positions, corner normals, [uv layers], material slots, materials)"""
    e = ob.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles); lo, vi, mi = np.empty(n * 3, "i4"), np.empty(n * 3, "i4"), np.empty(n, "i4"); me.loop_triangles.foreach_get("loops", lo); me.loop_triangles.foreach_get("vertices", vi); me.loop_triangles.foreach_get("material_index", mi)
    co, no = np.empty(len(me.vertices) * 3, "f4"), np.empty(len(me.loops) * 3, "f4"); me.vertices.foreach_get("co", co); me.corner_normals.foreach_get("vector", no); M = np.array(e.matrix_world); uv = []
    for l in me.uv_layers: u = np.empty(len(me.loops) * 2, "f4"); l.uv.foreach_get("vector", u); uv.append(u.reshape(-1, 2)[lo].reshape(-1, 3, 2))
    P = (co.reshape(-1, 3)[vi] @ M[:3, :3].T + M[:3, 3]).reshape(-1, 3, 3); Q = (no.reshape(-1, 3)[lo] @ np.linalg.inv(M[:3, :3])).reshape(-1, 3, 3); mats = [q.material for q in ob.material_slots]; e.to_mesh_clear()
    if np.linalg.det(M[:3, :3]) < 0: P, Q, uv = P[:, ::-1], Q[:, ::-1], [u[:, ::-1] for u in uv]
    return P, Q, uv, mi, mats


def part(name, S, keep, seen):
    """new object from some triangles; seen=False: it only casts shadows and reflects light"""
    P, Q, uv, mi, mats = S; n = int(keep.sum())
    if not n: return []
    me = bpy.data.meshes.new(name); me.from_pydata(P[keep].reshape(-1, 3).tolist(), [], np.arange(n * 3).reshape(-1, 3).tolist()); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", mi[keep]); me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    for i, u in enumerate(uv): me.uv_layers.new(name=f"UV{i}").uv.foreach_set("vector", u[keep].reshape(-1))
    q = Q[keep].reshape(-1, 3); me.normals_split_custom_set((q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)).tolist()); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.visible_camera = seen; return [ob]


def shadows(P, N, F, sun):
    """hidden triangles that still cast a shadow. The game's shadow pass draws what faces the light; the far layer of a thin sheet is left out, or it would shade its own front."""
    n = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); h = ~F & (n @ np.array(sun) > 0); I = np.where(F)[0]; kd = KDTree(max(1, len(I) * 3))
    for i in I: [kd.insert(c, i) for c in P[i]]
    kd.balance()
    for i in np.where(h)[0]: h[i] = not all(any(n[i] @ n[j] < -.8 for _, j, _ in kd.find_range(c, .05)) for c in P[i])       # all three corners lie on a drawn face that looks the other way
    return h


def behind(P, front, r, o, t, n=110):
    """share of the subject's part of the picture where a face seen from behind lies clearly before the first face the game draws"""
    T = [BVHTree.FromPolygons(P[k].reshape(-1, 3).tolist(), np.arange(int(k.sum()) * 3).reshape(-1, 3).tolist()) for k in (front, ~front)]; hit = bad = 0; gap = max(.02, .01 * float(np.ptp(P.reshape(-1, 3), axis=0).max()))      # cloth has two sides a little apart; on a large ship that is no hole
    for i in range(n):
        for j in range(n):
            d = r @ Vector(((2 * (i + .5) / n - 1) * t[0], (2 * (j + .5) / n - 1) * t[1], -1)).normalized(); a, b = (h[3] if h[0] is not None and h[0].z > .01 else math.inf for h in (q.ray_cast(o, d) for q in T)); hit += min(a, b) < math.inf; bad += b < a - gap
    return bad / hit if hit else 0.0


for sc in J["scenes"]:
    f = sc["file"]
    if f.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=f)
    else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); S = [soup(ob, dg) for ob in s.objects if ob.type == "MESH" and not ob.hide_render and not ob.name.startswith("Icosphere")]; S = [x for x in S if len(x[0])]
    for ob in s.objects: ob.hide_render = True
    if not S: raise SystemExit(f"no visible mesh in {f}")
    P = np.concatenate([x[0] for x in S]); v = P.reshape(-1, 3); v = v[v[:, 2] >= -.01] if (v[:, 2] >= -.01).any() else v; lo, hi = Vector(v.min(0)), Vector(v.max(0)); c = (lo + hi) / 2; pts = [Vector(x) for x in np.unique(v.round(3), axis=0)]; rules = sc.get("rules", True)
    if rules:
        for m in {m for x in S for m in x[4] if m and m.use_nodes}: game_rules(m, sc.get("player"))
    s.world = w = bpy.data.worlds.new("w"); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.62, .72, .85, 1); bg.inputs[1].default_value = .75
    def sun(e, col, rot): o = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(o); o.data.energy = e; o.data.angle = .02; o.data.color = col; o.rotation_euler = [math.radians(a) for a in rot]; return o.rotation_euler.to_matrix() @ Vector((0, 0, 1))
    if sc.get("light") == "portrait": bg.inputs[0].default_value = (1, .95, .88, 1); bg.inputs[1].default_value = .55; SUN = sun(3.4, (1, .95, .86), (52, 0, -38)); sun(1.2, (.75, .85, 1), (60, 0, 130))
    else: SUN = sun(3.2, (1, .95, .86), (48, 0, -75))
    if sc.get("ground", True):
        bpy.ops.mesh.primitive_plane_add(size=4000, location=(c.x, c.y, 0)); g = bpy.context.object; m = bpy.data.materials.new("ground"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .16, .06, 1); g.data.materials.append(m)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.angle = FOV
    s.render.engine = "CYCLES"; s.cycles.device = gpu(); s.cycles.denoising_use_gpu = True; s.cycles.samples = J.get("samples", 32); s.cycles.use_denoising = True; s.cycles.seed = 0; s.view_settings.view_transform = "Standard"; s.render.film_transparent = not sc.get("ground", True); s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    for q in sc["shots"]:
        W, H = q["size"]; r, o, D, t = aim(q, pts, c, W / H); cam.rotation_euler = r.to_euler(); cam.location = o; cam.data.clip_end = D * 6 + 500; cam.data.clip_start = D * .01; s.render.resolution_x, s.render.resolution_y = W, H; s.render.filepath = q["out"]
        # The game decides which side a triangle shows from its winding.
        normals = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        front = (normals * (np.array(o) - P[:, 0])).sum(1) > 0
        hidden = shadows(P, normals, front, SUN) if rules else None
        start = 0
        made = []
        for mesh in S:
            end = start + len(mesh[0])
            visible = front[start:end] if rules else np.ones(end - start, dtype=bool)
            made.extend(part("front", mesh, visible, True))
            if hidden is not None:
                made.extend(part("back", mesh, hidden[start:end], False))
            start = end
        bpy.ops.render.render(write_still=True); R.append(dict(out=q["out"], behind=round(behind(P, front, r, o, t), 4), size=[round(x, 2) for x in hi - lo])); [bpy.data.meshes.remove(ob.data) for ob in made]
json.dump(R, open(J["report"], "w"))
