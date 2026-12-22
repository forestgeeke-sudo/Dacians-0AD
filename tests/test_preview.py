# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The preview follows the game's rules: what the game hides, clamps or tints must look different from the correct model, or be reported."""
import json, pathlib, threading, time
from types import SimpleNamespace as NS
import numpy as np, pytest
from PIL import Image
from conftest import blender, R
from zeroad import atlas, preview as V, render as Q
from zeroad.actor import Actors
from zeroad.glb import GLB
from zeroad.pmp import read_pmp
from zeroad.scenario import Scenario


def wall(path, flip=False, u=1.0, alpha=255, double=0.0):
    """a 2 x 2 m wall facing the front camera; left half of the texture red, right half green"""
    g = GLB(); t = np.zeros((64, 64, 4), "u1"); t[:, :32, 0] = t[:, 32:, 1] = 220; t[..., 3] = alpha
    if alpha < 255: t[..., :3] = 220
    P = np.array([[-1, 0, 0], [1, 0, 0], [1, 2, 0], [-1, 2, 0]], "f4"); uv = np.array([[0, 1], [u, 1], [u, 0], [0, 0]], "f4"); F = np.array([0, 1, 2, 0, 2, 3], "u2"); N = np.tile(np.array([[0, 0, 1]], "f4"), (4, 1))
    if flip: F = F[::-1].copy(); N = -N
    if double: P = np.vstack([P, P + [0, 0, double]]).astype("f4"); N = np.vstack([N, -N]); uv = np.vstack([uv, uv]); F = np.concatenate([F, F[::-1] + 4]).astype("u2")      # a second layer for the other side, a little in front
    g.j["materials"].append(dict(name="m", pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.image(Image.fromarray(t))), metallicFactor=0)))
    g.j["meshes"].append(dict(name="wall", primitives=[dict(attributes=dict(POSITION=g.acc(P, "VEC3", 34962, True), NORMAL=g.acc(N, "VEC3", 34962), TEXCOORD_0=g.acc(uv, "VEC2", 34962)), material=0, indices=g.acc(F, "SCALAR", 34963))])); g.node(mesh=0); path.write_bytes(g.save()); return str(path)


@pytest.fixture(scope="module")
def shots(tmp_path_factory):
    """all test walls in one Blender run: {name: (pixels, share seen from behind)}"""
    d = tmp_path_factory.mktemp("walls"); K = dict(good={}, flipped=dict(flip=True), flipped_plain=dict(flip=True), wide=dict(u=2.0), wide_plain=dict(u=2.0), tinted=dict(alpha=0), sheet=dict(double=.02))
    rep = Q.blender([dict(file=wall(d / f"{n}.glb", **k), rules=not n.endswith("plain"), player=(200, 20, 20), shots=[dict(out=str(d / f"{n}.png"), az=0, el=0, size=[96, 96])]) for n, k in K.items()], 8); return {n: (np.asarray(Image.open(d / f"{n}.png").convert("RGB"), "f4"), r["behind"]) for n, r in zip(K, rep)}


@blender
def test_a_flipped_face_is_hidden_and_reported(shots):
    good, flipped, plain = (shots[n] for n in ("good", "flipped", "flipped_plain")); mid = (slice(40, 56), slice(20, 40))
    assert np.abs(good[0][mid] - flipped[0][mid]).mean() > 40 and np.abs(good[0][mid] - plain[0][mid]).mean() < 25      # hidden under the rules, though Blender alone shows it as if nothing were wrong
    assert good[1] == 0 and flipped[1] > .95


@blender
def test_textures_are_clamped(shots, tmp_path):
    """u runs to 2: the game smears the green edge over the right half, a repeating texture would start again with red"""
    c = lambda n, x: shots[n][0][44:52, x - 3:x + 3].mean((0, 1)).argmax(); assert [c("wide", x) for x in (20, 36, 56, 80)] == [0, 1, 1, 1] and c("wide_plain", 56) == 0
    assert Q.faults(Q.model_uv(wall(tmp_path / "a.glb"))) == [] and "clamps" in Q.faults(Q.model_uv(wall(tmp_path / "b.glb", u=2.0)))[0]


@blender
def test_player_colour_and_two_layer_cloth(shots):
    r, g, b = shots["tinted"][0][40:56, 40:56].mean((0, 1)); assert r > 3 * g and r > 3 * b
    assert np.abs(shots["sheet"][0][40:56] - shots["good"][0][40:56]).mean() < 12 and shots["sheet"][0][40:56, 20:40].max() > 60       # the hidden layer in front must not darken the drawn one


