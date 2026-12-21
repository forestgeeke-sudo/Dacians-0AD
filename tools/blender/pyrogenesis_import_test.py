# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Runs the community Pyrogenesis Actor Importer headlessly on source actors; writes GLB + JSON statistics per actor.
blender-4.5 -b --factory-startup -P pyrogenesis_import_test.py -- ADDON_PARENT_DIR ART_DIR OUT_DIR actor.xml ..."""
import bpy, sys, json, time, pathlib, importlib, traceback
a = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, a[0]); art, out = pathlib.Path(a[1]), pathlib.Path(a[2]); out.mkdir(parents=True, exist_ok=True)
m = importlib.import_module("io_scene_pyrogenesis"); m.register(); R = {}
for act in a[3:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); t = time.time(); n = act[:-4].replace("/", "_")
    try:
        bpy.ops.import_pyrogenesis_scene.xml(filepath=str(art / "actors" / act), import_props=True, import_textures=True); bpy.context.view_layer.update(); tri = 0; lo, hi = [1e9] * 3, [-1e9] * 3; im = set(); nm = 0
        for o in bpy.context.scene.objects:
            if o.type != "MESH": continue
            nm += 1; o.data.calc_loop_triangles(); tri += len(o.data.loop_triangles)
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
            for s in o.material_slots:
                if s.material and s.material.use_nodes: im |= {(x.image.name, tuple(x.image.size)) for x in s.material.node_tree.nodes if x.type == "TEX_IMAGE" and x.image}
        bpy.ops.export_scene.gltf(filepath=str(out / (n + ".glb"))); R[act] = dict(ok=True, seconds=round(time.time() - t, 2), meshes=nm, triangles=tri, lo=[round(x, 2) for x in lo], hi=[round(x, 2) for x in hi], images=sorted(i[0] for i in im), missing_images=sorted(i[0] for i in im if not i[1][0]), armatures=sum(o.type == "ARMATURE" for o in bpy.context.scene.objects), actions=len(bpy.data.actions), empties=sum(o.type == "EMPTY" for o in bpy.context.scene.objects))
    except Exception as e: R[act] = dict(ok=False, error=str(e).strip().splitlines()[-1][:300])
(out / "report.json").write_text(json.dumps(R, indent=1))
