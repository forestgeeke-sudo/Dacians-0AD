# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Pictures come from one manifest and are rewritten only when they look different."""
import json, os
import numpy as np, pytest
from PIL import Image
from conftest import blender, R
from zeroad import pictures as P
from zeroad.actor import Actors


def test_the_manifest_covers_every_unit_and_its_names_exist(dac_vfs):
    J = P.jobs(json.loads(P.MANIFEST.read_text(encoding="utf8"))); A = Actors(dac_vfs); drawn = {j["out"].split("portraits/")[-1] for j in J if j["kind"] == "portrait"}; have = {o.rsplit("/", 1)[-1] for o in drawn if o.startswith("units/")}; TEC = R / "mods/dacians/simulation/data/technologies"
    assert {o.rsplit("/", 1)[-1] for o in drawn if o.startswith("technologies/")} == {json.loads(f.read_text(encoding="utf8"))["icon"] for f in TEC.rglob("*.json")}           # every technology of ours has its own picture
    boats = {a["portrait"].rsplit("/", 1)[-1] for a in json.loads((R / "assets/dacian_set/set.json").read_text(encoding="utf8"))["assets"] if a.get("portrait")}; assert not have & boats                    # `zeroad batch` draws these
    assert have | boats == {f.name for f in (R / "mods/dacians/art/textures/ui/session/portraits/units/dac").glob("*.png")} and len({j["out"] for j in J}) == len(J)
    for j in J:
        assert j["kind"] == "portrait" or (R / j["out"]).exists(), j["out"]
        for s in j["shots"]: assert dac_vfs.exists("art/actors/" + s["actor"]), s["actor"]


def test_noise_is_not_a_change(tmp_path):
    rng = np.random.default_rng(1); a = np.full((64, 64, 3), 120, "u1"); a[20:40, 20:40] = 60; f = tmp_path / "a.png"; im = lambda x: Image.fromarray(x.astype("u1"))
    assert P.save(im(a), f); t = f.stat().st_mtime_ns; assert not P.save(im(a + rng.integers(-5, 6, a.shape)), f) and f.stat().st_mtime_ns == t
    b = a.copy(); b[20:26, 20:26] = 120; assert P.save(im(b), f)                             # a 6-pixel detail is a change


def test_the_digest_follows_what_is_shown(dac_vfs):
    A = Actors(dac_vfs); j = dict(kind="board", shots=[dict(actor="units/dacians/infantry_falxman_c.xml", select=["helmet"])]); d = P.digest(dac_vfs, A, j, {}); assert d == P.digest(dac_vfs, Actors(dac_vfs), json.loads(json.dumps(j)), {})
    j["shots"][0]["select"] = ["bareheaded"]; assert d != P.digest(dac_vfs, A, j, {})


@blender
def test_drawn_once_then_left_alone(dac_vfs, tmp_path):
    D = json.loads(P.MANIFEST.read_text(encoding="utf8")); D["portraits"]["pictures"] = D["portraits"]["pictures"][:1]; D["portraits"]["folder"] = "p"; D["boards"]["pictures"] = []; D["sheets"]["pictures"] = []; m = tmp_path / "m.json"; m.write_text(json.dumps(D))
    go = lambda force=False: P.pictures(dac_vfs, (), force, m, tmp_path, tmp_path / "seen.json", 1); (f, w), = go(); assert w and Image.open(tmp_path / f).size == (128, 128)
    t = (tmp_path / f).stat().st_mtime_ns; assert go() == [] and go(True) == [(f, False)] and (tmp_path / f).stat().st_mtime_ns == t
    D["portraits"]["pictures"][0]["select"] = ["nonsense"]; m.write_text(json.dumps(D))
    with pytest.raises(SystemExit, match="no variant nonsense"): go()
