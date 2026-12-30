# Handoff

For any person or AI agent continuing on any computer. Nothing outside this repository is needed except the installed game,
Blender and Python (README, "Install"). Execution mode: solo (chosen 2026-12-21).

## Rules
- **Never start or play a match**, including bot matches and replays. `tools/engine/run-isolated.sh` refuses the options that would.
- Do not touch the owner's real game profile or desktop. Use the isolated runner; it has its own profile and virtual screen.
- Do not commit game archives, exported game models, caches or credentials.
- Work on a branch and pull first. Do not push to `main` without the owner's word.
- "Valid files" is not proof. Look at a render or an Atlas screenshot before calling an asset done.

## Next step
The first match was played on 22 December 2026; the balance was adjusted afterwards (`docs/BALANCE.md`, "Group fights and economy"). Recorded matches are evidence: `replays/0.28.0/*/metadata.json` holds population, resources and losses every 30 seconds (read it, never replay it). Until the next results, continue with Phase 3 in `ROADMAP.md`. Read `docs/DESIGN_DECISIONS.md` before changing any technology, bonus or special building.

## Two computers, one version
GitHub's default branch is what the owner's computers install, by themselves, every 5 minutes, while the game is closed. So: tests and validator clean, **commit, push**. What is not pushed reaches nobody, and what is pushed is played: do not push a broken `mods/dacians` to the default branch.

`dacians-sync --status` (in `~/bin` on both) tells which commit is installed. On the Nitro it also fetches files that were changed in the Mac's game folder and puts them in `~/.cache/dacians-0ad/from-mac/DATE/` with `CHANGES.txt`. **Look there at the start of a session.** Merge such a change where it is made (table below, usually not in `mods/dacians` itself), build, test, push; the Mac then sees its change on GitHub and the note disappears. Until then the Mac keeps its own version of those files, except where GitHub changed the same file: then GitHub's is installed and the Mac's is kept in `~/.local/share/dacians-sync/local-edits`.
On another computer, reinstall by hand (README, "Install").

Since 2026-12-30 the owner's games load Dacians as one part of a combined mod, `ages_and_civs`. `dacians-sync` therefore installs into `parts/dacians` of the game's data folder (not `mods/dacians`) and rebuilds the combined mod. Nothing changes in this repository: `mods/dacians` stays a complete mod that also works alone.

## Where things are made
Never edit generated files in `mods/dacians` by hand; the next build overwrites them.

| To change | Edit | Then run |
|---|---|---|
| A building's shape | `assets/dacian_set/buildings.py` | `examples/build_dacian_set.sh` |
| A construction site | nothing: `assets/dacian_set/building_site.py` derives it from the building; seven models have one | the same |
| A boat's shape | `assets/dacian_set/ships.py` (its numbers and text: the unit template) | the same |
| The battering ram's shape and movements | `assets/dacian_set/machines.py` (its numbers and text: the unit template) | the same |
| The phone gallery | `tools/gallery/` | `python tools/gallery/build_gallery.py` |
| The Messenger's circles on the ground | `assets/dacian_set/build_rings.py` (radius comes from the aura files) | `python assets/dacian_set/build_rings.py` |
| Computed sounds (Messenger) | `assets/dacian_audio/made_sounds.py`; list `made` in `audio.json` | as the next row |
| Sounds and music | `assets/dacian_audio/audio.json` | `python3 assets/dacian_audio/build_audio.py`; read `docs/AUDIO.md` |
| A building's text, size or numbers | `assets/dacian_set/set.json` | the same, with `--convert-only` |
| Bodies, weapons, caps | `assets/dacian_infantry/build.py` | the same script |
| Who wears what, faces, beards | the table `assets/dacian_infantry/units.json` (`./zeroad actors list` prints it with chances) | the same, with `--convert-only` |
| Bolt shooter, its crew, trader, fisherman | their actors in `mods/dacians/art/actors/units/dacians/` **directly**; list new ones under `by_hand` in `units.json` with their sources | `zeroad validate`, `./zeroad evidence --write` |
| Borrowed templates | `assets/dacian_civ/standins.json` | `zeroad scaffold-civ` (line at the top of `docs/STANDINS.md`) |
| Unit numbers, heroes, bonuses, technologies | the files in `mods/dacians/simulation/` **directly** (hand-written, except those marked "TEMPORARY stand-in" and the buildings) | `zeroad validate`, `zeroad balance` |
| Portraits, unit boards, building sheet | `assets/pictures.json` | `./zeroad pictures` |
| What an asset rests on | `evidence` and `sources` in `set.json` and `units.json` | `./zeroad evidence --write` |
| Showcase map | `assets/dacian_civ/build_demo_map.py`; object numbers stay the same through `showcase_ids.tsv` | that script |

