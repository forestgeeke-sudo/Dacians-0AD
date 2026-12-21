# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Calls into the installed game: official mesh converter, entity schema dump, isolated Atlas session. Never starts a match."""
from __future__ import annotations
import json, os, pathlib, shutil, subprocess, tempfile, time
HERE = pathlib.Path(__file__).resolve().parents[1]; ID = "com.play0ad.zeroad"
PROFILE = pathlib.Path(os.environ.get("ZEROAD_PROFILE", pathlib.Path.home() / ".cache/dacians-0ad/profile"))


def is_flatpak(): return bool(shutil.which("flatpak")) and subprocess.run(["flatpak", "info", ID], capture_output=True).returncode == 0


def native_collada():
    for p in ("/usr/lib/games/0ad/libCollada.so", "/usr/lib/0ad/libCollada.so", "/usr/lib64/0ad/libCollada.so", os.environ.get("ZEROAD_COLLADA", "")):
        if p and os.path.exists(p): return p


def skeletons(vfs) -> bytes:
    """All skeleton definitions of the game in one document, as the engine loads them."""
    from lxml import etree
    if getattr(vfs, "_skel", None) is None:
        out = etree.Element("skeletons")
        for n in vfs.list("art/skeletons/", ".xml"): out.extend(etree.fromstring(vfs.read(n), etree.XMLParser(remove_comments=True)))
        vfs._skel = etree.tostring(out)
    return vfs._skel


def dae_to_pmd(pairs, skeletons: bytes = None):
    """[(in.dae, out.pmd)] through libCollada; returns the converter's result and messages per file."""
    with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
        t = pathlib.Path(t); sk = "-"
        if skeletons: (t / "s.xml").write_bytes(skeletons); sk = str(t / "s.xml")
        shutil.copy(HERE / "engine/collada_bridge.py", t / "b.py"); args = []
        for i, (a, b) in enumerate(pairs): shutil.copy(a, t / f"{i}.dae"); args += [str(t / f"{i}.dae"), str(t / f"{i}{pathlib.Path(b).suffix}")]
        if is_flatpak(): cmd = ["flatpak", "run", "--unshare=network", f"--filesystem={t}", "--command=python3", ID, "-I", str(t / "b.py"), "/app/lib/libCollada.so"]
        elif native_collada(): cmd = ["python3", "-I", str(t / "b.py"), native_collada()]
        else: raise RuntimeError("libCollada not found; set ZEROAD_COLLADA")
        for k in range(4):                                                   # two sandboxes starting together can trip over each other
            r = subprocess.run(cmd + [sk] + args, capture_output=True, text=True)
            if "merge-dirs" not in r.stderr or r.stdout: break
            time.sleep(1 + k)
        res = [json.loads(x) for x in r.stdout.splitlines() if x.startswith("{")]
        if len(res) != len(pairs): raise RuntimeError("converter crashed: " + r.stderr[-600:])
        for i, (a, b) in enumerate(pairs):
            res[i]["file"] = str(a); f = t / f"{i}{pathlib.Path(b).suffix}"
            if f.exists(): shutil.copy(f, b)
        return res


def dump_schema(out, mods=()):
    """Entity template schema from the installed engine (-dumpSchema writes entity.rng to the working directory)."""
    with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
        inner = f'cd "{t}" && export XDG_DATA_HOME="{t}/d" XDG_CONFIG_HOME="{t}/c" XDG_CACHE_HOME="{t}/k" XDG_STATE_HOME="{t}/s"; pyrogenesis -mod=mod -mod=public -dumpSchema'
        cmd = ["flatpak", "run", "--unshare=network", f"--filesystem={t}", "--command=sh", ID, "-c", inner] if is_flatpak() else ["sh", "-c", inner]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180); f = next(pathlib.Path(t).rglob("entity.rng"), None)
        if not f: raise RuntimeError("no entity.rng: " + (r.stdout + r.stderr)[-800:])
        shutil.copy(f, out); return out
