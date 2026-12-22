# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Ground circles of the Messenger's rites: textures and decal actors, written straight into mods/dacians.   build_rings.py [SCALE]
The bright line lies exactly on the edge of the aura (radius read from the aura file); teeth or ears of grain outside it, a faint glow inside it.
Red-orange with triangles and pale blue with grain: shape and brightness tell them apart as well, for eyes that confuse colours. The images are CC BY-SA 3.0."""
import json, pathlib, sys
import numpy as np
from PIL import Image
MOD = pathlib.Path(__file__).resolve().parents[2] / "mods/dacians"; N = 2048; SS = int(sys.argv[1]) if len(sys.argv) > 1 else 2
RINGS = {"victory": ((255, 74, 22), (255, 214, 150)), "harvest": ((70, 205, 255), (232, 252, 255))}
ACTOR = """<?xml version="1.0" encoding="utf-8"?>
<!-- Written by assets/dacian_set/build_rings.py. Radius {r} m, as in simulation/data/auras/structures/dac_rite_{k}.json -->
<actor version="1">
  <group>
    <variant frequency="1" name="Base">
      <decal width="{w:g}" depth="{w:g}" angle="0" offsetx="0" offsetz="0"/>
      <textures>
        <texture file="structural/dac/rite_ring_{k}.png" name="baseTex"/>
        <texture file="default_norm.png" name="normTex"/>
        <texture file="null_black.dds" name="specTex"/>
      </textures>
    </variant>
  </group>
  <material>terrain_norm_spec.xml</material>
</actor>
"""


def ring(kind, radius):
    """RGBA picture, `width` metres wide. Colour fills the whole sheet, so smaller copies of the texture get no dark seam."""
    width = 2 * radius + 6; n = N * SS; c = (np.arange(n) + .5) / n * width - width / 2; x, y = np.meshgrid(c, c); r = np.hypot(x, y).astype("f4"); th = np.arctan2(y, x).astype("f4"); edge, light = (np.array(v, "f4") for v in RINGS[kind])
    line = (r > radius - .75) & (r < radius); core = (r > radius - .50) & (r < radius - .25); d = r - radius
    if kind == "victory": p = 72; t = np.abs((th / (2 * np.pi) * p) % 1 - .5) * 2; mark = (d > .3) & (d < .3 + 2.0 * (1 - t)); inner = (d > -1.5) & (d < -1.15)
    else:                                                                   # ears: pairs of slanting grains on a stalk
        p = 48; s = ((th / (2 * np.pi) * p) % 1 - .5) * 2 * np.pi * radius / p; mark = np.zeros_like(line)
        for k in range(3):
            for q in (-1, 1): u, v = s * q - .42, d - .75 - .62 * k; a, b = (u * .60 + v * .80) / .52, (-u * .80 + v * .60) / .20; mark |= a * a + b * b < 1
        mark |= (np.abs(s) < .09) & (d > 0) & (d < 2.5); inner = (np.abs(d + 1.5) < .2) & (np.abs((th / (2 * np.pi) * p * 2) % 1 - .5) < .3)
    a = np.where(r < radius, .20 * np.clip((r - radius + 7) / 7, 0, 1) ** 1.6, 0); a = np.where(mark, .85, np.where(inner, .7, np.where(line, .95, a))); m = core[..., None]
    rgb = np.where(m, light, edge); f = lambda v: v.reshape(N, SS, N, SS, -1).mean((1, 3)); return Image.fromarray(np.dstack([f(rgb), f(a) * 255]).round().clip(0, 255).astype("u1")), width


for k in RINGS:
    r = json.loads((MOD / f"simulation/data/auras/structures/dac_rite_{k}.json").read_text())["radius"]; im, w = ring(k, r)
    im.save(MOD / f"art/textures/skins/structural/dac/rite_ring_{k}.png", optimize=True); (MOD / f"art/actors/props/structures/decals/dac_rite_ring_{k}.xml").write_text(ACTOR.format(r=r, k=k, w=w)); print(k, r, w)
