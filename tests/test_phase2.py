# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Phase 2 tools: batch conversion, skinning, stand-ins, texture-range check, balance comparison, export of skinned actors, and the Dacian mod itself."""
import json, shutil
import numpy as np, pytest
from lxml import etree
from conftest import R, blender
from zeroad import batch as B, dae, engine, pmd
from zeroad.actor import Actors
from zeroad.balance import SKIP, compare
from zeroad.civ import MARK, scaffold
from zeroad.convert import dump
from zeroad.glb import ActorExporter, read_glb
from zeroad.skin import rig_dae, skin
from zeroad.validate import validate

SET, INF, MOD = R / "assets/dacian_set", R / "assets/dacian_infantry", R / "mods/dacians"
RIG = INF / "rig/m_armor_pants_tunic_long.dae"


def canon(b):
    """Comparable XML: no indentation, and props in a fixed order (batch.py lists the ones a ruin loses in no fixed order)."""
    x = etree.fromstring(b, etree.XMLParser(remove_blank_text=True))
    for p in x.iter("props"): p[:] = sorted(p, key=lambda e: sorted(e.items()))
    return etree.tostring(x, method="c14n")


actor_path = lambda D, a: MOD / "art/actors" / a.get("actor", f"{D['actor_dir']}/{a['name']}.xml")


# ---------- the mod ----------
def test_dacian_mod_has_no_errors(): r = validate(MOD); assert r["errors"] == []


