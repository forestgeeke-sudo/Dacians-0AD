# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Export every mesh of a .blend as neutral skinned geometry: blender -b FILE.blend -P prepare_skinned.py -- OUT.npz
Vertex group names must be bone names of the game skeleton. At most four influences per vertex are kept."""
import sys, bpy, numpy as np
out = sys.argv[sys.argv.index("--") + 1]; P, N, U, W, names = [], [], [], [], {}; dg = bpy.context.evaluated_depsgraph_get()
for ob in [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render]:
    e = ob.evaluated_get(dg); me = e.to_mesh(); me.transform(ob.matrix_world); me.calc_loop_triangles(); g = {v.index: v.name for v in ob.vertex_groups}; uv = me.uv_layers.active.data; nr = me.corner_normals
    for t in me.loop_triangles:
        for l in t.loops:
            v = me.vertices[me.loops[l].vertex_index]; w = sorted(((x.weight, g[x.group]) for x in v.groups if x.weight > 1e-4), reverse=True)[:4]; s = sum(x for x, _ in w)
            if not w: raise SystemExit(f"vertex {v.index} of {ob.name} has no bone weight")
            P.append(v.co[:]); N.append(nr[l].vector[:]); U.append(uv[l].uv[:]); W.append([(names.setdefault(n, len(names)), x / s) for x, n in w] + [(-1, 0.0)] * (4 - len(w)))
W = np.array(W, float); np.savez(out, pos=np.array(P, "f4"), normal=np.array(N, "f4"), uv=np.array(U, "f4")[:, None], bi=W[:, :, 0].astype(int), bw=W[:, :, 1].astype("f4"), bones=np.array(sorted(names, key=names.get)), rig=bpy.context.scene.get("rig", ""),
         props=np.array([o.name for o in bpy.context.scene.objects if o.type == "EMPTY" and o.name.startswith("prop-")]), prop_at=np.array([o.matrix_world.translation[:] for o in bpy.context.scene.objects if o.type == "EMPTY" and o.name.startswith("prop-")], "f4").reshape(-1, 3))
