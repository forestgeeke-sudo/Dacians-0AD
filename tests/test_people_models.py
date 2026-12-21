# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The people models are plain Python geometry until Blender saves them, so their facing can be tested without Blender."""
import pathlib, sys, types
import pytest
SRC = pathlib.Path(__file__).resolve().parents[1] / "assets/dacian_infantry/build.py"


def load(monkeypatch, change=lambda s: s):
    monkeypatch.setitem(sys.modules, "bpy", types.ModuleType("bpy")); monkeypatch.setattr(sys, "argv", ["build.py", "--"])
    g = {"__file__": str(SRC), "__name__": "build_people"}; exec(compile(change(SRC.read_text(encoding="utf8")), str(SRC), "exec"), g); return g


def test_no_part_is_inside_out(monkeypatch):
    g = load(monkeypatch); assert len(g["ALL"]) == 11
    assert {n: b for n, f in g["ALL"].items() if (b := g["inside_out"](f()))} == {}


def test_check_finds_the_flipped_shield(monkeypatch):
    """the shield once showed its back to the enemy: Blender looked right, the game did not"""
    good, bad = "q = q[::-1] if front else q", "q = q if front else q[::-1]"
    def flip(s): assert s.count(good) == 2; return s.replace(good, bad)
    g = load(monkeypatch, flip); assert g["inside_out"](g["ALL"]["dac_shield_oval"]())
