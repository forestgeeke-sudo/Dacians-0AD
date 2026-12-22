# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""A machine with moving parts from one .blend: skinned mesh and animations as COLLADA, with bones of our own. The .blend carries the bone of every
point as vertex groups and, in the scene property "rig", the bones, their centres and their movements (see assets/dacian_set/machines.py).
Only the names of the bones come from the game: a mod can use any skeleton listed in art/skeletons, here the generic four-wheeled one."""
from __future__ import annotations
import json, math, pathlib, subprocess, tempfile
import numpy as np
from . import dae, engine, pmd
from .convert import ensure_mod, find_blender
FPS = 30
fl = lambda a: " ".join("%.7g" % (x + 0.0) for x in np.asarray(a, float).ravel())


def matrix(at, move=(0,) * 6):
    """Bone at `at`, shifted by move[:3] and turned about its own x, y and z axis by move[3:] degrees."""
    m = np.eye(4); m[:3, 3] = np.add(at, move[:3])
    for ax, d in enumerate(move[3:]): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); r = np.eye(4); i, j = (ax + 1) % 3, (ax + 2) % 3; r[i, i] = r[j, j] = c; r[i, j] = -s; r[j, i] = s; m = m @ r
    return m


def machine_dae(z, name, rig, move=None) -> bytes:
    """The mesh with its skeleton; with `move`, one of rig["moves"], also that animation."""
    bones, root = rig["bones"], rig["root"]; J = [root] + [b for b in bones if b != root]; at = {b: np.array(bones[b], float) for b in J}; miss = [str(b) for b in z["bones"] if str(b) not in J]
    if miss: raise SystemExit(f"points belong to bones without a centre: {miss}")
    remap = np.array([J.index(str(b)) for b in z["bones"]] + [-1]); a = np.concatenate([z["pos"], z["normal"], z["uv"][:, 0], remap[z["bi"]], z["bw"]], 1).astype("<f4") + 0.0
    _, first, inv = np.unique(a.view([("", a.dtype)] * a.shape[1]).ravel(), return_index=True, return_inverse=True); a = a[first]; f = inv.ravel().reshape(-1, 3); bi, bw = a[:, 8:12].astype(int), a[:, 12:16]; ok = bw > 0
    src = lambda i, x, par, kind="float": f'<source id="{i}"><float_array id="{i}-array" count="{np.size(x)}">{fl(x)}</float_array><technique_common><accessor source="#{i}-array" count="{np.size(x) // (16 if kind == "float4x4" else len(par))}" stride="{16 if kind == "float4x4" else len(par)}">' + "".join(f'<param name="{c}" type="{kind}"/>' for c in par) + "</accessor></technique_common></source>"
    local = lambda b, m: matrix(at[b] - (at[root] if b != root else 0), m); n = name
    o = ['<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1"><asset><contributor><author>Dacians for 0 A.D. contributors</author><authoring_tool>zeroad tools</authoring_tool></contributor><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>']
    if move:
        o.append("<library_animations>")
        for b, keys in move.items():
            keys = [*keys, keys[1]]; i = f"{n}-{b}"; k = len(keys);           # the converter drops the last two pictures; with one more, the first follows the last evenly
            o.append(f'<animation id="{i}-anim">' + src(i + "-t", [q / FPS for q in range(k)], ["TIME"]) + src(i + "-m", [local(b, m) for m in keys], ["TRANSFORM"], "float4x4")
                + f'<source id="{i}-i"><Name_array id="{i}-i-array" count="{k}">{" ".join(["LINEAR"] * k)}</Name_array><technique_common><accessor source="#{i}-i-array" count="{k}" stride="1"><param name="INTERPOLATION" type="name"/></accessor></technique_common></source>'
                + f'<sampler id="{i}-s"><input semantic="INPUT" source="#{i}-t"/><input semantic="OUTPUT" source="#{i}-m"/><input semantic="INTERPOLATION" source="#{i}-i"/></sampler><channel source="#{i}-s" target="{b}/transform"/></animation>')
        o.append("</library_animations>")
    o.append(f'<library_controllers><controller id="{n}-skin" name="{rig["skeleton"]}"><skin source="#{n}-mesh"><bind_shape_matrix>{fl(np.eye(4))}</bind_shape_matrix><source id="{n}-j"><Name_array id="{n}-j-array" count="{len(J)}">{" ".join(J)}</Name_array><technique_common><accessor source="#{n}-j-array" count="{len(J)}" stride="1"><param name="JOINT" type="name"/></accessor></technique_common></source>'
             + src(n + "-b", [np.linalg.inv(matrix(at[b])) for b in J], ["TRANSFORM"], "float4x4") + src(n + "-w", bw[ok], ["WEIGHT"]) + f'<joints><input semantic="JOINT" source="#{n}-j"/><input semantic="INV_BIND_MATRIX" source="#{n}-b"/></joints><vertex_weights count="{len(a)}"><input semantic="JOINT" source="#{n}-j" offset="0"/><input semantic="WEIGHT" source="#{n}-w" offset="1"/>'
             f'<vcount>{" ".join(map(str, ok.sum(1)))}</vcount><v>{" ".join(f"{b} {k}" for k, b in enumerate(bi[ok]))}</v></vertex_weights></skin></controller></library_controllers>')
    o.append(f'<library_geometries><geometry id="{n}-mesh" name="{n}"><mesh>' + src(n + "-pos", a[:, :3], "XYZ") + src(n + "-nrm", a[:, 3:6], "XYZ") + src(n + "-uv", a[:, 6:8], "ST") + f'<vertices id="{n}-vtx"><input semantic="POSITION" source="#{n}-pos"/></vertices><triangles count="{len(f)}"><input semantic="VERTEX" source="#{n}-vtx" offset="0"/><input semantic="NORMAL" source="#{n}-nrm" offset="0"/><input semantic="TEXCOORD" source="#{n}-uv" offset="0" set="0"/><p>{" ".join(map(str, f.ravel()))}</p></triangles></mesh></geometry></library_geometries>')
    node = lambda b, inner="": f'<node id="{b}" name="{b}" sid="{b}" type="JOINT"><matrix sid="transform">{fl(local(b, (0,) * 6))}</matrix>{inner}</node>'
    props = "".join(f'<node id="{p}" name="{p}" type="NODE"><matrix sid="transform">{fl(matrix(q - at[root]))}</matrix></node>' for p, q in zip(map(str, z["props"]), z["prop_at"]))
    o.append(f'<library_visual_scenes><visual_scene id="Scene" name="Scene"><node id="{rig["skeleton"]}" name="{rig["skeleton"]}" type="NODE">' + node(root, "".join(node(b) for b in J[1:]) + props)
             + f'<node id="{n}" name="{n}" type="NODE"><instance_controller url="#{n}-skin"><skeleton>#{root}</skeleton></instance_controller></node></node></visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n')
    return "\n".join(o).encode()


def machine(vfs, blend, mod, group):
    blend = pathlib.Path(blend).resolve(); name = blend.stem; mod = ensure_mod(mod); out = mod / "art/meshes" / group / f"{name}.dae"; anim = mod / "art/animation/mechanical" / pathlib.Path(group).name
    with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
        t = pathlib.Path(t); r = subprocess.run([find_blender(), "-b", str(blend), "-P", str(pathlib.Path(__file__).parent.parent / "blender/prepare_skinned.py"), "--", str(t / "g.npz")], capture_output=True, text=True)
        if not (t / "g.npz").exists(): raise SystemExit("Blender stage failed:\n" + (r.stdout + r.stderr)[-1500:])
        z = dict(np.load(t / "g.npz")); rig = json.loads(str(z["rig"]) or "{}")
        if not rig: raise SystemExit(f"{name} has no bones of its own; use `zeroad skin` with a --rig")
        files = {out: (machine_dae(z, name, rig), "pmd")} | {anim / f"{name}_{k}.dae": (machine_dae(z, name, rig, m), "psa") for k, m in rig["moves"].items()}; jobs = []
        for i, (p, (d, x)) in enumerate(files.items()): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(d); jobs.append((p, t / f"{i}.{x}"))
        res = engine.dae_to_pmd(jobs, engine.skeletons(vfs)); bad = [m for e in res for s, m in e["messages"] if s != "info"]
        if any(e["result"] for e in res): raise SystemExit(f"engine converter rejected {name}: {bad}")
        m = pmd.read_pmd((t / "0.pmd").read_bytes()); K = {p.stem: pmd.read_psa(q.read_bytes()).keys for p, q in jobs[1:]}
    return dict(name=name, triangles=len(m.faces), vertices=len(m.pos), bones=len(m.bones), props=[p.name for p in m.props], warnings=bad, frames={k: len(v) for k, v in K.items()}, start_error={k: float(np.abs(v[0, :, :3] - m.bones[:, :3]).max()) for k, v in K.items()})
