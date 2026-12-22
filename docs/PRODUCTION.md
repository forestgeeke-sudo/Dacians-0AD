# Making a new building or unit

Every step below was run on 2026-12-21 with Blender 4.5.18 on Linux: the building steps with a small test shed, the unit steps with the existing soldier.

**You need** the setup from the [README](../README.md). `$BL` = your Blender, `$PY` = the Python with the requirements.

```bash
BL=~/Apps/blender/blender-4.5.18-linux-x64/blender;  PY=.venv/bin/python
```

**How it fits together:** a script or a modeller makes a **master** (`.blend`, `.glb`, textures) in `assets/`. A **manifest** (`set.json`) says what the game should do with
it. The tools write the **game files** into `mods/dacians`. Never edit game files by hand: the next build replaces them.

## The everyday commands

| Command | What it does |
|---|---|
| `./zeroad preview house` | a sheet of several views under the game's rules (below) |
| `./zeroad preview --watch house` | the same on a local page that redraws when a source changes |
| `./zeroad preview --engine house` | the same subject in Atlas, on a small flat map |
| `./zeroad pictures` | portraits, unit boards and the building sheet; draws only what changed |
| `./zeroad machine` | converts a siege machine with its own moving parts (below) |
| `python tools/gallery/build_gallery.py` | one phone page with every piece, the music and the sounds, in `build/gallery` (not in git) |
| `./zeroad actors list` | who wears what, with the chance of each combination |
| `./zeroad compare-stats house` | our numbers beside the shared parent and the 15 shipped civilizations |
| `./zeroad evidence falx` | what an asset rests on, and what is our interpretation |
| `./zeroad studio` | all of this for every asset on one local page |

### preview

The subject is a template, an actor, a `.glb` or `.blend` model, or a short name; several are allowed. As in the game, faces seen from behind are hidden, textures are clamped at 0..1, player colour
is applied, and the actor's variants, pose and props are resolved. Two faults are printed in red on the sheet: texture coordinates outside 0..1, and **holes** (views where more than 2.5% shows a face from behind).

| Option | Use |
|---|---|
| `--views rts,front,three,back` | also `side`, `right`, `top`, `close` |
| `--select walnut-tunic helmet` | choose variants by name; `--looks 6` shows random ones instead |
| `--anim attack_melee --clip 0 --at .5` | another pose: animation, which of its files, moment from 0 to 1 |
| `--player 200,20,20`, `--size 640`, `--out FILE` | player colour, width of a view, where to save |

Sheets go to `~/.cache/dacians-0ad/preview/`. `--watch` also remakes the game files when a master changes (`buildings.py`, `kit.py`, `set.json`, a model, `units.json`), so it writes into `mods/dacians`.
`--engine` needs a free hidden display from 120 to 129 (`ZEROAD_DISPLAYS=FROM-TO` changes that) and uses the graphics card unless `ZEROAD_GPU=0`. The preview is an approximation of light and ground; the engine has the last word.

### pictures

`assets/pictures.json` says what to draw: `portraits`, `boards`, `sheets`. A shot names an `actor`, the variants to `select`, a pose (`anim`, `clip`, `moment`) and a camera: `look` (a view, or degrees around and
above), and for close-ups `focus` (attachment point), `span` (height of the picture there, in metres), `lift`, `right`. `rules: false` shows both sides of every face; the portraits use it.
`./zeroad pictures heroes` draws only matching files. A picture is skipped when nothing it shows has changed, and its file is kept when the new one looks the same. `--force` draws anyway.

Things that are not people (machines, helmets, tools for technology icons) use `"focus": null` with `at`, the point to look at, and `tall`, the height of the picture in metres.

### machine
The battering ram is `assets/dacian_set/machines.py`: a model, plus bones and movements in the scene property `rig`. It keeps the game's skeleton name `FourWheelRam` and its bone
names, but has its own mesh and its own animations. `examples/build_dacian_set.sh` builds it. The converter drops the last two frames of a movement, so the exporter adds one key.

### compare-stats

Neighbours are the templates of the same name, or else those with the same shared parent and rank. **above all**, **below all**: outside the range of the others. **only ours**, **missing**: a number they lack, or we do.
Numbers that are the same everywhere are left out unless `--all`. `--html FILE` writes a page that needs no network.

### evidence

`set.json` and `units.json` hold an `evidence` list (`cite`, `says`, `ours`), and each asset names its entries in `sources`. Cite only what [HISTORICAL_SOURCES.md](HISTORICAL_SOURCES.md) or
[ART_DIRECTION.md](ART_DIRECTION.md) hold: add it there first. Leave `cite` and `says` empty when nothing is known, and say so in `ours`. Then `./zeroad evidence --write` renews [EVIDENCE.md](EVIDENCE.md).
The tests fail when an original asset has no entry or cites a page the documents do not have.

### studio

`./zeroad studio [--port 8021]` prints its address. It answers only on this computer, changes nothing but preview pictures, and refuses requests from other pages. Stop it with Ctrl+C.

## Before you model

