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
    g = load(monkeypatch); assert len(g["ALL"]) == 12
    assert {n: b for n, f in g["ALL"].items() if (b := g["inside_out"](f()))} == {}


def test_check_finds_the_flipped_shield(monkeypatch):
    """the shield once showed its back to the enemy: Blender looked right, the game did not"""
    good, bad = "q = q[::-1] if front else q", "q = q if front else q[::-1]"
    def flip(s): assert s.count(good) == 2; return s.replace(good, bad)
    g = load(monkeypatch, flip); assert g["inside_out"](g["ALL"]["dac_shield_oval"]())


def test_blender_files_hold_no_personal_path():
    """Blender stores the home folder and the save path; build with examples/build_dacian_set.sh, which gives it neutral ones"""
    import re, shutil, subprocess
    root = SRC.parents[2]; files = subprocess.run(["git", "ls-files", "*.blend"], cwd=root, capture_output=True, text=True).stdout.split(); assert files; bad = []
    for f in files:
        d = (root / f).read_bytes()
        if d[:4] == b"\x28\xb5\x2f\xfd":
            if not shutil.which("zstd"): pytest.skip("zstd not installed")
            d = subprocess.run(["zstd", "-dc"], input=d, capture_output=True).stdout
        if m := re.search(rb"/(?:home|Users)/\w+", d): bad.append((f, m[0]))
    assert bad == []
