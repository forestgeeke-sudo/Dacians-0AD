# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Static validation of a mod: references, schemas, meshes, textures, templates, build permissions, maps."""
from __future__ import annotations
import io, json, pathlib, re, tempfile
from lxml import etree
from PIL import Image
from . import engine, pmd, pmp, scenario
from .actor import Actors
from .templates import Templates
from .vfs import VFS


def node_xml(tag, n):
    e = etree.Element(tag); e.text = n.v or None
    for k in sorted(n):
        if k.startswith("@"): e.set(k[1:], n[k].v)
        else: e.append(node_xml(k, n[k]))
    return e


RANKS = {"Basic", "Advanced", "Elite"}                                       # classes the game adds from a unit's rank


def _match(group, classes):
    """a class group matches when every word is present ("!X": absent); words joined by "+" mean the same as separate words"""
    return all((c[1:] not in classes) if c[0] == "!" else c in classes | RANKS for c in re.split(r"[\s+]+", group) if c)


def _stats(T):
    """(classes, statistic paths) of every unit and building"""
    out = []
    for n in T.names():
        if not n.startswith(("units/", "structures/")): continue
        try: e = T.load(n)["Entity"]
        except Exception: continue
        c = {w.lstrip("+") for k in ("Classes", "VisibleClasses") for w in (e.get_v("Identity/" + k) or "").split() if w[0] != "-"}; out.append((c, _Paths(e)))
    return out


class _Paths:
    """"in" test for a statistic; optional ones the game fills in with a default count as present"""
    def __init__(s, e): s.e = e
    def __contains__(s, path): return s.e.at(path) is not None or path in ("Health/RegenRate", "UnitMotion/WalkSpeed")


def _audio(v, f, data, e=None):
    """Missing files behind a sound group (.xml), a civilization's music (civs/*.json) or a template's sounds (e = its loaded entity)"""
    if e is not None:
        g = (e.get("Sound") or {}).get("SoundGroups") or {}; lang = e.get_v("Identity/Lang") or "greek"; who = (e.get_v("Identity/Phenotype") or "male").split(); civ = e.get_v("Identity/Civ") or ""
        want = {"audio/" + n.v.replace("{lang}", lang).replace("{phenotype}", w).replace("{civ}", civ) for n in g.values() if hasattr(n, "v") and n.v for w in who}
    elif f.endswith(".xml"): x = etree.fromstring(data); want = {(x.findtext("Path") or "").strip().rstrip("/") + "/" + (n.text or "").strip() for n in x.iter("Sound", "Intro", "Replacement")}
    else: want = {"audio/music/" + m["File"] for m in json.loads(data).get("Music", [])}
    return [f"{f}: sound {w} missing" for w in sorted(want) if not v.exists(w)]


