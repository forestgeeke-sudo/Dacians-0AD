# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Sound and music: complete, credited, in the form the game accepts, and built from what audio.json says."""
import json, pathlib, shutil, subprocess, sys
from types import SimpleNamespace as NS
import pytest
from lxml import etree
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "tools"))
from zeroad import cli                                                      # noqa: E402
from zeroad.templates import Templates                                      # noqa: E402
from zeroad.validate import _audio                                          # noqa: E402
M = R / "mods/dacians"; J = json.loads((R / "assets/dacian_audio/audio.json").read_text())


@pytest.fixture(scope="module")
def V():
    try: return cli._vfs(NS(mods=[str(M)]))
    except Exception as e: pytest.skip(f"needs the game's files: {e}")


def test_mod_holds_exactly_what_the_source_names():
    assert [m["File"] for m in json.loads((M / "simulation/data/civs/dac.json").read_text())["Music"]] == [t["file"] for t in J["music"]["tracks"]]
    assert {p.name for p in (M / "audio/music").glob("*.ogg")} == {t["file"] for t in J["music"]["tracks"]}
    assert {p.stem for p in (M / "audio/dacian").glob("*.ogg")} == set(J["clips"])


def test_everything_is_credited():
    c = (R / "CREDITS.md").read_text()
    assert all(f'"{t["title"]}" Kevin MacLeod' in c and t["file"] in c for t in J["music"]["tracks"])
    assert all(f["by"] in c and f"freesound.org/s/{f['id']}" in c for f in J["freesound"].values())
    made = {l for k, parts in J["clips"].items() if all(p[0] in J["made"] for p in parts) for l in [k]}; assert all(f"`{k}`" in c for k in made)      # computed sounds are named as our own


@pytest.mark.skipif(not shutil.which("ffprobe"), reason="needs ffprobe")
def test_music_is_as_long_as_other_civilizations_have():
    sec = []
    for t in J["music"]["tracks"]:
        o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,sample_rate,channels:format=duration", "-of", "csv=p=0", M / "audio/music" / t["file"]], capture_output=True, text=True).stdout.split()
        assert o[0] == "vorbis,44100,2"; sec.append(float(o[1]))
    assert len(sec) >= 5 and sum(sec) >= 17 * 60 and min(sec) > 90


def test_groups_follow_the_games_grammar(V):
    g = etree.RelaxNG(etree.fromstring(V.read("audio/sound_group.rng"))); f = list((M / "audio").rglob("*.xml")); assert len(f) == 32
    for p in f: assert g.validate(etree.fromstring(p.read_bytes())), f"{p.name}: {g.error_log}"


def test_the_volume_we_ask_for_is_the_one_the_engine_uses():
    for p in (M / "audio").rglob("*.xml"):                                  # with RandGain, Gain alone does nothing
        x = etree.fromstring(p.read_bytes()); v = lambda k: float(x.findtext(k, "nan"))
        assert x.findtext("RandGain") != "1" or v("GainUpper") == v("Gain") and .8 * v("Gain") <= v("GainLower") <= v("Gain"), p.name


def test_units_answer_in_dacian_and_nothing_is_missing(V):
    T = Templates(V)
    for p in (M / "simulation/templates/units/dac").glob("*.xml"):
        e = T.load("units/dac/" + p.stem)["Entity"]; assert e.get_v("Identity/Lang") == "dacian", p.stem; assert _audio(V, p.stem, None, e) == []


def test_missing_sound_is_reported(V):
    x = b"<SoundGroup><Path>audio/dacian/</Path><Sound>horn.ogg</Sound><Sound>nope.ogg</Sound></SoundGroup>"
    assert _audio(V, "a.xml", x) == ["a.xml: sound audio/dacian/nope.ogg missing"]
    assert _audio(V, "simulation/data/civs/x.json", b'{"Music": [{"File": "nope.ogg", "Type": "peace"}]}') == ["simulation/data/civs/x.json: sound audio/music/nope.ogg missing"]
