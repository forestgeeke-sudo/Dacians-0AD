# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Stage 1 of the converter: any modern model -> neutral geometry (.npz) + game textures (.png). Works in Blender 4.5 and 5.x.
blender -b -P prepare_asset.py -- SOURCE OUT_DIR NAME [options]      (normally called by `python -m zeroad convert`)
"""
import bpy, sys, json, math, argparse, pathlib, time
import numpy as np
from mathutils import Matrix, Vector
a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("out"); a.add_argument("name")
a.add_argument("--max-tris", type=int, default=8000); a.add_argument("--uv", default="auto", choices=["auto", "keep", "bake"])
a.add_argument("--tex", type=int, default=1024); a.add_argument("--ao", type=int, default=512); a.add_argument("--samples", type=int, default=48)
a.add_argument("--scale", type=float, default=1.0); a.add_argument("--rotate", type=float, default=0.0, help="degrees about the vertical axis; the front must end up facing -Y")
a.add_argument("--fit", type=float, default=0.0, help="scale so that the largest horizontal size is this many metres"); a.add_argument("--no-center", action="store_true")
a.add_argument("--dae45", action="store_true", help="also write Blender's own COLLADA export (4.5 only) for comparison"); a.add_argument("--icon", type=int, default=256)
o = a.parse_args(sys.argv[sys.argv.index("--") + 1:]); out = pathlib.Path(o.out); out.mkdir(parents=True, exist_ok=True); rep = dict(source=o.src, blender=bpy.app.version_string, steps=[]); T0 = time.time()
def step(n, **k): rep["steps"].append(dict(step=n, t=round(time.time() - T0, 1), **k)); print("STEP", n, k, flush=True)

ext = pathlib.Path(o.src).suffix.lower()
if ext == ".blend": bpy.ops.wm.open_mainfile(filepath=o.src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=o.src)
    elif ext == ".fbx": bpy.ops.import_scene.fbx(filepath=o.src)
    elif ext == ".obj": bpy.ops.wm.obj_import(filepath=o.src)
    else: sys.exit(f"unsupported source format {ext}")
S = bpy.context.scene; objs = [x for x in S.objects if x.type == "MESH" and not x.hide_render and len(x.data.polygons) and not x.name.startswith("Icosphere")]
if not objs: sys.exit("no mesh in source")
if any(m.type == "ARMATURE" for x in objs for m in x.modifiers): rep["warning_skinned"] = "armature found: only the current pose is converted"
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
props = [(x.name, x.matrix_world.copy()) for x in S.objects if x.type == "EMPTY" and x.name.lower().startswith(("prop-", "prop_"))]
# --- bake modifiers and transforms into one mesh
new = []
for x in objs:
    me = bpy.data.meshes.new_from_object(x.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(x.matrix_world)
    if x.matrix_world.determinant() < 0: me.flip_normals()
    if not me.uv_layers: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.zeros(len(me.loops) * 2, "f4"))   # Blender's default makes every face an island, which blocks simplification
    me.uv_layers[0].name = "UVMap"; me.uv_layers[0].active_render = True
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    n = bpy.data.objects.new("part", me); S.collection.objects.link(n); new.append(n)
for x in list(S.objects):
    if x not in new: bpy.data.objects.remove(x)
bpy.ops.object.select_all(action="DESELECT")
for n in new: n.select_set(True)
ob = new[0]; bpy.context.view_layer.objects.active = ob
if len(new) > 1: bpy.ops.object.join()
ob.name = ob.data.name = o.name; me = ob.data
P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
sc = o.scale * (o.fit / max(np.ptp(P[:, 0]), np.ptp(P[:, 1])) if o.fit else 1); M = Matrix.Rotation(math.radians(o.rotate), 4, "Z") @ Matrix.Scale(sc, 4)
me.transform(M); props = [(n, M @ w) for n, w in props]; step("import", parts=len(new), tris=sum(len(p.vertices) - 2 for p in me.polygons), scale=sc, materials=len([m for m in me.materials if m]))


sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from zeroad.solid import solid_box as _solid
def solid_box(me):
    me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return _solid(v.reshape(-1, 3)[t.reshape(-1, 3)])
def bounds(me): v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); return v.min(0), v.max(0)
box = solid_box(me)
if box and not o.no_center:                                                # static obstructions and footprints are always centred on the entity
    d = Matrix.Translation((-(box[0] + box[2]) / 2, -(box[1] + box[3]) / 2, 0)); me.transform(d); props = [(n, d @ w) for n, w in props]; rep["recentred_by"] = [round(x, 3) for x in d.translation[:2]]; box = solid_box(me)
lo, hi = bounds(me); above = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", above); above = above.reshape(-1, 3); above = above[above[:, 2] > .05]
rep.update(solid=box, bounds=[lo.tolist(), hi.tolist()], outline=[float(x) for x in (*above[:, :2].min(0), *above[:, :2].max(0))])

# --- geometry budget
tris = sum(len(p.vertices) - 2 for p in me.polygons)
def mod(kind, **k):
    m = ob.modifiers.new("m", kind); [setattr(m, x, y) for x, y in k.items()]; bpy.ops.object.modifier_apply(modifier=m.name)
def silhouettes(me, n=160):
    """Filled outlines seen from three directions, on a grid fixed by the source bounds. Used to prove that simplification kept the shape."""
    me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); T = (v.reshape(-1, 3)[t].reshape(-1, 3, 3) - lo) / max(hi - lo) * (n - 1); r = []
    for ax in ((1, 2), (0, 2), (0, 1)):
        g = np.zeros((n + 1, n + 1), bool)
        Q = T[:, :, ax]; big = np.ptp(Q, axis=1).max(1) > 3; w = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])
        d = np.round(np.einsum("kv,nvd->nkd", w, Q[~big])).astype(int).reshape(-1, 2).clip(0, n); g[d[:, 0], d[:, 1]] = True      # small triangles: samples are dense enough
        for q in Q[big]:
            x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int); X, Y = np.mgrid[max(x0, 0):min(x1, n) + 1, max(y0, 0):min(y1, n) + 1]
            e = [(q[(i + 1) % 3, 0] - q[i, 0]) * (Y - q[i, 1]) - (q[(i + 1) % 3, 1] - q[i, 1]) * (X - q[i, 0]) for i in range(3)]; g[X, Y] |= (np.minimum.reduce(e) >= 0) | (np.maximum.reduce(e) <= 0)
        r.append(g)
    return r
def area(me): return sum(p.area for p in me.polygons)
if tris > o.max_tris:
    src, a0 = silhouettes(me), area(me); size = float(max(hi - lo)); log = []
    count = lambda: sum(len(p.vertices) - 2 for p in ob.data.polygons)
    mod("WELD", merge_threshold=size * 1e-5); log.append(["weld", count()])      # glTF splits vertices at hard edges; collapsing such loose faces destroys the model
    for ang in (1, 3, 6, 10):                                                    # remove detail that lies in flat areas first
        if count() <= o.max_tris: break
        mod("DECIMATE", decimate_type="DISSOLVE", angle_limit=math.radians(ang), delimit={"MATERIAL", "SEAM", "UV"}); log.append([f"dissolve {ang} deg", count()])
    if count() > o.max_tris: mod("TRIANGULATE"); mod("DECIMATE", ratio=o.max_tris / count(), use_collapse_triangulate=True); log.append(["collapse", count()])
    out_ = silhouettes(ob.data); iou = [round(float((x & y).sum() / max(1, (x | y).sum())), 3) for x, y in zip(src, out_)]; rep["shape_check"] = dict(silhouette_overlap=iou, area_ratio=round(area(ob.data) / a0, 3)); step("simplify", before=tris, after=count(), passes=log, **rep["shape_check"])
me = ob.data


# --- material analysis
def bsdf(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
def up_image(sock):
    seen, q = set(), [l.from_node for l in sock.links]
    while q:
        n = q.pop(0)
        if n in seen: continue
        seen.add(n)
        if n.type == "TEX_IMAGE" and n.image: return n
        q += [l.from_node for i in n.inputs for l in i.links]
mats = [m for m in me.materials if m]; used = {me.materials[p.material_index].name for p in me.polygons if me.materials} if mats else set(); mats = [m for m in mats if m.name in used]
base = up_image(bsdf(mats[0]).inputs["Base Color"]) if len(mats) == 1 and bsdf(mats[0]) else None
mode = o.uv if o.uv != "auto" else ("keep" if base else "bake"); rep["uv_mode"] = mode; rep["materials"] = [m.name for m in mats]
if mode == "keep" and not base: sys.exit("--uv keep needs exactly one material with a base colour image")
R = S.render; R.engine = "CYCLES"; S.cycles.samples = o.samples; S.cycles.device = "CPU"
pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "METAL"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): [setattr(d, "use", d.type == t) for d in pr.devices]; S.cycles.device = "GPU"; break
    except Exception: pass
def pixels(im): im.update(); b = np.empty(im.size[0] * im.size[1] * 4, "f4"); im.pixels.foreach_get(b); return b.reshape(im.size[1], im.size[0], 4)
def save(arr, f, srgb=False):
    arr = np.clip(arr, 0, 1).astype("f4"); im = bpy.data.images.new("s", arr.shape[1], arr.shape[0], alpha=True, float_buffer=False); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(arr.reshape(-1)); im.filepath_raw = str(out / f); im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
def resized(im, size):
    c = im.copy(); c.colorspace_settings.name = "Non-Color"; c.alpha_mode = "CHANNEL_PACKED"
    s = min(size, 2 ** round(math.log2(max(c.size)))); r = [min(s, 2 ** round(math.log2(x))) for x in c.size]
    if list(c.size) != r:
        p = pixels(c); fy, fx = p.shape[0] / r[1], p.shape[1] / r[0]
        if fy == int(fy) and fx == int(fx): return p.reshape(r[1], int(fy), r[0], int(fx), 4).mean((1, 3))          # box filter keeps the alpha mask independent of colour
        c.scale(*r)
    return pixels(c)
def target(size, color=False):
    im = bpy.data.images.new("bake", size, size, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    for m in me.materials:
        n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "BAKE"; n.image = im; m.node_tree.nodes.active = n
        for x in m.node_tree.nodes: x.select = x == n
    return im
def untarget():
    for m in me.materials: m.node_tree.nodes.remove(m.node_tree.nodes["BAKE"])
def unwrap(name, margin):
    if name not in me.uv_layers: me.uv_layers.new(name=name)
    me.uv_layers[name].active = True; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
for m in me.materials: m.use_backface_culling = False
if not me.materials: me.materials.append(bpy.data.materials.new("plain")); me.materials[0].use_nodes = True
S.render.bake.margin = 6; S.render.bake.use_clear = True

if mode == "keep":
    b = resized(base.image, o.tex); has_mask = bool(b[..., 3].min() < .98); opaque = mats[0].get("alphaMode", "OPAQUE") == "OPAQUE" and not bsdf(mats[0]).inputs["Alpha"].is_linked
    if not has_mask: b[..., 3] = 1
    save(b, f"{o.name}.png"); rep["player_mask"] = "base alpha" if has_mask and opaque else "none"; rep["transparent"] = has_mask and not opaque
    nn = up_image(bsdf(mats[0]).inputs["Normal"])
    if nn: n = resized(nn.image, o.tex)
    else: n = np.ones((64, 64, 4), "f4") * np.array([.5, .5, 1, .5], "f4")
    save(n, f"{o.name}_norm.png"); me.uv_layers["UVMap"].name = "UV0"; step("textures kept", size=list(b.shape[:2]), mask=rep["player_mask"])
else:
    unwrap("UV0", .003); me.uv_layers["UVMap"].active_render = True; me.uv_layers["UV0"].active = True; W = {}
    # flat colour/mask passes are baked as emission so that lights and metalness cannot disturb them
    def emit(fn):
        undo = []
        for m in me.materials:
            nt = m.node_tree; os_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output); old = os_.inputs["Surface"].links[0].from_socket if os_.inputs["Surface"].is_linked else None
            e = nt.nodes.new("ShaderNodeEmission"); fn(m, e, nt); nt.links.new(e.outputs[0], os_.inputs["Surface"]); undo.append((nt, e, old, os_))
        im = target(o.tex); bpy.ops.object.bake(type="EMIT"); p = pixels(im).copy(); untarget()
        for nt, e, old, os_ in undo:
            nt.nodes.remove(e)
            if old: nt.links.new(old, os_.inputs["Surface"])
        return p
    def col(m, e, nt):
        b = bsdf(m)
        if b is None: return
        i = b.inputs["Base Color"]
        if i.is_linked: nt.links.new(i.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = i.default_value
    def mask(m, e, nt):
        b = bsdf(m); im = up_image(b.inputs["Base Color"]) if b else None; pc = "player" in m.name.lower() or bool(m.get("player_color")); e.inputs[0].default_value = (0, 0, 0, 1) if pc else (1, 1, 1, 1)
        if not pc and im and not b.inputs["Alpha"].is_linked and im.image.alpha_mode != "NONE": nt.links.new(im.outputs["Alpha"], e.inputs[0])
    def rough(m, e, nt):
        b = bsdf(m); 
        if b is None: return
        i = b.inputs["Roughness"]
        if i.is_linked: nt.links.new(i.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = (i.default_value,) * 3 + (1,)
    c = emit(col); c[..., :3] = np.where(c[..., :3] <= .0031308, c[..., :3] * 12.92, 1.055 * np.clip(c[..., :3], 1e-9, 1) ** (1 / 2.4) - .055)
    c[..., 3] = emit(mask)[..., 0]; has_mask = bool(c[..., 3].min() < .5); save(c, f"{o.name}.png"); r_ = emit(rough)[..., :1]; sp = np.repeat(np.clip(1 - r_, 0, 1) ** 2 * .7, 4, -1); sp[..., 3] = 1; save(sp, f"{o.name}_spec.png")
    im = target(o.tex); bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT"); n = pixels(im).copy(); untarget(); n[..., 3] = .5; save(n, f"{o.name}_norm.png")
    rep["player_mask"] = "baked" if has_mask else "none"; rep["transparent"] = False; me.uv_layers.remove(me.uv_layers["UVMap"]); step("textures baked", size=o.tex, mask=rep["player_mask"])
# --- ambient occlusion on a second, non-overlapping UV set
unwrap("UV1", .0015); me.uv_layers["UV0"].active_render = True; im = target(o.ao)
w = S.world or bpy.data.worlds.new("w"); S.world = w; w.light_settings.distance = 3.0; bpy.ops.object.bake(type="AO"); ao = pixels(im).copy(); untarget(); ao[..., 3] = 1
ao[..., :3] = .18 + .82 * np.clip(ao[..., :3], 0, 1) ** .8; save(ao, f"{o.name}_ao.png"); step("ao baked", size=o.ao, device=S.cycles.device)
me.uv_layers["UV0"].active = True

# --- neutral geometry (Blender space, triangles, per-corner attributes)
me.calc_loop_triangles(); nt_ = len(me.loop_triangles); li = np.empty(nt_ * 3, int); me.loop_triangles.foreach_get("loops", li); lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv)
V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); nn = np.empty(len(me.loops) * 3, "f4"); me.corner_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3); uv = []
for k in ("UV0", "UV1"): u = np.empty(len(me.loops) * 2, "f4"); me.uv_layers[k].data.foreach_get("uv", u); uv.append(u.reshape(-1, 2)[li])
np.savez_compressed(out / f"{o.name}.npz", pos=V[lv[li]], normal=nn[li], uv=np.stack(uv, 1), prop_names=np.array([n for n, _ in props]), prop_mats=np.array([[list(r) for r in m] for _, m in props]).reshape(-1, 4, 4)); step("geometry", tris=nt_)
if o.dae45:
    for n, m in props: e = bpy.data.objects.new(n, None); S.collection.objects.link(e); e.parent = ob; e.matrix_world = m
    for x in list(S.objects): x.select_set(True)
    bpy.ops.wm.collada_export(filepath=str(out / f"{o.name}_blender45.dae"), selected=False, triangulate=True, apply_modifiers=True, use_texture_copies=False)
# --- interface icon
if o.icon:
    lo, hi = bounds(me); g = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); g.data.energy = 3.5; g.data.color = (1, .95, .86); g.rotation_euler = (math.radians(48), 0, math.radians(-20)); S.collection.objects.link(g)
    for mt in me.materials:                                              # player-colour cloth has no colour of its own: show it in madder red
        nt = mt and mt.node_tree; bs = nt and next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None); lk = bs and bs.inputs["Base Color"].links
        if not lk or lk[0].from_node.type != "TEX_IMAGE": continue
        t = lk[0].from_node; t.image.alpha_mode = "CHANNEL_PACKED"; mx = nt.nodes.new("ShaderNodeMixRGB"); mx.inputs[2].default_value = (.30, .035, .02, 1); inv = nt.nodes.new("ShaderNodeInvert")
        mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1; mul.inputs[2].default_value = (.30, .035, .02, 1); nt.links.new(t.outputs["Color"], mul.inputs[1]); nt.links.new(t.outputs["Color"], mx.inputs[1])
        nt.links.new(mul.outputs[0], mx.inputs[2]); nt.links.new(t.outputs["Alpha"], inv.inputs["Color"]); nt.links.new(inv.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], bs.inputs["Base Color"])
        for l in list(bs.inputs["Alpha"].links): nt.links.remove(l)
        bs.inputs["Alpha"].default_value = 1
    bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.is_holdout = True                 # hides buried foundations
    w.use_nodes = True; bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg: bg.inputs[0].default_value = (.55, .62, .72, 1); bg.inputs[1].default_value = .8
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam; cam.data.type = "ORTHO"; d = Vector((-.52, -.72, .46)).normalized(); cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); c = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(0, hi[2]) / 2)); cam.location = c + d * 60
    inv = d.to_track_quat("Z", "Y").inverted(); q = [inv @ (Vector(p) - c) for p in V[V[:, 2] > -.05]]; cam.data.ortho_scale = 2.05 * max(max(abs(p.x), abs(p.y)) for p in q); R.resolution_x = R.resolution_y = o.icon; R.film_transparent = True; S.view_settings.view_transform = "Standard"; R.filepath = str(out / f"{o.name}_icon.png"); R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True); step("icon")
(out / f"{o.name}_prepare.json").write_text(json.dumps(rep, indent=1))
