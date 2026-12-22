# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Our numbers beside the shared parent and the same type elsewhere."""
import statistics
import pytest
from conftest import R
from zeroad import neighbours as N
from zeroad.templates import Templates
from zeroad.vfs import VFS


def test_house_against_all_fifteen(dac_vfs):
    r = N.compare(dac_vfs, "house"); q = {x["key"]: x for x in r["rows"]}["Health/Max"]; T = Templates(dac_vfs)
    v = [float(T.load(f"structures/{c}/house")["Entity"].get_v("Health/Max")) for c in r["peers"]]; assert len(v) == 15 and (q["min"], q["median"], q["max"]) == (min(v), statistics.median(v), max(v)) and q["parent"] == 800 and not q["mark"]


def test_peers(dac_vfs):
    P = lambda s: N.compare(dac_vfs, s)["peers"]; a = P("infantry_swordsman_e"); assert a and all(n.endswith("_e") for q in a.values() for n in q)                      # the same rank only
    assert len(P("hero_decebalus")) > 5 and len(P("champion_infantry_trumpeter")) == 1 and "dac" not in P("house")       # heroes have no namesake: the shared parent decides
    with pytest.raises(SystemExit, match="did you mean"): N.compare(dac_vfs, "hous")


def test_outliers_are_marked(tmp_path):
    f = tmp_path / "x/simulation/templates/structures/dac/house.xml"; f.parent.mkdir(parents=True); f.write_text((R / "mods/dacians/simulation/templates/structures/dac/house.xml").read_text().replace("</Entity>", "<Health><Max>5000</Max></Health><Cost><Resources><wood>10</wood></Resources></Cost></Entity>"))
    r = N.compare(VFS(["mod", "public", str(R / "mods/dacians"), str(tmp_path / "x")]), "structures/dac/house"); m = {x["key"]: x["mark"] for x in r["rows"]}
    assert m["Health/Max"] == "above all" and m["Cost/Resources/wood"] == m["Total cost"] == "below all" and m["Cost/BuildTime"] == ""
    assert "<< above all" in N.terminal(r); h = N.page([r]); assert ">above all<" in h and "http" not in h and "<script" not in h
