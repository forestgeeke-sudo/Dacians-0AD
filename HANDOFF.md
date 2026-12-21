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
Phase 2, item 1 in `ROADMAP.md`. Add `simulation/data/civs/dac.json` to `mods/dacians_dev`, switch the house to `--civ dac`, and drop
`--buildable-by`: builders list `structures/{civ}/house`, so units of civ `dac` find it on their own.

## Checking something in Atlas
```bash
python tools/engine/make_overlay.py mods/dacians_dev/maps/scenarios/miletus_external_edit /tmp/view 163 219   # map, output, x, z
python tools/engine/atlas_session.py --display 101 --mods public,dacians_dev,view \
  --mod dacians_dev=mods/dacians_dev --mod view=/tmp/view zoom:4 shot:out.png
```
Atlas has no "open this map" option, so the overlay replaces its start-up map. It works on a copy.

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
| Tile priorities are signed 32-bit in PMP but 16-bit in scripts | `map-to-js` re-ranks them |

## On the Nitro computer
Python environment `~/Projects/0ad-dev/.venv` and Blender in `~/Apps/blender` are found automatically. Source art at v0.28.0:
`~/Projects/0ad-dev/refs/0ad-official-v0.28.0`. Scratch files: `~/.cache/dacians-0ad` (safe to delete).
