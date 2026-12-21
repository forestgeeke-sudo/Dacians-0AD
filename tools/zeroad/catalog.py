# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Index of everything Atlas can place (entities and bare actors), terrains, and cached GLB models.

Cache key = hash of the exporter version and of every file the actor needs (mod + CRC or mtime), so installing, updating or
re-ordering mods only re-exports what really changed. Nothing here copies game assets into the repository.
"""
from __future__ import annotations
import collections, fnmatch, hashlib, json, pathlib, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from . import __version__, pmd
from .actor import Actors
from .glb import ActorExporter
from .solid import solid_box
from .templates import Templates
from .vfs import VFS

CACHE = pathlib.Path.home() / ".cache/dacians-0ad/assets"
_g = {}


def _init(mods): v = VFS(mods); _g.update(v=v, A=Actors(v), T=Templates(v))


def category(name, actor, n):
    c = (n.get_v("Identity/Classes", "") + " " + n.get_v("Identity/VisibleClasses", "")).split() if n else []; a = actor or ""
    if name.startswith("structures/") or "Structure" in c: return "building"
    if name.startswith("gaia/fauna") or "Animal" in c or a.startswith("fauna/"): return "animal"
    if name.startswith("units/"): return "unit"
    if name.startswith(("gaia/tree", "gaia/fruit", "gaia/flora")) or a.startswith("flora/"): return "vegetation"
    if n and n.at("ResourceSupply") is not None or name.startswith(("gaia/ore", "gaia/rock", "gaia/stone", "gaia/metal", "gaia/treasure")): return "resource"
    return "decorative"


def _real_actor(n, civ): return n.get_v("VisualActor/Actor", "").replace("{civ}", civ or "").replace("{phenotype}", (n.get_v("Identity/Phenotype") or "male").split()[0])


def _entry(k):
    v, A, T = _g["v"], _g["A"], _g["T"]; kind, name = k
    try:
        if kind == "entity":
            n = T.load(name)["Entity"]; civ = n.get_v("Identity/Civ"); actor = _real_actor(n, civ); e = dict(id=name, kind="entity", mod=v.owner(T.path(name)), civ=civ, name=n.get_v("Identity/GenericName"), specific=n.get_v("Identity/SpecificName"), classes=(n.get_v("Identity/Classes", "") + " " + n.get_v("Identity/VisibleClasses", "")).split(), icon=n.get_v("Identity/Icon"))
            f, o = n.at("Footprint/Square"), n.at("Obstruction/Static")
            if f: e["footprint"] = [float(f["@width"].v), float(f["@depth"].v)]
            elif n.at("Footprint/Circle"): e["footprint"] = float(n.at("Footprint/Circle")["@radius"].v)
            if o: e["obstruction"] = [float(o["@width"].v), float(o["@depth"].v)]
            if n.at("Cost/Resources"): e["cost"] = {a: b.v for a, b in n.at("Cost/Resources").items() if b.v not in ("0", "")}
            if n.at("ResourceSupply"): e["resource"] = [n.get_v("ResourceSupply/Type"), n.get_v("ResourceSupply/Max")]
            e["category"] = category(name, actor, n)
        else: actor = name; e = dict(id="actor|" + name, kind="actor", mod=v.owner("art/actors/" + name), category=category("", name, None))
        e["actor"] = actor
        if actor:
            d = A.dependencies(actor); e["dependencies"] = len(d); m = [x for x, ok in d.items() if not ok]
            if m: e["missing"] = m
            e["variants"] = [len(g) for g in A.load(actor)["groups"]] if v.exists("art/actors/" + actor) else []
            h = hashlib.sha1(__version__.encode())
            for x in sorted(d):
                w = v.stamp(x) or v.stamp(v.mesh(x[11:]) or "-") if x.startswith("art/meshes/") else v.stamp(v.texture(x) or "-") if x.startswith("art/textures/") else v.stamp(v.mesh(x[14:], "psa", "art/animation/") or "-") if x.startswith("art/animation/") else v.stamp(x); h.update(f"{x}={w}\n".encode())
            e["hash"] = h.hexdigest()[:16]
        return e
    except Exception as x: return dict(id=name, kind=kind, error=repr(x)[:200])


def _glb(a):
    actor, h, tex = a; f = CACHE / "glb" / f"{h}.glb"
    if f.exists(): return h, True, [], f.stat().st_size
    f.parent.mkdir(parents=True, exist_ok=True); x = ActorExporter(_g["v"], _g["A"], tex); d = x.export(actor); t = f.with_suffix(".tmp"); t.write_bytes(d); t.replace(f); return h, False, x.warn, len(d)


def index(mods, limit=None, jobs=8):
    v = VFS(mods); T = Templates(v); skip = ("template_", "mixins/", "special/filter/"); names = [("entity", n) for n in T.names() if not n.startswith(skip) and "/template_" not in n] + [("actor", p[11:]) for p in v.list("art/actors/", ".xml")]
    if limit: names = names[:: max(1, len(names) // limit)]
    with ProcessPoolExecutor(jobs, initializer=_init, initargs=(mods,)) as ex: return v, list(ex.map(_entry, names, chunksize=40))


def export_glbs(entries, mods, jobs=8, tex=512):
    job = {(e["actor"], e["hash"], tex) for e in entries if e.get("actor") and e.get("hash") and not e.get("error")}
    with ProcessPoolExecutor(jobs, initializer=_init, initargs=(mods,)) as ex: r = list(ex.map(_glb, sorted(job), chunksize=4))
    return {h: dict(cached=c, warnings=w, bytes=b) for h, c, w, b in r}


def build(a):
    from .worldio import terrain_index
    mods = ["mod", "public", *a.mods]; out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time(); v, E = index(mods, a.limit, a.jobs); t1 = time.time(); terr = [dict(id=k, path=p, mod=v.owner(p)) for k, p in terrain_index(v).items()]
    bad = [e for e in E if e.get("error")]; s = dict(mods=mods, seconds=round(t1 - t0, 1), entities=sum(e["kind"] == "entity" for e in E), actors=sum(e["kind"] == "actor" for e in E), terrains=len(terr), errors=len(bad), with_missing_files=sum("missing" in e for e in E), categories=dict(collections.Counter(e.get("category") for e in E if not e.get("error"))), by_mod=dict(collections.Counter(e.get("mod") for e in E)))
    if a.glb is not None:
        if len(a.glb) == 1 and pathlib.Path(a.glb[0]).is_file(): want = {e["template"] for e in json.loads(pathlib.Path(a.glb[0]).read_text())}; sel = [e for e in E if e["id"] in want]        # an entities.json: just what that map needs
        else: sel = [e for e in E if any(fnmatch.fnmatch(e["id"], g) for g in a.glb)]
        r = export_glbs(sel, mods, a.jobs); idx = {}
        for e in sel:
            if e.get("hash") in r: e["glb"] = f"glb/{e['hash']}.glb"; idx[e["id"]] = str(CACHE / e["glb"])
        (out / "index.json").write_text(json.dumps(idx, indent=0)); s["glb"] = dict(selected=len(sel), files=len(r), reused=sum(x["cached"] for x in r.values()), megabytes=round(sum(x["bytes"] for x in r.values()) / 1e6, 1), seconds=round(time.time() - t1, 1), warnings=dict(collections.Counter(w.split(":")[0] for x in r.values() for w in x["warnings"]).most_common(8)))
    (out / "catalog.json").write_text("[\n" + ",\n".join(json.dumps(e, separators=(",", ":")) for e in E) + "\n]\n"); (out / "terrains.json").write_text(json.dumps(terr, indent=0)); (out / "summary.json").write_text(json.dumps(s, indent=1)); print(json.dumps(s, indent=1)); [print("ERR", b["id"], b["error"]) for b in bad[:10]]


def _mesh_tris(v, A, actor, M=None, depth=0):
    """All triangles of an actor with its static props, Z up."""
    from .glb import _mat
    M = np.eye(4) if M is None else M; r = A.resolve(actor); out = []; m = None
    if r.mesh and (p := v.mesh(r.mesh)) and p.endswith(".pmd"): m = pmd.read_pmd(v.read(p)); w = m.pos @ M[:3, :3].T + M[:3, 3]; out.append(w[m.faces.astype(int)][:, :, [0, 2, 1]])
    pts = {p.name: p for p in m.props} if m else {}
    for at, act, _ in r.props:
        if depth < 2 and v.exists("art/actors/" + act): p = pts.get(at); out += _mesh_tris(v, A, act, M @ _mat(p.pos, p.rot) if p else M, depth + 1)
    return out


def _cal(name):
    from .convert import footprint
    v, A, T = _g["v"], _g["A"], _g["T"]; n = T.load(name)["Entity"]; f, o = n.at("Footprint/Square"), n.at("Obstruction/Static")
    if not f or not o or n.at("BuildRestrictions") is None: return None
    try:
        a = _real_actor(n, n.get_v("Identity/Civ")); t = _mesh_tris(v, A, a)
        if not t: return None
        t = np.concatenate(t); b = solid_box(t)
        if b is None: return None
        ab = t.reshape(-1, 3); ab = ab[ab[:, 2] > .05]; p = footprint(b, [*ab[:, :2].min(0), *ab[:, :2].max(0)], float(ab[:, 2].max())); g = lambda q, k: float(q[k].v); return dict(id=name, obstruction=[g(o, "@width"), g(o, "@depth")], predicted=list(p["obstruction"]), footprint=[g(f, "@width"), g(f, "@depth")], predicted_fp=list(p["footprint"]), height=float(n.get_v("Footprint/Height", "0")), top=round(float(ab[:, 2].max()), 1), centre=[round((b[0] + b[2]) / 2, 2), round((b[1] + b[3]) / 2, 2)])
    except Exception as x: return dict(id=name, error=repr(x))


def calibrate(v, out=None):
    names = [n for n in Templates(v).names() if n.startswith("structures/")]
    with ProcessPoolExecutor(8, initializer=_init, initargs=(["mod", "public"],)) as ex: R = [r for r in ex.map(_cal, names, chunksize=8) if r]
    ok = [r for r in R if "error" not in r]; q = lambda a, b: np.array([[r[a][i] / r[b][i] for i in (0, 1)] for r in ok]).ravel(); s = {}
    for a, b in (("predicted", "obstruction"), ("predicted_fp", "footprint")): x = q(a, b); s[a] = dict(buildings=len(ok), median_ratio=round(float(np.median(x)), 3), within_10pct=round(float((abs(x - 1) < .1).mean()), 2), within_20pct=round(float((abs(x - 1) < .2).mean()), 2), p5=round(float(np.quantile(x, .05)), 2), p95=round(float(np.quantile(x, .95)), 2))
    d = np.array([[r["footprint"][i] - r["obstruction"][i] for i in (0, 1)] for r in ok]).ravel(); s["shipped_footprint_minus_obstruction_m"] = dict(median=float(np.median(d)), p10=float(np.quantile(d, .1)), p90=float(np.quantile(d, .9))); s["shipped_footprint_height_over_model_top"] = round(float(np.median([r["height"] / r["top"] for r in ok])), 2); s["errors"] = len(R) - len(ok); print(json.dumps(s, indent=1))
    if out: pathlib.Path(out).write_text(json.dumps(dict(summary=s, rows=R), indent=0))
