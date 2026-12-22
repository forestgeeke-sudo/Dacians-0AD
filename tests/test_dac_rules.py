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
    assert {"dac_curved_iron", "dac_foreign_engineers"} <= set(at["forge"]) and "dac_foreign_engineers" not in at["arsenal"]
    assert "gather_lumbering_ironaxes" in at["storehouse"] and "siege_attack" in at["arsenal"] and "warship_arrow_attack" in at["dock"]                                        # the shared ones are still there
    assert set(words(ent(T, "units/dac/siege_oxybeles_packed"), "Identity/Requirements/Techs")) == {"phase_city"}


def test_woodland_hamlet(game):
    """extra building: housing and dropsite in one, also in neutral land; only civilians build it, it holds nobody and claims no land"""
    T = game[1]; h = ent(T, "structures/dac/woodland_hamlet"); g = h.get_v
    assert words(h, "BuildRestrictions/Territory") == ["own", "neutral"] and (g("BuildRestrictions/Distance/FromClass"), g("BuildRestrictions/Distance/MinDistance"), g("TerritoryDecay/Territory")) == ("Hamlet", "50", "enemy")
    assert (g("Population/Bonus"), g("ResourceDropsite/Types"), g("ResourceDropsite/Sharable"), words(h, "Identity/Requirements/Techs")) == ("5", "food wood", "false", ["phase_village"]) and {"Village", "Hamlet", "DropsiteWood"} <= classes(h)
    assert all(h.at(k) is None for k in ("GarrisonHolder", "TerritoryInfluence", "RallyPoint", "BuildingAI")); b = "structures/{civ}/woodland_hamlet"
    assert b in words(ent(T, "units/dac/support_civilian"), "Builder/Entities") and not any(b in words(ent(T, f"units/dac/infantry_{n}_b"), "Builder/Entities") for n in ("spearman", "swordsman", "javelineer", "archer"))


def test_draco_bearer_in_town_phase_and_at_the_ram(game):
    """trained from the town phase at the barracks; inside our own ram, after Foreign Engineers, +40% crush damage, once"""
    v, T = game; d, r = ent(T, "units/dac/champion_infantry_trumpeter"), ent(T, "units/dac/siege_ram"); a = json.loads(v.read("simulation/data/auras/units/dac_draco_ram.json"))
    assert words(d, "Identity/Requirements/Techs") == ["phase_town"] and "units/{civ}/champion_infantry_trumpeter" in words(ent(T, "structures/dac/barracks"), "Trainer/Entities")
    assert {"units/ram_garrison", "units/dac_draco", "units/dac_draco_ram"} <= set(words(d, "Auras")) and (a["type"], a["requiredTechnology"], a.get("stackable", False)) == ("garrison", "dac_foreign_engineers", False) and a["modifications"] == [{"value": "Attack/Melee/Damage/Crush", "multiply": 1.4}]
    assert any(_match(x, classes(r)) for x in a["affects"]) and not any(_match(x, classes(ent(T, "units/rome/siege_ram"))) for x in a["affects"]) and set(words(r, "GarrisonHolder/List")) & classes(d) and float(r.get_v("Attack/Melee/Damage/Crush")) > 0


def test_messenger(game):
    """one at a time, needs the technology, two pleas; the fires burn down by themselves, help only near them and cannot be captured, repaired or healed"""
    v, T = game; m = ent(T, "units/dac/messenger"); temple = ent(T, "structures/dac/temple")
    assert words(m, "Identity/Requirements/Techs") == ["dac_messenger"] and "units/{civ}/messenger" in words(temple, "Trainer/Entities") and "units/{civ}/support_healer_b" in words(temple, "Trainer/Entities") and "dac_messenger" in words(temple, "Researcher/Technologies")
    assert m.get_v("TrainingRestrictions/Category") == "Messenger" and ent(T, "special/players/dac").get_v("EntityLimits/Limits/Messenger") == "1" and m.at("Garrisonable") is None and "modifications" not in tech(v, "dac_messenger")
    for plea, seconds, who, not_who in (("Victory", 45, "infantry_spearman_b", "support_civilian"), ("Harvest", 90, "support_civilian", "champion_infantry_swordsman")):
        n = m.get_v(f"Upgrade/{plea}/Entity").replace("{civ}", "dac"); r = ent(T, n); g = r.get_v; assert float(m.get_v(f"Upgrade/{plea}/Time")) == 3 and str(seconds) in m.get_v(f"Upgrade/{plea}/Tooltip") and float(g("Health/Max")) / -float(g("Health/RegenRate")) == seconds and g("Health/Unhealable") == "true"
        assert g("Identity/Phenotype") and all(r.at(k) is None for k in ("Capturable", "Repairable", "TerritoryDecay", "RallyPoint"))      # without a phenotype the game cannot turn a person into it
        a = json.loads(v.read(f"simulation/data/auras/{g('Auras')}.json")); hit = lambda u: any(_match(x, classes(ent(T, "units/dac/" + u))) for x in a["affects"]); assert a["radius"] == 40 and hit(who) and not hit(not_who) and not a.get("stackable")


def test_a_unit_that_turns_into_a_building_counts_as_its_builder():
    from zeroad.validate import validate
    r = validate(ROOT / "mods/dacians"); assert not [w for w in r.get("warnings", r.get("warn", [])) if "rite_" in w]


def test_decebalus_only_attacks(game): assert [x for x in words(ent(game[1], "units/dac/hero_decebalus"), "Auras") if "decebalus" in x] == ["units/heroes/dac_hero_decebalus_1"]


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
