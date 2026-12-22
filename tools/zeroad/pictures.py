# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""`zeroad pictures`: portraits, captioned boards and the building sheet, all described in assets/pictures.json.
A picture is drawn again when something it shows has changed, and its file is replaced only if the new one looks different: renders of the same thing
differ by a few brightness steps from run to run and from card to card, which would fill git with noise."""
from __future__ import annotations
import hashlib, io, json, pathlib, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from . import glb, pmd, render as Q
from .actor import Actors
R = pathlib.Path(__file__).resolve().parents[2]; MANIFEST = R / "assets/pictures.json"; SEEN = Q.CACHE / "pictures.json"
CODE = b"".join(pathlib.Path(f).read_bytes() for f in (__file__, Q.__file__, glb.__file__, pmd.__file__, Q.HERE / "blender/render_rules.py"))


def jobs(D):
    """[{kind, out, shots, ...}]: one entry per picture; a shot is a dict with actor or model and how to stand and look"""
    L = [dict(kind="portrait", out=f"{D['portraits']['folder']}/{p['out']}", shots=[{**D["portraits"]["all"], **p}]) for p in D["portraits"]["pictures"]]
    L += [dict(kind="board", **{k: b.get(k, "") for k in ("out", "title", "line")}, cols=b.get("cols"), shots=[{**D["boards"]["all"], **b.get("all", {}), **s} for s in b["poses"]]) for b in D["boards"]["pictures"]]
    for s in D["sheets"]["pictures"]: L.append(dict(kind="sheet", out=s["out"], each=s.get("each"), cols=s["cols"], shots=[{**D["sheets"]["all"], **x} for x in s["models"]]))
    return L


def digest(vfs, A, j, memo):
    """changes when anything the picture is made of changes"""
    h = hashlib.sha1(CODE + json.dumps(j, sort_keys=True).encode())
    for a in sorted({s["actor"] for s in j["shots"]}):
        if a not in memo:
            m = hashlib.sha1()
            for d in sorted(A.dependencies(a)):
                f = vfs.mesh(d[11:]) if d.startswith("art/meshes/") else vfs.mesh(d[14:], "psa", "art/animation/") if d.startswith("art/animation/") else vfs.texture(d) if d.startswith("art/textures/") else d
                if f and vfs.exists(f): m.update(f.encode() + hashlib.sha1(vfs.read(f)).digest())
            memo[a] = m.digest()
        h.update(memo[a])
    return h.hexdigest()


def same(a, b, limit=9):
    """True when two pictures look alike: compared in blocks of 4 x 4, so that single noisy pixels do not count and a changed detail does"""
    if a.size != b.size or a.mode != b.mode: return False
    x, y = (np.asarray(i, "f4").reshape(i.height, i.width, -1) for i in (a, b)); d = x - y; h, w = d.shape[0] // 4 * 4, d.shape[1] // 4 * 4; return float(np.abs(d[:h, :w].reshape(h // 4, 4, w // 4, 4, -1).mean((1, 3))).max()) <= limit


def save(im, f):
    """write unless the file already shows this; True when written"""
    f = pathlib.Path(f); b = io.BytesIO(); im.save(b, "PNG", optimize=True) if f.suffix == ".png" else im.save(b, "JPEG", quality=90); b.seek(0)
    if f.exists() and same(Image.open(f), Image.open(b)): return False
    f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b.getvalue()); return True


def backdrop(n):
    """the brown half-light behind the game's portraits"""
    y, x = np.mgrid[0:n, 0:n] / (n - 1); t = np.clip(np.hypot(x - .5, (y - .42) * 1.1) / .72, 0, 1)[..., None]; return Image.fromarray((np.array([92, 80, 63]) * (1 - t) + np.array([12, 11, 8]) * t).astype("u1"))


def shot(q, e, out):
    """camera for one shot; `focus` aims at an attach point (metres above it: lift), `span` is the height of the picture there; or a point `at` of the model (x, y, z up) and the height `tall`"""
    az, el = q["look"] if isinstance(q["look"], list) else Q.VIEWS[q["look"]]; r = dict(out=str(out), az=az, el=el, size=q["size"], zoom=q.get("zoom", 1))
    if q.get("focus"):
        if q["focus"] not in e.where: raise SystemExit(f"{q['actor']} has nothing at '{q['focus']}' (it has {', '.join(sorted(e.where))})")
        x, y, z = e.where[q["focus"]]; r.update(at=[x + q.get("right", 0), z, y + q.get("lift", 0)], span=q["span"])
    if q.get("at"): r.update(at=q["at"], span=q["tall"])
    return r


