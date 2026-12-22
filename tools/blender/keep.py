# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Write a model only if it changed. Blender stamps every .blend it saves, so an unchanged model would still look new to git."""
import atexit, os, pathlib, shutil, tempfile
import bpy


def describe():
    """everything a .blend of ours holds, as text: objects, meshes, weights, materials with their nodes, scene notes"""
    val = lambda v: [round(float(x), 5) for x in v] if hasattr(v, "__len__") and not isinstance(v, str) else round(v, 5) if isinstance(v, float) else v if isinstance(v, (str, int, bool)) else None; L = [sorted((k, str(v)) for k, v in bpy.context.scene.items())]
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        L.append((o.name, o.type, o.parent and o.parent.name, [val(r) for r in o.matrix_world], sorted(g.name for g in o.vertex_groups))); me = o.data if o.type == "MESH" else None
        if me: L += [[(val(v.co), sorted((o.vertex_groups[g.group].name, round(g.weight, 5)) for g in v.groups)) for v in me.vertices], [(tuple(p.vertices), p.use_smooth, p.material_index) for p in me.polygons], [(e.key, e.use_edge_sharp) for e in me.edges if e.use_edge_sharp], [(u.name, [val(d.uv) for d in u.data]) for u in me.uv_layers], [m.name for m in me.materials]]
    for m in sorted(bpy.data.materials, key=lambda m: m.name):
        N = m.node_tree.nodes if m.node_tree else []; L.append((m.name, m.use_backface_culling, sorted((n.bl_idname, n.name, [(i.name, val(i.default_value)) for i in n.inputs if hasattr(i, "default_value")]) for n in N), sorted((k.from_node.name, k.from_socket.name, k.to_node.name, k.to_socket.name) for k in m.node_tree.links) if N else []))
    L += [(i.name, os.path.basename(i.filepath), i.alpha_mode, i.colorspace_settings.name) for i in sorted(bpy.data.images, key=lambda i: i.name)]; return repr(L)


def staging(old):
    """an empty folder beside `old`, so that relative texture paths stay right; gone when Blender ends"""
    t = pathlib.Path(tempfile.mkdtemp(prefix=".new-models-", dir=pathlib.Path(old).parent)); atexit.register(shutil.rmtree, t, True); return t


def commit(new, old, name, now):
    """move name.blend and name.glb from folder `new` to `old` unless the old pair is the same; `now` = describe() when the new .blend was saved. True when written"""
    new, old = pathlib.Path(new), pathlib.Path(old); b, g = old / f"{name}.blend", old / f"{name}.glb"
    if b.exists() and g.exists() and g.read_bytes() == (new / g.name).read_bytes():
        bpy.ops.wm.open_mainfile(filepath=str(b), load_ui=False)
        if describe() == now: print("UNCHANGED", name); return False
    old.mkdir(parents=True, exist_ok=True); shutil.copyfile(new / b.name, b); shutil.copyfile(new / g.name, g); print("WRITTEN", name); return True
