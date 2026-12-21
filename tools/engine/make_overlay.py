# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Test-only overlay mod: shows MAP (path without extension) as Atlas's start-up map, with a chosen camera. Atlas has no option to
open a map from the command line and always loads maps/scenarios/_default.   make_overlay.py MAP OUT_MOD X Z"""
import argparse, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from zeroad import pmp
a = argparse.ArgumentParser(); a.add_argument("map"); a.add_argument("out"); a.add_argument("x", type=float); a.add_argument("z", type=float); o = a.parse_args()
m = pathlib.Path(o.map); d = pathlib.Path(o.out) / "maps/scenarios"; d.mkdir(parents=True, exist_ok=True); shutil.copy(str(m) + ".pmp", d / "_default.pmp")
import json; from zeroad.scenario import Scenario                              # noqa: E402
# The engine aims the start camera at player 1's StartingCamera setting, else at a civic centre; the map's <Camera> is overridden. Pitch and
# distance are fixed at load, so zoom afterwards with atlas_session.py zoom:N.
h = float(pmp.read_pmp((d / "_default.pmp").read_bytes()).sample(o.x, o.z)); s = Scenario(pathlib.Path(str(m) + ".xml").read_bytes()); st = s.settings()
for pl in st["PlayerData"]:
    if pl is not None: pl["StartingCamera"] = dict(Position=dict(x=o.x, y=h, z=o.z), Rotation=dict(x=35, y=0, z=0))
s.set_settings(st); (d / "_default.xml").write_bytes(s.to_bytes()); (pathlib.Path(o.out) / "mod.json").write_text('{"name":"view","version":"0.0.1","label":"view","url":"","description":"test overlay","dependencies":[]}')
