# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes maps/scenarios/dacians_showcase: a small fortified settlement with every original asset, for inspection in Atlas (not balanced for play)."""
import math, pathlib, sys
import numpy as np
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "tools"))
from zeroad import pmp                                                      # noqa: E402
from zeroad.scenario import Scenario                                        # noqa: E402
from zeroad.scenario_ids import EntityIds                                  # noqa: E402
P, N = 8, 128; S = N * 4; rng = np.random.default_rng(106); C, Z = 256.0, 200.0; pi = math.pi; E = []


def fbm(n, b=2.4):
    f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]) * n; f[0, 0] = 1; a = f ** (-b / 2 - .3); a[0, 0] = 0; x = np.fft.irfft2(a * np.exp(2j * pi * rng.random(f.shape)), (n, n)); return x / x.std()


yy, xx = np.mgrid[0:N + 1, 0:N + 1] * 4.0; r = np.hypot((xx - C) / 1.15, yy - 235); h = 22 + 1.2 * fbm(N + 1 + 7)[:N + 1, :N + 1] * np.clip((r - 125) / 60, 0, 1) + np.clip((r - 165) / 70, 0, 1.6) ** 1.5 * (16 + 6 * fbm(N + 1 + 7)[:N + 1, :N + 1])
LX, LZ, WL = C + 128, Z - 98, 19.5; ld = np.hypot(xx - LX, (yy - LZ) * 1.05) + 1.5 * np.sin(xx * .11) * np.cos(yy * .13); h = np.maximum(h, WL + .9)      # a lake for the dock; no puddles elsewhere
h = np.minimum(h, WL + np.where(ld < 34, np.maximum((ld - 34) * .42, -10), np.where(ld < 46, (ld - 34) * .08, .96 + (ld - 46) * .3)))
TX = ["alpine_grass_01", "temperate_grass_05", "temperate_mud_01", "temperate_grass_mud_01", "temperate_forestfloor_01", "temperate_rocks_dirt_01", "temperate_paving_03"]; g = fbm(N); t = np.where(g > .9, 1, 0); cx, cz = xx[:-1, :-1] + 2, yy[:-1, :-1] + 2; rr = np.hypot((cx - C) / 1.15, cz - 235)
slope = np.hypot(*np.gradient(h))[:-1, :-1]; t[(rr > 185) & (g > -.4)] = 4; t[slope > 3.1] = 5; t[ld[:-1, :-1] < 39] = 2
def near(x, z, d, k, n=.5): t[np.hypot(cx - x, cz - z) + n * 4 * g < d] = k
def path(a, b, w=5, k=2):
    for i in range(40): near(a[0] + (b[0] - a[0]) * i / 39, a[1] + (b[1] - a[1]) * i / 39, w, k)
add = lambda n, x, z, a=pi, p=1: E.append((n, p, x, z, a)); D = "structures/dac/"


def wall(n, x, z, a, p=1): add(D + n, x, z, a, p); near(x, z, 9, 3)
wall("wall_gate", C, Z, pi)
for s, a in ((-1, 1.5 * pi), (1, .5 * pi)):
    wall("wall_tower", C + s * 22, Z, pi); wall("wall_long", C + s * 44, Z, pi); wall("wall_tower", C + s * 66, Z, pi); wall("wall_long", C + s * 66, Z + 22, a); wall("wall_tower", C + s * 66, Z + 44, a); wall("wall_medium", C + s * 66, Z + 60, a); wall("wall_tower", C + s * 66, Z + 76, a); wall("wall_short", C + s * 66, Z + 86, a); wall("wall_tower", C + s * 66, Z + 96, a)
