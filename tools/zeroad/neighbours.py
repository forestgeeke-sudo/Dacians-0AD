# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""`zeroad compare-stats`: the numbers of a unit or building beside its shared parent and the same type in every shipped civilization."""
from __future__ import annotations
import difflib, html, json, re, statistics
from .balance import base_of, flat
from .templates import Templates
SHAPE = ("TurretHolder/TurretPoints", "WallPiece")                                         # where things stand, not how strong they are
RANK = ("_a", "_b", "_e")
WORDS = dict(Resistance="armour", Entity="", Resources="", BuildTime="build time", Max="", Population="population", WalkSpeed="walk speed", RepeatTime="repeat time (ms)", MaxRange="range", PrepareTime="prepare time (ms)", Damage="", UnitMotion="", GarrisonHolder="garrison")


def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None


def show(v): return "-" if v is None else f"{v:.4g}" if abs(v) < 1000 else f"{v:.0f}"


def words(k):
    """Attack/Melee/Damage/Hack -> attack melee hack"""
    return " ".join(w for p in k.split("/") if (w := WORDS.get(p, re.sub(r"(?<=[a-z])(?=[A-Z])|_", " ", p).lower()))) or k


def numbers(e):
    """all numbers of a template, with the sums people compare first"""
    d = {k: x for k, v in flat(e).items() if (x := num(v)) is not None and not k.startswith(SHAPE)}; c = [v for k, v in d.items() if k.startswith("Cost/Resources/")]
    if c: d["Total cost"] = sum(c)
    for a in ("Melee", "Ranged", "Arrow"):
        q = [v for k, v in d.items() if k.startswith(f"Attack/{a}/Damage/")]
        if q and d.get(f"Attack/{a}/RepeatTime"): d[f"{a} damage per second"] = sum(q) * 1000 / d[f"Attack/{a}/RepeatTime"]
    return d


def civs(vfs):
    """{code: name} of the playable civilizations"""
    T = Templates(vfs); C = [d["Code"] for f in vfs.list("simulation/data/civs/", ".json") if (d := json.loads(vfs.read(f))).get("SelectableInGameSetup")]; return {c: T.load("special/players/" + c)["Entity"].get_v("Identity/GenericName") or c for c in C}


def find(T, s, play):
    """template name from a full or short one"""
    N = [n for n in T.names() if n.count("/") == 2 and n.split("/")[1] in play]; s = s.removesuffix(".xml")
    if s in N: return s
    hit = [n for n in N if n.endswith("/dac/" + s)] or [n for n in N if n.endswith("/dac/" + s + "_b")]
    if hit: return hit[0]
    raise SystemExit(f"no template '{s}'; did you mean {', '.join(difflib.get_close_matches(s, sorted({*N, *(n.rsplit('/', 1)[-1] for n in N if '/dac/' in n)}), 4, .5)) or 'another name'}?")


def peers(T, name, play, base):
    """{civ: [templates]}: the template of the same name or, where a civilization has none, all with the same shared parent and rank"""
    kind, civ, last = name.split("/"); rank = last[-2:] if last[-2:] in RANK else ""; same, like = {}, {}
    for n in T.names():
        p = n.split("/")
        if len(p) != 3 or p[0] != kind or p[1] == civ or p[1] == "dac" or p[1] not in play: continue
        if p[2] == last: same[p[1]] = [n]; continue
        if (p[2][-2:] if p[2][-2:] in RANK else "") != rank: continue
        try:
            if base and base_of(T, n) == base: like.setdefault(p[1], []).append(n)
        except (FileNotFoundError, KeyError, TypeError, ValueError): continue                                                      # generated ones such as fire ships on fire
    return {c: same.get(c) or like[c] for c in sorted({*same, *like})}


