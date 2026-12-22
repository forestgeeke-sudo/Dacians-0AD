# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Blender models are written when they change, and only then."""
import subprocess
from conftest import blender, R
from zeroad.convert import find_blender
CODE = """import sys, pathlib; sys.path.insert(0, {tools!r}); import bpy; from keep import commit, describe, staging
out = pathlib.Path({out!r})
def make(size, culled):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.mesh.primitive_cube_add(size=size); m = bpy.data.materials.new("m"); m.use_nodes = True; m.use_backface_culling = culled; bpy.context.object.data.materials.append(m)
    new = staging(out); bpy.ops.wm.save_as_mainfile(filepath=str(new / "a.blend")); now = describe(); bpy.ops.export_scene.gltf(filepath=str(new / "a.glb"), export_format="GLB"); return commit(new, out, "a", now)
print("RESULT", make(1, True), make(1, True), make(2, True), make(2, True), make(2, False), make(2, False))
"""


@blender
def test_a_model_is_written_only_when_it_changes(tmp_path):
    f = tmp_path / "t.py"; f.write_text(CODE.format(tools=str(R / "tools/blender"), out=str(tmp_path / "models"))); p = subprocess.run([find_blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(f)], capture_output=True, text=True)
    assert "RESULT True False True False True False" in p.stdout, p.stdout[-1500:] + p.stderr[-1500:]; assert {x.name for x in tmp_path.iterdir()} == {"t.py", "models"}      # nothing left behind
