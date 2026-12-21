# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""How much do civilizations differ? Compares every trainable unit and building with the shared template it derives from."""
from __future__ import annotations
import json
from lxml import etree
from .templates import Templates
SKIP = ("Identity", "VisualActor", "Sound", "Promotion", "Footprint", "Obstruction", "StatusBars", "Minimap", "Builder", "Selectable", "BuildRestrictions", "FormationAttack", "Decay", "Health/SpawnEntityOnDeath", "Trainer", "Researcher")


def flat(n, p=""):
    out = {}
    for k, c in n.items():
        if k.startswith("@"): continue
        q = f"{p}/{k}" if p else k
        if any(q == s or q.startswith(s + "/") for s in SKIP): continue
        if c.v != "" : out[q] = c.v
        out.update(flat(c, q))
    return out


def base_of(T, n):
    """first shared template_* ancestor"""
    while not n.split("|")[-1].startswith("template_"):
        r = etree.fromstring(T.vfs.read(T.path(T._find(n)))); n = r.get("parent")
        if n is None: return None
    return n


def compare(vfs, prefix="units/"):
    T = Templates(vfs); civs = {}
    for f in vfs.list("simulation/data/civs/", ".json"):
        d = json.loads(vfs.read(f)); civs[d["Code"]] = d
    rows = []
    for n in T.names():
        p = n.split("/")
        if not n.startswith(prefix) or len(p) != 3 or p[1] not in civs: continue
        try: b = base_of(T, n); a, c = flat(T.load(n)["Entity"]), flat(T.load(b)["Entity"])
        except Exception as e: continue
        diff = {k: (c.get(k), a.get(k)) for k in sorted({*a, *c}) if a.get(k) != c.get(k)}; rows.append(dict(name=n, civ=p[1], unit=p[2], base=b, diff=diff))
    return civs, rows, T
