# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Scenario/skirmish XML. The tree is edited in place, so anything this tool does not understand
(triggers, cinema paths, garrisons, turrets, unknown elements) survives a round trip untouched."""
from __future__ import annotations
import json, math
from lxml import etree


class Scenario:
    def __init__(self, data: bytes):
        self.original = data
        self.root = etree.fromstring(data, etree.XMLParser(strip_cdata=False, remove_blank_text=False,
                                                          resolve_entities=False, huge_tree=True))
        self.bom = data.startswith(b"\xef\xbb\xbf")
        self.head = data[:data.index(b"<Scenario")]
        self.tail = data[data.rindex(b">") + 1:]
        self.dirty = False

    # -- entities -------------------------------------------------------------------------
    @property
    def _ents(self):
        return self.root.find("Entities")

    def entities(self):
        out = []
        for e in self._ents if self._ents is not None else ():
            if e.tag != "Entity":
                continue
            p, r, a, pl = e.find("Position"), e.find("Orientation"), e.find("Actor"), e.find("Player")
            out.append(dict(uid=int(e.get("uid")), template=e.findtext("Template"),
                            player=int(pl.text) if pl is not None else None,
                            x=float(p.get("x")) if p is not None else 0.0, z=float(p.get("z")) if p is not None else 0.0,
                            rot=float(r.get("y")) if r is not None else 0.0,
                            seed=int(a.get("seed")) if a is not None and a.get("seed") else None))
        return out

    def _find(self, uid):
        for e in self._ents:
            if e.tag == "Entity" and e.get("uid") == str(uid):
                return e
        raise KeyError(uid)

    def move(self, uid, x=None, z=None, rot=None):
        e = self._find(uid); self.dirty = True
        p, r = e.find("Position"), e.find("Orientation")
        if x is not None: p.set("x", _num(x))
        if z is not None: p.set("z", _num(z))
        if rot is not None: r.set("y", _num(rot))

    def set_player(self, uid, player):
        self._find(uid).find("Player").text = str(player); self.dirty = True

    def remove(self, uid):
        """Refuses while another entity refers to this one (garrison, turret, obstruction group)."""
        e = self._find(uid)
        for tag, attr in (("GarrisonedEntity", "uid"), ("Turret", "uid"), ("Obstruction", "group"), ("Obstruction", "group2")):
            for r in self.root.iter(tag):
                if r.get(attr) == str(uid) and r.getparent() is not e:
                    raise ValueError(f"entity {uid} is referenced by <{tag}>")
        e.getparent().remove(e); self.dirty = True

    def add(self, template, player, x, z, rot=3 * math.pi / 4, uid=None):
        used = {int(e.get("uid")) for e in self._ents if e.tag == "Entity"}
        uid = uid or max(used, default=10) + 1
        if uid in used:
            raise ValueError(f"uid {uid} already used")
        e = etree.SubElement(self._ents, "Entity", uid=str(uid)); self.dirty = True
        prev = e.getprevious()
        if prev is not None:
            prev.tail = "\n\t\t"
        e.text = "\n\t\t\t"; e.tail = "\n\t"
        for tag, txt, att in (("Template", template, {}), ("Player", str(player), {}),
                              ("Position", None, dict(x=_num(x), z=_num(z))), ("Orientation", None, dict(y=_num(rot)))):
            s = etree.SubElement(e, tag, **att); s.text = txt; s.tail = "\n\t\t\t"
        s.tail = "\n\t\t"
        return uid

    # -- settings and environment ------------------------------------------------------------
    def settings(self):
        t = self.root.findtext("ScriptSettings")
        return json.loads(t) if t and t.strip() else {}

    def set_settings(self, d):
        self.root.find("ScriptSettings").text = etree.CDATA("\n" + json.dumps(d, indent=2, ensure_ascii=False) + "\n"); self.dirty = True

    def environment(self):
        def walk(e):
            kids = [c for c in e if isinstance(c.tag, str)]
            if kids: return {c.tag: walk(c) for c in kids}
            return dict(e.attrib) or (e.text or "").strip()
        env = self.root.find("Environment")
        return walk(env) if env is not None else {}

    def set_environment(self, path, value):
        e = self.root.find("Environment/" + path)
        if isinstance(value, dict):
            for k, v in value.items(): e.set(k, str(v))
        else: e.text = str(value)
        self.dirty = True

    def to_bytes(self):
        if not self.dirty:
            return self.original
        return self.head + etree.tostring(self.root, encoding="utf-8", with_tail=False) + self.tail


def _num(v):
    # the engine's fixed-point type has 1/65536 resolution
    s = f"{v:.5f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"
