# 0 A.D. Phase 1 Technical Report

**Development infrastructure validation.** 21 December 2026. Repository: <https://github.com/forestgeeke-sudo/Dacians-0AD>, branch `phase-1-infrastructure`.

## 1. Executive summary

Modern 3D tools can be connected to 0 A.D. reliably, in both directions, from the command line. An original Dacian house went from code to a model, through a one-command converter, into the real scenario editor. A shipped map went into Blender, was edited there, and came back into the editor with only the intended changes.

| # | Experiment | Status | Main evidence |
|---|---|---|---|
| 1 | Import game assets | **Pass** (static), **partial** (animated) | All 4,280 shipped meshes read and rewritten byte for byte; 487 structure models exported in 7.4 s |
| 2 | Original Dacian building | **Pass** | Editable model, textures and renders; 5,187 triangles |
| 3 | Automated conversion | **Pass** for buildings | One command; our mesh matches the engine's own conversion to within 0.000001 m |
| 4 | Native integration | **Pass** in Atlas; a live match was **not tested**, by design | Listed, rendered, placed, and collision detected in Atlas with no errors logged |
| 5 | Map import | **Pass** | 1,157 entities, all with models; terrain exact |
| 6 | Map export | **Pass** | Unedited round trip byte-identical; Atlas re-saved the edited map with identical terrain and entities |
| 7 | Asset library | **Pass** as a prototype | 1,760 entities, 5,674 actors and 687 terrains indexed in 4 s |

**Recommendation:** go ahead with both Asset Studio and World Studio on this base, but first make a small playable Dacian slice (section 11). The main open risk is not technical plumbing; it is the amount of art a full civilization needs.

**Terms used.** *Atlas*: the game's scenario editor. *Actor*: the game's description of how something looks. *Template*: how it behaves. *GLB*: a common modern 3D file. *PMD*: the game's own mesh file. *COLLADA (`.dae`)*: an older 3D format the game can import. *PMP*: the game's terrain file.

![Edited map in Atlas: original left, edited right](../docs/images/atlas_edit_before_after.jpg)

## 2. Software and hardware

| Item | Version |
|---|---|
| Computer | Intel i5-12400F (12 threads), 15 GB RAM, NVIDIA RTX 3050 OEM 8 GB, driver 580.173.02 |
| System | Pop!_OS 24.04, Linux 7.1.5, COSMIC desktop |
| 0 A.D. | 0.28.0, Flatpak `com.play0ad.zeroad` |
| Blender | 4.5.18 LTS (main), 5.3.1 (converter also tested) |
| Python | 3.12.3 with numpy 2.5.5, Pillow 13.0.0, lxml 6.2.1 |
| Pyrogenesis importer | 2.1.0, commit b31b5c4, plus a local fix |
| Virtual screen | Xvfb 21.1.12, software OpenGL (llvmpipe) |

## 3. Engine and file-format findings

Full reference: [docs/FINDINGS.md](../docs/FINDINGS.md). The findings that shaped the design:

- **The installed game contains no source art.** It has only converted meshes (`.pmd`) and textures (`.dds`). Tools that expect `.dae` files cannot read an installation. We read the converted files directly.
- **Mods can ship either format.** The engine converts `.dae` when needed. It uses a separate library, `libCollada`, which we can call without starting the game. That gives an exact reference for our own output.
- **Terrain is simple:** 16-bit heights at 92 units per metre, and 8 bytes per 4 m tile.
- **Scenario entities have no stored height that matters.** The engine places them on the ground.
- **Build menus use a pattern.** Builders list `structures/{civ}/house`, so a new civilization's house becomes available to its own units automatically.
- **Atlas ignores the map's saved camera** and cannot open a map from the command line. Our driver works around both.

A sweep over every shipped file: 4,280 meshes and 150 terrains rewritten byte-identical, 149 map XML files reproduced byte-identical, 1,220 animations parsed, 0 failures.

## 4. Results of each experiment

### Experiment 1: existing asset import. Pass for static, partial for animated

**Two routes were compared.** The community Pyrogenesis Importer reads source art; our exporter reads the installed game.

