# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes the infantry actors. The swordsman is fully Dacian; spearman, javelineer and slinger wear the same original body with shipped weapons.
Rank shows as in life: commoners bareheaded, then a cloak, then the felt cap of the nobility."""
import pathlib
M = pathlib.Path(__file__).resolve().parents[2] / "mods/dacians/art/actors/units/dacians"; M.mkdir(parents=True, exist_ok=True)
work = "tree grain fruit meat rock ore ruins praise".split(); goods = "food meat wood stone metal".split()
KIND = {"swordsman": ("base_swordsman_shield_fast", [("weapon_R", "props/units/weapons/dac_sica.xml"), ("shield", "props/units/shields/dac_shield_oval.xml")], None),
        "spearman": ("base_spearman_shield_relax", [("weapon_R", "props/units/weapons/spear.xml"), ("shield", "props/units/shields/dac_shield_oval.xml")], None),
        "javelineer": ("base_skirmisher_fast", [("weapon_R", "props/units/weapons/jav_loaded.xml"), ("ammo", "props/units/weapons/jav_ammo.xml"), ("shield", "props/units/shields/dac_shield_oval.xml")], "attack_ranged_javelinist"),
        "slinger": ("base_slinger_ready", [], "attack_ranged_slinger")}
RANK = {"b": ("dac_body", 0), "a": ("dac_body_cloak", 0), "e": ("dac_body_cloak", 1)}
for kind, (base, gear, ranged) in KIND.items():
    for r, (mesh, cap) in RANK.items():
        props = [("head", "props/units/heads/dac_head.xml"), *gear] + ([("helmet", "props/units/helmets/dac_pileus.xml")] if cap else [])
        o = ['<?xml version="1.0" encoding="utf-8"?>', '<actor version="1">', "  <castshadow/>", "  <group>", '    <variant frequency="1" name="Base">', f"      <mesh>skeletal/dac/{mesh}.dae</mesh>", "      <props>"] + [f'        <prop actor="{a}" attachpoint="{p}"/>' for p, a in props]
        o += ["      </props>", "      <textures>", '        <texture file="skeletal/dac/dac_infantry_norm.png" name="normTex"/>', '        <texture file="skeletal/dac/dac_infantry_spec.png" name="specTex"/>', "      </textures>", "    </variant>", "  </group>", "  <group>"]
        for n, t, q in (("undyed-tunic", "dac_infantry", 3), ("walnut-tunic", "dac_infantry_b", 2)): o += [f'    <variant frequency="{q}" name="{n}">', "      <textures>", f'        <texture file="skeletal/dac/{t}.png" name="baseTex"/>', "      </textures>", "    </variant>"]
        o += ["  </group>", "  <group>"] + [f'    <variant file="biped/{f}.xml"/>' for f in [base, *("carry_" + g for g in goods), *("approach_" + w for w in work)]] + ["  </group>", "  <group>", '    <variant frequency="1" name="Idle"/>']
        o += [f'    <variant file="biped/{f}.xml"/>' for f in [*([ranged] if ranged else []), "attack_capture", "attack_slaughter", *("gather_" + w for w in work), "build", "build_farm", "death_infantry"]] + ["  </group>", "  <material>player_trans_norm_spec.xml</material>", "</actor>", ""]
        (M / f"infantry_{kind}_{r}.xml").write_text("\n".join(o))
