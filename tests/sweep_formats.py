# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Round-trip every mesh, animation and map in the installed game. Usage: python tests/sweep_formats.py [mod ...]"""
import sys, json, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "tools"))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from zeroad import pmd, pmp, scenario
from zeroad.vfs import VFS
MODS = sys.argv[1:] or ["mod", "public"]
_v = None
def init():
    global _v; _v = VFS(MODS)
def one(p):
    try:
        d = _v.read(p)
        if p.endswith(".pmd"):
            m = pmd.read_pmd(d); same = pmd.write_pmd(m) == d
            g = m.pos[m.faces.astype(int)]; fn = np.cross(g[:,1]-g[:,0], g[:,2]-g[:,0])
            s = np.sign((fn * m.normal[m.faces.astype(int)].mean(1)).sum(1)); w = float((s > 0).sum() / max(1, (s != 0).sum()))
            return p, "pmd", m.version, same, dict(verts=len(m.pos), sets=m.uvs.shape[1], skinned=bool(m.skinned), ccw=w)
        if p.endswith(".psa"):
            a = pmd.read_psa(d); return p, "psa", 0, bool(np.isfinite(a.keys).all()), dict(bones=a.keys.shape[1])
        if p.endswith(".pmp"):
            m = pmp.read_pmp(d); return p, "pmp", 7, pmp.write_pmp(m) == d, dict(patches=m.patches, tail=len(m.trailing))
        s = scenario.Scenario(d); n = len(s.entities()); s.settings(); s.environment(); s.dirty = True
        r = s.to_bytes(); eq = r == d
        from lxml import etree
        c = lambda b: etree.tostring(etree.fromstring(b, etree.XMLParser(huge_tree=True)), method="c14n")
        return p, "xml", 0, eq or "canonical" if c(r) == c(d) else False, dict(ents=n)
    except Exception as e:
        return p, p.rsplit(".")[-1], "ERR", False, dict(err=repr(e)[:200])
if __name__ == "__main__":
    v = VFS(MODS)
    names = v.list("art/", ".pmd") + v.list("art/", ".psa") + v.list("maps/", ".pmp") + [x for x in v.list("maps/", ".xml") if v.exists(x[:-4] + ".pmp")]
    c = collections.Counter(); bad = []; ccw = []; vmax = 0
    with ProcessPoolExecutor(8, initializer=init) as ex:
        for p, k, ver, ok, info in ex.map(one, names, chunksize=20):
            c[(k, str(ver), str(ok))] += 1
            if not ok: bad.append((p, info))
            if "ccw" in info: ccw.append(info["ccw"]); vmax = max(vmax, info["verts"]); c[("uvsets", str(info["sets"]), "")] += 1; c[("skinned", str(info["skinned"]), "")] += 1
    for k, n in sorted(c.items()): print(*k, n)
    print("max verts", vmax, "| meshes whose stored winding is CCW-in-game-space:", sum(x > .5 for x in ccw), "of", len(ccw))
    print("failures:", len(bad)); [print("  ", *b) for b in bad[:15]]
