# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The Dacian economy and technologies as decided on 2026-12-21: where things are researched, who profits, and no research without effect."""
import json, pathlib, sys
import numpy as np
import pytest
from lxml import etree
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools"))
from zeroad.pmd import read_psa                                             # noqa: E402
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
        # the circle on the ground: shown while he pleads and while the fire burns, as wide as the aura; the plea has its own sound and one round of the animation outlasts it
        k = plea.lower(); var = m.get_v(f"Upgrade/{plea}/Variant"); assert var == f"rite_{k}" and m.get_v(f"Sound/SoundGroups/{var}") == f"interface/dacian/plea_{k}.xml" and g("Sound/SoundGroups/upgraded") == f"interface/dacian/lit_{k}.xml" and g("Sound/SoundGroups/death") == "interface/dacian/fire_out.xml"
        ring = f"props/structures/decals/dac_rite_ring_{k}.xml"; x = etree.fromstring(v.read(f"art/variants/biped/dac_{var}.xml")); an = x.find("animations/animation"); assert x.get("name") == an.get("name") == var and float(an.get("event")) < .1
        psa = read_psa(v.read(v.mesh(an.get("file"), "psa", "art/animation/"))); assert len(psa.keys) * psa.frame_time / 1000 / (float(an.get("speed")) / 100) > 3.2
        for part in (x, etree.fromstring(v.read("art/actors/" + g("VisualActor/Actor")))): p = part.find(f".//prop[@actor='{ring}']"); assert p.get("attachpoint") == "root" and p.get("selectable") == "false"
        dec = etree.fromstring(v.read("art/actors/" + ring)).find(".//decal"); im = Image.open(ROOT / f"mods/dacians/art/textures/skins/structural/dac/rite_ring_{k}.png"); al = np.asarray(im)[im.height // 2, :, 3]; solid = np.flatnonzero(al > 230)
        assert abs((im.width / 2 - solid[0]) / im.width * float(dec.get("width")) - a["radius"]) < 2.5 and np.asarray(im)[im.height // 2, im.width // 2, 3] == 0      # line at the edge, middle clear
    wears = etree.fromstring(v.read("art/actors/" + m.get_v("VisualActor/Actor"))).xpath("//prop/@actor"); assert {"props/units/helmets/dac_bear_hood.xml", "props/units/weapons/dac_torch.xml", "props/units/standards/dac_sun_staff.xml"} <= set(wears)


def test_building_icons_are_the_shared_ones(game):
    """all civilizations show the same icon for the same building, so players find it at once; only what nobody else has gets its own"""
    v, T = game; names = {n for n in T.names() if n.startswith("structures/")}; icon = lambda n: ent(T, n).get_v("Identity/Icon"); own = set()
    for n in sorted(x for x in names if x.startswith("structures/dac/")):
        others = {icon(n.replace("/dac/", f"/{c}/")) for c in ("gaul", "rome", "athen", "pers") if n.replace("/dac/", f"/{c}/") in names}
        if others: assert {icon(n)} == others, n
        else: own.add(n.split("/")[-1]); assert icon(n).startswith("structures/dac/")
    assert own == {"woodland_hamlet", "rite_victory", "rite_harvest"} == {p.stem for p in (ROOT / "mods/dacians/art/textures/ui/session/portraits/structures/dac").glob("*.png")}


def test_draco_bearer_needs_the_town_and_not_the_champion_technology(game):
    v, T = game; assert words(ent(T, "units/dac/champion_infantry_trumpeter"), "Identity/Requirements/Techs") == ["phase_town"]
    assert all("units/{civ}/champion_infantry_trumpeter" in words(ent(T, "structures/dac/" + b), "Trainer/Entities") for b in ("barracks", "fortress"))
    assert all(words(ent(T, "units/dac/champion_infantry_" + u), "Identity/Requirements/Techs") == ["unlock_champion_infantry"] for u in ("swordsman", "spearman"))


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


def test_mercenaries_are_read_as_the_engine_reads_them():
    """units/cart/..._gaul_b is `merc_inf|template...`, and merc_inf itself has the parent `mercenary` (TemplateLoader.cpp)."""
    e = Templates(VFS(["mod", "public", "mods/dacians"])).load("units/cart/infantry_swordsman_gaul_b")["Entity"]
    assert "Mercenary" in (e.get_v("Identity/Classes") or "") + " " + (e.get_v("Identity/VisibleClasses") or "")
    assert float(e.get_v("Cost/BuildTime")) == 7 and float(e.get_v("Cost/Resources/food") or 0) == 0 and float(e.get_v("Cost/Resources/metal")) == 60


def test_the_special_things_arrive_in_the_town_phase_without_a_surcharge(game):
    """Balance review of 2026-12-22: what makes the civilization special must be reachable before the first battle."""
    v, T = game; tech = lambda n: json.loads(v.read(f"simulation/data/technologies/{n}.json"))
    iron, melee = tech("dac_curved_iron"), tech("soldier_attack_melee_01")
    assert iron["cost"] == melee["cost"] and {"tech": "phase_town"} in iron["requirements"]["all"]
    ours, plain = ent(T, "structures/dac/forge"), ent(T, "template_structure_military_forge")
    for k in ("Cost/BuildTime", "Cost/Resources/wood", "Cost/Resources/stone"): assert ours.get_v(k) == plain.get_v(k), k
    assert all(m.get("multiply", 1) >= 1 and m["value"] != "Cost/BuildTime" for m in tech("civbonuses/dac_mountain_kingdom")["modifications"])


def test_the_strongest_blow_of_a_falx_stays_within_bounds(game):
    """Curved Iron, a draco and Decebalus together; Iberian swordsmen reach 1.44 beside their monument."""
    v, _ = game; f = lambda p: next(m["multiply"] for m in json.loads(v.read(f"simulation/data/{p}.json"))["modifications"] if m["value"] == "Attack/Melee/Damage/Hack")
    assert f("technologies/dac_curved_iron") * f("auras/units/dac_draco") * f("auras/units/heroes/dac_hero_decebalus_1") < 1.46
