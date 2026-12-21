# Project status

Updated 2026-12-21. Branch `phase-1-infrastructure`. **Phase 1 is complete**, with the limits below.

| # | Experiment | Result |
|---|---|---|
| 1 | Import game assets | **Pass** (static). Animated: **partial** |
| 2 | Original Dacian building | **Pass** |
| 3 | Automated conversion | **Pass** (buildings) |
| 4 | Native integration | **Pass** in Atlas; building it in a live match is untested by design |
| 5 | Map import | **Pass** |
| 6 | Map export | **Pass** |
| 7 | Asset library | **Pass** as a prototype |

## Works now
Everything in the README's "Use" section. 11 automated tests pass, also from a fresh clone.

## Open
- `structures/dac/house` uses civ `gaul` as a placeholder. A real `dac` civ needs `simulation/data/civs/dac.json` and more.
- Nobody has built the house in a match. AI agents must not start matches; the owner has to try it.
- No damage or construction-stage models for the house.
- Atlas was checked with software rendering, not on the graphics card.
- The repository has no licence for its own code and art yet. The owner must choose (see `docs/LICENSING.md`).
- `kush-extreme` and `dacians_dev` are the only mods the catalog was run with.
