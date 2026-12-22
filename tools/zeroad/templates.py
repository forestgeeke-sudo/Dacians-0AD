# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Entity template inheritance, following CParamNode::ApplyLayer and CTemplateLoader (v0.28.0)."""
from __future__ import annotations
import copy
from lxml import etree

ROOT = "simulation/templates/"


class Node(dict):
    """child name -> Node, attributes as '@name'; `.v` is the text value."""
    v = ""

    def get_v(self, path, default=None):
        n = self
        for p in path.split("/"):
            n = dict.get(n, p)
            if n is None: return default
        return n.v

    def at(self, path):
        n = self
        for p in path.split("/"):
            n = dict.get(n, p)
            if n is None: return None
        return n


def _num(x):
    try: return float(x)
    except ValueError: return 0.0


def _apply(parent, e):
    name, a, val = e.tag, e.attrib, (e.text or "").strip()
    if "disable" in a: parent.pop(name, None); return
    rep = "replace" in a
    if rep: parent.pop(name, None)
    if "merge" in a and name not in parent: return
    n = parent.setdefault(name, Node())
    if a.get("datatype") == "tokens":
        old = n.v.split(); tok = list(old)
        for t in val.split():
            if t.startswith("-"):
                if t[1:] in tok: tok.remove(t[1:])
            elif t not in old: tok.append(t)
        n.v = " ".join(tok)
    elif "op" in a:
        o, m = _num(n.v), _num(val)
        r = {"add": o + m, "mul": o * m, "mul_round": float(round(o * m))}.get(a["op"], o)
        n.v = f"{r:g}"
    elif "merge" not in a: n.v = val
    keep = set()
    for c in e:
        if isinstance(c.tag, str): _apply(n, c); keep.add(c.tag)
    if "filtered" in a:
        for k in [k for k in n if k not in keep]: del n[k]
    for k, x in a.items():
        if k not in ("replace", "op", "merge", "filtered"):
            c = Node(); c.v = x; n["@" + k] = c


class Templates:
    def __init__(self, vfs):
        self.vfs, self._c = vfs, {}

    def names(self):
        return [p[len(ROOT):-4] for p in self.vfs.list(ROOT, ".xml")]

    def path(self, name):
        return ROOT + name + ".xml"

    def _find(self, name):
        for sub in ("special/filter/", "mixins/", ""):
            if self.vfs.exists(self.path(sub + name)): return sub + name
        raise FileNotFoundError(name)

    def load(self, name) -> Node:
        """`a|b` applies filter/mixin `a` on top of `b`, as the engine does."""
        if name in self._c: return self._c[name]
        if name.startswith("actor|"):
            n = Node(); v = n.setdefault("Entity", Node()).setdefault("VisualActor", Node()).setdefault("Actor", Node()); v.v = name[6:]
            return n
        if "|" in name:
            top, base = name.split("|", 1); base = copy.deepcopy(self.load(base)); self._over(top, base)
        else:
            root = self._xml(name); p = root.attrib.pop("parent", None)
            base = copy.deepcopy(self.load(p)) if p else Node(); _apply(base, root)
        self._c[name] = base
        return base

    def _xml(self, name):
        return etree.fromstring(self.vfs.read(self.path(self._find(name))), etree.XMLParser(remove_comments=True))

    def _over(self, name, node):
        """Lay filter or mixin `name` over `node`, its own parents first (mixin merc_inf builds on mercenary)."""
        root = self._xml(name); p = root.attrib.pop("parent", None)
        if p: self._over(p, node)
        _apply(node, root)
