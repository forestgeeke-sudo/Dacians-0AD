# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Keep entity IDs across regenerations of a procedural showcase."""

from math import isfinite

from .scenario import _num


HEADER = "# uid\ttemplate\tplayer\tx\tz"


def placement_key(template, player, x, z):
    if not template or any(character in template for character in "\t\r\n") or not isfinite(x) or not isfinite(z):
        raise ValueError(f"invalid placement {template!r} at ({x}, {z})")
    return template, str(player), _num(x), _num(z)


class EntityIds:
    def __init__(self, path):
        self.path = path
        self.ids = {}
        self.text = path.read_text(encoding="utf8")
        header, *rows = self.text.splitlines()
        if header != HEADER:
            raise ValueError(f"unexpected showcase ID header in {path}")
        numbers = set()
        for row in rows:
            number, template, player, x, z = row.split("\t")
            uid = int(number)
            key = placement_key(template, int(player), float(x), float(z))
            if uid < 11 or uid >= 2**31 or key in self.ids or uid in numbers:
                raise ValueError(f"invalid or repeated showcase ID {uid} for {key} in {path}")
            self.ids[key] = uid
            numbers.add(uid)

    def assign(self, placements):
        """Use the recorded ID for a placement and allocate fresh IDs in stable order."""
        keys = [placement_key(template, player, x, z) for template, player, x, z, _ in placements]
        distinct = set(keys)
        if len(keys) != len(distinct):
            raise ValueError("showcase contains two copies of the same template for one player at the same point")
        next_uid = max(self.ids.values(), default=10) + 1
        unknown = sorted(distinct - self.ids.keys())
        if unknown and next_uid + len(unknown) > 2**31:
            raise ValueError("showcase ran out of entity IDs")
        self.ids.update((key, uid) for uid, key in enumerate(unknown, start=next_uid))
        return [self.ids[key] for key in keys]

    def save(self):
        """Keep retired IDs in the registry so they cannot be reassigned to another placement."""
        rows = [HEADER]
        for key, uid in sorted(self.ids.items(), key=lambda pair: pair[1]):
            rows.append("\t".join((str(uid), *key)))
        text = "\n".join(rows) + "\n"
        if text != self.text:
            self.path.write_text(text, encoding="utf8")
            self.text = text