def draw(vfs, j, t):
    """scenes of one picture"""
    A = Actors(vfs); S = []
    for i, q in enumerate(j["shots"]):
        e = Q.Posed(vfs, A, 1024, tuple(q.get("player", Q.PLAYER))); f = t / f"{i}.glb"; f.write_bytes(e.export(q["actor"], q.get("select", []), q.get("anim", "Idle"), q.get("clip", 0), q.get("moment", 0.0))); [print("  WARN", j["out"], w) for w in e.warn]
        miss = [s for s in q.get("select", []) if s.lower() not in {v["name"] for p in e.chosen for g in A.resolve(p).groups for v in g}]
        if miss: raise SystemExit(f"{j['out']}: {q['actor']} has no variant {', '.join(miss)}")
        S.append(dict(file=str(f), rules=q.get("rules", True), ground=j["kind"] != "portrait", light=j["kind"], shots=[shot(q, e, t / f"{i}.png")]))
    return S


def finish(j, t, root):
    """put the renders together; [(file, written)]"""
    P = [Image.open(t / f"{i}.png").convert("RGBA") for i in range(len(j["shots"]))]
    if j["kind"] == "portrait": n = j["shots"][0]["pixels"]; b = backdrop(P[0].width).convert("RGBA"); b.alpha_composite(P[0]); return [(j["out"], save(b.convert("RGB").resize((n, n), Image.LANCZOS), root / j["out"]))]
    caps = [q.get("caption", "") for q in j["shots"]]; out = []
    if j["kind"] == "sheet":
        out = [(o, save(p.convert("RGB"), root / o)) for p, q in zip(P, j["shots"]) if j["each"] and (o := j["each"].replace("NAME", q["name"]))]; P = [p.resize((464, round(464 * p.height / p.width)), Image.LANCZOS) for p in P]
    return out + [(j["out"], save(Q.board(P, j.get("title", ""), [j["line"]] if j.get("line") else [], caps if any(caps) else (), j["cols"]), root / j["out"]))]


def pictures(vfs, only=(), force=False, manifest=MANIFEST, root=R, seen=SEEN, workers=3):
    """draw what changed; [(file, written)]"""
    J = [j for j in jobs(json.loads(pathlib.Path(manifest).read_text(encoding="utf8"))) if not only or any(o.rstrip("s") == j["kind"] or o in j["out"] for o in only)]; root = pathlib.Path(root)
    if not J: raise SystemExit(f"nothing in {pathlib.Path(manifest).name} matches {' '.join(only)}")
    A = Actors(vfs); memo = {}; known = json.loads(seen.read_text()) if seen.exists() else {}; sha = lambda f: hashlib.sha1(f.read_bytes()).hexdigest() if f.exists() else None; todo = []
    for j in J:
        j["digest"] = digest(vfs, A, j, memo)
        if force or known.get(str(root / j["out"])) != [j["digest"], sha(root / j["out"])]: todo.append(j)
    print(f"{len(J) - len(todo)} pictures unchanged, {len(todo)} to draw", flush=True); done = []
    if todo: Q.cached_pmds(vfs, sorted({m for j in todo for s in j["shots"] for d in A.dependencies(s["actor"]) if d.startswith("art/meshes/") and (m := vfs.mesh(d[11:])) and m.endswith(".dae")}))      # once, before the workers need them
    def work(part):
        with tempfile.TemporaryDirectory(dir=Q.CACHE) as t:
            S = []
            for i, j in enumerate(part): (d := pathlib.Path(t) / str(i)).mkdir(); S += draw(vfs, j, d)
            Q.blender(S, 64); return [(j, finish(j, pathlib.Path(t) / str(i), root)) for i, j in enumerate(part)]
    todo.sort(key=lambda j: -len(j["shots"])); parts = [p for p in (todo[i::workers] for i in range(workers)) if p]
    with ThreadPoolExecutor(workers) as ex:
        for res in ex.map(work, parts):
            for j, r in res: done += r; known[str(root / j["out"])] = [j["digest"], sha(root / j["out"])]
    seen.write_text(json.dumps(known, indent=1)); [print("written  " if w else "looks the same, kept", f) for f, w in sorted(done)]; return done
