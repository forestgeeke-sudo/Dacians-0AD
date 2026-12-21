# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Example external edit, made on Blender data only (no map-format knowledge needed). blender -b miletus.blend -P edit_miletus.py -- OUT.blend"""
import bpy, sys, math
import numpy as np
S = bpy.context.scene; T = next(o for o in S.objects if o.get("zeroad") == "terrain"); me = T.data; ent = bpy.data.collections["entities"]; by = {o["uid"]: o for o in ent.objects}
v = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
# 1. terrain: a smooth 14 m hill at (120, 120), and a flat 40 m building platform at (150, 250)
d = np.hypot(v[:, 0] - 120, v[:, 1] - 120); v[:, 2] += np.where(d < 44, 14 * (.5 + .5 * np.cos(np.pi * np.clip(d / 44, 0, 1))), 0)
cx, cz = 170, 232; d = np.maximum(abs(v[:, 0] - cx), abs(v[:, 1] - cz)); m = d <= 26; z0 = float(np.median(v[m, 2])); w = np.clip((40 - d) / 14, 0, 1); v[:, 2] += (z0 - v[:, 2]) * w; me.vertices.foreach_set("co", v.ravel()); me.update()
def ground(x, z): n = int(round(len(v) ** .5)); return float(v[int(round(z / 4)) * n + int(round(x / 4)), 2])
# 2. terrain texture: repaint a disc of tiles with a texture the map already has (index 16 = aegean_paving_01)
c = np.empty(len(me.polygons) * 3, "f4"); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); t = np.empty(len(me.polygons), "i4"); me.attributes["tex"].data.foreach_get("value", t); t[np.hypot(c[:, 0] - cx, c[:, 1] - cz) < 13] = 16; me.attributes["tex"].data.foreach_set("value", t)
# 3. entities
def add(tpl, x, z, rot, player):
    e = bpy.data.objects.new("new " + tpl.rsplit("/", 1)[-1], None); c = bpy.data.collections.get(tpl)
    if c: e.instance_type = "COLLECTION"; e.instance_collection = c
    e.location = (x, z, ground(x, z)); e.rotation_euler.z = -(rot + math.pi); e["template"] = tpl; e["player"] = player; ent.objects.link(e)
q = 3 * math.pi / 4                                       # 0 A.D.'s default placement angle
add("structures/dac/house", cx - 14, cz - 6, q, 1); add("structures/dac/house", cx + 8, cz + 14, -q, 1); add("structures/dac/house", cx + 16, cz - 8, q + math.pi / 2, 2); add("structures/gaul/house", cx - 2, cz - 18, q, 1); add("units/athen/infantry_spearman_e", cx, cz, q, 1); add("gaia/tree/medit_fan_palm", 120, 120, 0, 0)
for o in ent.objects:                                    # clear existing objects off the platform
    if "uid" in o and max(abs(o.location.x - cx), abs(o.location.y - cz)) < 27 and not o["template"].startswith("structures/athen/wall"): print("removed", o["uid"], o["template"]); bpy.data.objects.remove(o)
by = {o["uid"]: o for o in ent.objects if "uid" in o}
by[369].location.x += 12; by[369].location.y -= 6; by[631].rotation_euler.z += math.radians(90); by[448]["player"] = 2
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True); print("EDITED", len(ent.objects))