path((C, 90), (C, Z + 45), 6); path((C - 42, Z + 30), (C + 42, Z + 30), 5); near(C, Z + 60, 22, 2)
add(D + "civil_centre", C, Z + 62); add(D + "barracks", C - 42, Z + 28, 1.0 * pi); add(D + "storehouse", C + 40, Z + 24, pi); add(D + "defense_tower", C + 34, Z + 62, pi)
add(D + "forge", C + 45, Z + 44, pi); add(D + "wonder", C, Z + 132, pi); add(D + "temple", C - 96, Z + 34, pi); add(D + "fortress", C - 98, Z + 86, pi); near(C, Z + 132, 26, 3); near(C - 98, Z + 60, 34, 3)      # outside the walls
for x, z, a in ((-42, 58, .8), (-40, 78, .85), (44, 84, 1.1), (18, 92, 1.0), (-14, 94, .95)): add(D + "house", C + x, Z + z, a * pi)
add(D + "farmstead", C + 104, Z + 20, 1.15 * pi); add(D + "field", C + 104, Z + 50, pi); add(D + "house", C + 100, Z - 14, 1.2 * pi); [add(D + "rite_" + n, C - 122 + 14 * i, Z + 18, pi) for i, n in enumerate(("victory", "harvest"))]; add("units/dac/messenger", C - 115, Z + 12, pi); add(D + "woodland_hamlet", C - 92, Z - 4, pi); near(C - 92, Z - 4, 13, 2)
for i, k in enumerate(("swordsman", "spearman", "javelineer", "archer")):  # parade in front of the gate: columns = type, rows = rank
    for j, q in enumerate("bae"):
        for m in (0, 1): add(f"units/dac/infantry_{k}_{q}", C - 25 + i * 14 + m * 4, Z - 22 - j * 6, pi)
