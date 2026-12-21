"""python -m zeroad <command>   (run from tools/, or with PYTHONPATH=tools)"""
from __future__ import annotations
import argparse, json, pathlib, sys


def _vfs(a):
    from .vfs import VFS
    return VFS(["mod", "public", *a.mods])


def main(argv=None):
    p = argparse.ArgumentParser(prog="zeroad"); p.add_argument("--mods", type=lambda x: [m for m in x.split(",") if m], default=[], help="comma-separated extra mods (names or paths), lowest priority first"); s = p.add_subparsers(dest="c", required=True)
    c = s.add_parser("convert", help="modern 3D building -> mod files"); c.add_argument("source"); c.add_argument("name"); c.add_argument("--mod", required=True); c.add_argument("--template", help="e.g. structures/dac/house"); c.add_argument("--parent", default="template_structure_civic_house"); c.add_argument("--civ", default="gaia")
    c.add_argument("--generic-name"); c.add_argument("--specific-name"); c.add_argument("--history"); c.add_argument("--group", default="structural"); c.add_argument("--actor-dir", default="structures"); c.add_argument("--material"); c.add_argument("--spec", help="specular texture for kept UVs"); c.add_argument("--prop", action="append", default=[], metavar="POINT=ACTOR"); c.add_argument("--destruction", default="small", choices=["", "small", "medium", "large"])
    c.add_argument("--buildable-by", action="append", default=[]); c.add_argument("--max-tris", type=int, default=8000); c.add_argument("--min-overlap", type=float, default=.93, help="reject simplification below this silhouette overlap (0-1)"); c.add_argument("--uv", default="auto", choices=["auto", "keep", "bake"]); c.add_argument("--tex", type=int, default=1024); c.add_argument("--ao", type=int, default=512); c.add_argument("--scale", type=float, default=1); c.add_argument("--fit", type=float, default=0); c.add_argument("--rotate", type=float, default=0); c.add_argument("--no-center", action="store_true")
    c.add_argument("--footprint", help="WxD override"); c.add_argument("--obstruction", help="WxD override"); c.add_argument("--work"); c.add_argument("--no-engine-check", action="store_true")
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
