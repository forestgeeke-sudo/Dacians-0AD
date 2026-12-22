# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The Dacian economy and technologies as decided on 2026-12-21: where things are researched, who profits, and no research without effect."""
import json, pathlib, sys
import pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools"))
from zeroad.templates import Templates                                      # noqa: E402
from zeroad.validate import _match                                          # noqa: E402
from zeroad.vfs import VFS                                                  # noqa: E402


@pytest.fixture(scope="module")
def game(): v = VFS(["mod", "public", str(ROOT / "mods/dacians")]); return v, Templates(v)


def ent(T, n): return T.load(n)["Entity"]
def words(e, p): return (e.get_v(p) or "").split()
def classes(e): return {w for k in ("Classes", "VisibleClasses") for w in words(e, "Identity/" + k)}
def tech(v, n): return json.loads(v.read(f"simulation/data/technologies/{n}.json"))


def allowed(r):
    """False when the requirements exclude dac; other conditions count as met"""
    if not r: return True
    if "civ" in r: return r["civ"] == "dac"
    if "notciv" in r: return r["notciv"] != "dac"
    if "all" in r: return all(map(allowed, r["all"]))
    if "any" in r: return any(map(allowed, r["any"]))
    return True


def test_where_things_are_researched(game):
    T = game[1]; at = {n: words(ent(T, "structures/dac/" + n), "Researcher/Technologies") for n in ("storehouse", "civil_centre", "forge", "arsenal", "dock")}
    assert "dac_terraces" in at["storehouse"] and "dac_terraces" not in at["civil_centre"] and {"dac_curved_iron", "dac_foreign_engineers"} <= set(at["forge"]) and "dac_foreign_engineers" not in at["arsenal"]
    assert "gather_lumbering_ironaxes" in at["storehouse"] and "siege_attack" in at["arsenal"] and "warship_arrow_attack" in at["dock"]                                        # the shared ones are still there
    assert {"phase_city", "dac_foreign_engineers"} <= set(words(ent(T, "units/dac/siege_oxybeles_packed"), "Identity/Requirements/Techs"))


def test_tower_house_takes_wood_and_nothing_else(game):
    T = game[1]; t = ent(T, "structures/dac/defense_tower"); assert (t.get_v("ResourceDropsite/Types"), t.get_v("ResourceDropsite/Sharable"), t.get_v("Population/Bonus")) == ("wood", "false", "3") and "DropsiteWood" in classes(t)
    assert ent(T, "structures/dac/sentry_tower").at("ResourceDropsite") is None and ent(T, "structures/dac/wall_tower").at("ResourceDropsite") is None


def test_only_civilians_have_the_wood_bonus(game):
    v, T = game; a = tech(v, "civbonuses/dac_timber")["affects"]; has = lambda n: any(_match(g, classes(ent(T, "units/dac/" + n))) for g in a)
    assert has("support_civilian") and has("support_civilian_house") and not any(has(n) for n in ("infantry_spearman_b", "infantry_archer_e", "cavalry_javelineer_b", "support_healer_b"))


def test_relic_is_our_own(game):
    v, T = game; r = ent(T, "units/dac/catafalque"); assert words(r, "Auras") == ["units/catafalques/dac_catafalque"] and r.get_v("Capturable/CapturePoints") == "250" and "Relic" in classes(r)
    assert v.exists("simulation/data/auras/units/catafalques/dac_catafalque.json")


def test_no_technology_without_effect(game):
    """every technology a Dacian building offers must change something the Dacians can have"""
    v, T = game; names = [n for n in T.names() if n.startswith(("units/dac/", "structures/dac/", "gaia/fauna_"))]; all_ = [classes(ent(T, n)) for n in names]; dead, seen = [], 0
    for b in (n for n in names if n.startswith("structures/dac/")):
        for t in words(ent(T, b), "Researcher/Technologies"):
            t = t.replace("{civ}", "dac")
            if not v.exists(f"simulation/data/technologies/{t}.json"): continue
            d = tech(v, t); M = d.get("modifications") or []; seen += 1
            if M and allowed(d.get("requirements")) and not any(_match(g, c) for m in M for g in ([m["affects"]] if isinstance(m.get("affects"), str) else m.get("affects") or d.get("affects") or [""]) for c in all_): dead.append((b, t))
    assert seen > 40 and dead == []
