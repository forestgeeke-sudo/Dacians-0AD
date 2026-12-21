# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Edited Blender scene -> unpacked map folder (then `zeroad map-pack`).   blender -b MAP.blend -P map_export.py -- MAP_DIR
Any instance empty with a `template` property is an entity; one without `uid` (or a duplicate made with Shift+D) becomes a new entity."""
import bpy, sys, json, math, pathlib
import numpy as np
D = pathlib.Path(sys.argv[sys.argv.index("--") + 1]).resolve(); S = bpy.context.scene; bpy.context.view_layer.update(); T = next(x for x in S.objects if x.get("zeroad") == "terrain"); me = T.data; n = int(round(len(me.vertices) ** .5))
assert n * n == len(me.vertices) and (n - 1) ** 2 == len(me.polygons), "terrain topology changed: only move vertices up or down"
v = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); h = np.clip(np.round((v[:, 2].astype("f8") * T.scale.z + T.location.z) * 92), 0, 65535).astype("u2").reshape(n, n)
t = np.empty(len(me.polygons), "i4"); me.attributes["tex"].data.foreach_get("value", t); p = np.empty_like(t); me.attributes["priority"].data.foreach_get("value", p); z = dict(np.load(D / "tiles.npz")); z["tex"] = t.reshape(n - 1, n - 1).astype("u2"); z["priority"] = p.reshape(n - 1, n - 1).astype("u4"); np.savez_compressed(D / "tiles.npz", **z); np.save(D / "height.npy", h)
old = {e["uid"]: e for e in json.loads((D / "entities.json").read_text())}; seen, out = set(), []; wrap = lambda r: (r + math.pi) % (2 * math.pi) - math.pi
for x in S.objects:
    if "template" not in x: continue
    l, r, _ = x.matrix_world.decompose(); rot = wrap(-r.to_euler("ZXY").z - math.pi); u = x.get("uid"); u = int(u) if u is not None else None; pl = int(x.get("player", 0)); e = dict(uid=u, template=x["template"], player=None if pl < 0 else pl, x=round(l.x, 5), z=round(l.y, 5), rot=round(rot, 5))
    if u in seen or u is None: e["uid"] = None
    elif u in old:                                                              # keep the exact source numbers when nothing moved
        q = old[u]; seen.add(u)
        if abs(q["x"] - l.x) < 2e-3 and abs(q["z"] - l.y) < 2e-3: e["x"], e["z"] = q["x"], q["z"]
        if abs(wrap(q["rot"] - rot)) < 2e-3: e["rot"] = q["rot"]
        e["seed"] = q["seed"]
    out.append(e)
out.sort(key=lambda e: e["uid"] if e["uid"] is not None else 1 << 40); (D / "entities.json").write_text(json.dumps(out, indent=0)); print(f"EXPORTED {len(out)} entities, {sum(e['uid'] is None for e in out)} new")
