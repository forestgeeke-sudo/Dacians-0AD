# Credits

This project is not made, checked or endorsed by Wildfire Games.

## 0 A.D. by Wildfire Games

**Author:** Wildfire Games, <http://www.wildfiregames.com/>. Game: [0 A.D.](https://play0ad.com), version 0.28.0.
**Art and audio:** [CC BY-SA 3.0](http://creativecommons.org/licenses/by-sa/3.0/). **Data and engine:** GPL version 2 or later.
0 A.D.'s own art notice adds that some of its textures derive from CGTextures material, distributed with special permission.

### Included in this repository

| Here | From 0 A.D. | Changes |
|---|---|---|
| every file in `assets/dacian_infantry/rig/`, such as `m_armor_pants_tunic_long.dae` | the file of the same name in `art/meshes/skeletal/new/` | none; complete files, with skeleton, skin weights and the original mesh |
| every body in `mods/dacians/art/meshes/skeletal/dac/` (`dac_body*`, `dac_robe*`, `dac_dress*`) | skeleton, bind pose and attachment points of those files | mesh, weights and materials replaced by ours |
| `mods/dacians/art/textures/ui/session/portraits/units/dac/` | heads, hair and weapons visible in the pictures | rendered with our bodies |
| `mods/dacians/simulation/data/civs/dac.json` | `simulation/data/civs/gaul.json` | civilization, templates and names replaced; music list kept |
| `mods/dacians/simulation/templates/`: every file marked "TEMPORARY stand-in" ([list](docs/STANDINS.md)) | the Gaul template of the same name | generated child template with changed references and names |
| `mods/dacians_dev/maps/` | scenario "Miletus" | terrain, textures and entities edited; second copy converted to a random-map script |
| `catalog/sample/`, `logs/` | names, statistics and measurements of shipped files | collected by our tools |
| `docs/images/` except `house/`, and pictures in `reports/` | game models, terrain and interface | screenshots and renders |

### Used by reference, not copied

`mods/dacians` needs the installed game and points to these files in it (listed from its actors and templates on 2026-12-21, units included):

- **Heads:** `props/new/head_beard`, `head_beard_longhair`, `head_beard_large`, `head_beard_small`, `head_beard_wide`, `head_longhair`, `head_boudicca`, `dudette_head_a`, with textures `props/head/celt_*`, `hele_d`, `hele_h`
- **Weapons and gear:** `props/units/weapons/` `spear`, `spear_lance_cavalry`, `jav_loaded`, `jav_ammo`, `csword`, `bow_recurve`, `arrow_back`; `quiver_back`, `staff`, helmet `hele_scythian_b`
- **Horses:** mesh `skeletal/horse_celtic`, with armour, blankets and reins from `props/horse/cav_*`
- **Animations and behaviour:** the variants `biped/base_*`, `carry_*`, `approach_*`, `gather_*`, `attack_*`, `build*`, `female_*`, `death_infantry` and the like
- **Building parts:** foundations `structures/fndn_*`, rubble `rubble/rubble_stone_*`, `scaf_9x3_wall`, destruction variants, `garrison_flag_celt`, smoke and
  dust particles, the rally-flag base
- **Materials and neutral textures:** `player_trans_*`, `objectcolor_*`, `basic_trans_*`, `default_norm`, `null_black`
- **Templates:** the shared `template_*` parents, and the Gaul templates and models behind the [stand-ins](docs/STANDINS.md)
- **Sound and music:** all of it, including the six Celtic pieces named in `dac.json`

People behind 0 A.D. are listed in the game under *Credits* in the main menu and in its `gui/credits/texts/`.

## This project

Dacians for 0 A.D. contributors. Much of the code, art and text was written with AI assistants (Claude, by Anthropic) under the direction of the
repository owner; commit messages name the assistant.

## Tools and sources

- [Blender](https://www.blender.org), Python, NumPy, SciPy, Pillow, lxml, pytest: used, not included.
- Historical facts: [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md) and [docs/HISTORICAL_SOURCES.md](docs/HISTORICAL_SOURCES.md) name the publications. No
  picture, drawing or 3D model from them was copied into this repository.
- Reviewed only, no code copied: the Pyrogenesis importer for Blender (GPL-2.0-or-later) and archimedix/0ad (MIT).
