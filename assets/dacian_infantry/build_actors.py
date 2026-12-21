# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes the actors of all Dacian people. Bodies, sica, falx, shields, cap, helmet, headscarf and draco are original; heads, spears, javelins, bow,
horses and animations ship with the game. Rank shows as in life: long-haired commoners (comati) go bareheaded and later wear a cloak; the felt cap
belongs to the nobility (pileati), who also own the scale armour."""
import pathlib, shutil
H = pathlib.Path(__file__).resolve().parent; MOD = H.parents[1] / "mods/dacians"; A = MOD / "art/actors"; U = A / "units/dacians"; SK = MOD / "art/textures/skins/skeletal/dac"
for d in (U, SK): d.mkdir(parents=True, exist_ok=True)
for f in (H / "textures").glob("*.png"): shutil.copy(f, SK)
work = "tree grain fruit meat rock ore ruins praise".split(); goods = "food meat wood stone metal".split()
W = "props/units/weapons/"; HEAD, NHEAD = (("head", f"props/units/heads/dac_head{x}.xml") for x in ("", "_noble")); SICA = ("weapon_R", W + "dac_sica.xml"); SPEAR = ("weapon_R", W + "spear.xml"); FALX = ("weapon_R", W + "dac_falx.xml")
OVAL, NOBLE = "props/units/shields/dac_shield_oval.xml", "props/units/shields/dac_shield_noble.xml"; CAP, HELM = ("helmet", "props/units/helmets/dac_pileus.xml"), ("helmet", "props/units/helmets/dac_helmet.xml")
COMMON = [("undyed-tunic", "dac_infantry", 3), ("walnut-tunic", "dac_infantry_b", 2)]; RICH = [("iron-scales", "dac_noble", 3), ("bronze-scales", "dac_noble_b", 2)]


def group(*v): return ["  <group>", *v, "  </group>"]
def variant(name="Base", freq=1, mesh=None, props=(), tex=(), file=None):
    o = ["    <variant" + (f' frequency="{freq}"' if freq else "") + f' name="{name}"' + (f' file="{file}"' if file else "") + ">"] + ([f"      <mesh>{mesh}</mesh>"] if mesh else [])
    if props: o += ["      <props>", *(f'        <prop actor="{a}" attachpoint="{p}"/>' for p, a in props), "      </props>"]
    if tex: o += ["      <textures>", *(f'        <texture file="{f}" name="{n}"/>' for n, f in tex), "      </textures>"]
    return "\n".join([*o, "    </variant>"])
def anim(*files, base=False):
    """base: the first file is the default state and needs a frequency, or the game picks any variant of the group at random"""
    return [f'    <variant file="{f}.xml"' + (' frequency="1"' if base and not i else "") + "/>" for i, f in enumerate(files)]
def write(path, *groups, material="player_trans_norm_spec.xml", note=""):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text("\n".join(['<?xml version="1.0" encoding="utf-8"?>', *([f"<!-- {note} -->"] if note else []), '<actor version="1">', "  <castshadow/>", *(x for g in groups for x in g), f"  <material>{material}</material>", "</actor>", ""]))
def person(name, mesh, looks, props, base, acts, choices=(), carry=False, note=""):
    """looks: [(name, texture, frequency)]; choices: groups of alternative props [[(name, freq, [(point, actor)])]]"""
    fam = looks[0][1].removesuffix("_b"); idle = ['    <variant frequency="1" name="Idle"/>']
    write(U / f"{name}.xml", group(variant(mesh=f"skeletal/dac/{mesh}.dae", props=props, tex=[("normTex", f"skeletal/dac/{fam}_norm.png"), ("specTex", f"skeletal/dac/{fam}_spec.png")])),
          group(*(variant(n, q, tex=[("baseTex", f"skeletal/dac/{t}.png")]) for n, t, q in looks)), *(group(*(variant(n, q, props=p) for n, q, p in c)) for c in choices),
          group(*anim(base, *([f"biped/carry_{g}" for g in goods] + [f"biped/approach_{w}" for w in work] if carry else []), base=True)), group(*idle, *anim(*acts)), note=note)


SOLDIER = ["biped/attack_capture", "biped/attack_slaughter", *(f"biped/gather_{w}" for w in work), "biped/build", "biped/build_farm", "biped/death_infantry"]; ELITE = ["biped/attack_capture", "biped/attack_slaughter", "biped/gather_praise", "biped/death_infantry"]
RANK = {"b": ("dac_body", 0), "a": ("dac_body_cloak", 0), "e": ("dac_body_cloak", 1)}
FOOT = {"swordsman": ("base_swordsman_shield_fast", [SICA, ("shield", OVAL)], None), "spearman": ("base_spearman_shield_relax", [SPEAR, ("shield", OVAL)], None),
        "javelineer": ("base_skirmisher_fast", [("weapon_R", W + "jav_loaded.xml"), ("ammo", W + "jav_ammo.xml"), ("shield", OVAL)], "attack_ranged_javelinist"),
        "archer": ("base_archer_relax", [("weapon_R", W + "arrow_back.xml"), ("weapon_bow", W + "bow_recurve.xml"), ("back", "props/units/quiver_back.xml")], "attack_ranged_archer")}
for kind, (base, gear, ranged) in FOOT.items():
    for r, (mesh, cap) in RANK.items():
        if kind == "archer" and mesh != "dac_body": mesh = "dac_body"      # the quiver sits where the cloak would hang
        person(f"infantry_{kind}_{r}", mesh, COMMON, [HEAD, *gear] + ([CAP] if cap else []), f"biped/{base}", ([f"biped/{ranged}"] if ranged else []) + SOLDIER, carry=True)
# champions
person("infantry_falxman_c", "dac_body", COMMON[::-1], [HEAD, FALX], "biped/base_swordsman_2hand_ready", ELITE, [[("bareheaded", 3, []), ("helmet", 2, [HELM])]])
person("infantry_noble_c", "dac_body_cloak", RICH, [NHEAD, SPEAR, ("shield", NOBLE)], "biped/base_spearman_shield_relax", ELITE, [[("cap", 3, [CAP]), ("helmet", 2, [HELM])]])
person("infantry_draco_c", "dac_body", RICH, [NHEAD, SICA, ("weapon_L", "props/units/standards/dac_draco.xml")], "biped/base_carnyx", ELITE, [[("cap", 1, [CAP]), ("helmet", 1, [HELM])]])
# civilians, priests
person("citizen_male", "dac_body", COMMON, [HEAD], "biped/base_peasant_male", ["biped/attack_capture", "biped/attack_melee_female", "biped/attack_slaughter", *(f"biped/gather_{w}" for w in work), "biped/build", "biped/build_farm", "biped/death_infantry"], carry=True)
FW = "tree grain fruit meat rock ore ruins".split(); FEM = [("madder-dress", "dac_dress", 2), ("undyed-dress", "dac_dress_b", 2), ("woad-weld-dress", "dac_dress_c", 1)]
write(U / "citizen_female.xml", group(variant(mesh="skeletal/dac/dac_dress.dae", props=[("head", "props/units/heads/dac_head_female.xml")], tex=[("normTex", "skeletal/dac/dac_dress_norm.png"), ("specTex", "skeletal/dac/dac_dress_spec.png")])),
      group(*(variant(n, q, tex=[("baseTex", f"skeletal/dac/{t}.png")]) for n, t, q in FEM)), group(variant("headscarf", 4, props=[("helmet", "props/units/helmets/dac_headscarf.xml")]), variant("bareheaded", 1)),
      group(*anim("biped/female_base_walk", *(f"biped/female_carry_{g}" for g in goods), *(f"biped/approach_{w}" for w in work), base=True)),
      group('    <variant frequency="1" name="Idle"/>', *anim("biped/attack_capture", "biped/attack_melee_female", "biped/attack_slaughter", "biped/female_death", *(f"biped/female_gather_{w}" for w in FW), "biped/gather_praise", "biped/female_build", "biped/female_build_farm")))
for r in "bae": person(f"healer_{r}", "dac_robe", [("undyed-robe", "dac_robe", 1)], [HEAD, ("weapon_R", "props/units/staff.xml")] + ([CAP] if r != "b" else []), "biped/base_healer_male", ELITE)


# --- riders: the small steppe-and-mountain horse of the shipped Celtic sets
def cavalry(name, rider, base_horse, coats, tack, horse="skeletal/horse_celtic.dae", meat=True):
    R = f"units/dacians/{rider}.xml"; write(U / f"{name}.xml", group(variant(mesh=horse, props=[("rider", R), *(("head" if "crest" in t else "root", t) for t in tack)])), group(*(variant(c.replace("_", "-"), 1, file=f"quadraped/horse/{c}.xml") for c in coats)),
        group(*anim(base_horse, "quadraped/base_horse_death", "quadraped/base_horse_run", base=True), *([variant("gather_meat", 0, props=[("rider_R", R)], file="quadraped/base_horse_gather_meat.xml")] if meat else [])), material="no_trans_parallax_spec.xml")
COATS = "brown beige tan cherrybay".split(); REIN = "props/horse/cav_rein_leather.xml"; BL = "props/horse/cav_blanket_leather_basic.xml"; RB = "biped/rider/"
for r, (_, cap) in RANK.items():
    looks = COMMON if r != "e" else RICH; hat = [CAP] if r != "b" else []
    person(f"cavalry_javelineer_{r}_r", "dac_body", COMMON, [HEAD, ("ammo", W + "jav_ammo.xml"), ("shield", OVAL), *hat], RB + "cavalry/base_javelin_relax", [RB + "cavalry/attack_ranged_javelin", RB + "promotion_shield", RB + "attack_slaughter_shield_celt", "biped/gather_meat", RB + "death_ranged"])
    person(f"cavalry_swordsman_{r}_r", "dac_body", looks, [HEAD, ("weapon_R", W + "csword.xml"), ("shield_arm", OVAL if r != "e" else NOBLE), *hat], RB + "cavalry/base_swordsman_relax_shield", [RB + "promotion_shield", RB + "attack_slaughter_shield_celt", "biped/gather_meat", RB + "death_shield"])
    cavalry(f"cavalry_javelineer_{r}_m", f"cavalry_javelineer_{r}_r", "quadraped/base_horse_javelin", COATS, [REIN, BL]); cavalry(f"cavalry_swordsman_{r}_m", f"cavalry_swordsman_{r}_r", "quadraped/base_horse_trot", COATS, [REIN, BL])
# Roxolani allies: Sarmatian lancers in scale, long lance in both hands, armoured horse
person("cavalry_roxolani_c_r", "dac_body", RICH, [HEAD, ("weapon_R", W + "spear_lance_cavalry.xml"), ("helmet", "props/units/helmets/hele_scythian_b.xml")], RB + "cavalry/base_spearman_2h_ready", [RB + "death_shield"])
cavalry("cavalry_roxolani_c_m", "cavalry_roxolani_c_r", "quadraped/base_horse_trot", "dark_chestnut gray cherrybay fading_black".split(), [REIN, BL, "props/horse/cav_front_armor_iron.xml", "props/horse/cav_back_armor_iron.xml"], meat=False)
# heroes
person("hero_decebalus", "dac_body_cloak", RICH[1:], [("head", "props/units/heads/dac_head_decebalus.xml"), SICA, ("shield", NOBLE), CAP], "biped/base_swordsman_shield_ready", ELITE)
person("hero_dromichaetes", "dac_body_cloak", RICH[1:], [("head", "props/units/heads/dac_head_dromichaetes.xml"), SPEAR, ("shield", NOBLE), HELM], "biped/base_spearman_shield_relax", ELITE)
person("hero_burebista_r", "dac_body", RICH[:1], [("head", "props/units/heads/dac_head_burebista.xml"), ("weapon_R", W + "csword.xml"), ("shield_arm", NOBLE), HELM], RB + "cavalry/base_swordsman_relax_shield", [RB + "death_shield"])
cavalry("hero_burebista_m", "hero_burebista_r", "quadraped/base_horse_trot", ["pure_black"], [REIN, "props/horse/cav_blanket_celt_basic.xml"], meat=False)
person("hero_deceneus", "dac_robe", [("undyed-robe", "dac_robe", 1)], [("head", "props/units/heads/dac_head_elder.xml"), ("weapon_R", "props/units/staff.xml"), CAP], "biped/base_healer_male", ELITE)

# --- heads and the noble shield
def head(name, looks, hair, note):
    """looks: [(name, mesh, face, frequency)]. Shape and face are one choice, so a modelled beard never carries a painted moustache only."""
    write(A / f"props/units/heads/{name}.xml", group(*(variant(n, q, mesh=f"props/new/{m}.dae", tex=[("baseTex", f"props/head/{f}.dds"), ("normTex", "default_norm.png"), ("specTex", "null_black.dds")]) for n, m, f, q in looks)),
          group(*(f'    <variant frequency="{q}" name="{n}">\n      <color>{c}</color>\n    </variant>' for n, c, q in hair)), material="objectcolor_norm_spec.xml", note=note)
HAIR = [("dark-brown", "75 61 38", 3), ("brown", "99 82 53", 3), ("medium-brown", "138 110 61", 2), ("fair", "186 154 92", 1)]; GREY = [("grey", "176 172 164", 1)]; DARK = HAIR[:2]
FULL = [("full-beard", "head_beard_longhair", "celt_c", 4), ("old-beard", "head_beard_longhair", "celt_j", 2), ("large-beard", "head_beard_large", "celt_c", 2), ("wide-beard", "head_beard_wide", "celt_j", 2)]
TRIM = [("trimmed-beard", "head_beard_small", "celt_c", 3), ("cheek-beard", "head_beard_small", "celt_d", 2), ("dark-beard", "head_beard", "hele_d", 2)]
head("dac_head", FULL + TRIM + [("moustache", "head_longhair", "celt_a", 2), ("youth", "head_longhair", "hele_h", 1)], HAIR, 'Shipped heads and faces, mostly bearded like the Dacians on Trajan\'s Column, for the commoners whom Cassius Dio calls "the long-haired men".')
head("dac_head_noble", TRIM + FULL[:2], HAIR[:3], "Shipped heads and faces with kept beards, for nobles and champions.")
head("dac_head_decebalus", FULL[2:3], DARK[:1], "Shipped head and face; the king is bearded on Trajan's Column.")
head("dac_head_burebista", FULL[1:2], DARK[1:], "Shipped head and face; no portrait of Burebista is known.")
head("dac_head_dromichaetes", FULL[3:4], HAIR[2:3], "Shipped head and face; no portrait of Dromichaetes is known.")
head("dac_head_elder", [FULL[1], FULL[3], FULL[0]], GREY, "Shipped heads and faces with grey hair.")
head("dac_head_female", [(f"{m}-{f[-1]}", m, f, 1) for m in ("dudette_head_a", "head_boudicca") for f in ("celt_fem_b", "celt_fem_c")], HAIR, "Shipped heads with brown to fair hair.")
write(A / NOBLE, group(variant(mesh="skeletal/dac/dac_shield_oval.dae", tex=[("baseTex", "skeletal/dac/dac_noble.png"), ("normTex", "skeletal/dac/dac_noble_norm.png"), ("specTex", "skeletal/dac/dac_noble_spec.png")])))
