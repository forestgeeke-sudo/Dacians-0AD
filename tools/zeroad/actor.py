# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Actor XML -> resolved object tree. Follows CObjectBase::Load / BuildVariation (v0.28.0).

Difference from the engine: when no selection matches, the engine picks a variant at random by
frequency (seeded per entity); here the choice is deterministic: the caller's `select`, then the first
variant with non-zero frequency. All alternatives are kept in `Resolved.groups`.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from lxml import etree

QUALITY = {"low": 100, "medium": 150, "high": 200}


@dataclass
class Variant:
    name: str = ""
    freq: int = 0
    mesh: str = None
    textures: dict = field(default_factory=dict)
    props: list = field(default_factory=list)      # (attachpoint, actor, attrs)
    anims: list = field(default_factory=list)
    color: str = None
    decal: dict = None
    particles: str = None
    files: list = field(default_factory=list)


@dataclass
class Resolved:
    path: str
    material: str
    groups: list          # [[{name, frequency}]] every alternative
    chosen: list
    mesh: str
    textures: dict
    props: list
    anims: dict
    color: str
    decal: dict
    particles: str
    castshadow: bool
    floats: bool
    files: list           # variant files used


def _q(v):
    return QUALITY.get(v, int(v) if v and v.isdigit() else 200)


class Actors:
    def __init__(self, vfs, quality=200):
        self.vfs, self.quality, self._c = vfs, quality, {}

    def _skip(self, e):
        return ("minquality" in e.attrib and _q(e.get("minquality")) > self.quality) or \
               ("maxquality" in e.attrib and _q(e.get("maxquality")) <= self.quality)

    def _variant(self, e, v=None):
        v = v or Variant()
        f = e.get("file")
        if f:
            v.files.append("art/variants/" + f)
            self._variant(etree.fromstring(self.vfs.read("art/variants/" + f)), v)
        if e.get("name") is not None: v.name = e.get("name").lower()
        if e.get("frequency") is not None: v.freq = int(e.get("frequency"))
        for o in e:
            if o.tag == "mesh": v.mesh = (o.text or "").strip()
            elif o.tag == "textures":
                for t in o.iter("texture"): v.textures[t.get("name")] = t.get("file")
            elif o.tag == "props":
                for p in o.iter("prop"):
                    v.props.append((p.get("attachpoint"), p.get("actor") or "",
                                    {k: x for k, x in p.attrib.items() if k not in ("attachpoint", "actor")}))
            elif o.tag == "animations":
                for a in o.iter("animation"): v.anims.append(dict(a.attrib))
            elif o.tag == "color": v.color = (o.text or "").strip()
            elif o.tag == "decal": v.decal = dict(o.attrib)
            elif o.tag == "particles": v.particles = o.get("file")
        return v

    def load(self, path):
        """path is relative to art/actors/"""
        if path in self._c: return self._c[path]
        root = etree.fromstring(self.vfs.read("art/actors/" + path))
        if root.tag == "qualitylevels":
            best = [a for a in root.iter("actor") if not self._skip(a)]
            a = best[-1]
            root = a if a.get("file") is None else etree.fromstring(self.vfs.read("art/actors/" + a.get("file")))
        groups = [[self._variant(v) for v in g if v.tag == "variant" and not self._skip(v)]
                  for g in root if g.tag == "group" and not self._skip(g)]
        mats = [m for m in root.findall("material") if not self._skip(m)]
        r = dict(groups=[g for g in groups if g], material=(mats[-1].text.strip() if mats and mats[-1].text else "default.xml"),
                 castshadow=root.find("castshadow") is not None, floats=root.find("float") is not None)
        self._c[path] = r
        return r

    def resolve(self, path, select=()) -> Resolved:
        a = self.load(path); sel = [s.lower() for s in select]
        mesh = color = decal = part = None; tex, props, anims, chosen, files = {}, [], {}, [], []
        for g in a["groups"]:
            v = next((x for s in sel for x in g if x.name == s), None) or next((x for x in g if x.freq > 0), g[0])
            chosen.append(v.name); files += v.files
            mesh, color, decal, part = v.mesh or mesh, v.color or color, v.decal or decal, v.particles or part
            over = {p[0] for p in v.props}
            props = [p for p in props if p[0] not in over] + [p for p in v.props if p[1]]
            names = {x.get("name") for x in v.anims}
            anims = {k: x for k, x in anims.items() if k not in names}
            for x in v.anims: anims.setdefault(x.get("name"), []).append(x)
            tex.update(v.textures)
        return Resolved(path, a["material"], [[dict(name=v.name, frequency=v.freq) for v in g] for g in a["groups"]],
                        chosen, mesh, tex, props, anims, color, decal, part, a["castshadow"], a["floats"], files)

    def dependencies(self, path, all_variants=True, _seen=None):
        """Every VFS file an actor needs, over all variants and nested props."""
        seen = _seen if _seen is not None else {}
        key = "art/actors/" + path
        if key in seen: return seen
        seen[key] = self.vfs.exists(key)
        if not seen[key]: return seen
        a = self.load(path)
        def add(want, found): seen[want] = found is not None
        add("art/materials/" + a["material"], self.vfs.which("art/materials/" + a["material"]))
        for g in a["groups"]:
            for v in g if all_variants else g[:1]:
                for f in v.files: add(f, self.vfs.which(f))
                if v.mesh: add("art/meshes/" + v.mesh, self.vfs.mesh(v.mesh))
                for t in v.textures.values(): add("art/textures/skins/" + t, self.vfs.texture("art/textures/skins/" + t))
                for x in v.anims:
                    if x.get("file"): add("art/animation/" + x["file"], self.vfs.mesh(x["file"], "psa", "art/animation/"))
                if v.particles: add("art/particles/" + v.particles, self.vfs.which("art/particles/" + v.particles))
                for _, act, _ in v.props:
                    if act: self.dependencies(act, all_variants, seen)
        return seen
