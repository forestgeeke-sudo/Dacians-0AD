# SPDX-License-Identifier: GPL-2.0-or-later
"""Derive a building site from a building's own structural parts: footings, standing frame and first wall courses.

The game shows the site while the finished building rises through it. It runs in a staged copy of the Dacians repository:

    blender -b --factory-startup --python-exit-code 1 -P assets/dacian_set/building_site.py -- house_a

It writes models/<name>_site.blend and .glb. The kit methods that a building calls say what each face
belongs to, so the building's source needs no extra markup.
"""
import functools
import json
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[2] / "tools")]
import buildings as B  # noqa: E402
import kit  # noqa: E402
from zeroad.solid import solid_box  # noqa: E402

FOOTING = {"ring", "curb", "flat", "stairs", "masonry"}
FRAME = {"post", "column", "lacing"}
WALLS = {"logwall", "masonry", "ring"}
STORED = {"logpile", "fence"}
BUILD = dict(
    house_a_site="house_a", house_b_site="house_b", woodland_hamlet_site="woodland_hamlet", barracks_site="barracks",
    sentry_tower_site="sentry_tower", defense_tower_site="defense_tower", temple_site="temple",
)


NARROWER = .99      # the walls of the rising building cover those of the site; in one plane they would flicker


def middle(K):
    """The point of a finished building that the batch puts on the entity's position."""
    triangles = [[K.verts[face[0]], K.verts[a], K.verts[b]] for face in K.faces for a, b in zip(face[1:], face[2:])]
    box = solid_box(np.array([[tuple(corner) for corner in triangle] for triangle in triangles]))
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2) if box else (0, 0)


def uncentred():
    """Models that the batch leaves where they are."""
    assets = json.loads((pathlib.Path(__file__).resolve().parent / "set.json").read_text(encoding="utf8"))["assets"]
    return {mesh for asset in assets if asset.get("no_center") and asset.get("template") for mesh in asset["meshes"]}


class Tagged(kit.Kit):
    """A kit that remembers for each face which nested calls made it."""

    def __init__(self, seed):
        super().__init__(seed)
        self.calls, self.tags = [], []

    def label(self):
        """Give the faces made since the last call or return to the call that is running."""
        self.tags += [tuple(self.calls)] * (len(self.faces) - len(self.tags))

    def __getattribute__(self, name):
        value = super().__getattribute__(name)
        if name.startswith("_") or name not in PARTS:
            return value

        @functools.wraps(value)
        def tagged(*args, **options):
            self.label()
            self.calls.append(name)
            try:
                return value(*args, **options)
            finally:
                self.label()
                self.calls.pop()
        return tagged


PARTS = {name for name, value in vars(kit.Kit).items() if callable(value) and not name.startswith("_")
         and name not in ("face", "row", "cell", "prop", "weather", "tris", "bquad", "cquad", "bquad_ring")}


def pieces(K, tags, wanted):
    """The faces of each single timber. Neighbouring timbers share no points."""
    found, points = [], set()
    for i, tag in enumerate(tags):
        if tag and wanted(tag):
            face = {tuple(round(c, 3) for c in K.verts[v]) for v in K.faces[i]}
            if not found or found[-1][-1] != i - 1 or not face & points:
                found.append([])
                points = set()
            found[-1].append(i)
            points |= face
    return found


def carried(beam, posts, reach=.75):
    """Whether a level beam rests on posts near both of its ends."""
    if max(p[2] for p in beam) - min(p[2] for p in beam) > .6:
        return False
    axis = max((0, 1), key=lambda k: max(p[k] for p in beam) - min(p[k] for p in beam))
    low, under = min(p[2] for p in beam), []
    for end in (min(beam, key=lambda p: p[axis]), max(beam, key=lambda p: p[axis])):
        under.append(any(abs(p[0] - end[0]) < reach and abs(p[1] - end[1]) < reach and abs(p[2] - low) < reach for p in posts))
    return all(under)