| | Community importer | Our direct exporter |
|---|---|---|
| Works from the installed game | No, needs the source repository | Yes |
| Blender | 4.5 with a patch; upstream crashes there; impossible in 5.x (no COLLADA) | Not needed to export; GLB opens anywhere |
| Player colour | Not applied | Applied, or kept as a mask |
| Animation | Not imported | Exported (bear 10 clips, spearman 16) |

Gaul house, Temple of Mars, Celtic house and brown bear had **identical triangle counts and bounds** in both. The Persian stable and the spearman differed. The likely reasons are random variants, a different rest pose and the ground decal that only the importer draws; this was not traced part by part. Proportions, textures, orientation and attached objects were correct on visual inspection.

![Community importer, our exporter, and an animated unit](../docs/images/import_importer_vs_direct_vs_unit.jpg)

**Batch conversion:** 565 structure templates resolved to 487 distinct models (416 MB) in 7.4 s. Each file records its original actor, chosen variants and materials.

**Limits:** ground decals and particles are kept as notes, not geometry (314 and 92 cases in that batch). A GLB holds one chosen variant, although all variants and dependencies can be listed. Riders and similar combinations stand in their rest pose in previews. Animated models can be exported but **not converted back**.

### Experiment 2: original Dacian building. Pass

![Final render, three-quarter view](../docs/images/house/three.jpg)

A two-room log house with a limestone footing, one clay-plastered room, a porch and a weathered shingle roof, based on the excavated terrace IV house at Sarmizegetusa Regia. [Evidence and conjecture are listed separately](../docs/HISTORICAL_SOURCES.md). The roof pitch and details are informed guesses, and no specialist has reviewed it.

It is made entirely by code, so an AI agent can edit it with precision. Several rounds of rendering led to fixes: daylight between shingle rows, colours that were too orange, a wrong ground level. A full rebuild takes 11 s and gives the same model and textures byte for byte.

| Method | Triangles | Finding |
|---|---|---|
| **Code-built geometry on a shared texture sheet** (chosen) | 5,187 | Best balance: sharp textures, reusable for the whole civilization, easy for AI to change |
| Individual shingles | 23,670 | Hardly different at play distance, 4.5 times heavier |
| Dense model simplified and baked | 4,000 | Works for models from elsewhere; textures less sharp, no reuse |

Shipped houses have a median of 1,202 triangles, 90% are under 2,461, and the heaviest has 20,406. Ours is therefore **heavier than typical**; a simpler version for low graphics settings would be sensible.

![Game version left, individual shingles right](../docs/images/house/game_vs_individual_shingles.jpg)

### Experiment 3: automated conversion. Pass for buildings

`./zeroad convert` takes GLB, glTF, FBX, OBJ or `.blend`. GLB was tested; the other formats were not. It takes about 5 s for the house.

| Fully automatic | Needs a decision for each asset |
|---|---|
| Scale to metres, axes, centring, triangle budget | Which side is the front (`--rotate`) |
| UV layout, texture and shadow baking, power-of-two sizes | Real-world size if the file has none (`--scale`, `--fit`) |
| Player-colour mask, from alpha or a material named "player" | Where player colour should be |
| Attachment points, from empties named `prop-...` | Which effects to attach (`--prop`) |
| Actor, template, icon, footprint and obstruction | Name, history, cost, parent template; footprint for open buildings |
| Check against the engine's own mesh converter | Final look |

**Three ways of writing the mesh were tested** for the house: our own `.dae`, Blender 4.5's `.dae`, and direct PMD. After the engine's converter, all give the same geometry (largest difference 0.000001 m). We ship our own `.dae`, because it works with Blender 5 and stays readable. As a control, the bridge converted the official Gaul house source to the same mesh the game ships (largest difference 0.00000006, in the normals).

**Footprint accuracy:** compared with 482 shipped buildings, 59% of sides were within 10% and about 79% within 20%. Good as a first value, not a final one.

