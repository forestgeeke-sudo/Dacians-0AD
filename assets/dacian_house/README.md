# Old Dacian house (Phase 1): superseded

**Do not use this model in the game.** `assets/dacian_set/` (`house_a`, `house_b`) replaced it.

Why: its texture coordinates run from 0 to 2.67 so that one texture strip repeats along a wall. The engine clamps model textures at 0..1
(`ObjectEntry.cpp`), so everything past the edge smears. `zeroad validate` reports this as an error. The buildings in `assets/dacian_set`
cut or shift long faces to stay inside the sheet.

Its actor, template, converted files and the overlay that let Gaul workers build it are gone from `mods/dacians_dev`, and so is
`examples/build_dacian_house.sh`. The last version with all of them is commit `5f7c37e`.

What is still used: `model/dac_house_high.glb` is the test input for "a bad simplification is rejected" (`tests/test_tools.py`). The rest stays as
the source behind the Phase 1 report.

Licence: scripts GPL-2.0-or-later; model and textures CC BY-SA 3.0. See `LICENSE.md` in the repository root.