def validate(mod, base=("mod", "public"), schema=None):
    mod = pathlib.Path(mod).resolve(); v = VFS([*base, str(mod)]); A, T = Actors(v), Templates(v); err, warn, info = [], [], []; stat, seen = None, {}                    # stat: filled when first needed; seen: one engine conversion per mesh
    files = [p.relative_to(mod).as_posix() for p in mod.rglob("*") if p.is_file()]
    for f in files:
        if f.startswith(("art/", "simulation/", "maps/", "gui/", "audio/")) and f != f.lower(): warn.append(f"{f}: upper case in a path (breaks on case-sensitive systems)")
        if f.endswith(".xml"):
            try: etree.fromstring((mod / f).read_bytes(), etree.XMLParser(huge_tree=True))
            except etree.XMLSyntaxError as x: err.append(f"{f}: {x}")
    try:
        j = json.loads((mod / "mod.json").read_text()); miss = [k for k in ("name", "version", "label", "description", "dependencies") if k not in j]; err += [f"mod.json: missing {k}" for k in miss]
        game = json.loads(v.layers[1][1].read("mod.json"))["version"] if len(v.layers) > 1 and "mod.json" in v.layers[1][1].names else None
        info.append(f"mod.json: {j.get('name')} {j.get('version')}; depends on {j.get('dependencies')}")
    except Exception as x: err.append(f"mod.json: {x}")
    rng = lambda p: etree.RelaxNG(etree.fromstring(v.read(p))); ar = rng("art/actors/actor.rng")
    def rel(r, x, f):
        if not r.validate(x): err.append(f"{f}: schema: {r.error_log[0].message} (line {r.error_log[0].line})")
    for f in files:
        p = mod / f
        if f.startswith("art/actors/") and f.endswith(".xml"):
            x = etree.fromstring(p.read_bytes()); rel(ar, x, f); deps = A.dependencies(f[11:]); err += [f"{f}: missing {d}" for d, ok in deps.items() if not ok]; r = A.resolve(f[11:]); req = {t.get("name") for t in etree.fromstring(v.read("art/materials/" + r.material)).iter("required_texture")}
            err += [f"{f}: material {r.material} needs {t}" for t in req - set(r.textures)]; warn += [f"{f}: texture {t} unused by {r.material}" for t in set(r.textures) - req]
            real = r.mesh and v.mesh(r.mesh)
            if real:
                if real in seen: m = seen[real]
                elif real.endswith(".dae"):
                    with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
                        t = pathlib.Path(t); (t / "a.dae").write_bytes(v.read(real)); q = engine.dae_to_pmd([(t / "a.dae", t / "a.pmd")], engine.skeletons(v))[0]
                        err += [f"{real}: {m}" for s, m in q["messages"] if s == "error"]; warn += [f"{real}: {m}" for s, m in q["messages"] if s == "warning"]; m = pmd.read_pmd((t / "a.pmd").read_bytes()) if (t / "a.pmd").exists() else None
                else: m = pmd.read_pmd(v.read(real))
                seen[real] = m
                if m is None: err.append(f"{real}: conversion produced nothing"); continue
                lo, hi = m.bounds(); info.append(f"{real}: {len(m.faces)} triangles, {len(m.pos)} vertices, size {[round(float(b - a), 1) for a, b in zip(lo, hi)]}, " + (f"attach points {[p.name for p in m.props]}" if len(m.props) < 20 else f"{len(m.props)} attach points"))
                u = m.uvs[:, 0]; (u.min() < -.01 or u.max() > 1.01) and err.append(f"{real}: UVs run from {u.min():.2f} to {u.max():.2f}; the game clamps model textures, so they smear outside 0..1")
                if "aoTex" in req and m.uvs.shape[1] < 2: err.append(f"{real}: aoTex needs a second UV set")
                pts = {p.name for p in m.props}; err += [f"{f}: attach point '{a}' not in mesh" for a, _, _ in r.props if a not in pts and not a.startswith("loaded-")]
        elif f.startswith("art/textures/") and f.endswith(".png"):
            w, h = Image.open(p).size
            if w & (w - 1) or h & (h - 1): err.append(f"{f}: {w}x{h} is not a power of two")
        elif (f.startswith("audio/") and f.endswith(".xml")) or (f.startswith("simulation/data/civs/") and f.endswith(".json")): err += _audio(v, f, p.read_bytes())
        elif f.startswith(("simulation/data/technologies/", "simulation/data/auras/")) and f.endswith(".json"):
            try: d = json.loads(p.read_text(encoding="utf8"))
            except Exception as x: err.append(f"{f}: {x}"); continue
            kind = "technologies" if "/technologies/" in f else "auras"; stat = stat or _stats(T); reqs = re.findall(r'"tech": "([^"]+)"', json.dumps(d.get("requirements", {})))
            err += [f"{f}: requires unknown technology {t}" for t in reqs if not v.exists(f"simulation/data/technologies/{t}.json")]
            if kind == "technologies" and d.get("icon") and not v.texture("art/textures/ui/session/portraits/technologies/" + d["icon"]): err.append(f"{f}: icon technologies/{d['icon']} missing")
            as_list = lambda a: [a] if isinstance(a, str) else list(a or [])
            works = []
            for m in d.get("modifications", []):
                groups = as_list(d.get("affects")) + as_list(m.get("affects")); used = {c.lstrip("!") for g in groups for c in re.split(r"[\s+]+", g) if c}
                bad = sorted(c for c in used if c not in RANKS and not any(c in k for k, _ in stat)); err += [f"{f}: no unit or building has the class {c}, so the effect never applies" for c in bad]
                if bad: continue
                if not any(m["value"] in paths for _, paths in stat): err.append(f"{f}: no unit or building has the statistic {m['value']}")
                works.append(any(any(_match(g, k) for g in groups) and m["value"] in paths for k, paths in stat))
            if works and not any(works): warn.append(f"{f}: changes nothing on the classes it affects")
        elif f.startswith("simulation/templates/") and f.endswith(".xml"):
            n = f[21:-4]
            try: t = T.load(n)["Entity"]
            except FileNotFoundError as x: err.append(f"{f}: parent not found: {x}"); continue
            for path, kind in (("Researcher/Technologies", "technologies"), ("Auras", "auras")):
                for q in (t.get_v(path) or "").split():
                    if "{" not in q and q[0] != "-" and not v.exists(f"simulation/data/{kind}/{q}.json"): err.append(f"{f}: unknown {kind[:-1].replace('technologie', 'technology')} {q}")
            err += _audio(v, f, None, t)
            if schema is None:
                try: s_ = pathlib.Path.home() / ".cache/dacians-0ad/entity.rng"; schema = s_ if s_.exists() else engine.dump_schema(s_)
                except Exception as x: warn.append(f"entity schema unavailable: {x}"); schema = False
            if schema: rel(etree.RelaxNG(etree.parse(str(schema))), node_xml("Entity", t), f)
            a = t.get_v("VisualActor/Actor")
            if a and not v.exists("art/actors/" + a.replace("{civ}", t.get_v("Identity/Civ", "")).replace("{phenotype}", "male")): err.append(f"{f}: actor {a} missing")
            ic = t.get_v("Identity/Icon")
            if ic and not v.texture("art/textures/ui/session/portraits/" + ic): err.append(f"{f}: icon {ic} missing")
            civ = t.get_v("Identity/Civ")
            if civ and civ not in ("gaia",) and not v.exists(f"simulation/data/civs/{civ}.json"): warn.append(f"{f}: civ '{civ}' has no simulation/data/civs/{civ}.json")
            if t.at("BuildRestrictions") is not None and t.get_v("BuildRestrictions/Category"):
                fs, ob = t.at("Footprint/Square"), t.at("Obstruction/Static"); by = []
                for u in T.names():
                    if u.startswith("units/"):
                        c = T.load(u)["Entity"].get_v("Builder/Entities", "").split(); uc = T.load(u)["Entity"].get_v("Identity/Civ", "")
                        up = T.load(u)["Entity"].at("Upgrade"); c += [r.get_v("Entity", "") for k, r in (up.items() if up is not None else ()) if k[0] != "@"]      # a unit may also turn into it
                        if n in [x.replace("{civ}", uc).replace("{native}", uc) for x in c]: by.append(u)
                info.append(f"{n}: footprint {fs and (fs['@width'].v, fs['@depth'].v)}, obstruction {ob and (ob['@width'].v, ob['@depth'].v)}, category {t.get_v('BuildRestrictions/Category')}, territory {t.get_v('BuildRestrictions/Territory')}, cost {({k: r.v for k, r in t.at('Cost/Resources').items() if r.v != '0'})}, needs {t.get_v('Identity/Requirements/Techs')}, health {t.get_v('Health/Max')}; buildable by {len(by)} unit template(s) {by[:3]}")
                if not by and t.get_v("BuildRestrictions/Category") != "Wall": warn.append(f"{n}: no unit template can build it")
        elif f.startswith("maps/") and f.endswith(".pmp"):
            try:
                m = pmp.read_pmp(p.read_bytes()); known = {q.split("/")[-1][:-4] for q in v.list("art/terrains/", ".xml")}; err += [f"{f}: unknown terrain texture {t}" for t in m.textures if t and t not in known]
                if f.startswith("maps/random/"): info.append(f"{f}: {m.patches} patches (random-map terrain)"); continue
                s = scenario.Scenario((mod / (f[:-4] + ".xml")).read_bytes()); tn = set(T.names()); E = s.entities(); L = m.size_m; ids = [e["uid"] for e in E]
                if len(ids) != len(set(ids)): err.append(f"{f}: duplicate entity uid")
                err += [f"{f}: unknown template {q}" for q in sorted({e["template"] for e in E if e["template"] not in tn and not (e["template"].startswith("actor|") and v.exists("art/actors/" + e["template"][6:])) and "|" not in e["template"]})]; out = [e["uid"] for e in E if not (0 <= e["x"] <= L and 0 <= e["z"] <= L)]
                if out: warn.append(f"{f}: {len(out)} entities outside the terrain")
                info.append(f"{f}: {m.patches} patches, {len(m.textures)} terrain textures, {len(E)} entities")
            except Exception as x: err.append(f"{f}: {x!r}")
    return dict(mod=str(mod), errors=list(dict.fromkeys(err)), warnings=list(dict.fromkeys(warn)), info=list(dict.fromkeys(info)))
