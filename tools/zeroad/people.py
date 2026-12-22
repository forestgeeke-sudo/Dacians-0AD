# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""How often does each look appear? Reads the actors as the game does: in every group one variant is drawn by its frequency, also inside props.
`zeroad actors list` prints the table assets/dacian_infantry/units.json with the chance of each combination."""
from __future__ import annotations
import itertools, json, pathlib
from .actor import Actors
TABLE = pathlib.Path(__file__).resolve().parents[2] / "assets/dacian_infantry/units.json"


def draws(A, path, seen=()):
    """[(actor, {variant: chance})]: every group with a real choice, of the actor and of the props it always wears"""
    if path in seen or not A.vfs.exists("art/actors/" + path): return []
    out, props = [], []
    for g in A.load(path)["groups"]:
        t = sum(v.freq for v in g); p = {v.name: (v.freq / t if t else 1 / len(g)) for v in g if v.freq or not t}
        if len(p) > 1: out.append((path, p))
        else: props += [a for v in g if v.name in p for _, a, _ in v.props if a]
    return out + [d for a in dict.fromkeys(props) for d in draws(A, a, (*seen, path))]


def combinations(groups):
    """[(chance, (variant, ...))], the most frequent first; the choices of different groups are independent"""
    out = []
    for c in itertools.product(*(g.items() for g in groups)):
        p = 1.0
        for _, x in c: p *= x
        out.append((p, tuple(n for n, _ in c)))
    return sorted(out, key=lambda x: (-x[0], x[1]))


def listing(vfs, only=(), full=False, table=TABLE):
    T = json.loads(pathlib.Path(table).read_text(encoding="utf8")); A = Actors(vfs); L = []; heads = {}
    rows = [r for r in (*T["people"], *T["mounts"]) if not only or any(o in r["name"] for o in only)]
    if not rows: raise SystemExit(f"no unit matches {' '.join(only)}; names are in {pathlib.Path(table).name}")
    pct = lambda p: f"{100 * p:5.1f}%"
    for r in rows:
        path = f"units/dacians/{r['name']}.xml"; D = draws(A, path); own = [g for a, g in D if a == path]; face = {a: [g for b, g in D if b == a] for a, _ in D if "/heads/" in a}
        L.append(f"{r['name']}   {r['body'] + ', ' + ', '.join(r['wears']) if 'body' in r else 'rider ' + r['rider'] + ', ' + ', '.join(r['tack'])}   at rest: {r['rest'][0]}")
        groups = own + [g for f in face.values() for g in f] if full else own; L += [f"  {pct(p)}  {' + '.join(c)}" for p, c in combinations(groups)] if groups else ["  always the same clothes"]
        if not full and face: heads.update(face); L[-1] += f"   (times the faces of {', '.join(pathlib.PurePath(a).stem for a in face)}, below)"
    for a, g in sorted(heads.items()): n = len(combinations(g)); L += ["", f"{pathlib.PurePath(a).stem}   {n} combinations of face and hair"] + [f"  {pct(p)}  {' + '.join(c)}" for p, c in combinations(g)[:None if full else 8]] + ([f"  ... {n - 8} rarer ones; --all shows every one"] if n > 8 else [])
    return "\n".join(L)