@pytest.fixture
def mini(tmp_path):
    """Smallest mod that has a building: the Dacian house, small enough to break and validate again quickly."""
    m = tmp_path / "mini"
    for f in ("mod.json", "simulation/data/civs/dac.json", "simulation/templates/structures/dac/house.xml", "art/actors/structures/dacians/house.xml", "art/textures/ui/session/portraits/structures/dac/house.png", *(f"art/textures/skins/structural/dac/dac_trim{s}.png" for s in ("", "_norm", "_spec")), *(f"art/meshes/structural/dac/house_{x}.dae" for x in "ab"), *(f"art/textures/skins/structural/dac/ao/house_{x}.png" for x in "ab")):
        (m / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(MOD / f, m / f)
    shutil.copytree(MOD / "audio", m / "audio"); return m


def test_validator_finds_a_missing_texture(mini):
    assert validate(mini)["errors"] == []; (mini / "art/textures/skins/structural/dac/ao/house_a.png").unlink(); assert any("ao/house_a" in e for e in validate(mini)["errors"])


def quad(u):
    """Upright 2 x 3 m rectangle whose texture runs from 0 to u."""
    q = np.array([[0, 0, 0], [2, 0, 0], [2, 0, 3], [0, 0, 0], [2, 0, 3], [0, 0, 3]], "f4"); uv = np.stack([q[:, [0, 2]] / [2, 3]] * 2, 1).astype("f4"); uv[:, 0] *= u
    return dict(pos=q, normal=np.tile(np.array([[0, -1, 0]], "f4"), (6, 1)), uv=uv, prop_names=np.array(["prop-smoke"]), prop_mats=np.eye(4)[None])


@pytest.mark.parametrize("u,ok", [(1.0, True), (1.005, True), (1.5, False), (2.67, False), (-.5, False)])
def test_texture_range_check(mini, u, ok):
    """The engine clamps model textures at 0..1, so a repeating texture coordinate must be an error, not a warning."""
    for x in "ab": (mini / f"art/meshes/structural/dac/house_{x}.dae").write_bytes(dae.write_dae(quad(u), "quad"))
    e = validate(mini)["errors"]; assert (e == []) if ok else (len(e) == 1 and "clamps model textures" in e[0])


# ---------- batch ----------
def test_batch_fill_writes_nested_xml():
    x = B.fill(etree.Element("E"), {"A": {"@w": 2, "#": "t"}, "B": None, "C": ["p", "q"], "D": 3}); assert etree.tostring(x) == b'<E><A w="2">t</A><B disable=""/><C datatype="tokens">p q</C><D>3</D></E>'
    B.fill(x, {"D": 4}); assert x.findtext("D") == "4" and len(x) == 4                                 # an existing tag is changed, not repeated


def test_batch_picks_shipped_construction_stages(vfs):
    for w, d in ((3, 3), (12, 8), (30, 28)):
        f, r = B.pick(vfs, "foundation", w, d), B.pick(vfs, "rubble", w, d); assert vfs.exists("art/actors/" + f) and r.startswith("decay|") and vfs.exists(f"simulation/templates/{r[6:]}.xml")


def test_generated_actors_match_the_manifest():
    """Nobody has edited a generated building actor by hand: the manifest still produces every one of them."""
    D = json.loads((SET / "set.json").read_text()); tex = {k: f"{D['group']}/dac_trim{s}.png" for k, s in (("baseTex", ""), ("normTex", "_norm"), ("specTex", "_spec"))}
    for a in D["assets"]:
        pts = [{n.get("name")[5:] for n in etree.parse(str(MOD / f"art/meshes/{D['group']}/{m}.dae")).iter("{*}node") if (n.get("name") or "").startswith("prop-")} for m in a["meshes"]]
        assert canon(etree.tostring(B.actor(a, D, tex, set.intersection(*pts)))) == canon(actor_path(D, a).read_bytes()), a["name"]


def manifest(tmp_path, **change):
    """The building manifest with absolute sources and an empty target mod."""
    D = json.loads((SET / "set.json").read_text()); D.update(mod=str(tmp_path / "m"), models=str(SET / "models"), textures=str(SET / "textures/dac_trim"))
    for a in D["assets"]: a.update(change if a["name"] == "house" else {})
    p = tmp_path / "set.json"; p.write_text(json.dumps(D)); return p


@blender
def test_batch_rebuilds_the_house_exactly(vfs, tmp_path):
    r = B.batch(vfs, manifest(tmp_path), ["house"], blender_work=tmp_path / "wk"); assert list(r) == ["house"] and max(r["house"]["engine_error"]) < 1e-4; new = tmp_path / "m"
    made = {p.relative_to(new).as_posix() for p in new.rglob("*") if p.is_file()} - {"mod.json"}; assert len(made) == 10                  # 2 meshes, 2 + 3 textures, actor, template, icon
    for f in made:
        if not f.endswith("house.png"): assert (new / f).read_bytes() == (MOD / f).read_bytes(), f              # the icon is a render and may differ slightly between Blender versions


@blender
def test_batch_refuses_an_attachment_point_the_model_lacks(vfs, tmp_path):
    with pytest.raises(SystemExit, match="chimney"): B.batch(vfs, manifest(tmp_path, props=[["chimney", "particle/smoke_small_light.xml"]]), ["house"], blender_work=tmp_path / "wk")


# ---------- skin ----------
def strip(bones):
    """Two triangles hanging on the given bones, half weight each."""
    n = len(bones); w = np.zeros((6, 4), "f4"); w[:, :n] = 1 / n; i = np.full((6, 4), -1); i[:, :n] = range(n); z = quad(1.0)
    return dict(pos=z["pos"], normal=z["normal"], uv=z["uv"][:, :1], bi=i, bw=w, bones=np.array(bones))


def test_skin_binds_to_the_shipped_skeleton(vfs, tmp_path):
    a, b = tmp_path / "a.dae", tmp_path / "a.pmd"; a.write_bytes(rig_dae(RIG.read_bytes(), strip(["hip", "spine"]), "strip")); r = engine.dae_to_pmd([(a, b)], engine.skeletons(vfs))[0]; assert r["result"] == 0
    m = pmd.read_pmd(b.read_bytes()); assert len(m.faces) == 2 and len(m.bones) > 40 and {"weapon_R", "shield", "head"} <= {p.name for p in m.props}; assert np.allclose(m.bone_wgt.sum(1), 1) and ((m.bone_wgt > 0).sum(1) == 2).all()
    assert b"Wildfire Games (CC BY-SA 3.0)" in a.read_bytes()                                             # the rig's credit travels with the file
def test_skin_rejects_an_unknown_bone():
    with pytest.raises(SystemExit, match="tail"): rig_dae(RIG.read_bytes(), strip(["hip", "tail"]), "strip")


@blender
def test_skin_command_from_a_blend_file(vfs, tmp_path):
    r = skin(vfs, INF / "models/dac_body.blend", tmp_path / "m", "skeletal/dac", RIG); assert not r["warnings"] and r["moved_vertices"] == 0 and r["max_influences"] <= 4 and r["weight_sum_error"] < 1e-4 and (tmp_path / "m/art/meshes/skeletal/dac/dac_body.dae").exists()


# ---------- stand-ins ----------
def test_scaffold_civ(vfs, tmp_path):
    m = tmp_path / "m"; t = m / "simulation/templates"; own = t / "structures/zzz/house.xml"; dump(etree.fromstring('<Entity parent="structures/gaul/house"/>'), own); before = own.read_bytes()
    kw = dict(exclude=["hero_"], names_={"Druid": "Priest"}, actors={"units/zzz/infantry_slinger_b": "units/x.xml"}, icons={"units/zzz/infantry_slinger": "units/x.png"}, table=tmp_path / "t.md"); made = {a: (b, g, act) for a, b, g, act in scaffold(vfs, "gaul", "zzz", m, **kw)}
    files = {p.relative_to(t).as_posix()[:-4] for p in t.rglob("*.xml")}; assert files == {*made, "structures/zzz/house"} and own.read_bytes() == before and not any("hero_" in f for f in files)   # original work is never overwritten
    assert made["units/zzz/support_healer_b"][1] == "Priest"; x = etree.parse(str(t / "units/zzz/infantry_slinger_b.xml")).getroot(); assert x.get("parent") == "units/gaul/infantry_slinger_b" and x.findtext("Identity/Civ") == "zzz" and x.findtext("VisualActor/Actor") == "units/x.xml" and x.findtext("Identity/Icon") == "units/x.png"
    assert x.findtext("Promotion/Entity") == "units/zzz/infantry_slinger_a" and MARK in (t / "units/zzz/infantry_slinger_b.xml").read_text(); assert f"{len(made)} templates" in (tmp_path / "t.md").read_text()
    stand = t / "structures/zzz/fortress.xml"; dump(etree.fromstring('<Entity parent="structures/gaul/fortress"/>'), stand); again = {a for a, *_ in scaffold(vfs, "gaul", "zzz", m, **kw)}; assert again == {*made} - {"structures/zzz/fortress"}                     # replaced by original work: dropped from the list


# ---------- balance ----------
def test_balance_compare(vfs):
    civs, rows, T = compare(vfs, "units/gaul/"); assert "gaul" in civs and len(rows) > 20 and {r["civ"] for r in rows} == {"gaul"}
    for r in rows: assert r["base"].split("|")[-1].startswith("template_") and all(a != b for a, b in r["diff"].values()) and not any(k == s or k.startswith(s + "/") for k in r["diff"] for s in SKIP)
    by = {r["unit"]: r for r in rows}; champ = by["champion_fanatic"]; k, (old, new) = next(iter(champ["diff"].items())); assert (T.load(champ["name"])["Entity"].get_v(k), T.load(champ["base"])["Entity"].get_v(k)) == (new, old)


# ---------- GLB export of a skinned unit from a mod ----------
def test_export_of_a_skinned_mod_unit(dac_vfs):
    """Mod meshes are COLLADA; the engine's converter needs every skeleton file of the game merged into one to read them."""
    assert len(dac_vfs.list("art/skeletons/", ".xml")) > 1 and engine.skeletons(dac_vfs).count(b"<standard_skeleton") > 1
    e = ActorExporter(dac_vfs, Actors(dac_vfs), 128); j, _ = read_glb(e.export("units/dacians/infantry_swordsman_e.xml", anim="Idle")); assert not [w for w in e.warn if "conversion failed" in w or "missing" in w]
    assert len(j["skins"]) == 1 and len(j["skins"][0]["joints"]) > 40 and j["animations"] and "JOINTS_0" in next(m for m in j["meshes"] if "dac_body" in m["name"])["primitives"][0]["attributes"]


def test_mod_carries_its_licences():
    m = R / "mods/dacians"
    for f in ["LICENSE.md", "CREDITS.md", *(f"LICENSES/{p.name}" for p in (R / "LICENSES").iterdir())]: assert (m / f).read_bytes() == (R / f).read_bytes(), f"{f}: run examples/build_dacian_set.sh"


# ---------- machines with moving parts ----------
def test_the_ram_moves_on_bones_of_its_own(dac_vfs):
    from zeroad.render import cached_pmds
    m = cached_pmds(dac_vfs, ["art/meshes/structural/dac/siege_ram.dae"])["art/meshes/structural/dac/siege_ram.dae"]; A = "art/animation/mechanical/dac/siege_ram_"; K = {n: cached_pmds(dac_vfs, [f"{A}{n}.dae"], "psa")[f"{A}{n}.dae"].keys for n in ("idle", "move", "attack")}
    assert len(m.bones) == 6 and {p.name for p in m.props} == {"root", "garrisoned"} and [len(K[n]) for n in ("idle", "move", "attack")] == [90, 36, 45]
    for k in K.values(): assert k.shape[1] == 6 and abs(k[0, :, :3] - m.bones[:, :3]).max() < .02                                    # every movement starts at rest
    z = K["attack"][:, 5, 2]; assert z.argmax() in range(14, 20) and z.argmin() in range(21, 25) and z.max() - z.min() > 2.5           # drawn back, then struck home at half time (forward is -z)
    turn = lambda a, b: 2 * np.degrees(np.arccos(np.clip(abs((a * b).sum()), 0, 1))); w = K["move"][:, 1, 3:]; steps = [turn(w[i], w[(i + 1) % 36]) for i in range(36)]; assert max(steps) < 10.5 and min(steps) > 9.5      # no jump where the loop closes


def test_one_broken_skeleton_file_harms_no_other(dac_vfs, tmp_path):
    (tmp_path / "a.dae").write_bytes(dac_vfs.read("art/meshes/structural/dac/siege_ram.dae")); r = engine.dae_to_pmd([(tmp_path / "a.dae", tmp_path / "a.pmd")], b"<skeletons><broken" + engine.SPLIT + engine.skeletons(dac_vfs))[0]; assert r["result"] == 0
