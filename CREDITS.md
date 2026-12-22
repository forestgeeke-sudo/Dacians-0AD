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
- **Weapons and gear:** `props/units/weapons/` `spear`, `spear_lance_cavalry`, `jav_loaded`, `jav_ammo`, `csword`, `bow_recurve`, `arrow_back`; `quiver_back`, `staff`
- **Horses:** mesh `skeletal/horse_celtic`, with armour, blankets and reins from `props/horse/cav_*`; Burebista's saddle cloth is the game's blanket mesh with our own picture
- **Trader's donkey, bolt shooter and its cart:** `units/celts/trader_h`, `units/hellenes/trader_h`, `skeletal/celt_trader`, `props/siege_artillery/*`, `props/special/wagon_two_wheel_empty`; the crew files `siege_crew_*`, `fisherman` and `trader_r` follow the
  shipped figures of the same role with Dacian bodies, heads and textures
- **Animations and behaviour:** the variants `biped/base_*`, `carry_*`, `approach_*`, `gather_*`, `attack_*`, `build*`, `female_*`, `death_infantry` and the like
- **Building parts:** foundations `structures/fndn_*`, rubble `rubble/rubble_stone_*`, `scaf_9x3_wall`, destruction variants, `garrison_flag_celt`, smoke and
  dust particles, the rally-flag base
- **Materials and neutral textures:** `player_trans_*`, `objectcolor_*`, `basic_trans_*`, `default_norm`, `null_black`
- **Templates:** the shared `template_*` parents, and the Gaul templates and models behind the [stand-ins](docs/STANDINS.md)
- **Sound:** everything not listed under [Sound and music we include](#sound-and-music-we-include)

People behind 0 A.D. are listed in the game under *Credits* in the main menu and in its `gui/credits/texts/`.

## Sound and music we include

**Music**, `mods/dacians/audio/music/`. Written and produced by a person, not generated. Changes: level adjusted, converted from MP3 to Ogg Vorbis.
These files stay under CC BY 4.0; our own licence does not replace it.

- "Night Vigil" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_night_vigil.ogg`)
- "Vulcan" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_vulcan.ogg`)
- "Gypsy Shoegazer" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_dirge.ogg`)
- "Crowd Hammer" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_crowd_hammer.ogg`)
- "Temple of the Manes" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_temple_of_the_manes.ogg`)
- "The Pyre" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_the_pyre.ogg`)
- "Willow and the Light" Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under Creative Commons: By Attribution 4.0, https://creativecommons.org/licenses/by/4.0/ (`dac_willow_and_the_light.ogg`)

**Sounds**, `mods/dacians/audio/dacian/`. All [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (public domain dedication; credit is a courtesy).
Changes: cut, filtered below 55 Hz, faded, level adjusted, two pieces of `timber` layered, converted from the Freesound preview files to Ogg Vorbis.

| Clip | Original title | By | Source |
|---|---|---|---|
| `smithy` | "Blacksmith.wav" | LarsErikErtzgaardRingen | [freesound.org/s/609757](https://freesound.org/s/609757/) |
| `door` | "short creaks creek creaky door open close.wav" | HowardV | [freesound.org/s/393800](https://freesound.org/s/393800/) |
| `timber` | "wood plank impact ground hits forest bouncing" | unfa | [freesound.org/s/857862](https://freesound.org/s/857862/) |
| `horn` | "war horn.wav" | adharca | [freesound.org/s/539956](https://freesound.org/s/539956/) |
| `battle_cry` | "Rowdy Group Hype Yell 2 - WITHOUT reverb..wav" | WelvynZPorterSamples | [freesound.org/s/621371](https://freesound.org/s/621371/) |
| `male_fight_1, male_fight_2, male_fight_3` | "Male Fight Grunts" | ale-batec | [freesound.org/s/511023](https://freesound.org/s/511023/) |
| `male_effort_1, male_effort_2` | "strenuous_grunts" | takareads | [freesound.org/s/841313](https://freesound.org/s/841313/) |
| `male_attack_1, male_attack_2` | "TELV 152 Worker Attack grunt.mp3" | mf_gloom | [freesound.org/s/517858](https://freesound.org/s/517858/) |
| `female_effort_1` | "EffortNoise.wav" | Keskaowl | [freesound.org/s/507730](https://freesound.org/s/507730/) |

`messenger_ready`, `messenger_tap_1`, `messenger_tap_2`, `plea_victory`, `plea_harvest`, `lit_harvest`, `fire_out`: computed by `assets/dacian_audio/made_sounds.py`, our own work
([CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)). `lit_victory` mixes such sounds with the horn and the group shout above.

The sound-group files (`.xml`) and `assets/dacian_audio/` are ours (GPL-2.0-or-later). Licences checked on the source pages on 2026-12-21.

## This project

Dacians for 0 A.D. contributors. Much of the code, art and text was written with AI assistants (Claude, by Anthropic) under the direction of the
repository owner; commit messages name the assistant.

## Tools and sources

- [Blender](https://www.blender.org), Python, NumPy, SciPy, Pillow, lxml, pytest: used, not included.
- Historical facts: [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md) and [docs/HISTORICAL_SOURCES.md](docs/HISTORICAL_SOURCES.md) name the publications. No
  picture, drawing or 3D model from them was copied into this repository.
- Reviewed only, no code copied: the Pyrogenesis importer for Blender (GPL-2.0-or-later) and archimedix/0ad (MIT).
