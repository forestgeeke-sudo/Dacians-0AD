"""Fast checks (about 15 s). Needs the installed game; Blender tests are skipped if Blender is missing.   ./.venv/bin/pytest -q tests"""
import json, pathlib, subprocess, sys
import numpy as np, pytest
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "tools"))
from zeroad import dae, engine, pmd, pmp, worldio                                   # noqa: E402
from zeroad.actor import Actors                                                     # noqa: E402
from zeroad.convert import find_blender                                             # noqa: E402
from zeroad.scenario import Scenario                                                # noqa: E402
from zeroad.templates import Templates                                              # noqa: E402
from zeroad.validate import validate                                                # noqa: E402
from zeroad.vfs import VFS                                                          # noqa: E402

MAP = "maps/scenarios/miletus"
@pytest.fixture(scope="session")
def vfs(): return VFS()
def run(*a, ok=0): r = subprocess.run([str(R / "zeroad"), *map(str, a)], capture_output=True, text=True); assert r.returncode == ok, r.stdout + r.stderr; return r.stdout + r.stderr


def test_pmd_roundtrip(vfs):
    n = [x for x in vfs.list("art/meshes/", ".pmd")][::40]; assert len(n) > 50
    for x in n: d = vfs.read(x); assert pmd.write_pmd(pmd.read_pmd(d)) == d, x
def test_map_roundtrip(vfs, tmp_path):
    worldio.unpack(vfs, MAP, tmp_path / "w", quiet=True); r = worldio.pack(tmp_path / "w", tmp_path / "o"); assert r["pmp_identical"] and r["xml_identical"]
def test_map_edit_changes_only_what_was_edited(vfs, tmp_path):
    w = tmp_path / "w"; worldio.unpack(vfs, MAP, w, quiet=True); E = json.loads((w / "entities.json").read_text()); E[0]["x"] += 3; gone = E.pop(5)["uid"]; E.append(dict(template="structures/gaul/house", player=1, x=100, z=100, rot=1.0)); (w / "entities.json").write_text(json.dumps(E)); worldio.pack(w, tmp_path / "o"); d = worldio.diff(vfs, MAP, tmp_path / "o")
    assert d["pmp_identical"] and d["moved"] == [E[0]["uid"]] and d["removed"] == [gone] and len(d["added"]) == 1 and not d["rotated"] and not d["settings_changed"] and not d["environment_changed"] and d["obstruction_groups_equal"]
def test_template_inheritance(vfs): t = Templates(vfs).load("structures/gaul/house")["Entity"]; assert t.get_v("Identity/Civ") == "gaul" and t.get_v("Cost/Resources/wood") == "75"
def test_actor_dependencies_exist(vfs): assert all(Actors(vfs).dependencies("structures/gauls/house.xml").values())
def test_engine_accepts_our_dae(tmp_path):
    q = np.array([[0, 0, 0], [2, 0, 0], [2, 0, 3], [0, 0, 0], [2, 0, 3], [0, 0, 3]], "f4"); uv = np.stack([q[:, [0, 2]] / 3] * 2, 1).astype("f4"); z = dict(pos=q, normal=np.tile(np.array([[0, -1, 0]], "f4"), (6, 1)), uv=uv, prop_names=np.array(["prop-top"]), prop_mats=np.array([[[1, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 3], [0, 0, 0, 1]]], float))
    (tmp_path / "a.dae").write_bytes(dae.write_dae(z, "quad")); r = engine.dae_to_pmd([(tmp_path / "a.dae", tmp_path / "a.pmd")])[0]; assert r["result"] == 0 and not [m for s, m in r["messages"] if s != "info"]; a, b = pmd.read_pmd((tmp_path / "a.pmd").read_bytes()), dae.to_pmd(z); assert np.allclose(a.pos[a.faces.astype(int)], b.pos[b.faces.astype(int)], atol=1e-5) and [p.name for p in a.props] == ["root", "top"]
def test_dev_mod_is_valid(): r = validate(R / "mods/dacians_dev"); assert r["errors"] == []
def test_validator_finds_breakage(tmp_path):
    import shutil; m = tmp_path / "bad"; shutil.copytree(R / "mods/dacians_dev", m); (m / "art/textures/skins/structural/dac_house_ao.png").unlink(); r = validate(m); assert any("dac_house_ao" in e for e in r["errors"])

blender = pytest.mark.skipif(not any(pathlib.Path(p).exists() for p in [find_blender()]), reason="no Blender")
@blender
def test_convert_house_end_to_end(tmp_path):
    run("convert", R / "assets/dacian_house/model/dac_house.glb", "dac_house", "--mod", tmp_path / "m", "--template", "structures/dac/house", "--civ", "gaul", "--work", tmp_path / "wk", "--prop", "smoke=particle/smoke_small_light.xml"); r = validate(tmp_path / "m"); assert r["errors"] == []
@blender
def test_bad_simplification_is_rejected(tmp_path): assert "changed the shape" in run("convert", R / "assets/dacian_house/model/dac_house_high.glb", "h", "--mod", tmp_path / "m", "--work", tmp_path / "wk", "--max-tris", 250, ok=1)
def test_runner_refuses_matches():
    for a in ("-autostart=scenarios/miletus", "-replay=x", "-rl-interface=127.0.0.1:6000"): r = subprocess.run([str(R / "tools/engine/run-isolated.sh"), "--", a], capture_output=True, text=True); assert r.returncode == 3 and "refused" in r.stderr