def compare(vfs, name):
    """dict(name, base, peers, rows=[dict(key, ours, parent, median, min, max, n, mark, who)], text=[(key, ours, parent)])"""
    T = Templates(vfs); play = civs(vfs); name = find(T, name, play); b = base_of(T, name); P = peers(T, name, play, b); me = T.load(name)["Entity"]; pa = T.load(b)["Entity"] if b else None
    a, c = numbers(me), numbers(pa) if pa is not None else {}; O = {n: numbers(T.load(n)["Entity"]) for q in P.values() for n in q}; rows = []
    for k in sorted({*a, *c, *(k for o in O.values() for k in o)}, key=lambda k: (k.count("/") > 0, k)):
        v = sorted((o[k], n) for n, o in O.items() if k in o); x = a.get(k)
        if x is None and len(v) * 2 <= len(O) and k not in c: continue                         # a speciality of a few others
        lo, hi = (v[0][0], v[-1][0]) if v else (None, None); mark = ""
        if v and x is None: mark = "missing"
        elif v and x > hi: mark = "above all"
        elif v and x < lo: mark = "below all"
        elif O and not v and x is not None: mark = "only ours"
        rows.append(dict(key=k, label=words(k), ours=x, parent=c.get(k), median=statistics.median(q for q, _ in v) if v else None, min=lo, max=hi, n=len(v), mark=mark, who=dict(min=v[0][1], max=v[-1][1]) if v else {}))
    f, g = flat(me), flat(pa) if pa is not None else {}; text = [(k, f.get(k, "-"), g.get(k, "-")) for k in sorted({*f, *g}) if f.get(k) != g.get(k) and num(f.get(k)) is None and num(g.get(k)) is None]
    return dict(name=name, base=b, peers=P, count=len(O), rows=rows, text=text, title=me.get_v("Identity/GenericName") or name, civs=play)


def intro(r): return f"{r['count']} templates of {len(r['peers'])} shipped civilizations: the same name, or else the same shared parent" + (" and rank" if r["name"][-2:] in RANK else "") + ". Basic values, without technologies."


def differs(q): return bool(q["mark"] or q["ours"] != q["parent"] or q["min"] != q["max"])


def terminal(r, every=False):
    R = [q for q in r["rows"] if every or differs(q)]; w = max([len(q["label"]) for q in R] + [10]); L = [f"{r['name']}  (parent {r['base']})", intro(r), "", f"{'':{w}} {'ours':>8} {'parent':>8} {'median':>8} {'min':>8} {'max':>8}  of"]
    L += [f"{q['label']:{w}} " + " ".join(f"{show(q[k]):>8}" for k in ("ours", "parent", "median", "min", "max")) + f"  {q['n']:2}" + (f"  << {q['mark']}" if q["mark"] else "") for q in R]; hid = len(r["rows"]) - len(R)
    return "\n".join(L + ([f"({hid} numbers are the same everywhere; --all shows them)"] if hid else []) + ["", *(f"{k}: {a}  (parent: {b})" for k, a, b in r["text"] if every)]).rstrip()


CSS = """:root{color-scheme:light dark;--bg:light-dark(#f9f9f9,#0b0b0b);--card:light-dark(#fff,#191919);--ink:light-dark(#191919,#efefef);--dim:light-dark(#595959,#a6a6a6);--line:light-dark(#e7e7e7,#303030);--band:light-dark(#c2c2c2,#5a5a5a);--mark:light-dark(#257de0,#338ced);--warn:light-dark(#b3261e,#ff9d94)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}:focus-visible{outline:3px solid var(--mark);outline-offset:2px}"""
TABLE = """.wrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:8px}table.n{border-collapse:collapse;width:100%}.n th,.n td{padding:5px 12px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.n th{font-weight:600;color:var(--dim)}.n tbody th{text-align:left;font-weight:400;color:var(--ink)}.n td.o{font-weight:700}.n td.m{text-align:left;color:var(--warn);font-weight:600}.n svg{display:block}.key{display:flex;gap:18px;flex-wrap:wrap;color:var(--dim);margin:10px 0}.key svg{vertical-align:middle;margin-right:6px}"""


