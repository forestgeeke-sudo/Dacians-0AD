# Making a new building or unit

Every step below was run on 2026-12-21 with Blender 4.5.18 on Linux: the building steps with a small test shed, the unit steps with the existing soldier.

**You need** the setup from the [README](../README.md). `$BL` = your Blender, `$PY` = the Python with the requirements.

```bash
BL=~/Apps/blender/blender-4.5.18-linux-x64/blender;  PY=.venv/bin/python
```

**How it fits together:** a script or a modeller makes a **master** (`.blend`, `.glb`, textures) in `assets/`. A **manifest** (`set.json`) says what the game should do with
it. The tools write the **game files** into `mods/dacians`. Never edit game files by hand: the next build replaces them.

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
$BL -b -P tools/blender/render_glb.py -- /tmp/look --views rts,three assets/dacian_set/models/shed.glb
```
`rts` is close to the game camera. Judge the shape there first; detail that vanishes at that distance costs triangles for nothing.

### 3. Describe it in `assets/dacian_set/set.json`

```json
{"name": "shed", "meshes": ["shed"], "template": "structures/dac/shed", "parent": "template_structure_economic_storehouse",
 "generic_name": "Shed", "history": "What is known and what is our interpretation.", "props": [["smoke", "particle/smoke_small_light.xml"]]}
```

| Field | Meaning |
|---|---|
| `meshes` | one or more models; the game picks one at random per building |
| `template`, `parent` | game entity to write, and the shipped type it inherits cost, health and function from. Leave out `template` for a part (such as a gate leaf) |
| `generic_name`, `specific_name`, `history` | texts in the game |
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
4. **Actor:** which body, pieces and animations belong together, and how ranks differ. Written by `assets/dacian_infantry/build_actors.py`. Heads and some weapons are still shipped ones.
5. **Statistics:** a template in `mods/dacians/simulation/templates/units/dac/`, with a `template_unit_...` parent. An original template replaces the stand-in of the same name at the next
   `./zeroad scaffold-civ gaul dac mods/dacians --config assets/dacian_civ/standins.json --table docs/STANDINS.md`.
6. **Check** as for buildings. To see it moving, export it with an animation and open the file in Blender:
   `./zeroad --mods "$PWD/mods/dacians" export-actor units/dacians/infantry_swordsman_e.xml /tmp/soldier.glb --anim Idle`

## Rebuild everything

```bash
examples/build_dacian_set.sh                  # textures, models, game files, validation
examples/build_dacian_set.sh --convert-only   # game files only
```

Measured on a 12-thread computer: 32 s for everything. On the same Blender version, all meshes, `.glb` files, textures and templates came out byte-identical. Expected differences:
`.blend` files (they store details of the session), icons (1 of 255 brightness steps at most) and the order of four lines in `wall_gate.xml`. If only those differ, run `git checkout` on them.

## When something fails

| Message | Do this |
|---|---|
| `UVs run from ... the game clamps model textures` | cut or shift long faces so texture coordinates stay in 0..1 |
| `attach points missing in the model` | add the `prop-NAME` empty, or remove the prop from the manifest |
| `simplification changed the shape too much` | raise `max_tris`, or simplify the model by hand |
| `bones not in the shipped rig` | rename the vertex group |
| `converter crashed: ... invalid merge-dirs` | run it again. Flatpak sometimes fails to start when several conversions begin at once (17 of 400 starts, eight at a time) |
| `Blender not found` | set `BLENDER=/path/to/blender` |

Licence lines and credits for new files: [LICENSING.md](LICENSING.md).
