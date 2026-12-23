# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""`zeroad studio`: one local page with every Dacian asset: picture, numbers beside their neighbours, evidence, stand-in state, and a button that draws the preview again.
Plain HTML without scripts. It listens on 127.0.0.1 only, changes nothing but the preview pictures, and refuses requests that come through another name or from another page."""
from __future__ import annotations
import html, io, json, re, threading, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace as NS
from PIL import Image
from . import evidence as V, neighbours as N, preview as P
from .civ import MARK
from .templates import Templates
e = html.escape; DRAW = threading.Lock(); SEEN = {}
CSS = N.CSS + N.TABLE + """body{padding-bottom:40px}main,header{max-width:1120px;margin:auto;padding:0 16px}header{padding-top:20px}a{color:var(--link)}:root{--link:light-dark(#1757ac,#84b9f3)}h1{font-size:24px;margin:0}h2{font-size:18px;margin:28px 0 8px}.skip{position:absolute;left:-999px}.skip:focus{left:16px;top:8px;background:var(--card);padding:8px}
nav{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin:12px 0}nav a[aria-current]{color:var(--ink);font-weight:700;text-decoration:none}input,button{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--edge);border-radius:6px;padding:7px 12px}:root{--edge:light-dark(#858585,#7d7d7d)}button{cursor:pointer;font-weight:600}
ul.a{list-style:none;margin:0;padding:0;background:var(--card);border:1px solid var(--line);border-radius:8px}.a li{display:grid;grid-template-columns:64px minmax(180px,1.4fr) 1fr 1fr;gap:4px 16px;align-items:center;padding:8px 12px;border-bottom:1px solid var(--line)}.a li:last-child{border:0}.a img{width:64px;height:64px;object-fit:cover;border-radius:4px;background:var(--line)}.a small,.dim{color:var(--dim)}.a small{display:block;overflow-wrap:anywhere}.warn{color:var(--warn);font-weight:600}
.pic{max-width:100%;height:auto;border-radius:8px;display:block;margin:8px 0}dl{margin:0}dt{font-weight:600;margin-top:12px}dd{margin:2px 0}@media(max-width:640px){.a li{grid-template-columns:64px 1fr}.a li>:nth-child(n+3){grid-column:2}}"""


def names(vfs): return [n for n in Templates(vfs).names() if re.fullmatch(r"(units|structures)/dac/[^/|]+", n)]


def subjects(vfs, n):
    try: return P.subjects(vfs, n)
    except SystemExit: return []                                                        # a wall set has no model of its own


def borrowed(vfs, n):
    """the template a stand-in borrows from, or None for our own"""
    t = vfs.read(f"simulation/templates/{n}.xml").decode("utf8"); m = re.search(r'<Entity[^>]*parent="([^"]+)"', t); return m[1].split("|")[-1] if MARK in t and m else None


def shipped(vfs, n): return [s["actor"] for s in subjects(vfs, n) if "/dacians/" not in s["actor"]]               # models of the game that our own template shows


def evidence(vfs, n):
    """[(asset, [entries])] for a template, by the buildings' manifest and by the actors it shows"""
    D, T = (json.loads(f.read_text(encoding="utf8")) for f in (V.SET, V.TABLE)); E = V.merge_evidence((D, T)); shown = {s["actor"] for s in subjects(vfs, n)}; rows = [a for a in D["assets"] if a.get("template") == n or a.get("actor") in shown]; mine = {a.rsplit("/", 1)[-1][:-4] for a in shown if a.startswith("units/dacians/")}
    for r in T["people"] + T["mounts"] + T["by_hand"]:
        if r["name"] in mine: rows += [q for q in T["people"] if q["name"] == r.get("rider")] + [r]
    return [(r["name"], [E[k] for k in r["sources"]]) for r in rows]


def numbers(vfs, n):
    """neighbours.compare, remembered until a template of the mod changes"""
    k = tuple((f.stat().st_mtime_ns, f.name) for f in sorted((V.R / "mods/dacians/simulation/templates").rglob("*.xml")))
    if SEEN.get("key") != k: SEEN.clear(); SEEN["key"] = k
    if n not in SEEN:
        try: SEEN[n] = N.compare(vfs, n)
        except (FileNotFoundError, KeyError, TypeError, ValueError): SEEN[n] = None
    return SEEN[n]


def frame(title, body, head=""): return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(title)}</title><style>{CSS}</style><a class="skip" href="#main">Skip to content</a><header>{head}</header><main id="main">{body}</main></html>'


def index(vfs, show="", q=""):
    T = Templates(vfs); L = {"Buildings": [], "Units": []}; nav = [("", "All"), ("buildings", "Buildings"), ("units", "Units"), ("standins", "Stand-ins"), ("outside", "Outside the usual range")]; count = 0
    for n in names(vfs):
        t = T.load(n)["Entity"]; title = t.get_v("Identity/GenericName") or n; own = t.get_v("Identity/SpecificName") or ""; b = borrowed(vfs, n); r = numbers(vfs, n); k = sum(bool(x["mark"]) for x in r["rows"]) if r else 0; g = "Buildings" if n.startswith("structures") else "Units"
        if q.lower() not in f"{n} {title} {own}".lower() or show in ("buildings", "units") and g.lower() != show or show == "standins" and not b or show == "outside" and not k: continue
        ev = evidence(vfs, n); s = sum(bool(x["cite"]) for _, E in ev for x in E); count += 1
        L[g].append(f'<li><img src="/icon/{n}" alt="" loading="lazy" width="64" height="64"><div><a href="/asset/{n}">{e(title)}</a><small>{e(n)}</small></div><div>' + (f'<span class="warn">Stand-in</span><small>from {e(b)}</small>' if b else f'Original<small>{s} source{"s" * (s != 1)}</small>' if ev else "Shipped model" if shipped(vfs, n) else "Original<small>no model of its own</small>") + "</div><div>" + (f'<span class="warn">{k} number{"s" * (k != 1)} outside the range</span>' if k else '<span class="dim">Numbers in the usual range</span>' if r and r["count"] else '<span class="dim">Nothing to compare with</span>') + "</div></li>")
    head = '<h1>Asset Studio</h1><nav aria-label="Filter">' + "".join(f'<a href="/?{urllib.parse.urlencode(dict(show=k, q=q))}"{" aria-current=page" if k == show else ""}>{v}</a>' for k, v in nav) + f'<form action="/"><input type="hidden" name="show" value="{e(show)}"><input name="q" type="search" value="{e(q)}" aria-label="Find by name" placeholder="Find by name"> <button>Find</button></form></nav>'
    return frame("Asset Studio", f'<p class="dim">{count} asset{"s" * (count != 1)}</p>' + "".join(f'<h2>{g}</h2><ul class="a">{"".join(x)}</ul>' for g, x in L.items() if x) + ("" if count else "<p>Nothing matches.</p>"), head)


def asset(vfs, n):
    t = Templates(vfs).load(n)["Entity"]; b = borrowed(vfs, n); S = subjects(vfs, n); B = []
    for s in S:
        f = P.OUT / f"{s['name']}.jpg"
        if f.exists():
            old = f.stat().st_mtime; stale = any(x.exists() and x.stat().st_mtime > old for x in P.sources(vfs, s)[0]); w, h = Image.open(f).size
            B.append(f'<a href="/picture/{s["name"]}?{int(old)}"><img class="pic" src="/picture/{s["name"]}?{int(old)}" width="{w}" height="{h}" alt="{e(s["name"])} from several sides, under the game\'s rules; opens full size"></a><p class="dim">Drawn {time.strftime("%Y-%m-%d %H:%M", time.localtime(old))}.' + (' <span class="warn">A source file has changed since.</span>' if stale else "") + "</p>")
    if S: B.append(("" if B else f'<img class="pic" src="/icon/{n}" alt="Portrait"><p class="dim">No preview yet; this is the portrait.</p>') + f'<form method="post" action="/render/{n}"><button>{"Draw the preview again" if B else "Draw the preview"}</button> <span class="dim">takes about {5 * len(S)} to {15 * len(S)} seconds</span></form>')
    B.append("<h2>State</h2>" + (f'<p><span class="warn">Stand-in.</span> Look and numbers are borrowed from <code>{e(b)}</code> until an original replaces it.</p>' if b else f"<p>Our numbers, but the model comes with the game: <code>{e(', '.join(shipped(vfs, n)))}</code>.</p>" if shipped(vfs, n) else "<p>Original.</p>")); r = numbers(vfs, n)
    B.append("<h2>Numbers beside their neighbours</h2>" + (f"<p>{e(N.intro(r))} Shared parent: <code>{e(r['base'] or 'none')}</code>.</p>{N.tables(r)}" if r and r["count"] else "<p>Nothing to compare with.</p>")); ev = evidence(vfs, n); B.append("<h2>Evidence</h2>")
    seen = []; B += [(f"<h3>{e(a)}</h3>" if len(ev) > 1 else "") + "<dl>" + "".join(f"<dt>{links(x['cite']) or 'No source'}</dt>" + (f"<dd>{e(x['says'])}</dd>" if x["says"] else "") + (f'<dd class="dim">Our interpretation: {e(x["ours"])}</dd>' if x["ours"] else "") for x in E if x not in seen and not seen.append(x)) + "</dl>" for a, E in ev]
    if not ev: B.append("<p>None: " + ("it shows another people's model.</p>" if b or shipped(vfs, n) else "no model of its own.</p>"))
    return frame(t.get_v("Identity/GenericName") or n, "".join(B), f'<p><a href="/">All assets</a></p><h1>{e(t.get_v("Identity/GenericName") or n)}</h1><p class="dim">{e(t.get_v("Identity/SpecificName") or "")} <code>{e(n)}</code></p>')


def links(cite): return re.sub(r"\[([\d-]+)\]\((https://[^)]+)\)", r'<a href="\2" rel="noreferrer">\1</a>', e(V.link(cite), quote=False))


class Page(BaseHTTPRequestHandler):
    make = None; server_version = "zeroad"; sys_version = ""

    def send(self, body, kind="text/html; charset=utf-8", code=200, **more):
        b = body.encode() if isinstance(body, str) else body; self.send_response(code)
        for k, v in {"Content-Type": kind, "Content-Length": len(b), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "same-origin", "Cross-Origin-Resource-Policy": "same-origin", "Content-Security-Policy": "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'", **more}.items(): self.send_header(k, str(v))
        self.end_headers(); self.wfile.write(b)

    def fail(self, code, text): self.close_connection = True; self.send(frame(text, f"<h1>{e(text)}</h1><p><a href='/'>All assets</a></p>"), code=code)

    def ours(self): p = self.server.server_address[1]; return self.headers.get("Host") in (f"127.0.0.1:{p}", f"localhost:{p}")          # another name pointing here (DNS rebinding) is refused

    def do_GET(self):
        if not self.ours(): return self.fail(403, "Wrong host")
        u = urllib.parse.urlsplit(self.path); a, _, n = u.path[1:].partition("/"); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}; v = Page.make()
        if u.path == "/": return self.send(index(v, q.get("show", ""), q.get("q", "")))
        if a == "picture" and n in {s["name"] for t in names(v) for s in subjects(v, t)} and (P.OUT / f"{n}.jpg").exists(): return self.send((P.OUT / f"{n}.jpg").read_bytes(), "image/jpeg")
        if a in ("asset", "icon") and n in names(v):
            if a == "asset":
                try:
                    return self.send(asset(v, n))
                except V.DuplicateEvidenceKey as problem:
                    return self.fail(500, str(problem))
            i = Templates(v).load(n)["Entity"].get_v("Identity/Icon"); f = i and v.texture("art/textures/ui/session/portraits/" + i)
            if f:
                b = v.read(f)
                if not f.endswith(".png"): o = io.BytesIO(); Image.open(io.BytesIO(b)).save(o, "PNG"); b = o.getvalue()
                return self.send(b, "image/png")
        self.fail(404, "Not found")

    def do_POST(self):
        if not self.ours() or self.headers.get("Origin") != "http://" + self.headers["Host"]: return self.fail(403, "Refused: this request came from another page")
        a, _, n = urllib.parse.urlsplit(self.path).path[1:].partition("/"); v = Page.make(); S = subjects(v, n) if a == "render" and n in names(v) else []
        if not S: return self.fail(404, "Not found")
        try:
            with DRAW: P.run(v, NS(views="rts,front,three,back", select=[], anim="Idle", clip=0, at=0.0, looks=0, player=",".join(map(str, P.Q.PLAYER)), size=640, out=None, watch=False), S)
        except (SystemExit, OSError, RuntimeError) as x: return self.fail(500, f"The preview could not be drawn: {x}")
        self.send("", code=303, Location=f"/asset/{n}")

    def log_message(self, *a): pass


def serve(make, port=8021):
    """server on 127.0.0.1; port 0 takes any free one"""
    Page.make = staticmethod(make); return ThreadingHTTPServer(("127.0.0.1", port), Page)


def main(make, port):
    s = serve(make, port); print(f"Asset Studio: http://127.0.0.1:{s.server_address[1]}/   (Ctrl+C ends it)", flush=True)
    try: s.serve_forever()
    except KeyboardInterrupt: s.server_close()
    return 0