1. Read [ART_DIRECTION.md](ART_DIRECTION.md). Note which features have evidence. Put that in the `history` text, honestly.
2. Look at a shipped building of the same type: `./zeroad template structures/gaul/storehouse` (sizes, cost), `./zeroad export-actor structures/gauls/storehouse.xml /tmp/s.glb`
   (shape; keep it out of the repository).

**One build at a time.** `batch` keeps its working files in `~/.cache/dacians-0ad/batch` whatever folder you start it from. Two builds at once, even from two copies of the project, can
put one copy's model into the other. This happened on 2026-12-21. `examples/build_dacian_set.sh` waits for itself, but a `batch` you start by hand does not.

## A building

### 1. Model

**Way A: from the component kit** (all current buildings). Add a function to `assets/dacian_set/buildings.py` and a line with a random seed to `BUILD`. This made the test shed:

```python
def shed(K):
    K.ring(rect(-3, 3, -2, 2), 0, .5, "rubble")                                      # stone base
    K.logwall((-3, -2), (3, -2), .5, 3.0, 5, (0, -1)); K.logwall((-3, 2), (3, 2), .5, 3.0, 5, (0, 1))
    K.logwall((-3, -2), (-3, 2), .5, 3.0, 5, (-1, 0), shift=.5); K.logwall((3, -2), (3, 2), .5, 3.0, 5, (1, 0), shift=.5)
    K.gable(-3, 3, -2, 2, 2.9, 5.2, "shingle", "x", .6, "plank", wall=3.0)
    K.door((0, -2.1, .5), 1.2, 2.0); K.cloth((1.4, -2.3, 2.6), (2.4, -2.3, 2.6), 1.0)  # cloth shows the player's colour
    K.prop("smoke", (0, 0, 5.2)); K.weather()
```
```bash
$BL -b --factory-startup --python-exit-code 1 -P assets/dacian_set/buildings.py -- shed      # writes models/shed.blend and shed.glb
```

The parts (`ring`, `logwall`, `daubwall`, `masonry`, `gable`, `hip`, `cone`, `door`, `window`, `stairs`, `jar`, ...) are described in `kit.py`. They keep textures in range for you.

**Way B: by hand in any 3D program.** Export a `.glb` and follow the same rules:

| Rule | Why |
|---|---|
| 1 unit = 1 metre, origin at ground centre, front facing -Y in Blender | size, placement and facing in the game |
| Continue walls about 2.5 m below ground | no gaps on slopes |
| Texture coordinates inside 0..1 | the engine clamps them; anything outside smears, and `validate` reports an error |
| At most 65,535 vertices. Current buildings: 580 to 3,550 triangles | engine limit; speed |
| Empties named `prop-NAME` mark attachment points (`prop-smoke`, `prop-garrisoned`) | smoke, flags, gate leaves |
| Player colour: base texture with alpha 0 there | the only place the owner's colour shows |

New texture strips go into `build_textures.py` and `trim_layout.json`; all buildings share that one sheet.

### 2. Look at it

```bash
./zeroad preview assets/dacian_set/models/shed.glb          # add --watch while you work on it
```
`rts` is close to the game camera. Judge the shape there first; detail that vanishes at that distance costs triangles for nothing.

### 3. Describe it in `assets/dacian_set/set.json`

```json
{"name": "shed", "meshes": ["shed"], "template": "structures/dac/shed", "parent": "template_structure_economic_storehouse",
 "generic_name": "Shed", "history": "What is known and what is our interpretation.", "sources": ["timber"], "props": [["smoke", "particle/smoke_small_light.xml"]]}
```

