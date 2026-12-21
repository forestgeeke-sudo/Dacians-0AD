# Dacians for 0 A.D.: development toolkit

Tools and tests for making original [0 A.D.](https://play0ad.com) civilizations, starting with the Dacians, with modern 3D
software. Phase 1 proves the pipelines; it is not a playable civilization yet.

**Start here:** [PROJECT_STATUS.md](PROJECT_STATUS.md) · [HANDOFF.md](HANDOFF.md) · [ROADMAP.md](ROADMAP.md) ·
Phase 1 report ([Markdown](reports/0AD_Phase_1_Technical_Report.md), [PDF](reports/0AD_Phase_1_Technical_Report.pdf))

![Dacian houses in Atlas](docs/images/atlas_house_close.jpg)

## Install

Needs: 0 A.D. **0.28.0** (Flatpak `com.play0ad.zeroad` or native), Python 3.11+, Blender 4.2 or newer (tested: 4.5.18 LTS and
5.3.1), Git LFS. For Atlas checks without a visible window: Xvfb, ImageMagick, libX11, libXtst, rsync (Linux only).

```bash
git lfs install && git clone -b phase-1-infrastructure https://github.com/forestgeeke-sudo/Dacians-0AD && cd Dacians-0AD
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/pytest -q tests          # about 15 s
```

Settings, only if detection fails: `BLENDER=/path/to/blender`, `ZEROAD_DATA=/path/to/data` (folder containing `mods/`),
`ZEROAD_COLLADA=/path/to/libCollada.so`, `ZEROAD_PYTHON=/path/to/python`.

## Use

```bash
examples/build_dacian_house.sh                                   # everything for the house, from code to validated mod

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
| `assets/dacian_house/` | original source: texture and model code, `.blend`, `.glb`, textures |
| `mods/dacians_dev/` | development mod (house, test scenario, test random map) |
| `catalog/sample/` | 60-entry sample of the asset catalog |
| `tests/`, `logs/`, `docs/`, `reports/` | tests, evidence, documentation, reports |

Licences and credits: [docs/LICENSING.md](docs/LICENSING.md).
