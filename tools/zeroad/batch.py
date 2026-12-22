# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Batch conversion of a building set that shares one texture sheet: manifest.json -> meshes, AO, actors, templates, icons.
The manifest is the single source for every generated template and actor, so a rebuild never loses hand edits. Fields: docs/PRODUCTION.md."""
from __future__ import annotations
import argparse, hashlib, json, math, pathlib, shutil
from concurrent.futures import ThreadPoolExecutor
from lxml import etree
from PIL import Image
from .convert import dump, ensure_mod, footprint, prepare, write_mesh
from .pictures import save


def fill(e, d):
    """Nested dict -> XML children. '@x' = attribute, '#' = text, None = <Tag disable=""/>."""
    for k, v in d.items():
        if k == "#": e.text = str(v)
        elif k[0] == "@": e.set(k[1:], str(v))
        else:
            c = e.find(k); c = etree.SubElement(e, k) if c is None else c
            if v is None: c.set("disable", "")
            elif isinstance(v, dict): fill(c, v)
            elif isinstance(v, list): c.set("datatype", "tokens"); c.text = " ".join(v)
            else: c.text = str(v)
    return e


def pick(vfs, kind, w, d):
    """Closest shipped foundation actor or rubble template for an obstruction of w x d metres (scale taken from shipped buildings)."""
    import re
    if kind == "foundation": names, unit, pat = vfs.list("art/actors/structures/fndn_", ".xml"), 3.6, r"(structures/fndn_(\d+)x(\d+)\.xml)$"
    else: names, unit, pat = vfs.list("simulation/templates/rubble/rubble_stone_", ".xml"), 4.0, r"(rubble/rubble_stone_(\d+)x(\d+))\.xml$"
    best = min((m for m in (re.search(pat, n) for n in names) if m), key=lambda m: abs(int(m[2]) * unit - w) + abs(int(m[3]) * unit - d)); return best[1] if kind == "foundation" else "decay|" + best[1]


def actor(a, D, tex, props):
    x = etree.Element("actor", version="1"); etree.SubElement(x, "castshadow"); a.get("float") and etree.SubElement(x, "float"); T = lambda v, m: [etree.SubElement(m, "texture", file=f, name=k) for k, f in v.items()]
    def P(v, ps):
        if ps:
            p = etree.SubElement(v, "props")
            for at, act, *at2 in ps: etree.SubElement(p, "prop", **({"actor": act} if act else {}), attachpoint=at, **(at2[0] if at2 else {}))       # no actor = remove the prop; third value = more attributes
    g = etree.SubElement(x, "group"); v = etree.SubElement(g, "variant", frequency="1", name="base"); a.get("defensive") and v.set("file", "structures/defensive_building.xml")
    P(v, a.get("props", [])); T({k: f for k, f in tex.items() if k != "aoTex"}, etree.SubElement(v, "textures")); g = etree.SubElement(x, "group")
    for m in a["meshes"]: v = etree.SubElement(g, "variant", frequency="1", name=m); etree.SubElement(v, "mesh").text = f"{D['group']}/{m}.dae"; a.get("ao", D.get("ao", 512)) and T({"aoTex": f"{D['group']}/ao/{m}.png"}, etree.SubElement(v, "textures"))
    if a.get("states"):                                                    # e.g. gate_closed / gate_open: selected by the engine by variant name
        g = etree.SubElement(x, "group")
        for i, (n, ps) in enumerate(a["states"].items()): v = etree.SubElement(g, "variant", name=n); i == 0 and v.set("frequency", "1"); P(v, ps)
    if a.get("garrison_flag"): g = etree.SubElement(x, "group"); etree.SubElement(g, "variant", frequency="1", name="ungarrisoned"); v = etree.SubElement(g, "variant", name="garrisoned"); q = etree.SubElement(etree.SubElement(v, "props"), "prop", actor=a["garrison_flag"], attachpoint="garrisoned", selectable="false")
    if a.get("scaffold"): g = etree.SubElement(x, "group"); etree.SubElement(g, "variant", frequency="1", name="Idle"); v = etree.SubElement(g, "variant", name="upgrading"); P(v, [("root", a["scaffold"]), ("root", "particle/destruction_dust_small.xml")])
    if a.get("destruction", D.get("destruction")):
        g = etree.SubElement(x, "group"); etree.SubElement(g, "variant", frequency="1", name="alive"); v = etree.SubElement(g, "variant", file=f"structures/destruction_{a.get('destruction', D.get('destruction'))}.xml")
        gone = [(p, None) for p in sorted(props) if p.startswith(("leaf_", "smoke")) and any(p == q[0] for q in a.get("props", []) + [r for s in a.get("states", {}).values() for r in s])]; P(v, gone)
    etree.SubElement(x, "material").text = D["material"]; return x


def template(a, D, fp, act, icon, vfs):
    t = etree.Element("Entity", parent=a["parent"]); w, d = fp["obstruction"]; ob = {"Static": {"@width": f"{w:.1f}", "@depth": f"{d:.1f}"}}; base = {"Footprint": {"Square": {"@width": f"{fp['footprint'][0]:.1f}", "@depth": f"{fp['footprint'][1]:.1f}"}, "Height": fp["height"]}, "Identity": {"Civ": D["civ"]}, "StatusBars": {"HeightOffset": fp["bar"]}, "VisualActor": {"Actor": act}}
    for k, j in (("GenericName", "generic_name"), ("SpecificName", "specific_name"), ("History", "history")):
        if a.get(j): base["Identity"][k] = a[j]
    if icon: base["Identity"]["Icon"] = icon                               # else the one of the parent, shared by all civilizations
    extra = a.get("extra", {})
    if "Obstruction" not in extra: base["Obstruction"] = ob
    if a.get("auto_stages", True): base["Health"] = {"SpawnEntityOnDeath": pick(vfs, "rubble", w, d)}; base["VisualActor"]["FoundationActor"] = pick(vfs, "foundation", w, d)
    if a.get("turrets"):
        u = a["turrets"]; names = "One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen".split(); base["TurretHolder"] = {"TurretPoints": {n: {"X": x, "Y": u["y"], "Z": z} for n, (z, x) in zip(names, [(z, x) for z in u["z"] for x in u["x"]])}}
    fill(fill(t, dict(sorted(base.items()))), extra); t[:] = sorted(t, key=lambda e: e.tag); return t


def batch(vfs, manifest, only=(), jobs=4, blender_work=None):
    mf = pathlib.Path(manifest).resolve(); D = json.loads(mf.read_text()); R = mf.parent; mod = ensure_mod(R / D["mod"], D.get("label")); work = pathlib.Path(blender_work or pathlib.Path.home() / f".cache/dacians-0ad/batch/{hashlib.sha1(str(mf).encode()).hexdigest()[:8]}"); skins = mod / "art/textures/skins"
    def sheet(name):                                                        # copies one texture sheet with its relief and shine maps
        tex = {}
        for k, suf in (("baseTex", ""), ("normTex", "_norm"), ("specTex", "_spec")): s, d = R / f"{name}{suf}.png", f"{D['group']}/{pathlib.Path(name).name}{suf}.png"; (skins / d).parent.mkdir(parents=True, exist_ok=True); shutil.copy(s, skins / d); tex[k] = d
        return tex
    tex = sheet(D["textures"]); own = {a["name"]: sheet(a["textures"]) for a in D["assets"] if a.get("textures") and (not only or a["name"] in only)}
    A = [a for a in D["assets"] if not only or a["name"] in only]; meshes = list({m: (a, m) for a in reversed(A) for m in reversed(a["meshes"])}.values())[::-1]      # each model once, for the first asset that uses it: two at a time would share a work folder
    def one(am):
        a, m = am; o = argparse.Namespace(source=str(R / D["models"] / f"{m}.glb"), name=m, max_tris=a.get("max_tris", 8000), uv="keep", tex=256, ao=a.get("ao", D.get("ao", 512)) or 64, scale=1.0, rotate=0.0, fit=0.0, no_center=a.get("no_center", False), work=str(work), min_overlap=.95, no_engine_check=False); rep, z, wd = prepare(o); M, check = write_mesh(o, rep, z, wd, mod, D["group"]); 
        if a.get("ao", D.get("ao", 512)): ao = skins / D["group"] / "ao" / f"{m}.png"; ao.parent.mkdir(parents=True, exist_ok=True); shutil.copy(wd / f"{m}_ao.png", ao)
        return m, dict(rep=rep, tris=len(M.faces), verts=len(M.pos), props=[p.name for p in M.props if p.name != "root"], check=check, dir=wd)
    with ThreadPoolExecutor(jobs) as ex: res = dict(ex.map(one, meshes))
    out = {}
    for a in A:
        r0 = [res[m] for m in a["meshes"]]; rel = f"{D['actor_dir']}/{a['name']}.xml"; pts = set.intersection(*[set(r["props"]) for r in r0]); used = [p[0] for p in a.get("props", [])] + [p[0] for s in a.get("states", {}).values() for p in s]; miss = [p for p in used if p not in pts and p != "root"]
        if miss: raise SystemExit(f"{a['name']}: attach points missing in the model: {miss} (found {sorted(pts)})")
        dump(actor(a, D, own.get(a["name"], tex), pts), mod / "art/actors" / a.get("actor", rel)); info = dict(triangles=[r["tris"] for r in r0], vertices=[r["verts"] for r in r0], engine_error=[r["check"]["max_position_error"] for r in r0])
        if a.get("template"):
            icon = f"structures/{D['civ']}/{a['name']}.png" if a["name"] in D.get("own_icons", [a["name"]]) else None
            if icon: ip = mod / "art/textures/ui/session/portraits" / icon; ip.parent.mkdir(parents=True, exist_ok=True); ip.exists() or save(Image.open(r0[0]["dir"] / f"{a['meshes'][0]}_icon.png"), ip)      # a better one may come from assets/pictures.json
            rp = r0[0]["rep"]; box = lambda k: [f(r["rep"][k][i] for r in r0) for i, f in enumerate((min, min, max, max))]; fp = footprint(box("solid"), box("outline"), max(r["rep"]["bounds"][1][2] for r in r0))
            for k in ("obstruction", "footprint"):
                if a.get(k): fp[k] = tuple(a[k])
            if a.get("height"): fp["height"] = a["height"]
            dump(template(a, D, fp, a.get("actor", rel), icon, vfs), mod / f"simulation/templates/{a['template']}.xml"); info["footprint"] = fp
        if a.get("portrait"): ip = mod / "art/textures/ui/session/portraits" / a["portrait"]; ip.parent.mkdir(parents=True, exist_ok=True); save(Image.open(r0[0]["dir"] / f"{a['meshes'][0]}_icon.png"), ip)      # units have hand-written templates
        out[a["name"]] = info
    return out
