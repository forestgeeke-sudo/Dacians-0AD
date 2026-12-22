# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The table assets/dacian_infantry/units.json: it alone decides who wears what, and `zeroad actors list` tells how often."""
import json, subprocess, sys
import pytest
from conftest import R
from zeroad.actor import Actors
from zeroad.people import TABLE, combinations, draws, listing
MOD, T = R / "mods/dacians", json.loads(TABLE.read_text(encoding="utf8"))


def test_the_table_gives_the_actors_in_the_mod_byte_for_byte(tmp_path):
    subprocess.run([sys.executable, str(TABLE.with_name("build_actors.py")), str(tmp_path)], check=True); made = [p.relative_to(tmp_path) for p in tmp_path.rglob("*.xml")]
    assert [str(p) for p in made if (tmp_path / p).read_bytes() != (MOD / p).read_bytes()] == []
    have = {p.name for p in (MOD / "art/actors/units/dacians").glob("*.xml")}; table = {r["name"] + ".xml" for r in T["people"] + T["mounts"]}; hand = {r["name"] + ".xml" for r in T["by_hand"]}; boats = {a["actor"].rsplit("/", 1)[-1] for a in json.loads((R / "assets/dacian_set/set.json").read_text(encoding="utf8"))["assets"] if a.get("actor", "").startswith("units/dacians/")}
    assert have == table | hand | boats and len(have) == len(table) + len(hand) + len(boats) and len(made) == len(table) + len(T["heads"]) + 2                  # each actor has exactly one place where it is made


def test_every_name_in_a_row_is_defined():
    for r in T["people"]: assert set(r["wears"]) <= set(T["parts"]) and set(r["cloth"]) <= set(T["cloths"]) and all(n in T["parts"] or n == "bareheaded" for c in r.get("either", []) for n in c), r["name"]
    for r in T["mounts"]: assert r["rider"] in {p["name"] for p in T["people"]} and set(r["tack"]) <= set(T["parts"])
    for r in T["heads"]: assert set(r["faces"]) <= set(T["faces"]) and set(r["hair"]) <= set(T["hair"])


def test_chances(dac_vfs):
    D = draws(Actors(dac_vfs), "units/dacians/infantry_falxman_c.xml"); own = [g for a, g in D if a.endswith("falxman_c.xml")]; c = {k: p for p, k in combinations(own)}
    assert c[("undyed-tunic", "bareheaded")] == pytest.approx(.6 * .6) and c[("walnut-tunic", "helmet")] == pytest.approx(.4 * .4) and len(c) == 4      # 3 of 5 each, independent
    for r in T["people"] + T["mounts"]: assert sum(p for p, _ in combinations([g for _, g in draws(Actors(dac_vfs), f"units/dacians/{r['name']}.xml")])) == pytest.approx(1)
    s = listing(dac_vfs, ["falxman"]); assert " 36.0%  undyed-tunic + bareheaded" in s and "dac_head   36 combinations" in s
