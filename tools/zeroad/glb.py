# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Small glTF 2.0 binary writer/reader plus actor -> GLB export.

Axes: game (left-handed, Y up) -> glTF (right-handed, Y up) by negating Z; triangle winding is unchanged on disk
because the engine stores faces clockwise. Blender then shows game (x, y, z) at (x, z, y).
"""
from __future__ import annotations
import io, json, struct
import numpy as np
from . import pmd as P, textures


class GLB:
    def __init__(self):
        self.j = dict(asset=dict(version="2.0", generator="zeroad tools"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[],
                      materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987)], accessors=[], bufferViews=[])
        self.b = bytearray()

    def view(self, data, target=None):
        while len(self.b) % 4: self.b.append(0)
        v = dict(buffer=0, byteOffset=len(self.b), byteLength=len(data))
        if target: v["target"] = target
        self.b += data; self.j["bufferViews"].append(v); return len(self.j["bufferViews"]) - 1

    def acc(self, a, typ, target=None, bounds=False):
        ct = {"f4": 5126, "u2": 5123, "u4": 5125, "u1": 5121}[a.dtype.str[1:]]
        r = dict(bufferView=self.view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
        if bounds: r["min"], r["max"] = [float(x) for x in np.atleast_1d(a.min(0))], [float(x) for x in np.atleast_1d(a.max(0))]
        self.j["accessors"].append(r); return len(self.j["accessors"]) - 1

    def image(self, im, jpeg=False):
        f = io.BytesIO(); im.convert("RGB").save(f, "JPEG", quality=88) if jpeg else im.save(f, "PNG")
        self.j["images"].append(dict(bufferView=self.view(f.getvalue()), mimeType="image/jpeg" if jpeg else "image/png"))
        self.j["textures"].append(dict(sampler=0, source=len(self.j["images"]) - 1)); return len(self.j["textures"]) - 1

    def node(self, parent=None, **k):
        self.j["nodes"].append(k); i = len(self.j["nodes"]) - 1
        (self.j["scenes"][0]["nodes"] if parent is None else self.j["nodes"][parent].setdefault("children", [])).append(i); return i

    def save(self):
        j = {k: v for k, v in self.j.items() if v != []}
        j["buffers"] = [dict(byteLength=len(self.b))]
        js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); b = bytes(self.b) + b"\0" * (-len(self.b) % 4)
        return struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(b)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(b), b"BIN\0") + b


def read_glb(d):
    n, = struct.unpack_from("<I", d, 12); j = json.loads(d[20:20 + n]); return j, d[28 + n:]


def flip_q(q): return [float(-q[0]), float(-q[1]), float(q[2]), float(q[3])]


def _mat(pos, q):
    m = np.eye(4); m[:3, :3] = P.quat_mat(q); m[:3, 3] = pos; return m


_S = np.diag([1.0, 1.0, -1.0, 1.0])


class ActorExporter:
    """Turns an actor and its props into one GLB. Game identifiers are kept in node `extras.zeroad`."""

    def __init__(self, vfs, actors, max_tex=1024, player=(38, 77, 178)):
        self.vfs, self.actors, self.max_tex, self.player = vfs, actors, max_tex, player
        self.warn = []

    def export(self, path, select=(), anim=None):
        self.g, self._mesh, self._mat_c, self.warn = GLB(), {}, {}, []
        self._add(path, select, None, np.eye(4), 0, anim)
        return self.g.save()

    def _material(self, r):
        key = (r.material, r.textures.get("baseTex"), r.textures.get("normTex"), r.color)
        if key in self._mat_c: return self._mat_c[key]
        g = self.g; pbr = dict(metallicFactor=0.0, roughnessFactor=0.9); m = dict(name=r.material.replace(".xml", ""), pbrMetallicRoughness=pbr)
        base = r.textures.get("baseTex")
        im = textures.load(self.vfs, "art/textures/skins/" + base, self.max_tex) if base else None
        if base and im is None: self.warn.append(f"missing texture {base}")
        if im is not None:
            mode = r.material
            tint = self.player if "player" in mode else tuple(int(x) for x in r.color.split()) if r.color and "objectcolor" in mode else None
            if im.mode != "RGB" and tint is not None:
                a = np.asarray(im.convert("RGBA"), "f4"); k = a[..., 3:] / 255
                # engine: mix(playerColor * tex, tex, alpha)
                rgb = a[..., :3] * k + a[..., :3] * (np.array(tint, "f4") / 255) * (1 - k)
                from PIL import Image
                im = Image.fromarray(rgb.astype("u1")); transp = False
            else:
                transp = im.mode != "RGB" and "trans" in mode and im.getextrema()[-1][0] < 250
                if not transp: im = im.convert("RGB")
            pbr["baseColorTexture"] = dict(index=g.image(im, jpeg=not transp))
            if transp: m.update(alphaMode="MASK", alphaCutoff=0.4, doubleSided=True)
        nt = r.textures.get("normTex")
        if nt and nt != "default_norm.png":
            n = textures.load(self.vfs, "art/textures/skins/" + nt, self.max_tex)
            if n is not None: m["normalTexture"] = dict(index=g.image(n.convert("RGB"), jpeg=True))
        m["extras"] = dict(zeroad=dict(material=r.material, textures=r.textures))
        g.j["materials"].append(m); self._mat_c[key] = len(g.j["materials"]) - 1; return self._mat_c[key]

    def _load(self, ref):
        real = self.vfs.mesh(ref)
        if real is None: self.warn.append(f"mesh not found: {ref}"); return None
        if real.endswith(".dae"):                                                  # mods may ship COLLADA: let the engine's converter read it
            import tempfile, pathlib; from . import engine
            with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / ".cache") as t:
                a, b = pathlib.Path(t) / "a.dae", pathlib.Path(t) / "a.pmd"; a.write_bytes(self.vfs.read(real)); r = engine.dae_to_pmd([(a, b)], engine.skeletons(self.vfs))[0]
                if not b.exists(): self.warn.append(f"DAE conversion failed: {ref}: {r['messages'][-1:]}"); return None
                return P.read_pmd(b.read_bytes())
        return P.read_pmd(self.vfs.read(real))

    def _prim(self, ref, m, mat, skin):
        key = (ref, mat, skin)
        if key in self._mesh: return self._mesh[key]
        g, z = self.g, np.array([1, 1, -1], "f4")
        n = m.normal / np.maximum(np.linalg.norm(m.normal, axis=1, keepdims=True), 1e-6)
        at = dict(POSITION=g.acc((m.pos * z).astype("<f4"), "VEC3", 34962, True), NORMAL=g.acc((n * z).astype("<f4"), "VEC3", 34962))
        for s in range(m.uvs.shape[1]):
            uv = m.uvs[:, s].copy(); uv[:, 1] = 1 - uv[:, 1]
            at[f"TEXCOORD_{s}"] = g.acc(np.nan_to_num(uv).astype("<f4"), "VEC2", 34962)
        if skin:
            bi, bw = m.bone_idx.astype("u1").copy(), m.bone_wgt.copy()
            # 0xFF = unused slot; index == bone count = bind-shape, exported as an extra static joint
            bw[bi == 0xFF] = 0; bi[bi == 0xFF] = 0; bi = np.minimum(bi, len(m.bones)); s = bw.sum(1, keepdims=True)
            bw = np.where(s > 0, bw / np.maximum(s, 1e-9), np.array([1, 0, 0, 0], "f4"))
            bi[s[:, 0] == 0] = [len(m.bones), 0, 0, 0]
            at["JOINTS_0"], at["WEIGHTS_0"] = g.acc(bi, "VEC4", 34962), g.acc(bw.astype("<f4"), "VEC4", 34962)
        g.j["meshes"].append(dict(name=ref, primitives=[dict(attributes=at, material=mat,
                             indices=g.acc(m.faces.reshape(-1).astype("<u2"), "SCALAR", 34963))]))
        self._mesh[key] = len(g.j["meshes"]) - 1; return self._mesh[key]

    def _add(self, path, select, parent, M, depth, anim, attach=None, pattr=None):
        if depth > 8: self.warn.append(f"prop nesting too deep at {path}"); return
        try: r = self.actors.resolve(path, select)
        except FileNotFoundError: self.warn.append(f"missing actor {path}"); return
        ex = dict(actor=path, variants=r.chosen, groups=r.groups, attachpoint=attach, **(dict(propAttributes=pattr) if pattr else {}))
        for k in ("decal", "particles"):
            if getattr(r, k): ex[k] = getattr(r, k); self.warn.append(f"{k} kept as metadata only: {path}")
        if r.anims: ex["animations"] = r.anims
        nd = dict(name=path.rsplit("/", 1)[-1][:-4], extras=dict(zeroad=ex))
        G = _S @ M @ _S
        if not np.allclose(G, np.eye(4)): nd["matrix"] = [float(x) for x in G.T.reshape(-1)]
        i = self.g.node(parent, **nd)
        m = self._load(r.mesh) if r.mesh else None; joints = None
        if m is not None:
            ex["propPoints"] = [p.name for p in m.props]
            use = anim is not None and m.skinned and depth == 0
            mi = self._prim(r.mesh, m, self._material(r), use)
            if use: joints = self._skin(i, mi, m, r, anim)
            else: self.g.node(i, name=r.mesh.rsplit("/", 1)[-1].rsplit(".", 1)[0], mesh=mi)
        pts = {p.name: p for p in m.props} if m is not None else {}
        for at, act, attr in r.props:
            if at in ("projectile",) or at.startswith("loaded-"): continue
            p = pts.get(at)
            if p is None and at != "root": self.warn.append(f"{path}: mesh has no attach point '{at}'"); continue
            L = np.eye(4) if p is None else _mat(p.pos, p.rot)
            if joints and p is not None and p.bone < len(m.bones):
                self._add(act, select, joints[p.bone], L, depth + 1, None, at, attr); continue  # follows the animated bone
            if p is not None and p.bone != 0xFF and m.skinned and p.bone < len(m.bones):
                L = _mat(m.bones[p.bone][:3], m.bones[p.bone][3:]) @ L
            self._add(act, select, i, L, depth + 1, None, at, attr)

    def _skin(self, parent, mi, m, r, anim):
        """PMD/PSA bones are flat model-space transforms, so joints are exported as siblings."""
        g = self.g; js = []
        for k, b in enumerate(m.bones):
            js.append(g.node(parent, name=f"bone_{k:02d}", translation=[float(b[0]), float(b[1]), float(-b[2])], rotation=flip_q(b[3:])))
        js.append(g.node(parent, name="bind_shape"))
        ib = []
        for b in m.bones: ib.append(np.linalg.inv(_S @ _mat(b[:3], b[3:]) @ _S).T.astype("<f4"))
        ib.append(np.eye(4, dtype="<f4"))
        g.j.setdefault("skins", []).append(dict(joints=js, inverseBindMatrices=g.acc(np.stack(ib).reshape(-1, 16), "MAT4")))
        g.node(parent, name="skinned", mesh=mi, skin=len(g.j["skins"]) - 1)
        for a in [x for n, l in r.anims.items() for x in l if (anim == "*" or n.lower() == anim.lower()) and x.get("file")]:
            real = self.vfs.mesh(a["file"], "psa", "art/animation/")
            if real is None or real.endswith(".dae"): self.warn.append(f"animation unavailable {a['file']}"); continue
            s = P.read_psa(self.vfs.read(real))
            if s.keys.shape[1] != len(m.bones): self.warn.append(f"bone count mismatch {a['file']}"); continue
            t = g.acc((np.arange(len(s.keys)) * s.frame_time / 1000).astype("<f4"), "SCALAR", bounds=True); sm, ch = [], []
            for k in range(len(m.bones)):
                tr = s.keys[:, k, :3] * np.array([1, 1, -1], "f4"); q = s.keys[:, k, 3:] * np.array([-1, -1, 1, 1], "f4")
                q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
                for f in range(1, len(q)):
                    if (q[f] * q[f - 1]).sum() < 0: q[f] *= -1
                for pth, arr, ty in (("translation", tr, "VEC3"), ("rotation", q, "VEC4")):
                    sm.append(dict(input=t, output=g.acc(arr.astype("<f4"), ty), interpolation="LINEAR")); ch.append(dict(sampler=len(sm) - 1, target=dict(node=js[k], path=pth)))
            g.j.setdefault("animations", []).append(dict(name=f"{a['name']}:{a['file']}", samplers=sm, channels=ch))
        return js
