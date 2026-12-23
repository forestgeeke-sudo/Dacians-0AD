# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Look, change, look again: `zeroad preview SUBJECT...` draws an actor, model or template from several sides on one sheet."""
from __future__ import annotations
import contextlib, fcntl, html, json, os, pathlib, random, re, shlex, subprocess, sys, tempfile, time
from PIL import Image
from . import render as Q
from .actor import Actors
from .people import combinations, draws
from .templates import Templates
from .vfs import VFS, _Dir
R = pathlib.Path(__file__).resolve().parents[2]; OUT = Q.CACHE / "preview"; SET, INF = R / "assets/dacian_set", R / "assets/dacian_infantry"


def subjects(vfs, s):
    """what the user named -> [{name, actor | file, template}]; a template with two phenotypes gives two"""
    p = pathlib.Path(s); T = Templates(vfs)
    if p.suffix in (".glb", ".blend"):
        if not p.is_file(): raise SystemExit(f"no such model: {s}")
        return [dict(name=p.stem, file=str(p.resolve()))]
    q = re.sub(r"^.*?(art/actors|simulation/templates)/", "", p.as_posix()).removesuffix(".xml")
    for n in (q, f"structures/dac/{q}", f"units/dac/{q}"):
        if vfs.exists(T.path(n)):
            e = T.load(n)["Entity"]; a = e.get_v("VisualActor/Actor")
            if not a: raise SystemExit(f"{n} has no actor of its own (a wall set, for example)")
            ph = (e.get_v("Identity/Phenotype") or "male").split() if "{phenotype}" in a else [""]; return [dict(name=n.split("/")[-1] + (f"_{h}" if h else ""), actor=a.replace("{civ}", e.get_v("Identity/Civ", "")).replace("{phenotype}", h), template=n) for h in ph]
    for n in (q, f"units/dacians/{q}", f"structures/dacians/{q}"):
        if vfs.exists(f"art/actors/{n}.xml"): return [dict(name=n.split("/")[-1], actor=n + ".xml")]
    if (f := SET / f"models/{q}.glb").exists(): return [dict(name=q, file=str(f))]
    near = [n for n in T.names() if q.split("/")[-1] in n and "/dac/" in n]; raise SystemExit(f"{s}: no such template, actor or model" + (f"; did you mean {', '.join(near[:6])}?" if near else ""))


def looks(A, actor, n, seed=1):
    """n looks drawn as the game draws them, always the same ones"""
    D = [g for _, g in draws(A, actor)]; r = random.Random(seed); return [[r.choices(list(g), list(g.values()))[0] for g in D] for _ in range(n)]