**A failure found and fixed:** a test tower with 129,584 triangles, 180 parts, no UVs and centimetre units passed every technical check, but simplification had removed its walls and posts. The converter now merges split edges first, removes flat detail, and **compares silhouettes before and after**. At 4,000 triangles the tower keeps at least 93% overlap from all three sides. An impossible request (800 triangles) is refused with an explanation.

![Tower at 4,000 triangles, its textures, the refused 800-triangle version, and the simplified house](../docs/images/converter_stress_test.jpg)

### Experiment 4: native integration. Pass in Atlas

The mod `mods/dacians_dev` was loaded by the installed game in a private profile on a virtual screen.

- Atlas lists `structures/dac/house`, and renders it with correct textures, materials, orientation and player colour (blue and red owners).
- It can be placed on clear ground. Over another building it turns red, so the engine is using its obstruction.
- No errors or warnings about the mod appeared in the engine log.
- Validation: 0 errors. This covers the actor schema, the entity schema dumped from the installed engine, all references, textures, attachment points and materials.
- Gameplay values: 75 wood, 800 health, village phase, own territory, footprint 13.5 x 10 m, obstruction 12 x 8 m. By inspection, two Gaul civilian templates can build it.

**Not tested:** construction, damage and population in a running match. Matches were excluded by instruction. The house currently borrows the Gaul civilization, because there is no Dacian one yet.

![House beside a shipped Gaul house](../docs/images/atlas_house_closer.jpg)
![Atlas object list, valid placement, blocked placement](../docs/images/atlas_placement_and_collision.jpg)

### Experiment 5: external map import. Pass

"Miletus" was chosen for its mix of cliffs, sea, city walls, ships and vegetation: 768 m wide, 18 terrain textures, 1,157 entities of 66 types. Blender shows all of it, with exact heights and each entity's original ID, template, owner and rotation. Import takes about 2 s.

![Miletus in Blender](../docs/images/blender_miletus_top.jpg)

Differences from the game are visual only: terrain textures meet at hard tile edges instead of blending, water is a flat sheet, and decals, particles and the game's lighting are missing.

**Review of archimedix/0ad:** a useful web viewer and resource placer with an MIT licence. It is not a safe base for editing. It scales heights wrongly, reads terrain tiles with the wrong size, and cannot write PMP files; its own notes list the reading faults. We wrote our own reader and used it only as a reference. Its notes also claim an engine territory overflow on large maps, which we did not check.

### Experiment 6: external map export. Pass

| Edit made in Blender | In the exported file | Seen in Atlas |
|---|---|---|
| 14 m hill and a levelled platform | 373 height points | Yes |
| Paved area | 34 tiles | Yes |
| 6 entities added (3 Dacian houses, Gaul house, soldier, palm) | 6 | Yes |
| 1 temple moved, 1 rotated, 1 owner changed | 1, 1, 1 | Rotation and owner seen; move confirmed by file comparison only |
| 18 entities cleared from the platform | 18 | Yes |

Everything else stayed as it was: settings, environment and linked wall groups. Atlas then saved the map itself. Its terrain file was **byte-identical** to ours, and all 1,145 entities matched. The only setting that differed was the player list: Atlas adds an empty slot for Gaia, and our test copy had a different start camera. With no edits, the trip through Blender returns byte-identical files.

![Hill: before and after](../docs/images/atlas_hill_before_after.jpg)

**Direct files or a native script?** Both work. `map-to-js` produces a random-map script that Atlas ran without errors, with identical heights, textures and entities.

| | Direct PMP and XML | Native JavaScript |
|---|---|---|
| Fidelity | Exact, including data we do not understand | Loses wall groups, garrisons, actor seeds and camera paths; colours round by one step in 255; tile priorities are renumbered in the same order |
| Good for | Hand-made scenarios | Procedural variety, repeated play |
| **Use** | **Main route** | Optional export |

**Can maps be edited entirely outside Atlas?** For terrain, textures, entities, ownership, settings and environment: yes. Not yet supported: resizing a map, and convenient editing of garrisons, triggers and camera paths. These are preserved, not editable.

### Experiment 7: asset library. Pass as a prototype

![Sample of the catalog](../docs/images/catalog_sample.jpg)