for x, z in ((8, 42), (-8, 40), (26, 38), (98, 40), (108, 44)): add("units/dac/support_civilian", C + x, Z + z, pi)
for i, n in enumerate(("champion_infantry_swordsman", "champion_infantry_spearman")):
    for j in range(6): add("units/dac/" + n, C + 34 + (j % 3) * 4 + i * 15, Z - 22 - (j // 3) * 5, pi)
add("units/dac/champion_infantry_trumpeter", C + 45, Z - 34, pi); [add("units/dac/hero_" + n, C + 31 + 7 * i, Z - 42, pi) for i, n in enumerate(("deceneus", "decebalus", "burebista", "dromichaetes"))]
for i, n in enumerate(("cavalry_javelineer_b", "cavalry_swordsman_b", "cavalry_swordsman_e", "champion_cavalry", "champion_cavalry")): add("units/dac/" + n, C - 26 + i * 9, Z - 50, pi)
[add("units/dac/support_healer_" + q, C + 6 + 4 * i, Z + 28, pi) for i, q in enumerate("bae")]; add("units/dac/siege_oxybeles_unpacked", C + 20, Z - 14, pi); add("units/dac/siege_ram", C + 30, Z - 12, 1.15 * pi); add("units/dac/siege_oxybeles_packed", C + 128, Z + 68, 1.3 * pi)
for i, n in enumerate(("house", "storehouse", "defense_tower")): add(D + n, C - 118 + i * 19, Z - 40, pi, 2)       # second owner, to compare player colours
add("units/dac/infantry_swordsman_e", C - 108, Z - 56, pi, 2); add("units/dac/infantry_swordsman_b", C - 103, Z - 56, pi, 2); near(C - 100, Z - 42, 26, 2)
for n, x, z in (("market", -58, -28), ("stable", 74, -28), ("arsenal", 104, 90), ("corral", 128, -24), ("outpost", 34, -64), ("sentry_tower", -34, -68)): add(D + n, C + x, Z + z); near(C + x, Z + z, 14 if n in ("market", "stable", "arsenal") else 7, 2)
add(D + "dock", LX, LZ + 34); [add("units/dac/" + n, LX + x, LZ + z, a * pi) for n, x, z, a in (("ship_arrow", -3, -3, 1.35), ("ship_merchant", 17, 3, .8), ("ship_scout", -19, 4, 1.1), ("ship_fishing", 13, -17, 1.6), ("ship_fire", -12, -19, 1.7))]; add("units/dac/support_trader", C - 58, Z - 46, pi)
add("gaia/rock/temperate_large", C + 62, Z - 66, 1.0, 0); add("gaia/ore/temperate_large", C + 78, Z - 62, 2.0, 0); [add("gaia/fruit/berry_01", C + 120 + 5 * (i % 3), Z + 4 + 5 * (i // 3), i, 0) for i in range(5)]
busy = [(x, z) for _, _, x, z, _ in E]; k = 0
while k < 560:
    x, z = rng.uniform(12, S - 12, 2); q = math.hypot((x - C) / 1.15, z - 235); i, j = int(x // 4), int(z // 4)
    if q < 128 or math.hypot(x - LX, z - LZ) < 50 or (abs(x - C) < 14 and z < Z) or min(math.hypot(x - a, z - b) for a, b in busy) < 17 or rng.random() > (.12 + .9 * min(1, max(0, (q - 135) / 60))) * (1.25 if g[j, i] > -.4 else .2): continue
    add("gaia/tree/" + rng.choice(["fir", "fir", "pine", "euro_beech", "fir_sapling"]), x, z, rng.uniform(0, 6), 0); k += 1
m = pmp.PMP(np.clip(h * 92, 0, 65535).astype("u2"), TX, t.astype("u2"), np.full((N, N), 0xFFFF, "u2"), np.where(t == 0, 0, 1 + t).astype("u4"))
X = b"""<?xml version="1.0" encoding="UTF-8"?>
<Scenario version="7"><Environment><SkySet>cumulus</SkySet><SunColor r="1.0" g="0.93" b="0.82"/><SunElevation angle="0.72"/><SunRotation angle="-0.75"/><AmbientColor r="0.42" g="0.46" b="0.55"/>
<Fog><FogFactor>0.0015</FogFactor><FogThickness>0.4</FogThickness><FogColor r="0.75" g="0.8" b="0.86"/></Fog><Water><WaterBody><Type>lake</Type><Color r="0.2" g="0.3" b="0.35"/><Tint r="0.2" g="0.3" b="0.35"/><Height>19.5</Height><Waviness>1</Waviness><Murkiness>0.8</Murkiness><WindAngle>0</WindAngle></WaterBody></Water>
<Postproc><Brightness>0.0</Brightness><Contrast>1.05</Contrast><Saturation>1.0</Saturation><Bloom>0.1</Bloom><PostEffect>hdr</PostEffect></Postproc></Environment>
<Camera><Position x="256" y="80" z="60"/><Rotation angle="0"/><Declination angle="0.6"/></Camera><ScriptSettings><![CDATA[{}]]></ScriptSettings><Entities></Entities><Paths/></Scenario>"""
s = Scenario(X); cam = lambda x, z: dict(Position=dict(x=x, y=22, z=z), Rotation=dict(x=35, y=0, z=0))
s.set_settings(dict(Name="Dacians Showcase", Description="A fortified Dacian settlement with every original building and soldier. For viewing in the Scenario Editor; not a balanced map.", VictoryConditions=["conquest"], PlayerData=[dict(Civ="dac", StartingCamera=cam(C, Z)), dict(Civ="dac", StartingCamera=cam(C - 100, Z - 40))]))
ids = EntityIds(pathlib.Path(__file__).with_name("showcase_ids.tsv"))
for (name, player, x, z, angle), uid in zip(E, ids.assign(E), strict=True):
    s.add(name, player, x, z, angle, uid=uid)
o = R / "mods/dacians/maps/scenarios"; o.mkdir(parents=True, exist_ok=True); (o / "dacians_showcase.pmp").write_bytes(pmp.write_pmp(m)); (o / "dacians_showcase.xml").write_bytes(s.to_bytes()); print(len(E), "entities")
ids.save()