def site(K, courses=.3):
    """Reduce a finished building to its site. `courses` is the share of the wall height that already stands."""
    heights = [[K.verts[i][2] for i in face] for face in K.faces]
    K.label()
    tags = K.tags
    walls = [max(z) for z, tag in zip(heights, tags) if tag and set(tag) & ({"logwall", "daubwall"} | FRAME)]
    top = max(walls, default=max(map(max, heights)))
    # The platform of a tower is a floor too, but not the one that the building stands on.
    floor = max((max(z) for z, tag in zip(heights, tags) if tag and tag[0] in ("curb", "flat") and max(z) <= top / 3), default=0.0)
    line = floor + courses * (top - floor)

    def keep(z, tag):
        if not tag:
            return max(z) <= floor + .05
        if tag[0] in STORED or (tag[0] in FOOTING and max(z) <= floor + .05):
            return True
        if set(tag) & FRAME:
            return False                          # decided below, one post at a time
        if set(tag) & WALLS:
            return max(z) <= line
        return tag[0] == "box" and max(z) <= floor + .6

    kept = [i for i, (z, tag) in enumerate(zip(heights, tags)) if keep(z, tag)]
    def corners(faces):
        return [K.verts[v] for i in faces for v in K.faces[i]]

    # A post of an upper storey has nothing to stand on yet.
    standing = [post for post in pieces(K, tags, lambda tag: set(tag) & FRAME) if min(p[2] for p in corners(post)) <= line + .3]
    kept += [i for post in standing for i in post]
    posts = [p for post in standing for p in corners(post)]
    kept += [i for beam in pieces(K, tags, lambda tag: tag[0] == "beam") if carried(corners(beam), posts) for i in beam]
    kept.sort()
    # The kit gives walls one side, since nobody sees the inside of a finished building. A site is open.
    # A floor hides the inner side of the footing below it.
    floored = any(tags[i] and tags[i][0] == "flat" for i in kept)
    open_walls = [i for i in kept if tags[i] and tags[i][0] in ({"logwall"} if floored else WALLS)]
    used = {old: new for new, old in enumerate(sorted({v for i in kept for v in K.faces[i]}))}
    K.verts = [K.verts[old] for old in used]
    K.faces, K.uvs, K.smooth = ([rows[i] for i in kept] for rows in (K.faces, K.uvs, K.smooth))
    K.faces = [type(face)(used[v] for v in face) for face in K.faces]
    places = {old: place for place, old in enumerate(kept)}
    for i in open_walls:
        face, uv = K.faces[places[i]], K.uvs[places[i]]
        first, points = len(K.verts), [K.verts[v] for v in reversed(face)]
        inward = sum(((points[k] - points[0]).cross(points[k + 1] - points[0]) for k in range(1, len(points) - 1)), 0 * points[0])
        if inward.length:
            inward = inward * (.12 / inward.length)     # a gap, or the two sides shade each other black
        K.verts += [point + inward for point in points]
        K.faces.append(list(range(first, first + len(face))))
        K.uvs.append(list(reversed(uv)))
        K.smooth.append(K.smooth[places[i]])
    K.props = {}
    return K


def main():
    B.HERE = B.neutral(B.HERE)
    for name in sys.argv[sys.argv.index("--") + 1:]:
        seed, build = B.BUILD[BUILD[name]]
        K = Tagged(seed)
        build(K)
        whole = K.tris()
        x, y = (0, 0) if BUILD[name] in uncentred() else middle(K)
        site(K)
        for v in K.verts:
            v.x, v.y = (v.x - x) * NARROWER, (v.y - y) * NARROWER
        B.export(name, K, B.HERE / "models")
        print("SITE", name, "triangles", K.tris(), "of", whole, "moved", round(-x, 3), round(-y, 3), flush=True)


if __name__ == "__main__":
    main()