`./zeroad catalog` indexes everything Atlas can place: 598 buildings, 754 units, 162 animals, 282 plants, 113 resources, 5,525 decorative objects and parts, and 687 terrain textures. Entries keep the original identifier, name, civilization, cost, footprint, variants and dependencies. One shipped entry refers to a missing file. A 60-entry sample is in `catalog/sample/`; its previews took 29 s.

- **Caching:** the key is a fingerprint of every file an asset needs. In a repeat run with two extra mods, 31 of 32 models were reused.
- **Mods:** the correct override order is applied, and our mod's `.dae` house was included. Tested with one installed mod, which adds only data, and our own.
- **Licences:** game art is CC BY-SA 3.0 (credit Wildfire Games, share alike); game data is GPL 2 or later. Local conversion is unproblematic. Redistribution carries those terms, so exported models are not committed. See [docs/LICENSING.md](../docs/LICENSING.md).

## 5. Screenshots and renders

The main images are shown above. All are in `docs/images/`: six house views in `docs/images/house/`, Atlas shots in `atlas_*.jpg`, Blender map renders in `blender_*.jpg`.

![Same map produced by the native script](../docs/images/atlas_scripted_map.jpg)

## 6. Commands, scripts and paths

```bash
examples/build_dacian_house.sh                # textures, model, conversion, validation
.venv/bin/pytest -q tests                     # 11 tests
python tests/sweep_formats.py                 # every shipped mesh, terrain, map, animation
./zeroad calibrate --out logs/footprint_calibration.json
./zeroad catalog OUT --glb 'structures/*'     # batch export

./zeroad map-unpack maps/scenarios/miletus W
./zeroad catalog CAT --glb W/entities.json
blender -b --factory-startup -P tools/blender/map_import.py -- W map.blend --glb CAT
blender -b map.blend -P examples/edit_miletus.py -- edited.blend
blender -b edited.blend -P tools/blender/map_export.py -- W
./zeroad map-pack W mods/dacians_dev/maps/scenarios/miletus_external_edit
./zeroad map-diff maps/scenarios/miletus mods/dacians_dev/maps/scenarios/miletus_external_edit
./zeroad map-to-js W mods/dacians_dev miletus_script
```

Atlas checks: see `HANDOFF.md`. Game data on the test computer: `/var/lib/flatpak/app/com.play0ad.zeroad/current/active/files/share/games/0ad/mods/`. Local cache: `~/.cache/dacians-0ad/`.

## 7. Recommended asset-conversion architecture

```
GLB / glTF / FBX / OBJ / .blend
  -> Blender, headless: join, scale, centre, simplify + silhouette check, UVs, bake
  -> neutral geometry (.npz) + textures (.png)
  -> Python: write .dae; engine's libCollada confirms it
  -> actor + template + icon + footprint -> mod folder -> validator -> Atlas screenshot
```

Blender handles only geometry and baking. Everything specific to 0 A.D. is plain Python, so a new Blender version cannot break the format code. Asset Studio should call these commands and add preview, footprint editing and attachment-point picking. For our own civilization, prefer shared texture sheets over baking.

## 8. Recommended external map-editor architecture

```
PMP + XML <-> editable folder (height, tiles, entities, settings, untouched original) <-> any editor
```

The editable folder is the contract. Packing applies only differences to the original, so unknown data survives. Blender is the first editor and suits scripted or sculpted work. World Studio can be a separate interface on the same folder, with the catalog as its palette. Atlas remains the final check.

## 9. Limitations, unresolved problems, failed attempts

**Limits**

- Nothing was tested in a running match or on the real graphics card. Atlas used software rendering.
- Map editing was proven in Atlas on one scenario. File round trips were proven on all shipped maps.
- No conversion of animated units, damage stages or construction stages.
- The entity-schema check uses the installed engine; the official `checkrefs.py` tool was not run.
- Only Linux was tested. The Atlas driver is Linux-only.

**Unresolved**

- The licence for this project's original work has not been chosen.
- The importer fix exists only as a local patch; it should be offered upstream.

**Failed or changed**

