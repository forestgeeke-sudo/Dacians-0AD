# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""The local asset page: shows everything, changes nothing but previews, and answers only this computer's own page."""
import http.client, threading
from concurrent.futures import ThreadPoolExecutor
import pytest
from conftest import blender, R
from zeroad import preview as P, studio as S
from zeroad.vfs import VFS


@pytest.fixture(scope="module")
def ask(tmp_path_factory):
    mp = pytest.MonkeyPatch(); mp.setattr(P, "OUT", tmp_path_factory.mktemp("out")); s = S.serve(lambda: VFS(["mod", "public", str(R / "mods/dacians")]), 0); threading.Thread(target=s.serve_forever, daemon=True).start(); port = s.server_address[1]; assert s.server_address[0] == "127.0.0.1"
    def ask(path, method="GET", **head):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=60); c.request(method, path, headers={k: v.replace("PORT", str(port)) for k, v in head.items()}); r = c.getresponse(); return r.status, r.read(), r.headers
    yield ask
    s.shutdown(); s.server_close(); mp.undo()


def test_every_asset_has_a_page(ask, dac_vfs):
    N = S.names(dac_vfs); c, b, h = ask("/"); t = b.decode(); assert c == 200 and len(N) > 60 and all(f'href="/asset/{n}"' in t for n in N) and "<script" not in t and "default-src 'none'" in h["Content-Security-Policy"]
    with ThreadPoolExecutor(4) as ex: R_ = dict(zip(N, ex.map(lambda n: ask("/asset/" + n), N)))
    assert {n for n, r in R_.items() if r[0] != 200} == set(); own = [n for n in N if not S.borrowed(dac_vfs, n) and not S.shipped(dac_vfs, n) and S.subjects(dac_vfs, n)]; assert all(b"<dt>" in R_[n][1] for n in own) and len(own) > 40           # each original shows its evidence
    assert [n for n in N if S.shipped(dac_vfs, n) and not S.borrowed(dac_vfs, n)] == ["units/dac/catafalque"] and b"Stand-in." in R_["structures/dac/field"][1] and b"Stand-in." not in R_["units/dac/siege_ram"][1]
    for n, s in {"units/dac/ship_merchant": b"single trunks", "units/dac/siege_oxybeles_packed": b"Domitian", "units/dac/support_trader": b"No source is noted for traders"}.items(): assert n in N and s in R_[n][1], n and b"above all" in R_["structures/dac/forge"][1] and ask("/icon/structures/dac/house")[1][:4] == b"\x89PNG"


def test_filters(ask):
    t = ask("/?show=standins")[1].decode(); assert all(f'/asset/{n}"' in t for n in ("structures/dac/field",)) and "1 asset<" in t and "structures/dac/market" not in t and "units/dac/catafalque" not in t; t = ask("/?q=falx")[1].decode(); assert "1 asset<" in t; assert b"&lt;b&gt;" in ask("/?q=%3Cb%3E")[1]


def test_other_pages_and_names_are_refused(ask):
    r = "/render/structures/dac/house"; own = "http://127.0.0.1:PORT"; assert ask("/", Host="evil.example:PORT")[0] == 403 and ask(r)[0] == 404                    # drawing needs a POST
    for h in ({}, {"Origin": "null"}, {"Origin": "http://evil.example"}, {"Origin": "http://127.0.0.1:1"}, {"Origin": "https://127.0.0.1:PORT"}, {"Origin": "http://evil.example:PORT", "Host": "evil.example:PORT"}): assert ask(r, "POST", **h)[0] == 403, h
    for p in ("/render/units/gaul/support_trader", "/render/../../x", "/asset/structures/dac/house"): assert ask(p, "POST", Origin=own)[0] == 404, p
    for p in ("/picture/../pictures.json", "/picture/%2e%2e/pictures", "/asset/units/gaul/support_trader", "/icon/x"): assert ask(p)[0] == 404, p
    assert not list(P.OUT.glob("*")); assert ask(r, "PUT", Origin=own)[0] == 501


@blender
def test_the_button_draws(ask):
    assert ask("/picture/storehouse")[0] == 404; c, _, h = ask("/render/structures/dac/storehouse", "POST", Origin="http://127.0.0.1:PORT"); assert c == 303 and h["Location"] == "/asset/structures/dac/storehouse"
    assert ask("/picture/storehouse")[1][:2] == b"\xff\xd8" and b"Draw the preview again" in ask("/asset/structures/dac/storehouse")[1]