def sheet(vfs, sub, views=("rts", "front", "three", "back"), select=(), anim="Idle", clip=0, at=0.0, rolls=0, player=Q.PLAYER, size=640, samples=32, work=None):
    """(picture, faults) of one subject"""
    A = Actors(vfs); shots = []; caps, scenes, lines, bad = [], [], [], []
    Q.CACHE.mkdir(parents=True, exist_ok=True)                              # absent until the first drawing on a new computer
    with tempfile.TemporaryDirectory(dir=Q.CACHE) as t:
        shot = lambda v: shots.append(dict(out=f"{t}/{len(shots)}.png", az=Q.VIEWS[v][0], el=Q.VIEWS[v][1], size=[size, size * 3 // 4 if "file" in sub or "structures/" in sub["actor"] else size])) or shots[-1]
        if "file" in sub: bad += Q.faults(Q.model_uv(sub["file"])) if sub["file"].endswith(".glb") else []; scenes = [dict(file=sub["file"], player=player, shots=[shot(v) for v in views])]; caps = list(views); lines = ["source model"]
        else:
            for i, sel in enumerate(looks(A, sub["actor"], rolls) if rolls else [list(select)]):
                e = Q.Posed(vfs, A, 1024, player); f = pathlib.Path(t) / f"{i}.glb"; f.write_bytes(e.export(sub["actor"], [*select, *sel], anim, clip, at)); bad += Q.faults(e.uv) + e.warn; ch = [n for c in e.chosen.values() for n in c]; V = views[:1] if rolls else views; scenes.append(dict(file=str(f), shots=[shot(v) for v in V]))
                if rolls: caps.append(" + ".join(ch) or "the only look")
                else: caps = list(V); lines = [sub.get("template") or sub["actor"], " + ".join(ch)]
        rep = Q.blender(scenes, samples); holes = [(c, r["behind"]) for c, r in zip(caps, rep) if r["behind"] > .025]
        if holes: bad.append("the game leaves holes here: " + ", ".join(f"{100 * b:.0f}% of the {c} view" for c, b in holes) + " shows faces from behind, which it hides")
        bad = list(dict.fromkeys(bad)); return Q.board([Image.open(s["out"]).copy() for s in shots], sub["name"], [x for x in lines if x], caps, cols=min(4, len(shots)), warn=bad[:6]), bad


# ---------- watching ----------
@contextlib.contextmanager
def build_lock():
    """the lock of examples/build_dacian_set.sh: one build at a time on this computer"""
    Q.CACHE.mkdir(parents=True, exist_ok=True)
    with open(Q.CACHE / "build.lock", "w") as f: fcntl.flock(f, fcntl.LOCK_EX); yield


def sources(vfs, sub):
    """{file: its change time} the picture is made of, and the steps that remake game files from masters: [(files, command)]"""
    B = [os.environ.get("BLENDER") or Q.find_blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(SET / "buildings.py"), "--"]; kit = [SET / "buildings.py", SET / "kit.py"]; steps = []; act = sub.get("actor", "")
    if act.startswith("units/dacians/"): steps = [([INF / "units.json", INF / "build_actors.py"], [sys.executable, str(INF / "build_actors.py")])]
    elif "file" in sub and pathlib.Path(sub["file"]).parent == SET / "models": steps = [(kit, [*B, sub["name"]])]
    elif act.startswith("structures/dacians/"):
        a = next((a for a in json.loads((SET / "set.json").read_text())["assets"] if a["name"] == pathlib.PurePath(act).stem), None)
        if a: steps = [(kit, [*B, *a["meshes"]]), ([SET / "set.json", *(SET / f"models/{m}.glb" for m in a["meshes"])], [str(R / "zeroad"), "batch", str(SET / "set.json"), "--only", a["name"]])]
    if "file" in sub: files = [pathlib.Path(sub["file"])]
    else:
        files = []
        for d in Actors(vfs).dependencies(act):
            real = vfs.mesh(d[11:]) if d.startswith("art/meshes/") else vfs.texture(d) if d.startswith("art/textures/") else d; w = real and vfs.which(real)
            if w and isinstance(w[1], _Dir): files.append(w[1].names[w[2]])
    return files, steps


def stamp(files): return tuple(f.stat().st_mtime_ns if f.exists() else 0 for f in files)


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Preview</title><style>:root{color-scheme:light dark}body{margin:0;font:16px system-ui;background:Canvas;color:CanvasText}header{padding:.6rem 1rem}img{display:block;max-width:100%%;margin:auto}pre{padding:0 1rem;white-space:pre-wrap}</style>
<header role="status" id="s"></header><pre id="e"></pre><main id="m"></main><script>let last;function show(d){if(d.n===last)return;last=d.n;s.textContent=d.text;e.textContent=d.error;m.replaceChildren(...d.images.map(f=>{const i=new Image;i.alt=f;i.src=f+"?"+d.n;return i}))}
const poll=()=>{const j=document.createElement("script");j.src="state.js?"+Date.now();j.onload=j.onerror=()=>j.remove();document.head.append(j)};poll();setInterval(poll,700)</script></html>"""


def page(images, text, error=""):
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "index.html").write_text(PAGE.replace("%%", "%")); t = OUT / "state.tmp"; t.write_text("show(" + json.dumps(dict(n=time.time_ns() // 1000, images=images, text=text, error=error)) + ")"); t.replace(OUT / "state.js")


def watch(a, make, subs, rounds=None):
    """draw, wait for a changed source, remake what depends on it, draw again. Ctrl+C ends it."""
    print(f"page: file://{OUT / 'index.html'}   (Ctrl+C stops)", flush=True); err = ""
    while rounds is None or rounds > 0:
        rounds = rounds and rounds - 1; t = time.time(); vfs = make(); S = [sources(vfs, s) for s in subs]; files = [f for q, _ in S for f in q]; steps = [x for _, q in S for x in q]; old, olds = stamp(files), [stamp(f) for f, _ in steps]
        if not err:
            try: page(["%s.jpg" % s["name"] for s in subs], f"drawn at {time.strftime('%H:%M:%S')}, waiting for changes", "\n".join(run(vfs, a, subs)))
            except (SystemExit, Exception) as x: err = str(x) or repr(x)
        if err: page(["%s.jpg" % s["name"] for s in subs], "this did not work, the picture is the last good one", err); print(err, flush=True)
        else: print(f"drawn in {time.time() - t:.1f} s", flush=True)
        err = ""
        if rounds == 0: return
        while stamp(files) == old and [stamp(f) for f, _ in steps] == olds: time.sleep(.3)
        time.sleep(.2)                                                                    # let the editor finish writing
        for (f, cmd), o in zip(steps, olds):
            if stamp(f) == o: continue
            page(["%s.jpg" % s["name"] for s in subs], "building ...")
            with build_lock(), tempfile.TemporaryDirectory(dir=Q.CACHE) as h:                 # Blender writes the home folder into .blend files; give it a neutral one
                r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "HOME": "/var/tmp"} if "buildings.py" in " ".join(cmd) else None)
            if r.returncode: err = shlex.join(cmd[-3:]) + " failed:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-12:]); break


def run(vfs, a, subs):
    """draw every subject; the faults found"""
    OUT.mkdir(parents=True, exist_ok=True); bad = []
    for s in subs:
        im, b = sheet(vfs, s, a.views.split(","), a.select, a.anim, a.clip, a.at, a.looks, tuple(map(int, a.player.split(","))), a.size); f = pathlib.Path(a.out) if a.out and len(subs) == 1 and not a.watch else OUT / f"{s['name']}.jpg"; f.parent.mkdir(parents=True, exist_ok=True); im.save(f, quality=90); print(f, flush=True); [print("  FAULT", x) for x in b]; bad += b
    return bad


def main(a, make):
    vfs = make(); subs = [x for s in a.subject for x in subjects(vfs, s)]
    if a.engine: from .atlas import show; return show(vfs, a, subs)
    if a.watch:
        try: return watch(a, make, subs)
        except KeyboardInterrupt: return 0
    run(vfs, a, subs); return 0
