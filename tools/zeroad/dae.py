# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Minimal COLLADA 1.4 writer for static 0 A.D. meshes, plus helpers for the neutral geometry of prepare_asset.py.
Replaces Blender's exporter, which was removed in Blender 5. Only what the engine's converter reads is written."""
from __future__ import annotations
import numpy as np
from xml.sax.saxutils import quoteattr
from .pmd import PMD, PropPoint


def dedupe(z):
    """Per-corner attributes -> unique vertices + triangle indices (float32 exact match)."""
    a = np.concatenate([z["pos"], z["normal"], z["uv"].reshape(len(z["pos"]), -1)], 1).astype("<f4") + 0.0
    _, first, inv = np.unique(a.view([("", a.dtype)] * a.shape[1]).ravel(), return_index=True, return_inverse=True)
    order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); a = a[first[order]]
    f = rank[inv.ravel()].reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return a[:, :3], a[:, 3:6], a[:, 6:].reshape(len(a), -1, 2), f


def mat_quat(m):
    m = np.asarray(m, float)[:3, :3]; m = m / np.linalg.norm(m, axis=0); K = np.array([
        [m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0], [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0],
        [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0], [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], np.trace(m)]])
    w, v = np.linalg.eigh(K, "L"); q = v[:, -1]; return q if q[3] >= 0 else -q


def to_pmd(z) -> PMD:
    p, n, uv, f = dedupe(z); pts = [PropPoint("root", (0.0, 0.0, 0.0))]
    for nm, m in zip(z["prop_names"], z["prop_mats"]):
        q = mat_quat(m); pts.append(PropPoint(str(nm)[5:], (m[0][3], m[2][3], m[1][3]), (q[0], q[2], q[1], -q[3])))
    return PMD(p[:, [0, 2, 1]], n[:, [0, 2, 1]], uv, f, props=pts)


def write_dae(z, name) -> bytes:
    p, n, uv, f = dedupe(z); fl = lambda a: " ".join("%.7g" % x for x in a.ravel()); o = []
    def src(i, a, par): o.append(f'<source id="{name}-{i}"><float_array id="{name}-{i}-array" count="{a.size}">{fl(a)}</float_array><technique_common><accessor source="#{name}-{i}-array" count="{len(a)}" stride="{a.shape[1]}">' + "".join(f'<param name="{c}" type="float"/>' for c in par) + "</accessor></technique_common></source>")
    o.append('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1"><asset><contributor><authoring_tool>zeroad tools</authoring_tool></contributor><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>'
             f'<library_geometries><geometry id="{name}-mesh" name="{name}"><mesh>')
    src("pos", p, "XYZ"); src("nrm", n, "XYZ")
    for s in range(uv.shape[1]): src(f"uv{s}", uv[:, s], "ST")
    o.append(f'<vertices id="{name}-vtx"><input semantic="POSITION" source="#{name}-pos"/></vertices><triangles count="{len(f)}"><input semantic="VERTEX" source="#{name}-vtx" offset="0"/><input semantic="NORMAL" source="#{name}-nrm" offset="0"/>'
             + "".join(f'<input semantic="TEXCOORD" source="#{name}-uv{s}" offset="0" set="{s}"/>' for s in range(uv.shape[1])) + "<p>" + " ".join(map(str, f.ravel())) + "</p></triangles></mesh></geometry></library_geometries>")
    o.append(f'<library_visual_scenes><visual_scene id="Scene" name="Scene"><node id="{name}" name="{name}" type="NODE"><instance_geometry url="#{name}-mesh"/>')
    for nm, m in zip(z["prop_names"], z["prop_mats"]): o.append(f"<node id={quoteattr(str(nm))} name={quoteattr(str(nm))} type=\"NODE\"><matrix sid=\"transform\">{fl(np.asarray(m))}</matrix></node>")
    o.append('</node></visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n'); return "\n".join(o).encode()