| Field | Meaning |
|---|---|
| `meshes` | one or more models; the game picks one at random per building |
| `template`, `parent` | game entity to write, and the shipped type it inherits cost, health and function from. Leave out `template` for a part (such as a gate leaf) |
| `generic_name`, `specific_name`, `history` | texts in the game |
| `sources` | what it rests on: names from `evidence` at the top of the file ([evidence](#evidence)) |
| `props` | attachment point and what sits there; every point must exist in **every** listed mesh |
| `states` | props for named states, such as an open and a closed gate |
| `extra` | anything else for the template, as nested tags |
| `turrets` | standing places on walls: `x`, `z` lists and height `y` |
| `obstruction`, `footprint`, `height` | only when the measured size is wrong (yards, open fronts) |
| `max_tris`, `ao`, `destruction`, `no_center` | triangle limit (8000), size of the baked shadow texture (512; 0 = none), collapse effect, keep the model's own origin |
| `defensive`, `garrison_flag`, `scaffold`, `auto_stages` | defensive-building behaviour, flag when garrisoned, upgrade scaffold, automatic foundation and rubble (on by default) |
| `actor` | another path for the visual file |

At the top of the file: target `mod`, `civ`, texture sheet, folders and material for the whole set.

### 4. Build and check

```bash
./zeroad batch assets/dacian_set/set.json --only shed        # the last argument can list several names
./zeroad validate mods/dacians
$PY -m pytest -q tests
```

`batch` prints triangles, the size the game will use and `engine_error`, the difference from the mesh the game's own converter makes (should be near 0).
`validate` must say **0 errors**. "no unit template can build it" means the building works but is on no builder's list: workers build
the names in their template's `Builder/Entities` (`structures/{civ}/house` and so on). A building with a new name must be added there.

### 5. See it in the real engine

Atlas, the scenario editor, on a hidden screen with its own profile. This never starts a match.

```bash
$PY assets/dacian_civ/build_demo_map.py                       # showcase map; add your building there
$PY tools/engine/make_overlay.py mods/dacians/maps/scenarios/dacians_showcase /tmp/view 256 200    # camera at x, z
$PY tools/engine/atlas_session.py --display 120 --mods public,dacians,view --mod dacians=mods/dacians --mod view=/tmp/view zoom:4 shot:/tmp/shot.png
```
With an NVIDIA card, put `ZEROAD_GPU=1` in front ([GPU_RENDERING.md](GPU_RENDERING.md)). Files can pass every check and still look wrong: look at the picture.

### A single building without a manifest

For a one-off model with its own textures. It writes mesh, textures, actor, template and icon in one go:

```bash
./zeroad convert model.glb my_house --mod /tmp/my_mod --template structures/dac/my_house --civ dac --prop smoke=particle/smoke_small_light.xml
```

## A unit

A soldier is a **body** bound to the game's skeleton, plus **pieces** (weapon, shield, cap) attached to its points. The skeleton brings all shipped animations.

1. **Body.** Model it around the rest pose of `assets/dacian_infantry/rig/m_armor_pants_tunic_long.dae` (about 3.9 units to the top of the neck, front -Y). Name the vertex groups like the
   rig's bones and give each vertex one to four. `assets/dacian_infantry/build.py` does it by script:
   `$BL -b --factory-startup --python-exit-code 1 -P assets/dacian_infantry/build.py`
2. **Bind it.** Use the rig the body was made for (`f_dress.dae` for the woman's dress). Unknown bone names stop the command.
   ```bash
   ./zeroad skin assets/dacian_infantry/models/dac_body.blend --rig assets/dacian_infantry/rig/m_armor_pants_tunic_long.dae --mod mods/dacians --group skeletal/dac
   ```
   Expect no `warnings`, `moved_vertices` 0 and `max_influences` of 4 or less.
3. **Pieces.** Origin at the grip or attachment point, `"no_center": true` in `assets/dacian_infantry/set.json`, then `./zeroad batch assets/dacian_infantry/set.json`.
4. **Actor:** one row in the table `assets/dacian_infantry/units.json`: `body`, `cloth` (colour: frequency), `wears` (names from `parts`), `either` (a choice, with frequencies), `rest` (resting animations), `acts`
   (the others), `sources`. Riders have a second row under `mounts`. An actor written by hand goes under `by_hand`, with its `sources`; the tests want every actor in exactly one place. Then run `$PY assets/dacian_infantry/build_actors.py` and `./zeroad actors list NAME`. Heads and some weapons are still shipped ones.
5. **Statistics:** a template in `mods/dacians/simulation/templates/units/dac/`, with a `template_unit_...` parent. An original template replaces the stand-in of the same name at the next
   `./zeroad scaffold-civ gaul dac mods/dacians --config assets/dacian_civ/standins.json --table docs/STANDINS.md`.
6. **Picture:** a line under `portraits` in `assets/pictures.json`, then `./zeroad pictures`.
7. **Check** as for buildings. To see it moving, export it with an animation and open the file in Blender:
   `./zeroad --mods "$PWD/mods/dacians" export-actor units/dacians/infantry_swordsman_e.xml /tmp/soldier.glb --anim Idle`

## Rebuild everything

```bash
examples/build_dacian_set.sh                  # textures, models, game files, validation
examples/build_dacian_set.sh --convert-only   # game files only
```

Measured on a 12-thread computer on 2026-12-21: 44 s for everything, and `git status` was clean afterwards. Files that would only differ in stamps or noise are kept: a Blender model is written when its
`.glb` or the contents of its `.blend` changed (`tools/blender/keep.py`), an icon when it looks different. So a changed file in git means a real change.

## When something fails

| Message | Do this |
|---|---|
| `UVs run from ... the game clamps model textures` | cut or shift long faces so texture coordinates stay in 0..1 |
| `attach points missing in the model` | add the `prop-NAME` empty, or remove the prop from the manifest |
| `simplification changed the shape too much` | raise `max_tris`, or simplify the model by hand |
| `bones not in the shipped rig` | rename the vertex group |
| `converter crashed: ... invalid merge-dirs` | run it again. Flatpak sometimes fails to start when several conversions begin at once (17 of 400 starts, eight at a time) |
| `the game leaves holes here` | a face is missing its other side: give the sheet a second layer facing the other way, or close the shape |
| `no evidence entry`, `has no sources` | see [evidence](#evidence) |
| `Blender not found` | set `BLENDER=/path/to/blender` |

Licence lines and credits for new files: [LICENSING.md](LICENSING.md).
