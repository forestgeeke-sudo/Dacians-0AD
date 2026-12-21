# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Unpacked map folder -> Blender scene.   blender -b -P map_import.py -- MAP_DIR OUT.blend [--glb DIR] [--px 4]
Game (x, y, z) is shown at Blender (x, z, y). Entities are instances of one collection per template; custom properties hold the
game identifiers. The terrain mesh keeps one vertex per height sample and one face per tile (face attribute `tex`)."""
import bpy, sys, json, math, argparse, pathlib
import numpy as np
a = argparse.ArgumentParser(); a.add_argument("dir"); a.add_argument("out"); a.add_argument("--glb", default=""); a.add_argument("--px", type=int, default=8); o = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
D = pathlib.Path(o.dir).resolve(); W = json.loads((D / "world.json").read_text()); E = json.loads((D / "entities.json").read_text()); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def load(p):
    im = bpy.data.images.load(str(p)); im.colorspace_settings.name = "Non-Color"; b = np.empty(im.size[0] * im.size[1] * 4, "f4"); im.pixels.foreach_get(b); r = b.reshape(im.size[1], im.size[0], 4)[::-1]; bpy.data.images.remove(im); return r   # row 0 = first row of the file
H = np.round(load(D / "height.png")[..., 0].astype("f8") * 65535).astype(int); n = H.shape[0]; t = n - 1; Z = np.load(D / "tiles.npz"); tex = Z["tex"].astype(int)
j, i = np.mgrid[0:n, 0:n]; P = np.stack([i * 4.0, j * 4.0, H / 92.0], -1).reshape(-1, 3).astype("f4"); j, i = np.mgrid[0:t, 0:t]; k = (j * n + i).ravel(); F = np.stack([k, k + 1, k + n + 1, k + n], -1)
me = bpy.data.meshes.new("terrain"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
me.attributes.new("tex", "INT", "FACE").data.foreach_set("value", tex.ravel()); me.attributes.new("priority", "INT", "FACE").data.foreach_set("value", Z["priority"].astype("i4").ravel()); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", (P[F.ravel(), :2] / (t * 4.0)).astype("f4").ravel())
T = bpy.data.objects.new("terrain", me); S.collection.objects.link(T); T["zeroad"] = "terrain"; T["patches"] = W["patches"]
# preview image: every tile shows its own piece of the real terrain texture (no blending between tiles)
q = o.px; img = np.zeros((t * q, t * q, 3), "f4")
for s, r in enumerate(W["textures"]):
    m = tex == s
    if not m.any(): continue
    p = D / f"terrain/{r['name']}.png"; c = load(p)[..., :3] if p.exists() else np.full((64, 64, 3), .5, "f4"); st = 64 // q // 2 or 1; c = c.reshape(64 // st, st, 64 // st, st, 3).mean((1, 3)); y, x = np.nonzero(np.repeat(np.repeat(m, q, 0), q, 1)); img[y, x] = c[y % c.shape[0], x % c.shape[1]]
im = bpy.data.images.new("terrain_preview", t * q, t * q, alpha=False); im.pixels.foreach_set(np.dstack([img, np.ones(img.shape[:2], "f4")]).astype("f4").ravel()); im.pack(); mt = bpy.data.materials.new("terrain"); mt.use_nodes = True; tn = mt.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = im; bs = mt.node_tree.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 1; mt.node_tree.links.new(tn.outputs[0], bs.inputs["Base Color"]); me.materials.append(mt)
if W["water"] > H.min() / 92:
    bpy.ops.mesh.primitive_plane_add(size=t * 4, location=(t * 2, t * 2, W["water"])); w = bpy.context.object; w.name = "water"; m = bpy.data.materials.new("water"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.03, .12, .16, 1); b.inputs["Roughness"].default_value = .15; b.inputs["Alpha"].default_value = .72; w.data.materials.append(m); w["zeroad"] = "water"
# one library collection per template
lib = bpy.data.collections.new("asset_library"); C = {}; idx = json.loads((pathlib.Path(o.glb) / "index.json").read_text()) if o.glb else {}
for name in sorted({e["template"] for e in E}):
    c = bpy.data.collections.new(name); lib.children.link(c); C[name] = c; g = idx.get(name)
    if g:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(pathlib.Path(o.glb) / g)); new = [x for x in bpy.data.objects if x not in before]
        for x in new:
            for u in list(x.users_collection): u.objects.unlink(x)
            c.objects.link(x)
    else: x = bpy.data.objects.new(name + "_missing", None); x.empty_display_type = "CUBE"; c.objects.link(x)
ent = bpy.data.collections.new("entities"); S.collection.children.link(ent)
for e in E:
    x = bpy.data.objects.new(f"{e['uid']} {e['template'].rsplit('/', 1)[-1]}", None); x.instance_type = "COLLECTION"; x.instance_collection = C[e["template"]]; x.location = (e["x"], e["z"], e["y"]); x.rotation_euler = (0, 0, -(e["rot"] + math.pi)); x.empty_display_size = 1
    x["template"] = e["template"]; x["uid"] = e["uid"]; x["player"] = -1 if e["player"] is None else e["player"]; ent.objects.link(x)
S["zeroad_map"] = str(W["source"]); bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(o.out).resolve()), compress=True); print(f"IMPORTED terrain {n}x{n}, {len(E)} entities, {sum(1 for c in C if idx.get(c))}/{len(C)} templates with models")
