# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Pictures under the game's rules: an actor is posed and assembled here as the game does it, then drawn by tools/blender/render_rules.py.
Light and shading are Blender's; for those look at the real engine (`zeroad preview --engine`)."""
from __future__ import annotations
import hashlib, json, pathlib, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from . import engine, pmd as P, textures
from .convert import HERE, find_blender
from .glb import ActorExporter, _S, _mat
CACHE = pathlib.Path.home() / ".cache/dacians-0ad"; PLAYER = (38, 77, 178); INK, DIM, WARN, BACK = (242, 232, 208), (186, 178, 152), (255, 150, 110), (33, 35, 30)
VIEWS = dict(rts=(-45, 35), front=(0, 4), three=(-35, 14), back=(145, 20), side=(-90, 6), right=(90, 6), top=(0, 89), close=(-25, 10))      # degrees around and above, as in render_glb.py


def cached_pmds(vfs, refs, ext="pmd"):
    """COLLADA meshes (or, with "psa", animations) of a mod, compiled by the engine's converter; {path: PMD or PSA}. Each content is converted once."""
    d = CACHE / "pmd"; d.mkdir(parents=True, exist_ok=True); sk = hashlib.sha1(engine.skeletons(vfs)).digest(); f = {r: d / (hashlib.sha1(sk + vfs.read(r)).hexdigest() + "." + ext) for r in refs}; todo = [r for r in f if not f[r].exists()]
    if todo:
        with tempfile.TemporaryDirectory(dir=CACHE) as t:
            t = pathlib.Path(t); pairs = [(t / f"{i}.dae", t / f"{i}.{ext}") for i in range(len(todo))]
            for r, (a, _) in zip(todo, pairs): a.write_bytes(vfs.read(r))
            res = engine.dae_to_pmd(pairs, engine.skeletons(vfs))
            for r, (_, b), q in zip(todo, pairs, res):
                if b.exists(): b.replace(f[r])
                else: raise SystemExit(f"{r}: the game's converter refuses this file: {q['messages'][-1:]}")
    return {r: (P.read_psa if ext == "psa" else P.read_pmd)(q.read_bytes()) for r, q in f.items()}


class Posed(ActorExporter):
    """The actor and everything it wears, frozen at one moment of an animation. A prop plays the same animation as its owner, else its idle one."""

    def export(self, path, select=(), anim="Idle", clip=0, at=0.0):
        self.pose, self.uv, self.chosen, self.where = (anim, clip, at), {}, {}, {}; deps = self.actors.dependencies(path); real = {m for d in deps if d.startswith("art/meshes/") and (m := self.vfs.mesh(d[11:])) and m.endswith(".dae")}; self.pmds = cached_pmds(self.vfs, sorted(real)); return super().export(path, select)

    def _load(self, ref): real = self.vfs.mesh(ref); return self.pmds[real] if real in self.pmds else super()._load(ref)

    def _bones(self, r, m):
        """(rest, posed) bone matrices"""
        rest = np.stack([_mat(b[:3], b[3:]) for b in m.bones]); names = {k.lower(): v for k, v in r.anims.items()}; name, clip, at = self.pose; a = [x for x in names.get(name.lower()) or names.get("idle") or [] if x.get("file")]
        if name.lower() not in names and name.lower() != "idle" and a: self.warn.append(f"{r.path}: no animation {name}, idle shown (it has {', '.join(sorted(names))})")
        real = a and self.vfs.mesh(a[clip % len(a)]["file"], "psa", "art/animation/")
        if not real: return rest, rest
        k = (cached_pmds(self.vfs, [real], "psa")[real] if real.endswith(".dae") else P.read_psa(self.vfs.read(real))).keys
        if k.shape[1] != len(m.bones): self.warn.append(f"{r.path}: {real} is for another skeleton"); return rest, rest
        k = k[min(int(at * len(k)), len(k) - 1)]; return rest, np.stack([_mat(b[:3], b[3:] / max(np.linalg.norm(b[3:]), 1e-9)) for b in k])

    def _add(self, path, select, parent, M, depth, anim, attach=None, pattr=None):
        if depth > 8: self.warn.append(f"props nested too deep at {path}"); return
        try: r = self.actors.resolve(path, select)
        except FileNotFoundError: self.warn.append(f"missing actor {path}"); return
        if attach: self.where.setdefault(attach, tuple(float(x) for x in M[:3, 3]))
        self.chosen[path] = [n for g, n in zip(r.groups, r.chosen) if sum(v["frequency"] > 0 for v in g) > 1]; m = self._load(r.mesh) if r.mesh else None; bones = None
        if m is not None:
            u = m.uvs[:, 0]; self.uv[r.mesh] = (float(np.nanmin(u)), float(np.nanmax(u))); pos, nor = m.pos, m.normal
            if m.skinned:
                rest, bones = self._bones(r, m); K = np.concatenate([bones @ np.linalg.inv(rest), np.eye(4)[None]]); n = len(m.bones); w = np.where(m.bone_idx == 0xFF, 0, m.bone_wgt); i = np.where(m.bone_idx == 0xFF, n, np.minimum(m.bone_idx, n)); s = w.sum(1, keepdims=True)
                w = np.where(s > 0, w / np.maximum(s, 1e-9), [[1, 0, 0, 0]]); i = np.where(s > 0, i, n); B = np.einsum("nk,nkij->nij", w, K[i]); pos = np.einsum("nij,nj->ni", B[:, :3, :3], pos) + B[:, :3, 3]; nor = np.einsum("nij,nj->ni", B[:, :3, :3], nor)
            q = P.PMD((pos @ M[:3, :3].T + M[:3, 3]).astype("f4"), (nor @ M[:3, :3].T).astype("f4"), m.uvs, m.faces); self.g.node(None, name=path.rsplit("/", 1)[-1][:-4], mesh=self._prim(f"{path}@{len(self.g.j['meshes'])}", q, self._material(r), False))
        pts = {p.name: p for p in m.props} if m is not None else {}
        for at, act, _ in r.props:
            if at == "projectile" or at.startswith("loaded-") or act.startswith("particle/"): continue
            p = pts.get(at)
            if p is None and at != "root": self.warn.append(f"{path}: its mesh has no attach point '{at}'"); continue
            L = np.eye(4) if p is None else _mat(p.pos, p.rot); self._add(act, select, None, M @ (bones[p.bone] if bones is not None and p is not None and p.bone < len(bones) else np.eye(4)) @ L, depth + 1, None, at)


