# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Bonuses that name a wrong class or statistic do nothing in the game and give no message, so the validator has to find them."""
import json, pathlib, shutil, sys
import pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools"))
from zeroad.validate import validate                                        # noqa: E402
TECH = "simulation/data/technologies/civbonuses/dac_walls.json"


@pytest.fixture
def mini(tmp_path):
    """the civilization's data with only its icons, so that checking takes about a second"""
    m = tmp_path / "dacians"; shutil.copytree(ROOT / "mods/dacians/simulation/data", m / "simulation/data"); shutil.copy(ROOT / "mods/dacians/mod.json", m)
    I = "art/textures/ui/session/portraits/technologies"; shutil.copytree(ROOT / "mods/dacians" / I, m / I); return m


def problems(m, change):
    f = m / TECH; d = json.loads(f.read_text(encoding="utf8")); change(d); f.write_text(json.dumps(d), encoding="utf8"); r = validate(m); return [e for e in r["errors"] + r["warnings"] if TECH in e]


@pytest.mark.parametrize("change, message", [
    (lambda d: None, None),
    (lambda d: d.update(affects=["DefenseTower"]), "has the class DefenseTower"),
    (lambda d: d["modifications"][0].update(value="Health/Maximum"), "has the statistic Health/Maximum"),
    (lambda d: d.update(icon="no_such_icon.png"), "no_such_icon.png missing"),
    (lambda d: d.update(requirements={"all": [{"tech": "phase_nowhere"}, {"civ": "dac"}]}), "unknown technology phase_nowhere")])
def test_bonus_mistakes_are_reported(mini, change, message):
    p = problems(mini, change); assert p == [] if message is None else any(message in x for x in p), p