- Community importer on the installed game: no source art. Replaced with direct reading.
- First simplification method: destroyed the model (Experiment 3).
- Setting the view through the map's camera: ignored by Atlas. Replaced with the player start camera.
- First native script: colour errors and wrapped tile priorities. Both fixed.
- Stopping Atlas through its launcher left it running in the background. The driver now stops the right process.

## 10. What can realistically be automated

| Level | Work |
|---|---|
| **Fully** | Format conversion, baking, icons, validation, catalog, map transfer and comparison, screenshots |
| **Mostly, with review** | Modelling buildings by code, texture sheets, footprints, scripted map edits |
| **Partly** | Balance, terrain composition, historical judgement, soldiers built from existing skeletons |
| **Not realistically yet** | New skeletal animation at the game's quality, final artistic approval, testing how a match feels |

This table is a judgement from Phase 1 experience, not a measurement.

## 11. Phase 2 recommendations

1. Create the `dac` civilization file, reusing Gaul units, and move the house to it.
2. Build five or six core buildings on the same texture sheet, with simpler versions for low graphics settings.
3. Add damage and construction stages to the converter.
4. **You play a short test match** and report. This is the largest untested area.
5. Make one Dacian soldier from existing skeletons, to learn the cost of units before promising a full roster.
6. Choose a licence, then ask the 0 A.D. community for a historical and artistic review.

Start the Asset Studio interface after step 2, when real use has shown what it needs.

## 12. Documentation and source links

- 0 A.D.: [website](https://play0ad.com), [source](https://gitea.wildfiregames.com/0ad/0ad)
- [Pyrogenesis Actor Importer](https://github.com/StanleySweet/blender_pyrogenesis_importer), [archimedix/0ad](https://github.com/archimedix/0ad)
- [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), [glTF](https://www.khronos.org/gltf/), [Blender](https://www.blender.org)
- Dacian sources: [site catalogue, TU Cluj-Napoca](https://dacit.utcluj.ro/upload/rezultate/spread_html/files/basic-html/page168.html), [Sarmizegetusa Regia](https://en.wikipedia.org/wiki/Sarmizegetusa_Regia), [Oltean thesis](https://theses.gla.ac.uk/971/1/20004olteanphd.pdf)

## 13. Artifact inventory

| Path | What it is |
|---|---|
| `assets/dacian_house/build_textures.py`, `build_model.py`, `trim_layout.json` | Source code of the house |
| `assets/dacian_house/model/` | `dac_house.blend`, `dac_house.glb`, `dac_house_high.glb` |
| `assets/dacian_house/textures/` | Base, normal and specular textures |
| `mods/dacians_dev/` | Test mod: house, builder change, edited scenario, scripted map |
| `tools/zeroad/` | Library: `vfs`, `pmd`, `pmp`, `scenario`, `actor`, `templates`, `textures`, `glb`, `dae`, `solid`, `convert`, `validate`, `catalog`, `worldio`, `engine`, `cli` |
| `tools/blender/` | `prepare_asset`, `map_import`, `map_export`, `render_glb`, `render_map`, `previews`, `pyrogenesis_import_test` |
| `tools/engine/` | `run-isolated.sh`, `atlas_session.py`, `make_overlay.py`, `collada_bridge.py` |
| `examples/` | House build script, example map edit |
| `tests/` | Test suite, format sweep, awkward test model generator |
| `logs/` | Format sweep, footprint calibration, Atlas re-save and script comparisons |
| `catalog/sample/sample.json` | 60 catalog entries |
| `docs/`, `reports/` | Documentation, images, this report |

Not committed: exported game models, previews, engine source, caches.

## 14. Continuing on another computer

1. Install 0 A.D. 0.28.0, Blender 4.2 or newer, Python 3.11 or newer, and Git LFS.
2. Clone the branch and create the environment (README, "Install").
3. Run the tests, then `examples/build_dacian_house.sh`.
4. Read `HANDOFF.md` for the rules, the next step and known traps.

This was checked with a fresh clone on the same computer: the build finished with 0 errors and all 11 tests passed. The only changed files were the `.blend` and the icon, which are not byte-stable. **A second physical computer has not been tried.**
