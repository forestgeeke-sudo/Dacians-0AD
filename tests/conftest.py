# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Shared by all test files: the repository root, the game's files, and the mark for tests that need Blender."""
import pathlib, sys
import pytest
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "tools"))
from zeroad.convert import find_blender                                             # noqa: E402
from zeroad.vfs import VFS                                                          # noqa: E402


def have_blender():
    try: return pathlib.Path(find_blender()).exists()
    except SystemExit: return False                                                 # find_blender stops the program when it finds nothing


blender = pytest.mark.skipif(not have_blender(), reason="no Blender")


@pytest.fixture(scope="session")
def vfs(): return VFS()


@pytest.fixture(scope="session")
def dac_vfs():
    """The game with the Dacian mod on top."""
    return VFS(["mod", "public", str(R / "mods/dacians")])