def faults(uv):
    return [f"{n}: texture coordinates run from {a:.2f} to {b:.2f}; the game clamps them to 0..1, so the edge smears" for n, (a, b) in uv.items() if a < -.01 or b > 1.01]


def model_uv(f):
    """texture range of a .glb, as faults() wants it"""
    from .glb import read_glb
    j, b = read_glb(pathlib.Path(f).read_bytes()); out = {}
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            if "TEXCOORD_0" in p["attributes"]:
                a = j["accessors"][p["attributes"]["TEXCOORD_0"]]; v = j["bufferViews"][a["bufferView"]]; u = np.frombuffer(b, "<f4", a["count"] * 2, v.get("byteOffset", 0) + a.get("byteOffset", 0)) if a["componentType"] == 5126 else np.zeros(2); lo, hi = out.get(m["name"], (9, -9)); out[m["name"]] = (min(lo, float(u.min())), max(hi, float(u.max())))
    return out


def blender(scenes, samples=32):
    """draw the scenes (render_rules.py); the report of every shot, in order"""
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as t:
        job, rep = pathlib.Path(t) / "job.json", pathlib.Path(t) / "rep.json"; job.write_text(json.dumps(dict(samples=samples, report=str(rep), scenes=scenes)))
        r = subprocess.run([find_blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(HERE / "blender/render_rules.py"), "--", str(job)], capture_output=True, text=True)
        if not rep.exists(): raise SystemExit("Blender failed:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-15:]))
        return json.loads(rep.read_text())


def font(size, bold=False):
    for f in ("DejaVuSerif-Bold.ttf",) * bold + ("DejaVuSerif.ttf",):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)


def board(tiles, title="", lines=(), captions=(), cols=None, gap=8, warn=()):
    """pictures side by side under a title; `lines` smaller, `warn` in orange"""
    cols = cols or len(tiles); w, h = tiles[0].size; rows = -(-len(tiles) // cols); W = cols * (w + gap); F = [(title, font(38, True), INK, 62)] * bool(title) + [(x, font(21), DIM, 30) for x in lines] + [(x, font(19), WARN, 28) for x in warn]
    F = [(x, f if f.getlength(x) <= W - 24 else font(max(11, int(f.size * (W - 24) / f.getlength(x)))), c, s) for x, f, c, s in F]; top = sum(s for *_, s in F) + (12 if F else 0); cap = 30 if captions else 0; im = Image.new("RGB", (W, top + rows * (h + gap + cap)), BACK); d = ImageDraw.Draw(im); y = 6
    for x, f, c, s in F: d.text((W / 2, y + s / 2), x, c, f, "mm"); y += s
    for i, t in enumerate(tiles):
        x, y = i % cols * (w + gap) + gap // 2, top + i // cols * (h + gap + cap); im.paste(t.convert("RGB"), (x, y))
        if captions: d.text((x + w / 2, y + h + cap / 2), captions[i], DIM, font(18), "mm")
    return im