def strip(q):
    """where our value (dot) lies in the range of the others (bar, tick = median)"""
    v = [q[k] for k in ("min", "max", "ours", "median") if q[k] is not None]
    if q["min"] is None or q["ours"] is None or min(v) == max(v): return ""
    lo, hi = min(v), max(v); x = lambda t: 8 + 124 * (t - lo) / (hi - lo); a, b = x(q["min"]), x(q["max"]); t = html.escape(f"ours {show(q['ours'])}; others {show(q['min'])} ({q['who']['min']}) to {show(q['max'])} ({q['who']['max']}), median {show(q['median'])}")
    return f'<svg width="140" height="22" role="img" aria-label="{t}"><title>{t}</title><rect width="140" height="22" fill="transparent"/><rect x="{a - 1:.1f}" y="9" width="{b - a + 2:.1f}" height="4" rx="2" fill="var(--band)"/><rect x="{x(q["median"]) - 1:.1f}" y="4" width="2" height="14" fill="var(--dim)"/><circle cx="{x(q["ours"]):.1f}" cy="11" r="5" fill="var(--mark)" stroke="var(--card)" stroke-width="2"/></svg>'


def table(rows):
    B = []
    for q in rows:
        B.append(f'<tr><th scope="row" title="{html.escape(q["key"])}">{html.escape(q["label"])}</th><td class="o">{show(q["ours"])}</td>' + "".join(f"<td>{show(q[k])}</td>" for k in ("parent", "median", "min", "max", "n")) + f'<td>{strip(q)}</td><td class="m">{q["mark"]}</td></tr>')
    return '<div class="wrap" tabindex="0" role="region" aria-label="Numbers"><table class="n"><thead><tr><th scope="col"></th>' + "".join(f'<th scope="col">{t}</th>' for t in ("ours", "parent", "median", "min", "max", "of", "ours in the range", "")) + "</tr></thead><tbody>" + "".join(B) + "</tbody></table></div>"


def tables(r):
    """the numbers that differ somewhere, then the others folded away"""
    D, S = [q for q in r["rows"] if differs(q)], [q for q in r["rows"] if not differs(q)]; return (KEY + table(D) if D else "<p>No number differs, here or in any of the others.</p>") + (f"<details><summary>{len(S)} numbers that are the same everywhere</summary>{table(S)}</details>" if S else "")


KEY = '<p class="key"><span><svg width="14" height="14"><circle cx="7" cy="7" r="5" fill="var(--mark)"/></svg>ours</span><span><svg width="26" height="14"><rect y="5" width="26" height="4" rx="2" fill="var(--band)"/></svg>range of the others</span><span><svg width="6" height="14"><rect x="2" width="2" height="14" fill="var(--dim)"/></svg>their median</span></p>'


def page(R):
    e = html.escape; S = []
    for r in R:
        S.append(f'<section><h2>{e(r["title"])}</h2><p><code>{e(r["name"])}</code>, parent <code>{e(r["base"] or "none")}</code>. {e(intro(r))}</p>{tables(r)}<details><summary>Compared with</summary><p>' + "; ".join(f'{e(r["civs"][c])}: {e(", ".join(n.split("/")[-1] for n in q))}' for c, q in r["peers"].items()) + "</p></details>" + ("<details><summary>Other differences from the parent</summary><ul>" + "".join(f"<li>{e(k)}: {e(a)} <small>(parent: {e(b)})</small></li>" for k, a, b in r["text"]) + "</ul></details>" if r["text"] else "") + "</section>")
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Numbers beside their neighbours</title><style>{CSS}{TABLE}main{{max-width:1080px;margin:auto;padding:24px 16px}}details{{margin:10px 0}}summary{{cursor:pointer}}</style><main><h1>Numbers beside their neighbours</h1>{"".join(S)}</main></html>'
