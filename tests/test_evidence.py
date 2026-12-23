# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Every original asset says what it rests on, and cites only what the two source documents hold."""
import json, re
from conftest import R
from zeroad import evidence as V
from zeroad.people import TABLE
DOCS = "".join((R / "docs" / f).read_text(encoding="utf8") for f in ("HISTORICAL_SOURCES.md", "ART_DIRECTION.md"))


def covered(p):
    """is page p inside a page or range that the documents name?"""
    return any(int(a) <= p <= int(b or a) for a, b in re.findall(r"\b(1[3-9]\d|2[0-3]\d)(?:-(\d{3}))?\b", DOCS))


def test_every_asset_has_evidence(): assert V.problems() == []


def test_an_asset_without_evidence_is_reported(tmp_path):
    d = json.loads(V.SET.read_text(encoding="utf8")); d["assets"][0]["sources"] = []; d["assets"][1]["sources"] = ["hearsay"]; f = tmp_path / "set.json"; f.write_text(json.dumps(d)); P = V.problems([f, TABLE])
    assert any("house has no sources" in p for p in P) and any("'hearsay'" in p for p in P)


def test_nothing_is_cited_that_the_documents_do_not_have():
    for k, e in V.load()[1].items():
        for p in V.pages(e["cite"]): assert covered(p), (k, p)
        for w in re.findall(r"\b\d+\.\d+(?:\.\d+)?\b", e["cite"]): assert w in DOCS, (k, w)
        for w in ("Dio", "Strabo", "Jordanes", "Ammianus", "Fronto", "Column"): assert w not in e["cite"] or w in DOCS
        for w in re.findall(r"\d+(?:\.\d+)?", e["says"]): assert w in DOCS, (k, w)              # sizes and counts too


def test_what_a_person_carries_is_accounted_for():
    T = json.loads(TABLE.read_text(encoding="utf8")); need = dict(sica="sica", falx="falx", draco="draco", helmet="helmet", oval_shield="shield", noble_shield="shield", oval_shield_rider="shield", noble_shield_rider="shield", bow="bow", spear="spear", javelin="spear", headscarf="women")
    for r in T["people"]:
        w = {*r["wears"], *(k for g in r.get("either", []) for k in g)}; assert {need[k] for k in w if k in need} <= set(r["sources"]), r["name"]
        assert "scales" in r["sources"] or not any("scales" in c for c in r["cloth"]), r["name"]


def test_the_document_is_current(): assert V.DOC.read_text(encoding="utf8") == V.markdown()


def test_two_manifests_cannot_silently_replace_each_others_evidence(tmp_path):
    duplicate = tmp_path / "units.json"
    duplicate.write_text(json.dumps({"evidence": {"messenger_rite": {"ours": "clobbered"}}}), encoding="utf8")
    assert V.problems([V.SET, duplicate]) == ["duplicate evidence entry 'messenger_rite'"]


def test_messenger_and_rites_keep_their_interpretations():
    assets, evidence = V.load()
    refs = {name: sources for _, name, _, sources in assets}
    assert "messenger" in refs["messenger"]
    assert all("messenger_rite" in refs[rite] for rite in ("rite_victory", "rite_harvest"))
    assert refs["messenger"] != refs["rite_victory"]
    assert evidence["messenger"]["ours"] != evidence["messenger_rite"]["ours"]
