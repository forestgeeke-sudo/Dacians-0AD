# Dacians for 0 A.D.

**Unit changes** · Follow the [Unit Atlas verification guide](docs/UNIT-ATLAS.md) when changing a unit, building, combat rule, bonus, or actor.

An original Dacian civilization for [0 A.D.](https://play0ad.com), and the tools that build it from modern 3D software.

**State:** the Dacians can be selected, with original buildings, soldiers and heroes, and their own sounds and music. Only the field and the relic cart (catafalque) still use the game's shared looks
([stand-ins](docs/STANDINS.md)). **No match has been played yet**; gameplay is unverified.

| I want to | Read |
|---|---|
| try it in the game | [docs/PLAYTEST.md](docs/PLAYTEST.md) |
| know where the project stands | [PROJECT_STATUS.md](PROJECT_STATUS.md), [ROADMAP.md](ROADMAP.md), [HANDOFF.md](HANDOFF.md) |
| make a building or unit | [docs/PRODUCTION.md](docs/PRODUCTION.md) |
| know how it should look, and why | [docs/ART_DIRECTION.md](docs/ART_DIRECTION.md), [docs/HISTORICAL_SOURCES.md](docs/HISTORICAL_SOURCES.md) |
| understand the engine's formats | [docs/FINDINGS.md](docs/FINDINGS.md), [docs/GPU_RENDERING.md](docs/GPU_RENDERING.md) |
| reuse something | [LICENSE.md](LICENSE.md), [CREDITS.md](CREDITS.md) |
| read about Phase 1 | report as [Markdown](reports/0AD_Phase_1_Technical_Report.md) or [PDF](reports/0AD_Phase_1_Technical_Report.pdf) |

## Install

Needs: 0 A.D. **0.28.0** (Flatpak `com.play0ad.zeroad` or native), Python 3.11+, Blender 4.2 or newer (tested: 4.5.18 LTS and
5.3.1), Git LFS. For Atlas checks without a visible window: Xvfb, ImageMagick, libX11, libXtst, rsync (Linux only).

```bash
git lfs install && git clone -b phase-2-civilization https://github.com/forestgeeke-sudo/Dacians-0AD && cd Dacians-0AD
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/pytest -q tests          # about 40 s
```

Settings, only if detection fails: `BLENDER=/path/to/blender`, `ZEROAD_DATA=/path/to/data` (folder containing `mods/`),
`ZEROAD_COLLADA=/path/to/libCollada.so`, `ZEROAD_PYTHON=/path/to/python`.

## Use

```bash
examples/build_dacian_set.sh                                     # buildings and infantry pieces, from code to validated mod
./zeroad batch assets/dacian_set/set.json --only house           # only one building

# modern model -> game files (add --prop, --footprint, --max-tris ... see ./zeroad convert -h)
./zeroad convert model.glb my_house --mod mods/my_mod --template structures/dac/my_house --civ gaul
./zeroad validate mods/my_mod

# game assets -> modern formats, and the searchable library
./zeroad export-actor structures/gauls/house.xml house.glb
./zeroad catalog OUT --glb 'structures/gaul/*'                   # --mods a,b before "catalog" adds other mods

# maps: unpack -> Blender -> pack
./zeroad map-unpack maps/scenarios/miletus W
./zeroad catalog CAT --glb W/entities.json                       # models this map needs
blender -b --factory-startup -P tools/blender/map_import.py -- W map.blend --glb CAT
#   ... edit map.blend by hand or by script (examples/edit_miletus.py) ...
blender -b map.blend -P tools/blender/map_export.py -- W
./zeroad map-pack W mods/my_mod/maps/scenarios/my_map
./zeroad map-diff maps/scenarios/miletus mods/my_mod/maps/scenarios/my_map
./zeroad map-to-js W mods/my_mod my_script                       # same map as a native random-map script
```

## Layout

| Path | Contents |
|---|---|
| `zeroad`, `tools/zeroad/` | command line and Python library (file formats, converter, validator, catalog, maps) |
| `tools/blender/` | headless Blender scripts |
| `tools/engine/` | isolated game/Atlas runner, engine converter bridge |
| `mods/dacians/` | **the mod**; mostly generated, see [docs/PRODUCTION.md](docs/PRODUCTION.md) |
| `assets/dacian_set/`, `assets/dacian_infantry/`, `assets/dacian_civ/` | masters: buildings, soldiers, civilization files and showcase map |
| `assets/dacian_house/` | Phase 1 house, superseded |
| `mods/dacians_dev/` | two test maps for the map tools |
| `examples/` | rebuild script, example map edit |
| `catalog/sample/` | 60-entry sample of the asset catalog |
| `tests/`, `logs/`, `docs/`, `reports/` | tests, evidence, documentation, reports |

## Licence

Code, tools and gameplay templates: **GPL-2.0-or-later**. Artwork, models and textures: **CC BY-SA 3.0**. Parts come from 0 A.D. by Wildfire Games and keep
their credit: [LICENSE.md](LICENSE.md), [CREDITS.md](CREDITS.md). This project is not affiliated with Wildfire Games.