Details: `docs/PRODUCTION.md`. To look at something: `./zeroad preview NAME` (`--watch`, `--engine`); everything on one page: `./zeroad studio`.

## Checking something in Atlas
```bash
python tools/engine/make_overlay.py mods/dacians/maps/scenarios/dacians_showcase /tmp/view 256 200      # map, output, x, z
ZEROAD_GPU=1 python tools/engine/atlas_session.py --display 101 --mods public,dacians,view \
  --mod dacians=$PWD/mods/dacians --mod view=/tmp/view zoom:4 shot:out.png
```
Atlas has no "open this map" option, so the overlay replaces its start-up map. It works on a copy. `--game` instead of Atlas opens the main menu (menus only, never start a match).

## Traps already hit
| Trap | What to do |
|---|---|
| The installed game has no `.dae` or `.png` art, only `.pmd` and `.dds` | Use our reader. The community importer needs source art from the game's Git LFS |
| The community importer 2.1.0 crashes on Blender 4.4+ | Accept extra arguments in its operator `__init__` (local patch, not in this repository) |
| Blender 5 has no COLLADA | We write `.dae` ourselves |
| glTF splits vertices, and Blender's default UVs make every face an island; simplifying then destroys the model | Weld, dissolve, collapse, then the silhouette check (`shape_check`) |
| Files can pass every check and still look broken | Same check, plus look at the icon |
| Building fronts face -Y in Blender; the engine adds 180 degrees to entity rotation | Handled in `map_import.py` and `map_export.py` |
| Atlas ignores the map's `<Camera>` | Set player `StartingCamera` (the overlay does) |
| Atlas survives its wrapper process and may ignore SIGTERM after its display is gone | `atlas_session.py` stops it by profile path before closing the display |
| A bonus that names a class no unit has does nothing and gives no message | `validate` now checks classes, statistics, icons and technologies |
| Blender shows faces from both sides, the game does not: shields looked right in Blender and showed their back in the game | `inside_out` in `build.py` and `tests/test_people_models.py` |
| Cloth and boards are two sheets a few centimetres apart; when one side is forgotten the game shows a hole, Blender does not | `./zeroad preview` reports holes |
| The order of vertex groups in a rebuilt body changes from run to run | harmless; `keep.py` compares weights by bone name |
| A variant without `frequency` is only chosen by name; if every variant of a group has one, any animation can become the resting pose | give a frequency to the default only |
| A tube that bends more sharply than it is thick turns inside out at the fold (the felt cap did) | give each ring its own front and back point, so that rings never cross; `tests/test_preview.py` looks for the hole |
| `RandGain` in a sound group makes the game ignore `Gain` | write the range around the wanted level |
| One bad skeleton file stopped the conversion of all others | `engine.py` hands them over one by one, as the game does |
| Several Flatpak starts at once sometimes fail ("invalid merge-dirs", "Can't mkdir") | `engine.py` retries |
| Blender writes the home folder into `.blend` files | build with `examples/build_dacian_set.sh` |
| Sounds, music, maps and models are in Git LFS. A copy made without Git LFS holds 130-byte notes instead: the mod loads and is silent | compare checksums with a complete copy; `git lfs pull`, or as in the Mac's `~/bin/dacians-sync` |
| `Engine.PlayUISound` says nothing about a missing sound group | `validate` checks them; test clips by path |
| More than about 6 zoom steps in Atlas put the camera underground: black picture | `zoom:6` is the closest safe view |
| The automatic footprint of a building with an open yard covers only its hall | set `obstruction` and `footprint` in `set.json` |
| Tile priorities are signed 32-bit in PMP but 16-bit in scripts | `map-to-js` re-ranks them |

## On the Nitro computer
Python environment `~/Projects/0ad-dev/.venv` and Blender in `~/Apps/blender` are found automatically. Source art at v0.28.0:
`~/Projects/0ad-dev/refs/0ad-official-v0.28.0`. Scratch files: `~/.cache/dacians-0ad` (safe to delete).
