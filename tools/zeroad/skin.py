# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Bind original geometry to a skeleton that ships with the game. The rig (joints, bind poses, prop points) is copied from a shipped .dae, so all
animations of that skeleton work; geometry, normals, UVs and weights come from a .blend whose vertex groups carry the bone names."""
from __future__ import annotations
import pathlib, subprocess, tempfile
import numpy as np
from lxml import etree
from . import dae, engine, pmd
from .convert import find_blender, ensure_mod
NS = "{http://www.collada.org/2005/11/COLLADASchema}"


def rig_dae(rig: bytes, z, name) -> bytes:
    r = etree.fromstring(rig); q = lambda e, p: e.find("/".join(NS + x for x in p.split("/"))); skin = q(r, "library_controllers/controller/skin"); jn = q(skin, "joints"); src = {s.get("id"): s for s in skin.findall(NS + "source")}
    joints = src[next(i for i in jn if i.get("semantic") == "JOINT").get("source")[1:]]; J = joints.find(NS + "Name_array").text.split(); miss = [b for b in z["bones"] if str(b) not in J]
    if miss: raise SystemExit(f"bones not in the shipped rig: {miss}")
    remap = np.array([J.index(str(b)) for b in z["bones"]] + [-1]); a = np.concatenate([z["pos"], z["normal"], z["uv"][:, 0], z["bi"], z["bw"]], 1).astype("<f4") + 0.0
    _, first, inv = np.unique(a.view([("", a.dtype)] * a.shape[1]).ravel(), return_index=True, return_inverse=True); a = a[first]; f = inv.ravel().reshape(-1, 3); bi, bw = remap[a[:, 8:12].astype(int)], a[:, 12:16]
    g = {k: v for k, v in z.items() if k in ("pos", "normal", "uv")}; fl = lambda x: " ".join("%.7g" % v for v in np.asarray(x).ravel()); E = lambda s: etree.fromstring(f'<x xmlns="{NS[1:-1]}">{s}</x>')
    s_ = lambda i, x, par: f'<source id="{name}-{i}"><float_array id="{name}-{i}-array" count="{x.size}">{fl(x)}</float_array><technique_common><accessor source="#{name}-{i}-array" count="{len(x)}" stride="{x.shape[1]}">' + "".join(f'<param name="{c}" type="float"/>' for c in par) + "</accessor></technique_common></source>"
    geo = q(r, "library_geometries"); geo[:] = E(f'<geometry id="{name}-mesh" name="{name}"><mesh>' + s_("pos", a[:, :3], "XYZ") + s_("nrm", a[:, 3:6], "XYZ") + s_("uv", a[:, 6:8], "ST") + f'<vertices id="{name}-vtx"><input semantic="POSITION" source="#{name}-pos"/></vertices><triangles count="{len(f)}"><input semantic="VERTEX" source="#{name}-vtx" offset="0"/><input semantic="NORMAL" source="#{name}-nrm" offset="1"/><input semantic="TEXCOORD" source="#{name}-uv" offset="2" set="0"/><p>{" ".join(str(i) for i in np.repeat(f.ravel(), 3))}</p></triangles></mesh></geometry>')[:]
    skin.set("source", f"#{name}-mesh"); vw = q(skin, "vertex_weights"); wi = next(i for i in vw if i.get("semantic") == "WEIGHT"); wid = wi.get("source")[1:]; ws = src[wid]; ok = bw > 0; w = bw[ok]; arr = ws.find(NS + "float_array"); arr.text = fl(w); arr.set("count", str(len(w))); ws.find(f".//{NS}accessor").set("count", str(len(w)))
    vw.set("count", str(len(a))); q(vw, "vcount").text = " ".join(map(str, ok.sum(1))); q(vw, "v").text = " ".join(f"{b} {k}" for k, b in enumerate(bi[ok]))
    for t in ("library_materials", "library_effects", "library_images"): e = q(r, t); e is not None and r.remove(e)
    for e in r.iter(NS + "bind_material"): e.getparent().remove(e)
    au = q(r, "asset/contributor/author"); au.text = "Mesh: Dacians for 0 A.D. contributors; rig: Wildfire Games (CC BY-SA 3.0)"; return etree.tostring(r, xml_declaration=True, encoding="utf-8")


def skin(vfs, blend, mod, group, rig):
    blend = pathlib.Path(blend).resolve(); name = blend.stem; out = ensure_mod(mod) / "art/meshes" / group / f"{name}.dae"; out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
        t = pathlib.Path(t); r = subprocess.run([find_blender(), "-b", str(blend), "-P", str(pathlib.Path(__file__).parent.parent / "blender/prepare_skinned.py"), "--", str(t / "g.npz")], capture_output=True, text=True)
        if not (t / "g.npz").exists(): raise SystemExit("Blender stage failed:\n" + (r.stdout + r.stderr)[-1500:])
        z = dict(np.load(t / "g.npz")); src = pathlib.Path(rig).read_bytes()
        out.write_bytes(rig_dae(src, z, name)); e = engine.dae_to_pmd([(out, t / "e.pmd")], engine.skeletons(vfs))[0]; bad = [m for s, m in e["messages"] if s != "info"]
        if e["result"]: raise SystemExit(f"engine converter rejected {name}: {bad}")
        m = pmd.read_pmd((t / "e.pmd").read_bytes())
    P = z["pos"][:, [0, 2, 1]]; from_ = {tuple(x) for x in P.round(3)}; far = sum(tuple(x) not in from_ for x in m.pos.round(3))
    return dict(name=name, triangles=len(m.faces), vertices=len(m.pos), bones=len(m.bones), props=[p.name for p in m.props], warnings=bad, moved_vertices=far, max_influences=int((m.bone_wgt > 0).sum(1).max()), weight_sum_error=float(abs(m.bone_wgt.sum(1) - 1).max()))