def test_the_actor_is_posed_and_its_variants_chosen(dac_vfs):
    e = Q.Posed(dac_vfs, Actors(dac_vfs), 64); from zeroad.glb import read_glb
    def box(actor, *a, **k):
        j, _ = read_glb(e.export(actor, *a, **k)); acc = [j["accessors"][m["primitives"][0]["attributes"]["POSITION"]] for m in j["meshes"]]; return {m["name"].split("@")[0].split("/")[-1]: (q["min"], q["max"]) for m, q in zip(j["meshes"], acc)}, j
    b, j = box("units/dacians/infantry_falxman_c.xml", ["walnut-tunic", "helmet"]); assert "dac_helmet.xml" in b and any("dac_infantry_b" in json.dumps(m["extras"]) for m in j["materials"]) and not e.warn
    b, _ = box("units/dacians/cavalry_swordsman_e_m.xml"); horse, rider = b["cavalry_swordsman_e_m.xml"], b["cavalry_swordsman_e_r.xml"]; assert rider[1][1] > horse[1][1] and rider[0][1] > .5 and rider[1][0] - rider[0][0] < 3          # he sits on the horse, arms not stretched out
    stand, _ = box("units/dacians/infantry_swordsman_b.xml"); strike, _ = box("units/dacians/infantry_swordsman_b.xml", (), "attack_melee", 0, .5); assert stand["dac_sica.xml"] != strike["dac_sica.xml"]


@blender
def test_cap_tunic_and_eave_have_no_holes(dac_vfs, tmp_path):
    """faults the game showed once: the fold of the felt cap, the inside of the skirt in a wide stance, the underside of a gable's overhang"""
    A = Actors(dac_vfs); S = []
    for i, (a, *how) in enumerate((("props/units/helmets/dac_pileus.xml",), ("units/dacians/infantry_falxman_c.xml", ["walnut-tunic", "bareheaded"], "attack_melee", 0, .5), ("structures/dacians/house.xml",), ("structures/dacians/corral.xml",))):
        f = tmp_path / f"{i}.glb"; f.write_bytes(Q.Posed(dac_vfs, A, 256).export(a, *how)); S.append(dict(file=str(f), rules=True, shots=[dict(out=str(tmp_path / f"{i}{v}.png"), az=Q.VIEWS[v][0], el=Q.VIEWS[v][1], size=[200, 200]) for v in ("rts", "back", "three")]))
    assert [r["out"][-10:] for r in Q.blender(S, 4) if r["behind"] > .025] == []


def test_subjects(dac_vfs):
    f = lambda s: V.subjects(dac_vfs, s); assert f("house")[0]["template"] == "structures/dac/house" and f("units/dacians/infantry_falxman_c.xml")[0]["actor"] == "units/dacians/infantry_falxman_c.xml" and f("wall_gate_leaf")[0]["file"].endswith("wall_gate_leaf.glb")
    assert [s["name"] for s in f("support_civilian")] == ["support_civilian_male", "support_civilian_female"] or len(f("support_civilian")) == 2
    with pytest.raises(SystemExit, match="did you mean"): f("hous")


def test_the_flat_map(tmp_path):
    d = atlas.flat_map(tmp_path, "structures/dac/house", 20) / "maps/scenarios/_default"; m = read_pmp(d.with_suffix(".pmp").read_bytes()); E = Scenario(d.with_suffix(".xml").read_bytes()).entities()
    assert len(set(m.heights.flat)) == 1 and len(E) == len(atlas.ANGLES) and {e["template"] for e in E} == {"structures/dac/house"} and all(0 < e["x"] < m.size_m for e in E)


@blender
def test_watch_draws_again_when_the_source_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(V, "OUT", tmp_path / "out"); src = tmp_path / "w.glb"; wall(src); a = NS(views="front", select=[], anim="Idle", clip=0, at=0, looks=0, player="38,77,178", size=96, out=None, watch=True); subs = [dict(name="w", file=str(src))]
    t = threading.Thread(target=V.watch, args=(a, lambda: None, subs, 2), daemon=True); t.start(); pic = tmp_path / "out/w.jpg"
    for _ in range(200):
        if (tmp_path / "out/state.js").exists() and "waiting" in (tmp_path / "out/state.js").read_text(): break
        time.sleep(.1)
    first = pic.read_bytes(); time.sleep(.5); assert t.is_alive() and pic.read_bytes() == first; wall(src, u=2.0); t.join(30); assert not t.is_alive() and pic.read_bytes() != first and "clamps" in (tmp_path / "out/state.js").read_text()
