# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Writes the actors of all Dacian people from the table units.json.   build_actors.py [MOD]   (default: mods/dacians)
Bodies, sica, falx, shields, cap, helmets, headscarf, draco and the king's saddle cloth are original; heads, spears, javelins, bow, horses and animations ship with the game.
Rank shows as in life: long-haired commoners (comati) go bareheaded and later wear a cloak; the felt cap belongs to the nobility (pileati), who also
own the scale armour."""
import json, pathlib, shutil, sys
H = pathlib.Path(__file__).resolve().parent; MOD = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H.parents[1] / "mods/dacians"; A = MOD / "art/actors"; U = A / "units/dacians"; SK = MOD / "art/textures/skins/skeletal/dac"
T = json.loads((H / "units.json").read_text(encoding="utf8")); PART = T["parts"]


def group(*v): return ["  <group>", *v, "  </group>"]
def variant(name="Base", freq=1, mesh=None, props=(), tex=(), file=None):
    o = ["    <variant" + (f' frequency="{freq}"' if freq else "") + f' name="{name}"' + (f' file="{file}"' if file else "") + ">"] + ([f"      <mesh>{mesh}</mesh>"] if mesh else [])
    if props: o += ["      <props>", *(f'        <prop actor="{a}" attachpoint="{p}"/>' for p, a in props), "      </props>"]
    if tex: o += ["      <textures>", *(f'        <texture file="{f}" name="{n}"/>' for n, f in tex), "      </textures>"]
    return "\n".join([*o, "    </variant>"])
def anim(files, base=False):
    """base: the first file is the default state and needs a frequency, or the game picks any variant of the group at random"""
    files = [g for f in files for g in T["lists"].get(f, [f])]; return [f'    <variant file="{f}.xml"' + (' frequency="1"' if base and not i else "") + "/>" for i, f in enumerate(files)]
def write(path, *groups, material="player_trans_norm_spec.xml", note=""):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text("\n".join(['<?xml version="1.0" encoding="utf-8"?>', *([f"<!-- {note} -->"] if note else []), '<actor version="1">', "  <castshadow/>", *(x for g in groups for x in g), f"  <material>{material}</material>", "</actor>", ""]), encoding="utf8")


def person(r):
    fam = T["cloths"][next(iter(r["cloth"]))].removesuffix("_b"); sk = "skeletal/dac/"        # colours of one garment share its normal and gloss maps
    write(U / f"{r['name']}.xml", group(variant(mesh=f"{sk}{r['body']}.dae", props=[PART[p] for p in r["wears"]], tex=[("normTex", f"{sk}{fam}_norm.png"), ("specTex", f"{sk}{fam}_spec.png")])),
          group(*(variant(n, q, tex=[("baseTex", f"{sk}{T['cloths'][n]}.png")]) for n, q in r["cloth"].items())), *(group(*(variant(n, q, props=[PART[n]] if n in PART else []) for n, q in c.items())) for c in r.get("either", [])),
          group(*anim(r["rest"], base=True)), group('    <variant frequency="1" name="Idle"/>', *anim(r["acts"])))
def mount(r):
    """the small steppe-and-mountain horse of the shipped Celtic sets"""
    R = f"units/dacians/{r['rider']}.xml"; write(U / f"{r['name']}.xml", group(variant(mesh="skeletal/horse_celtic.dae", props=[("rider", R), *(PART[t] for t in r["tack"])])), group(*(variant(c.replace("_", "-"), q, file=f"quadraped/horse/{c}.xml") for c, q in r["coats"].items())),
        group(*anim(r["rest"], base=True), *([variant("gather_meat", 0, props=[("rider_R", R)], file="quadraped/base_horse_gather_meat.xml")] if r["gathers_meat"] else [])), material="no_trans_parallax_spec.xml")
def head(r):
    """Shape and face are one choice, so a modelled beard never carries a painted moustache only."""
    write(A / f"props/units/heads/{r['name']}.xml", group(*(variant(n, q, mesh=f"props/new/{T['faces'][n][0]}.dae", tex=[("baseTex", f"props/head/{T['faces'][n][1]}.dds"), ("normTex", "default_norm.png"), ("specTex", "null_black.dds")]) for n, q in r["faces"].items())),
          group(*(f'    <variant frequency="{q}" name="{n}">\n      <color>{T["hair"][n]}</color>\n    </variant>' for n, q in r["hair"].items())), material="objectcolor_norm_spec.xml", note=r["note"])


SK.mkdir(parents=True, exist_ok=True)
for f in (H / "textures").glob("*.png"): shutil.copy(f, SK)
for r in T["people"]: person(r)
for r in T["mounts"]: mount(r)
for r in T["heads"]: head(r)
write(A / PART["noble_shield"][1], group(variant(mesh="skeletal/dac/dac_shield_oval.dae", tex=[("baseTex", "skeletal/dac/dac_noble.png"), ("normTex", "skeletal/dac/dac_noble_norm.png"), ("specTex", "skeletal/dac/dac_noble_spec.png")])))
HORSE = ["javelin_fast", "archer_fast", "javelin", "chariot", "archer", "trader", "fauna", "trot", "pace", "walk"]      # the states in which the game shows a horse blanket
write(A / PART["saddle_cloth"][1], group(variant(mesh="props/horse/blanket_short.dae", tex=[("baseTex", "skeletal/dac/dac_saddle_cloth.png"), ("normTex", "default_norm.png"), ("specTex", "null_black.dds")])),
      group(*(f'    <variant file="quadraped/base_horse_{n}.xml" frequency="1"/>' for n in HORSE), '    <variant file="quadraped/base_horse_gather_meat.xml"/>'))
