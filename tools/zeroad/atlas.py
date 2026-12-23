# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""`zeroad preview --engine`: the same subject in Atlas, the real engine, on a hidden screen and a small flat map made for it. Never starts a match."""
from __future__ import annotations
import math, os, pathlib, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from . import render as Q
from .convert import HERE
from .pmp import PMP, write_pmp
from .scenario import Scenario
from .templates import Templates
R = HERE.parent; ANGLES = (("front", 0.0), ("three quarters", .22), ("side", .5), ("back", 1.0)); GROUND = "temperate_grass_05"


def size_of(vfs, name):
    """(width, height) in metres that the subject needs"""
    t = Templates(vfs).load(name)["Entity"]; s = t.at("Footprint/Square"); c = t.at("Footprint/Circle"); w = math.hypot(float(s["@width"].v), float(s["@depth"].v)) if s is not None else 2 * float(c["@radius"].v) if c is not None else 5.0; return max(w, 4.0), float(t.get_v("Footprint/Height") or 4)


def flat_map(out, what, step, mod="preview"):
    """write a mod whose start-up map shows `what` once per angle, in a row; returns its folder"""
    P = max(4, -(-int(step * 6) // 64)); N = P * 16; d = pathlib.Path(out) / mod / "maps/scenarios"; d.mkdir(parents=True); c = N * 2.0; z = np.zeros((N, N), "u2")
    (d / "_default.pmp").write_bytes(write_pmp(PMP(np.full((N + 1, N + 1), 20 * 92, "u2"), [GROUND], z, np.full((N, N), 0xFFFF, "u2"), z.astype("u4"))))
    s = Scenario((R / "mods/dacians/maps/scenarios/dacians_showcase.xml").read_bytes()); s._ents[:] = []; st = s.settings()                                                     # sun, sky and players of the showcase map
    for p in st["PlayerData"]: p and p.update(StartingCamera=dict(Position=dict(x=c, y=20, z=c), Rotation=dict(x=35, y=0, z=0)))
    st.update(Name="Preview", Description="Flat ground for one subject."); s.set_settings(st)
    for i, (_, a) in enumerate(ANGLES): s.add(what, 1, c + (i - (len(ANGLES) - 1) / 2) * step, c, (1 + a) * math.pi)       # a building's front looks at the camera at angle pi
    (d / "_default.xml").write_bytes(s.to_bytes()); (d.parents[1] / "mod.json").write_text(f'{{"name":"{mod}","version":"0.0.1","label":"{mod}","url":"","description":"preview map","dependencies":[]}}'); return d.parents[1]


def free_display():
    lo, _, hi = os.environ.get("ZEROAD_DISPLAYS", "120-129").partition("-")
    for n in range(int(lo), int(hi or lo) + 1):
        if not pathlib.Path(f"/tmp/.X{n}-lock").exists(): return n
    raise SystemExit("no free display; set ZEROAD_DISPLAYS=FROM-TO")


def shoot(vfs, mods, sub, out):
    """screenshot of one subject; mods: {name: folder}"""
    Q.CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=Q.CACHE) as t:
        t = pathlib.Path(t); what = sub.get("template")
        if "file" in sub:                                                                 # a source model must become a building first
            import argparse; from .convert import convert
            from .vfs import VFS
            o = argparse.Namespace(source=sub["file"], name="subject", mod=str(t / "subject"), template="structures/subject", parent="template_structure_civic_house", civ="dac", generic_name=None, specific_name=None, history=None, group="structural", actor_dir="structures", material=None, spec=None, prop=[], destruction="", buildable_by=[], max_tris=20000, min_overlap=.9, uv="auto", tex=1024, ao=512, scale=1.0, fit=0.0, rotate=0.0, no_center=False, footprint=None, obstruction=None, work=str(t / "work"), no_engine_check=True); convert(o, vfs); mods = {**mods, "subject": t / "subject"}; vfs = VFS(["mod", "public", *map(str, mods.values())]); what = "structures/subject"
        w, h = size_of(vfs, what) if what else (30.0, 12.0) if "structures/" in sub["actor"] else (7.0, 7.0) if sub["actor"].endswith("_m.xml") else (5.0, 4.0); step = w * 1.08; m = {**mods, "preview": flat_map(t, what or "actor|" + sub["actor"], step)}
        wide = step * len(ANGLES) + w * .3; zoom = max(-6, min(6, int((145 - wide) / 19))); px, py = (3200, 2000) if wide < 26 else (1600, 1000)       # measured: the middle of the view is 145 m wide at the start and 19 m less per wheel step, up to six
        raw = t / "raw.png"; r = subprocess.run([sys.executable, str(HERE / "engine/atlas_session.py"), "--display", str(free_display()), "--size", f"{px}x{py}", "--mods", ",".join(["public", *m]), *(x for k, v in m.items() for x in ("--mod", f"{k}={v}")), f"zoom:{zoom}", f"shot:{raw}"], capture_output=True, text=True, env={"ZEROAD_GPU": "1", **os.environ})
        if not raw.exists(): raise SystemExit("Atlas gave no picture:\n" + (r.stdout + r.stderr)[-800:])
        im = Image.open(raw).convert("RGB").crop((290, 75, px, py)); W, H = im.size; cw = min(W, int(W * wide / (145 - 19 * zoom))); ch = min(H, max(int(cw / 2.6), int(W * h * 1.7 / (145 - 19 * zoom)))); x, y = (W - cw) // 2, max(0, int(H * .5 - ch * .68)); im = im.crop((x, y, x + cw, y + ch)); im = im.resize((1600, round(1600 * ch / cw)), Image.LANCZOS)
        return Q.board([im], sub["name"], [(what or sub.get("actor", "")) + " in Atlas: " + ", ".join(n for n, _ in ANGLES)]), r.stdout


def show(vfs, a, subs):
    mods = {pathlib.Path(m).name: m for m in a.mods if pathlib.Path(m).is_dir()}
    for s in subs:
        im, log = shoot(vfs, mods, s, a.out); f = pathlib.Path(a.out) if a.out and len(subs) == 1 else Q.CACHE / f"preview/{s['name']}_engine.jpg"; f.parent.mkdir(parents=True, exist_ok=True); im.save(f, quality=90); print(f, log.splitlines()[0] if log else "")
    return 0
