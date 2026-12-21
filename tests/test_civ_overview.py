# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""What the game's Civilization Overview shows for the Dacians: enough of it, reachable, and true to the data."""
import json, pathlib, re, sys
from types import SimpleNamespace as NS
import pytest
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "tools"))
from zeroad import cli                                                      # noqa: E402
from zeroad.templates import Templates                                      # noqa: E402
M = R / "mods/dacians"; DATA = M / "simulation/data"


@pytest.fixture(scope="module")
def T():
    try: v = cli._vfs(NS(mods=[str(M)])); return Templates(v)
    except Exception as e: pytest.skip(f"needs the game's files: {e}")


def names(kind): return [f"{kind}/dac/{p.stem}" for p in sorted((M / f"simulation/templates/{kind}/dac").glob("*.xml"))]
def words(e, path): return (e.get_v(path) or "").split()


def test_every_unique_technology_can_be_researched(T):
    offered = {t for n in names("structures") for t in words(T.load(n)["Entity"], "Researcher/Technologies")}
    unique = {p.stem for p in (DATA / "technologies").glob("dac_*.json")}
    assert 6 <= len(unique) <= 8 and unique <= offered, unique - offered


def test_specific_structures_are_listed_and_described(T):
    seen = [n for n in names("structures") if "CivSpecific" in words(T.load(n)["Entity"], "Identity/Classes")]
    assert len(seen) >= 4 and all(T.load(n)["Entity"].get_v("Identity/Tooltip") for n in seen), seen


def test_hero_descriptions_match_their_auras(T):
    """Each figure in a hero's description must be a real aura figure or radius, and each aura figure must be described."""
    heroes = [n for n in names("units") if "/hero_" in n]; assert len(heroes) == 4
    trained = words(T.load("structures/dac/fortress")["Entity"], "Trainer/Entities"); assert all("units/{civ}/" + h.split("/")[-1] in trained for h in heroes)
    for h in heroes:
        e = T.load(h)["Entity"]; tip = e.get_v("Identity/Tooltip").split("Counters")[0]; real = set()
        for a in words(e, "Auras"):
            if "dac_" not in a: continue
            d = json.loads((DATA / f"auras/{a}.json").read_text())
            if d["type"] == "range": real.add(f"{d['radius']} meters")
            for m in d["modifications"]: real.add(f"{round((m['multiply'] - 1) * 100):+d}%".replace("-", "−") if "multiply" in m else f"+{m['add']:g}")
        told = set(re.findall(r"\d+ meters|[+−][\d.]+%?", tip)); told = {t.rstrip(".") for t in told}
        assert told == real, (h, told, real)


def test_required_technology_of_auras_exists():
    for p in (DATA / "auras").rglob("*.json"):
        t = json.loads(p.read_text()).get("requiredTechnology"); assert not t or (DATA / f"technologies/{t}.json").exists(), p
