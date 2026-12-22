# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""python -m zeroad <command>   (run from tools/, or with PYTHONPATH=tools)"""
from __future__ import annotations
import argparse, json, pathlib, sys


def _vfs(a):
    from .vfs import VFS
    return VFS(["mod", "public", *a.mods])


def _dac(a):
    """the game with the Dacian mod on top, unless --mods names others"""
    a.mods = a.mods or [str(pathlib.Path(__file__).resolve().parents[2] / "mods/dacians")]; return _vfs(a)


def main(argv=None):
    p = argparse.ArgumentParser(prog="zeroad"); p.add_argument("--mods", type=lambda x: [m for m in x.split(",") if m], default=[], help="comma-separated extra mods (names or paths), lowest priority first"); s = p.add_subparsers(dest="c", required=True)
    c = s.add_parser("convert", help="modern 3D building -> mod files"); c.add_argument("source"); c.add_argument("name"); c.add_argument("--mod", required=True); c.add_argument("--template", help="e.g. structures/dac/house"); c.add_argument("--parent", default="template_structure_civic_house"); c.add_argument("--civ", default="gaia")
    c.add_argument("--generic-name"); c.add_argument("--specific-name"); c.add_argument("--history"); c.add_argument("--group", default="structural"); c.add_argument("--actor-dir", default="structures"); c.add_argument("--material"); c.add_argument("--spec", help="specular texture for kept UVs"); c.add_argument("--prop", action="append", default=[], metavar="POINT=ACTOR"); c.add_argument("--destruction", default="small", choices=["", "small", "medium", "large"])
    c.add_argument("--buildable-by", action="append", default=[]); c.add_argument("--max-tris", type=int, default=8000); c.add_argument("--min-overlap", type=float, default=.93, help="reject simplification below this silhouette overlap (0-1)"); c.add_argument("--uv", default="auto", choices=["auto", "keep", "bake"]); c.add_argument("--tex", type=int, default=1024); c.add_argument("--ao", type=int, default=512); c.add_argument("--scale", type=float, default=1); c.add_argument("--fit", type=float, default=0); c.add_argument("--rotate", type=float, default=0); c.add_argument("--no-center", action="store_true")
    c.add_argument("--footprint", help="WxD override"); c.add_argument("--obstruction", help="WxD override"); c.add_argument("--work"); c.add_argument("--no-engine-check", action="store_true")
    c = s.add_parser("batch", help="convert a building set that shares one texture sheet (docs/PRODUCTION.md)"); c.add_argument("manifest"); c.add_argument("--only", nargs="*", default=[]); c.add_argument("--jobs", type=int, default=4)
    c = s.add_parser("skin", help="bind an original .blend mesh to a skeleton of the game (docs/PRODUCTION.md)"); c.add_argument("blend", nargs="+"); c.add_argument("--rig", required=True, help="COLLADA file that supplies the skeleton"); c.add_argument("--mod", required=True); c.add_argument("--group", required=True)
    c = s.add_parser("machine", help="a .blend with moving parts and bones of its own -> mesh and animations (docs/PRODUCTION.md)"); c.add_argument("blend", nargs="+"); c.add_argument("--mod", required=True); c.add_argument("--group", required=True)
    c = s.add_parser("balance", help="compare a civilization with all shipped ones (docs/BALANCE.md)"); c.add_argument("civ"); c.add_argument("--out", help="write the comparison as Markdown")
    c = s.add_parser("scaffold-civ", help="labelled stand-in templates for everything a new civ still lacks"); c.add_argument("source"); c.add_argument("civ"); c.add_argument("mod"); c.add_argument("--config", help="JSON with exclude, names, actors, icons, add"); c.add_argument("--table", help="write a Markdown list of the stand-ins")
    c = s.add_parser("preview", help="draw an actor, model or template from several sides under the game's rules (docs/PRODUCTION.md)"); c.add_argument("subject", nargs="+", help="e.g. house, structures/dac/house, units/dacians/infantry_falxman_c.xml, model.glb"); c.add_argument("--views", default="rts,front,three,back", help="of rts, front, three, back, side, right, top, close"); c.add_argument("--select", nargs="*", default=[], help="variant names to choose, e.g. walnut-tunic helmet"); c.add_argument("--looks", type=int, default=0, metavar="N", help="N random looks from one side instead")
    c.add_argument("--anim", default="Idle"); c.add_argument("--clip", type=int, default=0, help="which file, when an animation has several"); c.add_argument("--at", type=float, default=0, help="moment of the animation, 0 to 1"); c.add_argument("--player", default="38,77,178", help="player colour R,G,B"); c.add_argument("--size", type=int, default=640, help="width of one view"); c.add_argument("--out"); c.add_argument("--watch", action="store_true", help="draw again whenever a source changes, on a local page"); c.add_argument("--engine", action="store_true", help="show it in the real engine (Atlas on a hidden screen) instead")
    c = s.add_parser("studio", help="a local page with every Dacian asset: picture, numbers, evidence, stand-in state"); c.add_argument("--port", type=int, default=8021)
    c = s.add_parser("evidence", help="what each original asset rests on, and what is our interpretation"); c.add_argument("only", nargs="*", help="part of an asset's name"); c.add_argument("--write", action="store_true", help="write docs/EVIDENCE.md")
    c = s.add_parser("compare-stats", help="numbers of a unit or building beside the shared parent and the same type in the 15 shipped civilizations"); c.add_argument("template", nargs="+", help="e.g. structures/dac/house, or just house"); c.add_argument("--html", metavar="FILE", help="also write a page"); c.add_argument("--all", action="store_true", help="also numbers that are the same everywhere")
    c = s.add_parser("pictures", help="draw portraits, unit boards and the building sheet from assets/pictures.json; unchanged ones are left alone"); c.add_argument("only", nargs="*", help="portraits, boards, sheets, or part of a file name"); c.add_argument("--force", action="store_true", help="draw even if nothing changed (a picture that looks the same is still kept)")
    c = s.add_parser("actors", help="who wears what: the table of people with the chance of each combination"); c.add_argument("do", choices=["list"]); c.add_argument("name", nargs="*", help="only units whose name contains this"); c.add_argument("--all", action="store_true", help="multiply clothes with faces and hair")
    c = s.add_parser("validate", help="check a mod folder"); c.add_argument("mod"); c.add_argument("--json")
    c = s.add_parser("export-actor", help="game actor -> GLB"); c.add_argument("actor"); c.add_argument("out"); c.add_argument("--select", nargs="*", default=[]); c.add_argument("--anim", help="animation name or * (skinned actors)"); c.add_argument("--tex", type=int, default=1024)
    c = s.add_parser("deps", help="every file an actor needs, over all variants"); c.add_argument("actor")
    c = s.add_parser("template", help="resolved entity template"); c.add_argument("name")
    c = s.add_parser("catalog", help="index entities, actors and terrains"); c.add_argument("out"); c.add_argument("--limit", type=int); c.add_argument("--glb", nargs="*", default=None, help="also export GLB for these template patterns"); c.add_argument("--jobs", type=int, default=8)
    c = s.add_parser("calibrate", help="compare the automatic footprint rule with shipped buildings"); c.add_argument("--out")
    c = s.add_parser("map-unpack", help="scenario -> editable folder"); c.add_argument("map", help="maps/scenarios/name (VFS) or a path without extension"); c.add_argument("out")
    c = s.add_parser("map-pack", help="editable folder -> .pmp/.xml"); c.add_argument("dir"); c.add_argument("out", help="path without extension")
    c = s.add_parser("map-to-js", help="editable folder -> native random-map script"); c.add_argument("dir"); c.add_argument("mod"); c.add_argument("name"); c.add_argument("--label")
    c = s.add_parser("map-diff", help="semantic difference of two maps"); c.add_argument("a"); c.add_argument("b")
    c = s.add_parser("schema", help="dump the engine's entity schema"); c.add_argument("out")
    a = p.parse_args(argv)
    if a.c == "convert":
        from .convert import convert; r = convert(a, _vfs(a)); r.pop("prepare"); print(json.dumps(r, indent=1))
    elif a.c == "batch":
        from .batch import batch
        for n, r in batch(_vfs(a), a.manifest, a.only, a.jobs).items(): print(n, json.dumps(r))
    elif a.c == "skin":
        from .skin import skin; v = _vfs(a)
        for b in a.blend: print(json.dumps(skin(v, b, a.mod, a.group, a.rig)))
    elif a.c == "machine":
        from .machine import machine; v = _vfs(a)
        for b in a.blend: print(json.dumps(machine(v, b, a.mod, a.group)))
    elif a.c == "balance":
        from .balance import report; t = report(_vfs(a), a.civ); pathlib.Path(a.out).write_text(t, encoding="utf8") if a.out else print(t)
    elif a.c == "scaffold-civ":
        from .civ import scaffold; k = json.loads(pathlib.Path(a.config).read_text()) if a.config else {}; r = scaffold(_vfs(a), a.source, a.civ, a.mod, k.get("exclude", ()), a.table, k.get("names"), k.get("actors"), k.get("icons"), k.get("add"), k.get("lang")); print(f"{len(r)} stand-in templates")
    elif a.c == "preview":
        from .preview import main; return main(a, lambda: _dac(a))
    elif a.c == "studio":
        from .studio import main as studio; return studio(lambda: _dac(a), a.port)
    elif a.c == "evidence":
        from . import evidence as V; P = V.problems()
        if a.write and not P: V.DOC.write_text(V.markdown(), encoding="utf8"); print("wrote", V.DOC.relative_to(V.R))
        elif not P: print(V.text(a.only))
        [print("ERROR", p) for p in P]; return 1 if P else 0
    elif a.c == "compare-stats":
        from . import neighbours as N; v = _dac(a); R = [N.compare(v, t) for t in a.template]; print("\n\n".join(N.terminal(r, a.all) for r in R))
        if a.html: pathlib.Path(a.html).write_text(N.page(R), encoding="utf8"); print("\nwrote", a.html)
    elif a.c == "pictures":
        from .pictures import pictures; pictures(_dac(a), a.only, a.force)
    elif a.c == "actors":
        from .people import listing; print(listing(_dac(a), a.name, a.all))
    elif a.c == "validate":
        from .validate import validate; r = validate(a.mod, ("mod", "public", *a.mods)); [print("INFO ", x) for x in r["info"]]; [print("WARN ", x) for x in r["warnings"]]; [print("ERROR", x) for x in r["errors"]]; print(f"{len(r['errors'])} errors, {len(r['warnings'])} warnings")
        if a.json: pathlib.Path(a.json).write_text(json.dumps(r, indent=1))
        return 1 if r["errors"] else 0
    elif a.c == "export-actor":
        from .actor import Actors; from .glb import ActorExporter; v = _vfs(a); e = ActorExporter(v, Actors(v), a.tex); d = e.export(a.actor, a.select, a.anim); pathlib.Path(a.out).write_bytes(d); print(f"{a.out}: {len(d)} bytes"); [print("WARN", w) for w in e.warn]
    elif a.c == "deps":
        from .actor import Actors; d = Actors(_vfs(a)).dependencies(a.actor); [print("ok     " if x else "MISSING", k) for k, x in d.items()]
    elif a.c == "template":
        from lxml import etree; from .templates import Templates; from .validate import node_xml; x = node_xml("Entity", Templates(_vfs(a)).load(a.name)["Entity"]); etree.indent(x); print(etree.tostring(x, encoding="unicode"))
    elif a.c == "catalog":
        from .catalog import build; build(a)
    elif a.c == "calibrate":
        from .catalog import calibrate; calibrate(_vfs(a), a.out)
    elif a.c.startswith("map-"):
        from . import worldio
        if a.c == "map-unpack": worldio.unpack(_vfs(a), a.map, a.out)
        elif a.c == "map-pack": worldio.pack(a.dir, a.out)
        elif a.c == "map-to-js": worldio.to_js(a.dir, a.mod, a.name, a.label)
        else: print(json.dumps(worldio.diff(_vfs(a), a.a, a.b), indent=1))
    elif a.c == "schema":
        from .engine import dump_schema; print(dump_schema(a.out))
    return 0
